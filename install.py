"""Source ZIP fallback installer; public entry point: geoset install-skill."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

def main():
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description='从源码包安装 GeoSet Skill 及独立环境。')
    parser.add_argument('--target',type=Path)
    args=parser.parse_args()
    if sys.version_info<(3,11):parser.error('需要 Python 3.11+。')
    source=Path(__file__).resolve().parent
    env=dict(os.environ)
    for key in list(env):
        if (key.lower() in {'http_proxy','https_proxy','all_proxy','pythonpath','pythonhome','virtual_env'}
            or key.upper().startswith('PIP_') and key.upper() not in {'PIP_NO_INDEX','PIP_FIND_LINKS'}):env.pop(key)
    env['PIP_CONFIG_FILE']=os.devnull;env['PIP_INDEX_URL']='https://pypi.org/simple'
    if 'ycstech.cn' in env.get('PIP_FIND_LINKS','').lower():env.pop('PIP_FIND_LINKS',None)
    try:
        with tempfile.TemporaryDirectory(prefix='geoset-bootstrap-') as directory:
            stage=Path(directory);python=stage/('env/Scripts/python.exe' if os.name=='nt' else 'env/bin/python')
            venv.EnvBuilder(with_pip=True).create(stage/'env')
            pip=[str(python),'-m','pip','--disable-pip-version-check','--cache-dir',str(stage/'cache')]
            subprocess.run([*pip,'wheel','--no-deps','--wheel-dir',str(stage/'wheels'),str(source)],env=env,check=True)
            wheels=list((stage/'wheels').glob('geoset-*.whl'))
            if len(wheels)!=1:raise ValueError('未取得唯一的 GeoSet wheel。')
            subprocess.run([*pip,'install',str(wheels[0])],env=env,check=True)
            command=[str(python),'-m','geoset_local.cli','install-skill','--package-file',str(wheels[0])]
            if args.target:command+=['--target',str(args.target.expanduser().absolute())]
            subprocess.run(command,env=env,check=True)
    except (OSError,ValueError,subprocess.CalledProcessError) as error:
        print('安装未完成：'+(str(error) if isinstance(error,ValueError) else '请核对网络、依赖与目标目录。'),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
