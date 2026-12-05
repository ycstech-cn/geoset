# GeoSet 本机工具说明

命令与参数保持上游形式，执行前用 `<python> -m geoset_local.cli <命令> --help` 确认。全部在本机计算；参数中的目标网站需要联网。

| 任务 | CLI | 材料及边界 |
|---|---|---|
| 网站总审计 | `audit --url URL --format json --output report.json` | 单页 URL；默认九维规则 v5，不调用 YCS API |
| 爬虫访问条件 | `access --url URL` | 访问声明与技术状态，不代表实际被引用 |
| 整改草稿 | `fix --url URL` | 先预览；`--apply` 才写本机文件，不部署 |
| llms.txt | `llms --base-url URL --output llms.txt` | 读取站点地图，结果需人工审核 |
| JSON-LD 生成 | `schema --type organization --name 企业名称 --url URL` | 名称等由用户核实；不认证事实 |
| HTML 中的 JSON-LD | `schema --file page.html --analyze` | 本机 HTML；MCP 可直接校验 JSON 字符串 |
| 客户问题覆盖 | `align` | 需要页面 URL 与实际问题文件；用 --help 获取参数 |
| 内容表达 | `lint` | 中文表达规则覆盖有限，逐项核对原文 |
| 主题子问题 | `fanout` | 模板偏向英文，不把空命中当作中文主题缺失 |
| 回答与来源 | `fidelity` | 需要真实回答与来源；不是事实认证 |
| 两站比较 | `diff` | 重新审计两个网站，网络结果可能变化 |
| 本机历史变化 | `history` / `drift` | 需要此前保存在本机的同规则记录 |
| 日志分析 | `logs` | 读取用户提供并脱敏的日志；不把 UA 当作身份认证 |
| 多页关系 | `coherence` / `authority` | 可能读取站点地图及其页面，范围用参数控制 |
| 页面身份线索 | `perception` | 提取页面身份，不查询模型实际印象 |
| 快照及追踪 | `snapshots` / `track` / `monitor` | 数据保存在本机；不建立云端账户或自动化 |
| 中文阅读说明 | `explain report.json --output report-zh.md` | 只读成功的单页原版 JSON，不重算分数，不覆盖文件 |

## MCP

本机 stdio 共 12 项，复用上游函数和参数，仅改 GeoSet 名称及中文描述：
`geoset_audit`、`geoset_fix`、`geoset_llms_generate`、`geoset_citability`、`geoset_schema_validate`、`geoset_compare`、`geoset_gap_analysis`、`geoset_ai_discovery`、`geoset_check_bots`、`geoset_trust_score`、`geoset_negative_signals`、`geoset_factual_accuracy`。

客户端通过 tools/list 获得准确参数。JSON-LD 校验参数名为 `json_string`，不是本机路径；网站审计参数为 `url`，可选 `score_version` 与 `include_receipt`。

CLI 与 MCP 的任务颗粒度沿用原版，不强行凑成旧网页的 21 项清单；底层共用同一引擎。原版 MCP `compare` 是重新检查多个网站，不能拿两份文件内容当 URL。旧版 GeoSet 的报告对比参数不适用于这里。

## 中国企业解释示例

发现缺少 Organization 数据时，先核对网页中企业名称与联系方式，再说明可以补哪些已核实字段。发现产品页没有数字线索时，核实该页是否本来需要参数；不能建议随意增加数字。发现英文规则没有命中中文内容时，阅读中文原文，明确规则适用性有限，不把它当作企业内容质量定论。

不提供外部模型 API 查询，不另算行业分数，不以评分保证排名或引用。
