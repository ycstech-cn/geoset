"""Runtime boundary: no YCS service, no installed check plugins, no env proxy.

This is a boundary for GeoSet entry points, not an OS firewall for other apps.
"""
from __future__ import annotations
import ipaddress
import os
import socket
from urllib.parse import urlsplit

_installed = False
_dns = socket.getaddrinfo


def forbidden(host):
    if isinstance(host, bytes):
        host = host.decode('ascii', errors='replace')
    host = str(host or '').lower().rstrip('.')
    return host == 'ycstech.cn' or host.endswith('.ycstech.cn')


def assert_allowed(url):
    host = urlsplit(url if '://' in url else 'https://' + url).hostname
    if forbidden(host):
        raise ValueError('GeoSet 本机版禁止连接 YCS 服务器（包括将其作为检查目标）。')


def install():
    global _installed
    os.environ['GEO_NO_PLUGINS'] = '1'
    if _installed:
        return
    _installed = True

    def guarded_dns(host, *args, **kwargs):
        if forbidden(host):
            raise OSError('GeoSet 本机版禁止连接 YCS 服务器。')
        return _dns(host, *args, **kwargs)
    socket.getaddrinfo = guarded_dns

    import requests
    original_request = requests.sessions.Session.request
    original_init = requests.sessions.Session.__init__

    def init(session, *args, **kwargs):
        original_init(session, *args, **kwargs)
        # Do not inherit an old YCS/proxy routing configuration from another app.
        session.trust_env = False

    def request(session, method, url, *args, **kwargs):
        assert_allowed(url)
        return original_request(session, method, url, *args, **kwargs)
    requests.sessions.Session.__init__ = init
    requests.sessions.Session.request = request
    # Upstream audit can use the async fetcher; cover both HTTPX paths too.
    import httpx
    for client_type in (httpx.Client, httpx.AsyncClient):
        original_client_init = client_type.__init__
        def make_init(original):
            def client_init(client, *args, **kwargs):
                kwargs['trust_env'] = False
                original(client, *args, **kwargs)
            return client_init
        client_type.__init__ = make_init(original_client_init)
    install_fake_ip_fallback()


def install_fake_ip_fallback():
    """Only resolve via public DoH when every system answer is TUN Fake-IP."""
    from geo_optimizer.utils import validators
    original = validators.resolve_and_validate_url
    cache = {}

    def resolve(url):
        assert_allowed(url)
        result = original(url)
        if result[0]:
            return result
        # A DNS fallback must not undo a scheme/credential/internal-host rejection.
        structural_ok, _, _ = validators._validate_url_structure(url)
        if not structural_ok:
            return result
        host = urlsplit(url).hostname
        try:
            addresses = {ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(host, None)}
            fake = ipaddress.ip_network('198.18.0.0/15')
            if not addresses or not all(ip in fake for ip in addresses):
                return result
            if host not in cache:
                import httpx
                response = httpx.get('https://dns.alidns.com/resolve', params={'name':host, 'type':'A'}, timeout=8, trust_env=False)
                response.raise_for_status()
                body = response.json()
                ips = [item['data'] for item in body.get('Answer', []) if item.get('type') == 1]
                if body.get('Status') != 0 or not ips or not all(
                    isinstance(ipaddress.ip_address(ip), ipaddress.IPv4Address)
                    and ipaddress.ip_address(ip).is_global
                    and not validators._check_ip_blocked(ip)[0] for ip in ips
                ):
                    return result
                cache[host] = ips
            return True, None, cache[host]
        except Exception:
            # Preserve upstream failure, never relax private-address validation.
            return result
    validators.resolve_and_validate_url = resolve
