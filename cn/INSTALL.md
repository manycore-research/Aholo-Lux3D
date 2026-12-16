# 安装 Aholo3D 中国版

请在当前 Agent 的个人环境中安装 Aholo3D，连接中国站账号，并验证连接。只安装本指南指定的版本。安装过程无需上传素材、创建任务或消耗积分。

| 项目 | 值 |
| --- | --- |
| 版本 | `1.2.5` |
| 安装包 | `https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/fbb0c0e587bab95a754d9ee7c2fcf18e9195def5/packages/1.2.5/cn/package.zip` |
| SHA-256 | `073b5cc557d468721f3845c88266ab1e9d172c8744eb93e6d5482e2c996afb31` |
| 插件 ID / MCP 名称 | `aholo3d-cn` |
| Skill 名称 | `aholo3d` |
| MCP 地址 | `https://api.aholo3d.cn/lux3d-mcp/mcp` |

## 1. 检查现有安装

检查已安装的插件、Skill 和 MCP 连接。两个地区都使用 `aholo3d` 作为 Skill 名称，请核对实际连接地址。

- 同版本、同地区且组件完整时，直接跳到第 4 步。已有连接或有效授权可以复用。
- 如发现国际版、旧版双区插件、同名冲突或本地修改，先说明影响，征得用户同意后再替换。不要跨站复用凭据。
- 升级前备份需要修改的文件和配置。保留无关配置，不要自动降级。

## 2. 下载并核对安装包

通过上方 HTTPS 地址下载 ZIP，核对 SHA-256，再解压到临时目录。拒绝包含绝对路径或越出解压目录的文件。

确认根目录的 `plugin.json` 中插件 ID 和版本与上表一致，`mcp.json` 仅包含上表中的服务和地址，且存在 `skills/aholo3d/SKILL.md`。任一检查失败都应停止，不要执行包内脚本。

## 3. 选择一种安装方式

如果宿主支持从目录安装 Agent Plugins 1.0.0，并能加载 Skill 和远程 OAuth MCP，使用原生安装器安装解压后的包根目录，然后跳到第 4 步。

否则按当前宿主分别安装组件。复制完整的 `skills/aholo3d/` 目录，包括脚本、参考文档和资源。仅在缺少对应连接时执行添加命令。

### Codex

将 Skill 安装到 `~/.agents/skills/aholo3d/`。用 `codex mcp list` 检查现有连接。

```sh
codex mcp add aholo3d-cn --url https://api.aholo3d.cn/lux3d-mcp/mcp
```

需要登录时执行 `codex mcp login aholo3d-cn`。

### Claude Code

将 Skill 安装到 `~/.claude/skills/aholo3d/`。用 `claude mcp list` 检查现有连接。

```sh
claude mcp add --transport http --scope user aholo3d-cn https://api.aholo3d.cn/lux3d-mcp/mcp
```

需要登录时使用 `/mcp`。

### 其他宿主

先确认宿主支持个人 Skill、Streamable HTTP 和 OAuth。按宿主文档安装 Skill，并使用上表的名称和地址注册 MCP。缺少必要能力时，说明限制并停止。

## 4. 验证并反馈

按需重载宿主。确认能发现 `aholo3d` Skill 和 `aholo3d-cn` 服务。需要授权时，引导用户在浏览器完成中国站登录。由宿主管理 OAuth，按需申请 `get_user_info`，不要让用户在聊天中粘贴令牌。

仅通过 `aholo3d-cn` 调用只读工具 `get_account_balance`。可用此指令复查：「帮我查询 Aholo3D 账户余额。」

向用户报告版本、地区、安装范围和验证结果。若仍需登录或重启，明确说明待办步骤。若安装失败，只回滚本次改动，并说明尚未恢复的内容。
