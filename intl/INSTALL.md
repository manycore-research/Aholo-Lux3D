# Install Aholo3D

Install the International edition for the current user and connect their account through the host's OAuth flow. Use the user's language for progress and results.

```yaml
name: Aholo3D
version: "1.2.5"
region: international
plugin_id: aholo3d-intl
package: https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/aa149b9688f49e12883344a122617eed8e84ef24/packages/1.2.5/intl/package.zip
sha256: "826ef2a08f18ab83fe39275c48275c9e1716a089bf63da0e59ba1d3ab41a4a84"
skill: skills/aholo3d/
build: "bac62c07a6f20e2a97516a6085af68997def76d891ebe1b6a1fbf1b8a1af8a5e"
mcp:
  name: aholo3d-intl
  transport: streamable-http
  url: https://api.aholo.ai/lux3d-mcp/mcp
  authentication: oauth
  scope: get_user_info
```

## 1. Check only Aholo3D

Use the host's existing Skill and MCP settings. Match the full endpoint, including the path. Both editions use the same Skill directory. If another edition, a conflicting server name, a newer version or local edits are present, stop and ask before replacing anything. Preserve other settings, user files and existing authorization.

Reuse matching components. For a component install, compare `skills/aholo3d/references/installation.json` with the build above and check the entry point, UI metadata and icon. Earlier 1.2.5 builds without this marker need the updated Skill. Back up managed files before updating. Skip the download if the Skill is current and complete. Repair only missing components.

## 2. Install once

If files are needed, download the ZIP over HTTPS and verify the SHA-256 above before extracting into a temporary directory. Reject absolute paths, links and path traversal. Check the root `plugin.json` ID and version, the single server in `mcp.json` and the Skill directory against the manifest. Stop on any mismatch.

Use a known native installer if it accepts local Agent Plugins 1.0.0 with Skills and OAuth MCP. Otherwise install components directly. Copy all of `skills/aholo3d/`, including `agents/`, assets, references and scripts. Register only a missing connection. Use the host's native transport syntax. Choose just one host below.

**Codex** · `~/.agents/skills/aholo3d/`

- Add only if missing `codex mcp add aholo3d-intl --url https://api.aholo.ai/lux3d-mcp/mcp`
- Sign in if needed `codex mcp login aholo3d-intl`

**Claude Code** · `~/.claude/skills/aholo3d/`

- Add only if missing `claude mcp add --transport http --scope user aholo3d-intl https://api.aholo.ai/lux3d-mcp/mcp`
- Sign in if needed `/mcp`

**Other hosts** · Use the host's personal Skill location and MCP settings for Streamable HTTP and OAuth as specified above.

If only one component is supported, install that component and report the limitation. Do not guess unsupported commands or change unrelated settings. On failure, undo only the changes from this attempt.

## 3. Sign in and finish

Reuse valid authorization. If sign-in is required, start host-managed OAuth and let the user authorize in the browser. Never ask for tokens in chat. If the host cannot report status, leave it unconfirmed without forcing another login.

Verify only the installed files, configured endpoint and available host status. Stop there. Do not query balances, call business tools, upload assets, install runtime dependencies, launch another session, restart the host or ask the user to do so. Do not write custom verification scripts. Defer account checks to the first task that needs them.

If both components and OAuth are confirmed, say “Aholo3D is installed and connected. Describe a model or upload a reference image to get started.” Otherwise report what is installed and any pending authorization or unsupported capability.
