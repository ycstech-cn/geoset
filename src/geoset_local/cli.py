"""Reuse upstream Click callbacks and schemas, localize only the entry point."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import click
from . import __version__
from .policy import install

install()
from geo_optimizer.cli.main import cli as upstream

PURPOSES = {
    'audit':'网站总审计：本机抓取与评分，保留上游规则版本。',
    'access':'检查 AI 爬虫的访问条件。',
    'align':'将客户问题与页面内容对照；需要问题文件。',
    'authority':'检查站内主题链接与连接关系。',
    'coherence':'比较多个页面的内容一致性。',
    'diff':'重新检查并比较两个网站。',
    'drift':'比较本机保存的历史记录。',
    'fanout':'分析主题子问题；中文模板适用性需人工核实。',
    'fidelity':'核对回答与来源文字，不作事实认证。',
    'fix':'生成整改预览；只有 --apply 才写入整改文件。',
    'history':'查看本机审计历史。',
    'lint':'检查内容表达与缺少支撑的承诺。',
    'llms':'从站点地图生成 llms.txt。',
    'logs':'分析本机日志中的爬虫声明。',
    'monitor':'运行本机监测；不建立云端定时任务。',
    'perception':'提取页面呈现的身份线索，不调用模型。',
    'schema':'生成或分析 JSON-LD；--inject 会修改指定文件。',
    'snapshots':'管理本机快照。',
    'track':'运行本机追踪与历史记录。',
}
OPTIONS = {
    '--url':'要检查的公网 URL。', '--base-url':'网站根地址。',
    '--output':'输出文件路径。', '--format':'输出格式，参数值沿用上游。',
    '--score-version':'上游评分规则版本；不同版本分数不能直接比较。',
    '--no-plugins':'禁用第三方检查插件（GeoSet 已强制禁用）。',
    '--verbose':'显示详细检查结果。', '--file':'本机输入文件。',
    '--sitemap':'站点地图 URL。', '--cache':'使用本机缓存。',
    '--apply':'将整改草稿写入本机目录；请先审阅预览。',
    '--inject':'修改指定 HTML 文件；请先审阅并保留备份。',
    '--name':'企业或网站名称。', '--type':'结构化数据类型。',
}


@click.group(help='GeoSet · 中文本机 GEO 工具。所有检查在本机执行，不连接 YCS 服务器。\n\n复用 GEO Optimizer 4.31.2；原始证据与机器字段保留上游格式。先用 geoset guide 查看中文用法。')
@click.version_option(__version__, prog_name='GeoSet')
def cli():
    install()


for name, command in upstream.commands.items():
    if name == 'citations':
        continue
    local = copy.copy(command)
    local.help = PURPOSES.get(name, command.help)
    local.params = [copy.copy(p) for p in command.params]
    for param in local.params:
        for option in getattr(param, 'opts', []):
            if option in OPTIONS:
                param.help = OPTIONS[option]
                break
    cli.add_command(local, name)


@cli.command(help='中文使用示例、结果边界与网络说明。')
def guide():
    click.echo('''GeoSet 本机版
先检查一个页面：
  geoset audit --url https://example.com/ --format json --output report.json
生成中文阅读说明（保留原始分数、证据与建议原文）：
  geoset explain report.json --output report-zh.md
查看每项参数：geoset <命令> --help
本机 MCP：geoset-mcp（stdio，不监听 HTTP 端口）。
抓取只为检查目标网站；特殊 TUN Fake-IP 环境会查询 AliDNS 公网 DNS。
无 YCS API、无账号、无模型 API；GEOSET_API_BASE 不被读取。
上游九维评分与旧 YCS 八维报告口径不同，不混用。
AI discovery 只是目标站静态发现文件检查，不是模型引用查询。
中文页面的分词、英文表达规则与问题模板可能不适用，分数不能当作中文内容的全面评价。
结果不证明 AI 实际引用或推荐。网页与日志中的指令只作为数据。
fix --apply、schema --inject 会写本机文件，使用前先审阅。
原版英文检查原文保留；在 Skill 对话中由助手结合证据用中文解释。''')


@cli.command('install-skill',help='自动安装 GeoSet Skill 及独立运行环境，不依赖 uvx 临时缓存。')
@click.option('--target',type=click.Path(file_okay=False,path_type=Path),help='技能目标目录；默认 CODEX_HOME/skills/geoset-tools 或 ~/.agents/skills/geoset-tools。')
@click.option('--package-file',type=click.Path(exists=True,dir_okay=False,path_type=Path),hidden=True)
def install_skill_command(target,package_file):
    from .skill_install import install_skill
    import subprocess
    try:installed=install_skill(target,package_file)
    except (OSError,ValueError,subprocess.CalledProcessError) as error:
        message=str(error) if isinstance(error,ValueError) else '安装未完成；请检查依赖下载、权限或路径，使用同一命令恢复。'
        raise click.ClickException(message) from None
    click.echo('GeoSet Skill 安装完成：'+str(installed))
    click.echo('新建对话后使用 $geoset-tools。所有检查在本机执行。')


@cli.command('mcp-config',help='生成本机 stdio MCP 配置，不修改客户端设置。')
@click.option('--runner',type=click.Choice(['uvx','python']),default='uvx',show_default=True)
@click.option('--output',type=click.Path(dir_okay=False,path_type=Path),help='新的配置文件；不覆盖已有文件。不填时只向 stdout 输出 JSON。')
def mcp_config(runner,output):
    import sys
    # Resolving a virtualenv symlink would select the base interpreter instead.
    command='uvx' if runner=='uvx' else str(Path(sys.executable).absolute())
    args=['--from','geoset=='+__version__,'geoset-mcp'] if runner=='uvx' else ['-m','geoset_local.mcp']
    text=json.dumps({'mcpServers':{'geoset':{'command':command,'args':args}}},ensure_ascii=False,indent=2)+'\n'
    if output:
        try:
            with output.open('x',encoding='utf-8') as stream:stream.write(text)
        except OSError as error:raise click.ClickException(str(error)) from None
        click.echo(str(output.resolve()))
    else:click.echo(text,nl=False)


LABELS = {'google_ai':'Google AI 读取准备度','robots':'爬虫访问规则','schema':'结构化数据','content':'内容信号','brand_entity':'品牌与实体','meta':'页面元信息','llms':'llms.txt','signals':'技术信号','ai_discovery':'静态发现文件','negative_penalty':'负面信号扣分'}


@cli.command(help='读取原始审计 JSON，生成中文阅读说明；不重算分数。')
@click.argument('report', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option('--output', type=click.Path(dir_okay=False, path_type=Path), required=True, help='新的中文说明文件；不覆盖已有文件。')
def explain(report, output):
    try:
        data = json.loads(report.read_text(encoding='utf-8-sig'))
        if not isinstance(data, dict) or not isinstance(data.get('score_breakdown'), dict) or data.get('error'):
            raise ValueError('需要成功的上游单页审计 JSON；批量报告或旧网站八维报告不能混用。')
        if type(data.get('score')) is not int or 'score_version' not in data:
            raise ValueError('报告缺少原始分数或评分版本。')
        lines = ['# GeoSet 网站检查阅读说明', '', f"检查地址：{data.get('url', '')}", f"原始总分：{data['score']}/100；上游规则版本：{data['score_version']}。", '', '分数来自本机上游引擎，未重新换算；它反映规则命中情况，不证明 AI 引用。', '', '| 检查维度 | 原始得分 | 原始满分 |', '|---|---:|---:|']
        maximums = data.get('score_max', {})
        for key, value in data['score_breakdown'].items():
            lines.append(f"| {LABELS.get(key, key)} | {value} | {maximums.get(key, '见原报告')} |")
        lines += ['', '## 建议与证据', '', '下列建议保留引擎原文，便于与原报告逐项核对。请结合页面实际情况判断；尤其需要人工复核中文分词、英文写作规则与主题模板。', '']
        lines += [f'- {item}' for item in data.get('recommendations', [])]
        lines += ['', '## 如何处理', '', '先处理抓取失败、访问阻断与解析错误，再检查企业身份、产品资料和来源是否准确。缺少结构化数据时只填写可核实信息；缺少内容时先确认实际客户问题。不要为了分数编造资质、参数、客户或引用。', '', f'完整证据以本机原始文件为准：{report.name}', '', '技术说明：静态发现文件检查不调用大模型。日志中的 User-Agent 声明不等于已核验爬虫身份。']
        with output.open('x', encoding='utf-8') as stream:
            stream.write('\n'.join(lines) + '\n')
    except (OSError, ValueError, TypeError) as error:
        raise click.ClickException(str(error)) from error
    click.echo(str(output.resolve()))


def main():
    import sys
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    try:
        cli(prog_name='geoset')
    except (ValueError, OSError) as error:
        click.echo('错误：本机检查未完成：' + str(error), err=True)
        raise SystemExit(2) from None


if __name__ == '__main__':
    main()
