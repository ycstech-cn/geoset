# GeoSet 发布说明

本文说明 GeoSet 的可信发布流程。公开命令只有在对应版本成功上传 PyPI 后才可使用，实际发行记录以 PyPI 为准。

## 命名

- 产品显示名：GeoSet。
- PyPI分发名：拟用 geoset，提交时以平台接受为准；404检查不预留名称。
- CLI：geoset。
- MCP进程：geoset-mcp；工具名保留 geoset_audit 等前缀。
- Skill：$geoset-tools；自动安装入口 geoset install-skill。
- Python内部模块 geoset_local 不作为用户产品名。

## 账号与首次发布

用户在 https://pypi.org/account/register/ 注册并验证邮箱，按平台要求完成账号设置。不通过聊天发送密码或API令牌。

优先使用PyPI Trusted Publishing，使GitHub Actions以短期身份上传，无需长期密钥。官方说明：

- https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/
- https://docs.pypi.org/trusted-publishers/using-a-publisher/

GitHub源码仓库：ycstech-cn/geoset。源码公开时仅上传本产品目录中的必要文件，不上传网站工程、历史真实HTTP快照、测试环境、账号配置或本机路径资料。

首次PyPI项目在所有者账号（本次为 YCStech）中配置 Pending Publisher：

| 字段 | 值 |
|---|---|
| PyPI project name | geoset |
| GitHub owner | ycstech-cn |
| Repository | geoset |
| Workflow filename | publish.yml |
| Environment | pypi |

这些字段必须与实际创建的仓库/工作流一致，不能只按计划填写后就声称发布完成。Pending Publisher本身也不会占用包名。

工作流只允许手动触发，publish默认false；只有在main分支选择publish=true才会进入pypi发布job。创建仓库后先运行verify并检查结果。公开上传成功后再更新README的候选状态，不提前宣传pip命令可用。

## 发布前验收

```sh
python -m pytest -q
python -m build
python -m twine check dist/*
```

确认wheel包含四份Skill资源与geoset/geoset-mcp两个可执行入口。对候选做独立pip安装、uvx运行、uvx安装Skill、移走uv缓存后的Skill运行、安装失败恢复、本机MCP真实协议调用。已知上游两处问题保留在README，不重写评分；PDF环境限制明确说明。

旧1.0.0三份ZIP不覆盖。1.1.0只改分发、安装及配置入口，固定上游4.31.2，不改检测算法。

## 发布后验收

从公共PyPI实际安装，不能使用本地wheelhouse冒充公网验收：

```sh
python -m pip install geoset==1.1.0
geoset --version
uvx --from geoset==1.1.0 geoset --version
uvx --from geoset==1.1.0 geoset install-skill --target <新目录>
uvx --from geoset==1.1.0 geoset-mcp
```

最后一条是stdio服务，需要用MCP客户端握手及调用工具，不将进程等待输入误判为卡住。不连接YCS网站API。
