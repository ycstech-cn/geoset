# GeoSet

[![M8ven Score](https://m8ven.ai/badge/mcp/ycstech-cn-geoset-gmyz9w)](https://m8ven.ai/mcp/ycstech-cn-geoset-gmyz9w?s=readme)

**生成式引擎优化（GEO）工具集 · Generative Engine Optimization Toolkit**

GEO = Generative Engine Optimization（生成式引擎优化）：研究网站内容如何被 AI 搜索与生成式回答发现、理解并引用。GeoSet 把这件事做成可执行的检查与报告。

GeoSet 帮助网站运营者、内容团队、开发者和 GEO 从业者，检查网站是否具备便于 AI 搜索系统发现、访问、理解和引用的信息条件，并将检查结果整理为报告和改进建议。工具围绕网站审计、内容分析、结构化数据检查、网站比较与历史追踪展开，支持 **CLI、MCP、Skills** 三种使用方式。

[快速安装](#快速安装) · [Windows](#windows) · [Linux](#linux) · [macOS](#macos) · [功能介绍](#功能介绍) · [MCP 配置](#mcp-配置) · [许可与第三方声明](#许可与第三方声明)

## 快速安装

已安装 [uv](https://docs.astral.sh/uv/getting-started/installation/) 时，Windows、Linux、macOS 均可使用以下命令。运行环境要求 Python 3.11+；uv 可按需下载兼容的 Python。

### CLI：一条命令安装

```sh
uv tool install geoset
```

安装后查看版本和中文指南：

```sh
geoset --version
geoset guide
```

已有 Python 3.11+ 和可用的 pip 环境，也可以运行 `python -m pip install geoset`。Linux、macOS 的 pip 安装建议使用虚拟环境，详见下方系统说明。

### Skill：一条命令安装

```sh
uvx --from geoset geoset install-skill
```

自动安装技能文件及独立 Python 环境。在支持该技能目录的 AI 客户端中新建对话，使用：

```text
$geoset-tools 检查 https://example.com/，解释主要问题并保存检查报告。
```

### MCP：一条命令启动

```sh
uvx --from geoset==1.1.1 geoset-mcp
```

该命令自动准备所需包并启动 stdio 工具进程；要让 AI 调用工具，还需在客户端添加下文的 [MCP 配置](#mcp-配置)。终端中等待输入属于正常状态。

三个入口共用检查引擎，按需要选择即可。首次安装需要联网下载依赖，耗时取决于网络情况。

## Windows、Linux、macOS 安装

### Windows

打开 PowerShell，通过 WinGet 安装 uv：

```powershell
winget install --id=astral-sh.uv -e
```

安装后重新打开 PowerShell，再运行：

```powershell
uv tool install geoset
geoset --version
```

没有 WinGet 时，可选择 [uv 官方提供的其他安装方式](https://docs.astral.sh/uv/getting-started/installation/)。

如果已有 Python 3.11+，也可直接使用 pip：

```powershell
py -m pip install geoset
```

电脑没有 `py`、但有 `python` 命令时，改用 `python -m pip install geoset`。安装 Skill 或启动 MCP 使用上面的通用 `uvx` 命令。

### Linux

在终端安装 uv：

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

按安装提示重新打开终端，然后执行：

```sh
uv tool install geoset
geoset --version
```

已有 Python 3.11+、希望使用 pip 时，建议使用独立环境：

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install geoset
geoset --version
```

部分发行版需要先通过系统包管理器安装 Python 的 `venv` 支持。以后使用此 pip 环境时，先运行 `source .venv/bin/activate`。安装 Skill 或启动 MCP 使用上面的通用 `uvx` 命令。

### macOS

在终端安装 uv：

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

已使用 Homebrew 的用户也可以选择：

```sh
brew install uv
```

任选一种方式安装 uv 后，重新打开终端，再执行：

```sh
uv tool install geoset
geoset --version
```

已有 Python 3.11+、希望使用 pip 时：

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install geoset
geoset --version
```

以后使用此 pip 环境时，先运行 `source .venv/bin/activate`。安装 Skill 或启动 MCP 使用上面的通用 `uvx` 命令。

### 找不到命令时

若 uv 提示工具目录未加入 PATH，运行以下命令后重新打开终端：

```sh
uv tool update-shell
```

环境准备方式参照 [uv 安装文档](https://docs.astral.sh/uv/getting-started/installation/)和[工具管理文档](https://docs.astral.sh/uv/guides/tools/)。

## 第一次检查网站

将网址替换为需要检查的公开页面：

```sh
geoset audit --url https://example.com/ --format json --output report.json
```

GeoSet 抓取目标页面并执行检查，将规则得分、证据、建议及评分版本等结果保存为 `report.json`。一次单页审计不代表检查了网站全部页面。

生成中文阅读说明：

```sh
geoset explain report.json --output report-zh.md
```

阅读说明保留原始得分，部分建议保留英文原文以便核对，不重新计算总分。请为输出选择新路径。

查看功能和参数：

```sh
geoset --help
geoset audit --help
```

## 功能介绍

### 网站审计与访问检查

| 功能 | 检查内容与用途 |
|---|---|
| 网站总审计 | 综合检查访问条件、结构化数据、内容、品牌实体、元信息和静态发现文件等信号，生成得分、证据与建议 |
| 爬虫访问条件 | 检查 robots.txt 等访问声明及相关技术条件，辅助排查访问问题 |
| 内容可引用性 | 检查便于提取和引用的内容结构与信息线索 |
| 静态发现文件 | 检查目标站点的相关发现文件，不调用大模型 |
| 信任与负面信号 | 提取来源、身份及可能影响可信度的页面信号，辅助人工判断 |

适合网站现状检查、页面上线前复核和整改问题整理。部分专项由 MCP 独立提供，CLI 按命令组织检查任务。

### 结构化数据与配置生成

| 功能 | 输入与输出 |
|---|---|
| JSON-LD 生成 | 根据名称、类型、网址等输入，生成结构化数据草稿 |
| JSON-LD 分析与校验 | 分析本机 HTML 中的数据，或通过 MCP 校验 JSON-LD 文本 |
| llms.txt 生成 | 读取站点地图，整理 llms.txt 草稿 |
| 整改草稿 | 根据目标网站的检查结果生成可审阅的整改内容 |

生成企业结构化数据草稿：

```sh
geoset schema --type organization --name "企业名称" --url https://example.com/
```

生成 llms.txt：

```sh
geoset llms --base-url https://example.com/ --output llms.txt
```

结果需要人工审核。企业名称、产品信息、联系方式及其他事实字段应核实后填写；模板占位内容应替换或删除。

### 内容与客户问题分析

| 功能 | 用途 |
|---|---|
| 客户问题覆盖 | 将实际问题清单与页面内容对照，查找覆盖线索与缺口 |
| 内容表达检查 | 检查部分表达模式、承诺与支撑线索 |
| 主题子问题分析 | 辅助梳理主题下可能需要回答的问题 |
| 回答与来源核对 | 对照真实回答和来源文字，检查匹配与偏离情况 |
| 页面身份线索 | 提取页面呈现的企业、品牌和业务身份信息 |

仅提供网址不能完成需要问题清单、回答文本或来源材料的全部分析。部分规则偏向英文，中文结果应结合原文复核。

### 多页面与网站比较

| 功能 | 用途 |
|---|---|
| 内容一致性 | 查找多页面或不同描述之间的潜在冲突 |
| 站内主题链接 | 检查页面之间的主题连接关系 |
| 网站比较 | 重新检查多个目标，比较同口径结果 |
| 差异分析 | 识别两个网站的检查差异及处理方向 |

比较应使用相同评分版本。网站变化、抓取状态与缓存差异可能影响结果。

### 日志、历史与追踪

| 功能 | 用途 |
|---|---|
| 日志分析 | 分析用户提供的日志中的爬虫 User-Agent 声明 |
| 审计历史与变化 | 查看本机已有记录，并比较历史变化 |
| 快照管理 | 管理本机保存的检查快照 |
| 监测与追踪 | 在本机执行监测与记录任务 |

日志应先脱敏，历史比较需要已有记录。监测需要相应进程或任务实际运行，安装 GeoSet 不会自动建立定时任务。

## CLI、MCP、Skills 怎么选

| 入口 | 适用场景 | 使用方式 |
|---|---|---|
| CLI | 终端操作、脚本处理、生成报告文件 | 输入 `geoset` 命令 |
| Skills | 用自然语言安排检查并解释结果 | AI 助手按技能说明选择并调用本机工具 |
| MCP | 将工具接入支持 MCP 的 AI 客户端 | 客户端发现并调用 `geoset_*` 工具 |

三个入口的任务组织与工具数量不同，底层共用检查引擎。

### CLI 命令一览

| 命令 | 功能 | 命令 | 功能 |
|---|---|---|---|
| `audit` | 网站总审计 | `access` | 爬虫访问条件 |
| `align` | 问题与内容对照 | `authority` | 站内主题链接 |
| `coherence` | 内容一致性 | `diff` | 网站比较 |
| `drift` | 历史变化 | `fanout` | 主题子问题 |
| `fidelity` | 回答与来源核对 | `fix` | 整改预览与草稿 |
| `history` | 审计历史 | `lint` | 内容表达检查 |
| `llms` | llms.txt 生成 | `logs` | 日志分析 |
| `monitor` | 本机监测 | `perception` | 页面身份线索 |
| `schema` | JSON-LD 生成与分析 | `snapshots` | 快照管理 |
| `track` | 本机追踪 | | |

辅助命令：`guide` 查看中文指南，`explain` 生成报告阅读说明，`install-skill` 安装技能，`mcp-config` 生成 MCP 配置。每项参数可通过 `geoset <命令> --help` 查看。

### Skill 安装位置

默认写入 `CODEX_HOME/skills/geoset-tools`；未设置 `CODEX_HOME` 时写入 `~/.agents/skills/geoset-tools`。客户端需要支持该技能格式，并有权读取目录、执行本机工具。

指定客户端实际读取的技能目录，例如：

Windows：

```powershell
uvx --from geoset geoset install-skill --target "C:\my-skills\geoset-tools"
```

Linux / macOS：

```sh
uvx --from geoset geoset install-skill --target "$HOME/my-skills/geoset-tools"
```

示例路径需替换为实际技能目录。Skill 使用目录内的独立 Python 环境，uvx 缓存清理后仍可运行。未知旧目录不会覆盖；已有旧版时先备份或另选目录，安装中断可使用同一命令恢复。

## MCP 配置

在支持本机 stdio MCP 的客户端添加：

```json
{
  "mcpServers": {
    "geoset": {
      "command": "uvx",
      "args": ["--from", "geoset==1.1.1", "geoset-mcp"]
    }
  }
}
```

客户端需能找到 `uvx`；如找不到，可填入本机 `uvx` 可执行文件的绝对路径。不同客户端的设置入口和配置外层结构可能不同。

已安装 CLI 时，运行 `geoset mcp-config` 输出配置。已有持久 Python 环境时，运行 `geoset mcp-config --runner python` 生成使用当前解释器绝对路径的配置。命令不会自动修改客户端设置。

MCP 通过 stdio 通信，不监听 HTTP 端口。提供 12 项工具，准确参数由客户端通过工具列表获取：

| 工具 | 功能 |
|---|---|
| `geoset_audit` | 网站总审计 |
| `geoset_fix` | 整改草稿 |
| `geoset_llms_generate` | llms.txt 生成 |
| `geoset_citability` | 可引用性信号 |
| `geoset_schema_validate` | JSON-LD 校验 |
| `geoset_compare` | 多网站比较 |
| `geoset_gap_analysis` | 差异分析 |
| `geoset_ai_discovery` | 静态发现文件 |
| `geoset_check_bots` | 爬虫访问规则 |
| `geoset_trust_score` | 信任信号 |
| `geoset_negative_signals` | 负面信号 |
| `geoset_factual_accuracy` | 来源与一致性线索 |

## 运行方式与结果说明

检查在本机执行。网页检查需要联网读取目标网站；日志、文本和历史记录类任务使用提供的材料。普通网络使用系统 DNS，特殊 TUN Fake-IP 环境可能通过 AliDNS 查询目标主机名。不调用大模型 API，不包含付费引用查询。

使用 Skill 或 MCP 时，AI 客户端如何处理工具结果，由该客户端及其模型服务决定，应另行核对客户端的数据设置。

**检查分数反映规则命中情况，不代表网站已经获得 AI 引用，也不保证特定排名或推荐结果。**

- 不同 `score_version` 的得分不能直接比较；抓取或解析失败时应先处理错误，不能将失败解释为零分。
- 部分分词、表达规则和问题模板偏向英文，中文内容需结合原文复核。部分参数、证据与建议保留英文。
- robots.txt 允许访问不代表实际来访；日志 User-Agent 声明不等于已核验爬虫身份；文字匹配不等于事实认证。
- 意图命中词前五条的展示顺序或内容可能不稳定，数量与分数不受此问题影响。
- 一致性规则可能将同一页面的多段描述计入跨页冲突，需要人工复核。
- PDF 导出需可选 WeasyPrint 和对应系统运行库，默认安装不保证可用。三个系统的依赖不同，见 [WeasyPrint 安装说明](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation)。
- `fix --apply` 与 `schema --inject` 会写本机文件，使用前应审阅并备份。GeoSet 不自动部署或发布网站修改。

### 平台验证状态

| 平台 | 已完成验证 |
|---|---|
| Windows | 公开安装包 pip、uvx、Skill 安装及 MCP 真实调用 |
| Linux | GitHub 自动化测试与打包检查 |
| macOS | 提供安装方式，尚未完成实际运行验收 |

## 下载与反馈

- [PyPI](https://pypi.org/project/geoset/)：命令安装所用的软件包。
- [GitHub Releases](https://github.com/ycstech-cn/geoset/releases)：下载 wheel 和源码包。
- [Issues](https://github.com/ycstech-cn/geoset/issues)：提交问题与建议。

本地 wheel 安装示例：`python -m pip install ./geoset-1.1.1-py3-none-any.whl`。源码安装步骤与发布流程见 [RELEASING.md](https://github.com/ycstech-cn/geoset/blob/main/RELEASING.md)。

反馈时请附 GeoSet 版本、操作系统、执行命令及脱敏错误信息，不提交密码、令牌或未经脱敏的客户材料。

## 许可与第三方声明

GeoSet 由 **[上海赢钞帅科技有限公司](https://ycstech.cn)（YCS Tech）**维护。

GeoSet 自有代码与文档采用 [MIT License](https://github.com/ycstech-cn/geoset/blob/main/LICENSE)，允许在保留必要版权与许可声明的条件下使用、修改和再分发，包括商业使用。

检查引擎使用 [Auriti Labs / GEO Optimizer](https://github.com/Auriti-Labs/geo-optimizer-skill) 4.31.2，保留 Juan Camilo Auriti 的版权与 MIT 许可声明。其他第三方依赖保留各自许可，完整来源说明见 [NOTICE](https://github.com/ycstech-cn/geoset/blob/main/NOTICE)。

软件按现状提供，不保证特定排名、流量或 AI 引用结果。
