# 安装 Aholo3D

为当前用户安装中国版，并通过宿主的 OAuth 流程连接账号。用用户的语言反馈结果。

```yaml
name: Aholo3D
version: "1.2.5"
region: cn
plugin_id: aholo3d-cn
package: https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/aa149b9688f49e12883344a122617eed8e84ef24/packages/1.2.5/cn/package.zip
sha256: "45196d3c3c1f71dc67986b951bc83c6907b1d1c17c8abbe68f4b7af3ea18c58d"
skill: skills/aholo3d/
build: "5809ce8c06395afa7929cba77cd0114ab11856be9e30ea42ad63aa4955d22417"
mcp:
  name: aholo3d-cn
  transport: streamable-http
  url: https://api.aholo3d.cn/lux3d-mcp/mcp
  authentication: oauth
  scope: get_user_info
```

## 1. 只检查 Aholo3D

读取宿主已有的 Skill 和 MCP 配置，按包含路径的完整地址识别连接。国内外共用同一个 Skill 目录。遇到另一地区的安装、同名服务地址冲突、更新版本或本地修改时，先说明影响，征得同意后再替换。保留其他设置、用户文件和已有授权。

复用匹配的组件。按组件安装时，核对 `skills/aholo3d/references/installation.json` 中的构建标识及入口文件、展示配置和图标。缺少标识的旧版 1.2.5 需要更新 Skill。先备份受影响文件。已有完整且匹配的 Skill 时跳过下载，只补缺失组件。

## 2. 选择一种方式安装

需要安装文件时，通过上方 HTTPS 链接下载 ZIP，核对 SHA-256 后解压到临时目录。拒绝绝对路径、链接和越界路径。核对根目录 `plugin.json` 里的插件 ID 和版本、`mcp.json` 中唯一的服务和地址，以及 Skill 目录。任一项不符就停止。

已知宿主支持从本地目录安装含 Skill 和 OAuth MCP 的 Agent Plugins 1.0.0 包时，使用原生安装器。否则直接按组件安装，完整复制 `skills/aholo3d/`，包括 `agents/`、资源、参考文档和脚本。仅在缺少连接时按宿主格式注册。只执行对应宿主的步骤。

**Codex** · `~/.agents/skills/aholo3d/`

- 缺少连接时添加 `codex mcp add aholo3d-cn --url https://api.aholo3d.cn/lux3d-mcp/mcp`
- 需要登录时使用 `codex mcp login aholo3d-cn`

**Claude Code** · `~/.claude/skills/aholo3d/`

- 缺少连接时添加 `claude mcp add --transport http --scope user aholo3d-cn https://api.aholo3d.cn/lux3d-mcp/mcp`
- 需要登录时使用 `/mcp`

**其他宿主** · 使用宿主支持的个人 Skill 目录和 MCP 配置入口，按清单设置 Streamable HTTP 和 OAuth。

仅支持部分组件时，安装支持的部分并说明限制。不要猜测命令或修改无关配置。失败时只回滚本次操作。

## 3. 授权并结束

复用有效授权。需要登录时，由宿主发起 OAuth，用户在浏览器中授权。不要在聊天中索取令牌。宿主无法提供授权状态时，注明状态未确认，不强制重新登录。

仅核对已安装文件、连接地址和宿主提供的状态，到此结束。安装期间不查余额、不调用业务工具、不上传素材、不准备运行依赖、不编写额外验证脚本。不要启动新会话、重启应用或要求用户这样做。需要账号信息时，等首次相关任务再获取。

两个组件和 OAuth 都确认后，回复「Aholo3D 已安装并连接账号。描述想创建的模型，或上传一张参考图，就可以开始了。」否则说明已完成的部分、待授权步骤或宿主限制。
