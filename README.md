# GeoSet

面向中文用户的本机 GEO 工具，提供 **CLI、Skill、MCP** 三种入口。基于 [Auriti Labs / GEO Optimizer](https://github.com/Auriti-Labs/geo-optimizer-skill) 4.31.2，复用检查引擎与评分；由 YCS Tech（上海赢钞帅科技有限公司）提供品牌入口、中文引导和阅读说明。

**所有检查（包括总审计）在使用者电脑执行，不连接 YCS 服务器，不需要 YCS 账号。**网页检查仍需联网读取目标网站，不提供模型 API 或付费引用查询。

> 1.1.0 已发布至 [PyPI](https://pypi.org/project/geoset/1.1.0/)，源码和安装包也可从 [GitHub Release](https://github.com/ycstech-cn/geoset/releases/tag/v1.1.0) 获取。

## CLI

Python 3.11+：

```sh
python -m pip install geoset
geoset --version
geoset guide
geoset audit --url https://example.com/ --format json --output report.json
geoset explain report.json --output report-zh.md
```

需要隔离环境时可用 `uv tool install geoset`。产品显示名是 GeoSet，终端命令统一小写 geoset。分发名由未发布的 geoset-local 调整为 geoset；内部模块名 geoset_local 保留，避免触及检查核心。

## Skill

已安装uv的用户：

```sh
uvx --from geoset==1.1.0 geoset install-skill
```

已安装CLI的用户也可运行 `geoset install-skill`。安装器把Skill文件和独立 .venv 一起准备好，不只是复制SKILL.md；uvx缓存被回收后，Skill仍可运行。

默认目标为 CODEX_HOME/skills/geoset-tools；未设置CODEX_HOME时为 ~/.agents/skills/geoset-tools。可用 `--target` 指定实际技能目录，不进行客户端专项适配。安装后新建对话使用 `$geoset-tools`。旧版或未知文件不会覆盖，先备份旧目录或另选目标；安装中断可用同一命令恢复。

## 本机 MCP

已安装uv的用户可启动：

```sh
uvx --from geoset==1.1.0 geoset-mcp
```

进程等待stdio消息，不监听HTTP。客户端通常填写：

```json
{"mcpServers":{"geoset":{"command":"uvx","args":["--from","geoset==1.1.0","geoset-mcp"]}}}
```

`geoset mcp-config`输出上述JSON；`geoset mcp-config --runner python`使用当前解释器的绝对路径，适合已有持久Python环境。加 `--output mcp-local.json` 写入新文件，不覆盖已有文件，不自动改客户端。不要填写YCS服务器URL。

## 本地 wheel 与源码安装

使用本地wheel：

```sh
python -m pip install ./geoset-1.1.0-py3-none-any.whl
geoset --version
```

本地Skill验收：`geoset install-skill --target <新目录> --package-file <本地wheel路径>`。公开使用不需要 --package-file。源码ZIP保留 `python install.py --target <新技能目录>` 作为备用。

首次安装从公共Python包源下载依赖，不经过YCS。pip/uv本身由用户准备。

## 能力与已知限制

- 核心固定复用上游4.31.2和原版九维规则，不同score_version或旧网站八维报告不可直接混用，不另拼总分。
- CLI复用19个原命令，提供guide/explain/install-skill/mcp-config四个辅助入口；MCP保留12项工具。Skill指导使用本机工具，三个入口不强求工具数量相同。
- 静态ai_discovery检查只读取目标网站的发现文件，不调用模型。需要模型API的citations不提供。
- 中文化主要是帮助、引导与解释；部分参数/证据为英文。中文分词、英语措辞规则和子问题模板需人工复核。
- PDF需可选WeasyPrint及所在系统的运行库，不属于默认装完即用功能。
- 上游命中词列表有顺序及前五条展示不稳定的问题，但数量/分数不变；上游跨页一致性规则可能把同页多种描述计入跨页冲突。用户决定暂不修改这两处，不能宣称已修复。
- 分数不证明实际AI引用或企业事实真实；error非空时不把失败当零分。robots允许不等于实际来访，UA声明不等于爬虫身份。
- fix先预览；--apply和schema --inject会写本机文件，先审阅。没有自动发布、部署或云端定时任务。
- 普通网络用系统DNS；TUN Fake-IP时经AliDNS HTTPS查询主机名，不修改系统DNS或放开内网。GeoSet入口拒绝YCS域及子域、忽略环境代理、禁用第三方检查插件。这不是系统防火墙。
- 依赖会附带其原始geo/geo-mcp入口；本产品使用geoset/geoset-mcp，原版入口不经过GeoSet限制。

## 来源与发布

薄包装和中文说明采用MIT许可，依赖保留各自许可证。保留Auriti Labs / Juan Camilo Auriti来源，不将其算法宣称为YCS原创或表示得到其背书。见LICENSE、NOTICE。

旧1.0.0三个ZIP和验收保留；1.1.0只调整分发与安装，不改检测算法。发布流程与验证要求见 [RELEASING.md](RELEASING.md)。
