import json
from pathlib import Path
import pytest
from click.testing import CliRunner

def test_skill_resources_ship_with_python_package():
    from geoset_local.skill_install import resource_files
    resources=resource_files()
    assert set(resources)=={'SKILL.md','agents/openai.yaml','references/tools.md','scripts/geoset.py'}
    assert b'geoset-tools' in resources['SKILL.md']
    canonical=Path(__file__).resolve().parents[1]/'skill/geoset-tools'
    assert all(body==(canonical/name).read_bytes() for name,body in resources.items())

def test_install_skill_refuses_unmanaged_directory(tmp_path):
    from geoset_local.skill_install import install_skill
    target=tmp_path/'existing';target.mkdir();(target/'important.txt').write_text('keep')
    with pytest.raises(ValueError,match='已有'):install_skill(target)
    assert (target/'important.txt').read_text()=='keep'

def test_install_skill_refuses_link_before_mutation(tmp_path):
    from geoset_local.skill_install import install_skill
    other=tmp_path/'other';other.mkdir();link=tmp_path/'linked'
    try:link.symlink_to(other,target_is_directory=True)
    except OSError:pytest.skip('System cannot create symlinks')
    with pytest.raises(ValueError,match='链接|联接'):install_skill(link)
    assert not list(other.iterdir())

def test_installer_child_environment_does_not_use_ycs(monkeypatch):
    from geoset_local.skill_install import child_environment
    for name in ['HTTPS_PROXY','ALL_PROXY','PIP_PROXY','PIP_INDEX_URL','PIP_EXTRA_INDEX_URL']:
        monkeypatch.setenv(name,'https://ycstech.cn')
    monkeypatch.setenv('PIP_TARGET','E:/should-not-be-created-by-geoset')
    monkeypatch.setenv('PIP_PREFIX','E:/should-not-be-created-by-geoset')
    env=child_environment()
    assert 'HTTPS_PROXY' not in env and 'ALL_PROXY' not in env
    assert env['PIP_INDEX_URL']=='https://pypi.org/simple'
    assert 'PIP_EXTRA_INDEX_URL' not in env
    assert 'PIP_PROXY' not in env and 'PIP_TARGET' not in env and 'PIP_PREFIX' not in env

def test_mcp_config_has_geoset_command_and_is_pure_json():
    from geoset_local.cli import cli
    result=CliRunner().invoke(cli,['mcp-config'])
    assert result.exit_code==0
    server=json.loads(result.output)['mcpServers']['geoset']
    assert server['command']=='uvx'
    assert server['args']==['--from','geoset==1.1.0','geoset-mcp']
    assert 'ycstech' not in result.output

def test_mcp_python_config_is_local():
    import sys
    from geoset_local.cli import cli
    result=CliRunner().invoke(cli,['mcp-config','--runner','python'])
    assert result.exit_code==0
    config=json.loads(result.output)['mcpServers']['geoset']
    assert config['command']==str(Path(sys.executable).absolute())
    assert config['args']==['-m','geoset_local.mcp']

def test_mcp_config_does_not_overwrite_file(tmp_path):
    from geoset_local.cli import cli
    path=tmp_path/'config.json';path.write_text('keep')
    result=CliRunner().invoke(cli,['mcp-config','--output',str(path)])
    assert result.exit_code!=0 and path.read_text()=='keep'

def test_mcp_python_config_preserves_environment_path(tmp_path,monkeypatch):
    import os,subprocess,sys
    from geoset_local.cli import cli
    real=tmp_path/'runtime';real.mkdir();(real/'python.exe').write_bytes(b'fixture')
    alias=tmp_path/'venv'
    if os.name=='nt':
        result=subprocess.run(['cmd','/c','mklink','/J',str(alias),str(real)],capture_output=True)
        if result.returncode:pytest.skip('Cannot create test junction')
    else:alias.symlink_to(real,target_is_directory=True)
    selected=str(alias/'python.exe')
    monkeypatch.setattr(sys,'executable',selected)
    result=CliRunner().invoke(cli,['mcp-config','--runner','python'])
    assert result.exit_code==0
    assert json.loads(result.output)['mcpServers']['geoset']['command']==selected
