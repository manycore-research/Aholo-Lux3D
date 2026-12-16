# Install Aholo3D International

Install Aholo3D for the current user, connect their International account and verify access. Do not upload assets, create tasks or spend credits during setup.

| Item | Value |
| --- | --- |
| Version | `1.2.5` |
| Package | `https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/fbb0c0e587bab95a754d9ee7c2fcf18e9195def5/packages/1.2.5/intl/package.zip` |
| SHA-256 | `4996e1e341cd1c82f3fe16a0f0a25bd2302598062c5dcca789bc9b8b4f73adbc` |
| Plugin ID / MCP server | `aholo3d-intl` |
| Skill | `aholo3d` |
| MCP endpoint | `https://api.aholo.ai/lux3d-mcp/mcp` |

## 1. Check the current installation

Inspect installed plugins, Skills and MCP connections. Both editions use the Skill name `aholo3d`, so check the actual endpoint.

- If the same version and region are fully installed, skip to step 4. Reuse matching connections and valid authorization.
- If you find the China edition, the legacy dual-region plugin, a name conflict or local edits, explain the impact and ask before replacing anything. Never transfer credentials between regions.
- Before upgrading, back up affected files and settings. Preserve unrelated configuration and avoid automatic downgrades.

## 2. Download and verify the package

Download the ZIP over HTTPS from the URL above. Verify its SHA-256 before extracting it into a temporary directory. Reject absolute paths and entries that escape the extraction directory.

Check that the root `plugin.json` matches the plugin ID and version above, that `mcp.json` lists only the specified server and endpoint, and that `skills/aholo3d/SKILL.md` exists. If any check fails, stop without running bundled scripts.

## 3. Choose one installation method

If the host supports installing Agent Plugins 1.0.0 from a directory with Skills and remote OAuth MCP, use its native installer on the extracted package root. Then skip to step 4.

Otherwise, follow the instructions for your host below. Copy the complete `skills/aholo3d/` directory, including scripts, references and assets. Run the add command only if the connection is missing.

### Codex

Install the Skill at `~/.agents/skills/aholo3d/`. Check existing connections with `codex mcp list`.

```sh
codex mcp add aholo3d-intl --url https://api.aholo.ai/lux3d-mcp/mcp
```

If sign-in is needed, run `codex mcp login aholo3d-intl`.

### Claude Code

Install the Skill at `~/.claude/skills/aholo3d/`. Check existing connections with `claude mcp list`.

```sh
claude mcp add --transport http --scope user aholo3d-intl https://api.aholo.ai/lux3d-mcp/mcp
```

Use `/mcp` to sign in if needed.

### Other hosts

Confirm support for personal Skills, Streamable HTTP and OAuth before making changes. Follow the host documentation to install the Skill and register the MCP server with the name and URL above. If a required capability is missing, explain the limitation and stop.

## 4. Verify and report

Reload the host if needed. Confirm discovery of the `aholo3d` Skill and the `aholo3d-intl` server. If authorization is required, guide the user through International sign-in in the browser. Let the host manage OAuth, requesting `get_user_info` when needed. Never ask for tokens in chat.

Call the read-only `get_account_balance` tool through `aholo3d-intl` only. The user can repeat this check by asking “What is my Aholo3D account balance?”

Report the version, region, installation scope and verification result. Identify any pending sign-in or restart. If installation fails, roll back only changes from this attempt and report anything that could not be restored.
