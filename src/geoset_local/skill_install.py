"""Install bundled Skill plus a persistent environment, independent of uvx cache."""
from importlib.resources import files
import json
import os
from pathlib import Path
import stat
import subprocess
import venv
from . import __version__

RESOURCES=('SKILL.md','agents/openai.yaml','references/tools.md','scripts/geoset.py')

def resource_files():
    root=files('geoset_local').joinpath('skill_bundle')
    return {name:root.joinpath(*name.split('/')).read_bytes() for name in RESOURCES}

def child_environment():
    env=dict(os.environ)
    for key in list(env):
        if (key.lower() in {'http_proxy','https_proxy','all_proxy','pythonpath','pythonhome','virtual_env'}
            or key.upper().startswith('PIP_') and key.upper() not in {'PIP_NO_INDEX','PIP_FIND_LINKS'}):
            env.pop(key)
    env['PIP_CONFIG_FILE']=os.devnull
    env['PIP_INDEX_URL']='https://pypi.org/simple'
    # Local wheel directories are supported for offline release verification.
    links=env.get('PIP_FIND_LINKS','').lower()
    if 'ycstech.cn' in links:env.pop('PIP_FIND_LINKS',None)
    return env

def linked(path):
    try:info=path.lstat()
    except FileNotFoundError:return False
    return path.is_symlink() or bool(getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))

def default_target():
    base=Path(os.environ['CODEX_HOME'])/'skills' if os.environ.get('CODEX_HOME') else Path.home()/'.agents/skills'
    return base/'geoset-tools'

def install_skill(target=None,package_file=None):
    target=Path(target if target is not None else default_target()).expanduser().absolute()
    for part in (target,*target.parents):
        if linked(part):raise ValueError('目标目录或上级包含符号链接/目录联接，已停止。')
    target=target.resolve()
    marker=target/'.geoset-skill.json'
    state={}
    if target.exists() and any(target.iterdir()):
        try:
            state=json.loads(marker.read_text(encoding='utf-8'))
            if state.get('name')!='geoset-skill' or state.get('format')!=1:raise ValueError()
        except (OSError,ValueError,AttributeError):
            raise ValueError('目标已有其他文件或旧版技能，请先备份旧目录或另选 --target。') from None
        for folder,dirs,names in os.walk(target,followlinks=False):
            for name in [*dirs,*names]:
                path=Path(folder)/name
                safe_lib64=os.name!='nt' and path==target/'.venv/lib64' and path.is_symlink() and path.resolve()==target/'.venv/lib'
                if linked(path) and not safe_lib64:raise ValueError('目标内存在符号链接/目录联接，已停止。')
    resources=resource_files()
    if package_file is not None:
        package_file=Path(package_file).expanduser().resolve(strict=True)
        if package_file.suffix!='.whl':raise ValueError('本地安装文件必须是 .whl。')
    target.mkdir(parents=True,exist_ok=True)
    metadata={'name':'geoset-skill','format':1,'package_version':__version__,'state':'creating'}
    marker.write_text(json.dumps(metadata),encoding='utf-8')
    env=target/'.venv'
    python=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not python.is_file() or state.get('state')!='ready':venv.EnvBuilder(with_pip=True).create(env)
    child=child_environment()
    package=str(package_file) if package_file else 'geoset=='+__version__
    subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check','--cache-dir',str(target/'.pip-cache'),package],env=child,check=True)
    # Verify version before copying resources from this release.
    subprocess.run([str(python),'-c',"from geoset_local import __version__; assert __version__ == "+repr(__version__)],env=child,check=True)
    for name,body in resources.items():
        destination=target/name;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(body)
    subprocess.run([str(python),'-m','geoset_local.cli','--version'],env=child,check=True)
    metadata['state']='ready';marker.write_text(json.dumps(metadata),encoding='utf-8')
    return target
