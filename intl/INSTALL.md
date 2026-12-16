# Install Aholo3D International

Act only on an explicit installation request. Install Common Skill 1.2.6 for International accounts for acceptance testing. Install the local Skill only. Connect MCP on first use. Do not submit tasks, upload assets or spend credits during setup.

1. Identify the host's supported Skill directory and scope. Use Python 3.10–3.14. Check existing `aholo3d` and `aholo-lux3d` installations for region, version and local edits. Both editions share a directory. Ask before resolving conflicts and preserve credentials, settings and task history.
2. Download all four files below into one temporary directory under their original names. Check the scripts and ZIP against the SHA-256 values below before execution. Check the ZIP sidecar too. Stop on any mismatch.

- [install_common_skill.py](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/scripts/install_common_skill.py)
- [common_skill_update.py](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/scripts/common_skill_update.py)
- [Aholo3D-intl-1.2.6.zip](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/dist/common/history/1.2.6/regional-candidates/intl/Aholo3D-intl-1.2.6.zip)
- [Aholo3D-intl-1.2.6.zip.sha256](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/dist/common/history/1.2.6/regional-candidates/intl/Aholo3D-intl-1.2.6.zip.sha256)

```text
928cb5fa64880a9e715e5be0183131005f44bfacff8d8844b120d43f07458d3c  install_common_skill.py
93c68853ed03e0e1b01b31344e80777e2df0fe655a2bcbec71d569cf1af1ed2b  common_skill_update.py
281e869571704a8d40f4068b162badcf4ac148c3ce7d0386a9de4dd81fec15f4  Aholo3D-intl-1.2.6.zip
```

3. Run the command from the temporary directory. Replace the directory argument with the absolute path of the host's Skill parent directory. Pass `--invite-code` only if explicitly supplied by the user. Never echo the code.

```sh
python3 -B install_common_skill.py --archive "Aholo3D-intl-1.2.6.zip" --skills-dir "/absolute/path/to/skills"
```

4. Check the receipt for version `1.2.6` and region `international`. Confirm `aholo3d/SKILL.md` exists. Reload if needed and report the path and actual discovery status, including any pending steps.
5. On first use, reuse the Streamable HTTP connection matching `https://api.aholo.ai/lux3d-mcp/mcp` exactly. If absent, register it as `aholo3d-intl`. Stop on a conflicting name. Use host-managed OAuth and verify the account with a read-only balance check.
