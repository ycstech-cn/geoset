import json
import socket
from unittest.mock import patch

import pytest
from click.testing import CliRunner


def test_ycs_domains_rejected_before_dns():
    from geoset_local.policy import install, assert_allowed
    install()
    for host in ['ycstech.cn', 'WWW.YCSTECH.CN.', 'audit.ycstech.cn']:
        with pytest.raises(ValueError, match='YCS'):
            assert_allowed('https://' + host + '/audit/')
        with pytest.raises(OSError, match='YCS'):
            socket.getaddrinfo(host, 443)


def test_cli_reuses_upstream_and_removes_model_api_command():
    from geoset_local.cli import cli
    from geo_optimizer.cli.main import cli as upstream
    assert 'audit' in cli.commands
    assert cli.commands['audit'].callback is upstream.commands['audit'].callback
    assert 'citations' not in cli.commands
    result = CliRunner().invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert 'GeoSet' in result.output and '本机' in result.output


def test_real_schema_validation(tmp_path):
    from geoset_local.cli import cli
    source = tmp_path / 'schema.json'
    source.write_text(json.dumps({'@context':'https://schema.org','@type':'Organization','name':'示例企业','url':'https://example.com/'}), encoding='utf-8')
    result = CliRunner().invoke(cli, ['schema', '--type', 'organization', '--name', '示例企业', '--url', 'https://example.com/'])
    assert result.exit_code == 0
    assert '示例企业' in result.output and 'Organization' in result.output


def test_mcp_has_local_upstream_tools_no_citations():
    import asyncio
    from geoset_local.mcp import create_server
    async def run():
        server = create_server()
        names = {t.name for t in await server.list_tools()}
        assert 'geoset_audit' in names and 'geoset_schema_validate' in names
        assert len(names) == 12
        assert not any('citation' in n for n in names)
        result = await server.call_tool('geoset_schema_validate', {'json_string':json.dumps({'@context':'https://schema.org','@type':'Organization','name':'示例企业','url':'https://example.com/'})})
        assert result
    asyncio.run(run())


def test_plugins_disabled_and_remote_base_ignored(monkeypatch):
    import os
    monkeypatch.setenv('GEOSET_API_BASE','https://ycstech.cn')
    monkeypatch.setenv('GEO_NO_PLUGINS','0')
    from geoset_local.policy import install
    install()
    assert os.environ['GEO_NO_PLUGINS'] == '1'


def test_redirect_request_to_ycs_blocked_before_transport():
    from geoset_local.policy import install
    import requests
    install()
    with patch.object(requests.adapters.HTTPAdapter, 'send') as send:
        with pytest.raises(ValueError, match='YCS'):
            requests.get('https://www.ycstech.cn/audit/')
        send.assert_not_called()


@pytest.mark.parametrize('url', ['ftp://public.example/file', 'https://user:pass@public.example/', 'https://localhost/'])
def test_fake_ip_never_bypasses_url_structure(url):
    from geoset_local.policy import install
    from geo_optimizer.utils import validators
    import httpx
    install()
    fake = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('198.18.0.1', 0))]
    response = httpx.Response(200, json={'Status':0,'Answer':[{'type':1,'data':'93.184.216.34'}]}, request=httpx.Request('GET','https://dns.alidns.com/resolve'))
    with patch('socket.getaddrinfo', return_value=fake), patch('httpx.get', return_value=response) as doh:
        assert validators.resolve_and_validate_url(url)[0] is False
        doh.assert_not_called()


def test_explain_preserves_score_and_refuses_overwrite(tmp_path):
    from geoset_local.cli import cli
    source = tmp_path / 'report.json'
    source.write_text(json.dumps({'score':55,'score_version':5,'score_breakdown':{'robots':14},'score_max':{'robots':14},'recommendations':['Original evidence'],'error':None}), encoding='utf-8')
    output = tmp_path / '中文.md'
    runner = CliRunner()
    result = runner.invoke(cli, ['explain',str(source),'--output',str(output)])
    assert result.exit_code == 0
    text = output.read_text(encoding='utf-8')
    assert '55/100' in text and 'Original evidence' in text and '爬虫访问规则' in text
    second = runner.invoke(cli, ['explain',str(source),'--output',str(output)])
    assert second.exit_code != 0
    assert output.read_text(encoding='utf-8') == text


def test_request_does_not_inherit_environment_proxy(monkeypatch):
    from geoset_local.policy import install
    import requests
    install()
    monkeypatch.setenv('HTTPS_PROXY', 'https://ycstech.cn:443')
    assert requests.Session().trust_env is False


def test_async_and_sync_httpx_do_not_inherit_proxy(monkeypatch):
    from geoset_local.policy import install
    import httpx
    install()
    monkeypatch.setenv('HTTPS_PROXY', 'http://198.51.100.1:8080')
    monkeypatch.setenv('ALL_PROXY', 'http://198.51.100.1:8080')
    with httpx.Client() as client:
        assert client._trust_env is False
        assert not client._mounts
    import asyncio
    async def run():
        async with httpx.AsyncClient() as client:
            assert client._trust_env is False
            assert not client._mounts
    asyncio.run(run())


def test_ycs_cli_has_clear_error_without_traceback():
    import subprocess
    import sys
    from pathlib import Path
    import os
    env = {**os.environ, 'PYTHONPATH':str(Path(__file__).resolve().parents[1] / 'src')}
    result = subprocess.run([sys.executable,'-m','geoset_local.cli','audit','--url','https://ycstech.cn/','--format','json'], capture_output=True, text=True, encoding='utf-8', env=env)
    assert result.returncode != 0
    assert 'YCS' in result.stderr
    assert 'Traceback' not in result.stderr
