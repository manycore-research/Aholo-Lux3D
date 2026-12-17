# 安装 Aholo3D

为当前用户安装中国版，并通过宿主的 OAuth 流程连接账号。用用户的语言反馈结果。

```yaml
name: Aholo3D
version: "1.2.5"
region: cn
plugin_id: aholo3d-cn
package: https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/72b88d36c2d60f89f872d86a4341da40027989d5/packages/1.2.5/cn/package.zip
sha256: "7063a155f42b5156cba8edb0a2be27fe6b157086dd43ba3cbaed798d27cfcf7f"
skills:
  - skills/aholo3d-create/
  - skills/aholo3d-setup/
build: "919631cc6f342065a4759a3c344be524bd99b6606fa23765d42a358de35ba32c"
mcp:
  name: aholo3d-cn
  transport: streamable-http
  url: https://api.aholo3d.cn/lux3d-mcp/mcp
  authentication: oauth
  scope: get_user_info
```

## 1. 只检查 Aholo3D

读取宿主已有的 Skill 和 MCP 配置，按包含路径的完整地址识别连接。国内外使用相同的两个 Skill 名称。检查旧版 `aholo3d` 和其他插件提供的同名 `aholo3d-setup`。停用旧入口前说明影响并征得同意，备份到宿主不会加载的位置。不要删除其他插件的文件。遇到另一地区的安装、同名服务地址冲突、更新版本或本地修改时，先说明影响，征得同意后再替换。保留其他设置、用户文件和已有授权。

复用匹配的组件。按组件安装时，分别核对两个 Skill 的 `references/installation.json` 中的构建标识及入口文件、展示配置和图标。即使版本号同为 1.2.5，也要核对两个构建标识是否匹配。先备份受影响文件。两个 Skill 都完整且匹配时跳过下载，只补缺失组件。

## 2. 选择一种方式安装

需要安装文件时，通过上方 HTTPS 链接下载 ZIP，核对 SHA-256 后解压到临时目录。拒绝绝对路径、链接和越界路径。核对根目录 `plugin.json` 里的插件 ID 和版本、`mcp.json` 中唯一的服务和地址，以及 Skill 目录。任一项不符就停止。

已知宿主支持从本地目录安装含 Skill 和 OAuth MCP 的 Agent Plugins 1.0.0 包时，使用原生安装器。否则直接按组件安装，将 `skills/aholo3d-create/` 和 `skills/aholo3d-setup/` 两个目录并列完整复制到宿主的 Skill 根目录，包括 `agents/`、资源、参考文档和脚本。仅在缺少连接时按宿主格式注册。只执行对应宿主的步骤。

**Codex** · `~/.agents/skills/`

- 缺少连接时添加 `codex mcp add aholo3d-cn --url https://api.aholo3d.cn/lux3d-mcp/mcp`
- 需要登录时使用 `codex mcp login aholo3d-cn`

**Claude Code** · `~/.claude/skills/`

- 缺少连接时添加 `claude mcp add --transport http --scope user aholo3d-cn https://api.aholo3d.cn/lux3d-mcp/mcp`
- 需要登录时使用 `/mcp`

**其他宿主** · 使用宿主支持的个人 Skill 目录和 MCP 配置入口，按清单设置 Streamable HTTP 和 OAuth。

仅支持部分组件时，安装支持的部分并说明限制。不要猜测命令或修改无关配置。失败时只回滚本次操作。

## 3. 授权并结束

在当前会话按 `aholo3d-setup` 操作。若宿主暂未识别它，直接读取已安装的 SKILL.md。跳过宿主已完成的步骤，复用有效授权。需要登录时，优先使用宿主正在进行的 OAuth 流程，没有时再发起。不要在聊天中索取令牌。

一旦 OAuth 启动（包括注册 MCP 时自动启动），立即通过进度消息提供授权链接或浏览器操作提示。在当前会话中等待同一次授权，直到宿主确认成功、失败、授权过期或用户取消。单次轮询超时不代表授权过期。等待期间继续跟进，不要重复登录或发送最终回复。若宿主无法继续等待，说明授权仍待完成及具体限制。

仅以宿主返回的结果确认授权。没有进行中的流程且状态未知时，注明未确认，不强制重新登录。最后仅核对已安装文件、连接地址和宿主提供的状态。安装期间不查余额、不调用业务工具、不上传素材、不准备运行依赖、不编写额外验证脚本。不要启动新会话、重启应用或要求用户这样做。需要账号信息时，等首次相关任务再获取。

两个 Skill、MCP 和 OAuth 都确认后，回复「Aholo3D 已安装并连接账号。描述想创建的模型，或上传一张参考图，就可以开始了。」否则说明已完成的部分、待授权步骤或宿主限制。
