# Install Aholo3D

Install the International edition for the current user and connect their account through the host's OAuth flow. Use the user's language for progress and results.

```yaml
name: Aholo3D
version: "1.2.6"
region: international
plugin_id: aholo3d-intl
package: https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/4021e509a2df998b58740ba8134bc8a3ee28fab2/packages/1.2.6/intl/package.zip
sha256: "a8f1fb47083fd7a03e9363968215ef8bd97f2adf307f96d999baa1dbe47b970f"
skills:
  - skills/aholo3d-create/
  - skills/aholo3d-setup/
build: "c3d337b9c7e235af8edb40a68706274affdbfb78984fe17b11e38386b7189980"
mcp:
  name: aholo3d-intl
  transport: streamable-http
  url: https://api.aholo.ai/lux3d-mcp/mcp
  authentication: oauth
  scope: get_user_info
```

## 1. Check only Aholo3D

Use the host's existing Skill and MCP settings. Match the full endpoint, including the path. Both editions use the same two Skill names. Check for the old `aholo3d` Skill and a pre-existing `aholo3d-setup` from another plugin. Before retiring a legacy entry, explain the change and get permission. Keep it recoverable outside the host's discovery paths and never remove a different plugin's files. If another edition, a conflicting server name, a newer version or local edits are present, stop and ask before replacing anything. Preserve other settings, user files and existing authorization.

Reuse matching components. For a component install, compare each Skill’s `references/installation.json` with the build above and check the entry point, UI metadata and icon. Both Skills must match this build, even when the version numbers match. Back up managed files before updating. Skip the download if both Skills are current and complete. Repair only missing components.

## 2. Install once

If files are needed, download the ZIP over HTTPS and verify the SHA-256 above before extracting into a temporary directory. Reject absolute paths, links and path traversal. Check the root `plugin.json` ID and version, the single server in `mcp.json` and both Skill directories against the manifest. Stop on any mismatch.

Use a known native installer if it accepts local Agent Plugins 1.0.0 with Skills and OAuth MCP. Otherwise install components directly. Copy `skills/aholo3d-create/` and `skills/aholo3d-setup/` as sibling directories under the host’s Skill root, including `agents/`, assets, references and scripts. Register only a missing connection. Use the host's native transport syntax. Choose just one host below.

**Codex** · `~/.agents/skills/`

- Add only if missing `codex mcp add aholo3d-intl --url https://api.aholo.ai/lux3d-mcp/mcp`
- Sign in if needed `codex mcp login aholo3d-intl`

**Claude Code** · `~/.claude/skills/`

- Add only if missing `claude mcp add --transport http --scope user aholo3d-intl https://api.aholo.ai/lux3d-mcp/mcp`
- Sign in if needed `/mcp`

**Other hosts** · Use the host's personal Skill location and MCP settings for Streamable HTTP and OAuth as specified above.

If only one component is supported, install that component and report the limitation. Do not guess unsupported commands or change unrelated settings. On failure, undo only the changes from this attempt.

## 3. Sign in and finish

Follow `aholo3d-setup` in the current conversation. If it is not yet discoverable, read its installed SKILL.md directly. Skip any steps already completed by the host. Reuse valid authorization. If sign-in is required, reuse any active host-managed OAuth flow or start one if none is active. Never ask for tokens in chat.

If OAuth starts, including automatically during MCP registration, immediately share the authorization link or browser instructions in a progress update. Keep the current session open and wait on the same host operation until success, failure, expiry or user cancellation. A single poll timeout is not expiry. While pending, continue waiting without starting another login or sending a final reply. If the host cannot continue waiting, report authorization as pending and explain the limitation.

Only the host can confirm authorization. If no flow is active and status is unknown, report it as unconfirmed without forcing another login. Finish by checking only the installed files, configured endpoint and available host status. Do not query balances, call business tools, upload assets, install runtime dependencies, launch another session, restart the host or ask the user to do so. Do not write custom verification scripts. Defer account checks to the first task that needs them.

If both Skills, MCP and OAuth are confirmed, say “Aholo3D is installed and connected. Describe a model or upload a reference image to get started.” Otherwise report what is installed and any pending authorization or unsupported capability.
