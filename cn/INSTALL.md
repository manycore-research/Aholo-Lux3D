# 安装 Aholo3D 中国版

仅在用户明确要求安装时操作。安装国内版 Common Skill 1.2.6，供上线前验收。只安装本地 Skill，首次使用时再连接 MCP。不要创建任务、上传素材或消耗积分。

1. 检查当前宿主支持的 Skill 目录及安装范围。使用 Python 3.10–3.14。若已有 `aholo3d` 或 `aholo-lux3d`，先核对地区、版本和本地修改。两个地区共用同一目录，不能直接覆盖。发生冲突时先征得用户同意，保留原配置、授权和任务记录。
2. 在临时目录下载以下四个文件，保留原文件名。执行前核对脚本及 ZIP 的 SHA-256，并核对 ZIP 旁的校验文件。任何不符都应停止。

- [install_common_skill.py](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/scripts/install_common_skill.py)
- [common_skill_update.py](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/scripts/common_skill_update.py)
- [Aholo3D-cn-1.2.6.zip](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/dist/common/history/1.2.6/regional-candidates/cn/Aholo3D-cn-1.2.6.zip)
- [Aholo3D-cn-1.2.6.zip.sha256](https://raw.githubusercontent.com/manycore-research/Aholo-Lux3D/403edc158d039917b343bc2873629f46a7c88e83/dist/common/history/1.2.6/regional-candidates/cn/Aholo3D-cn-1.2.6.zip.sha256)

```text
928cb5fa64880a9e715e5be0183131005f44bfacff8d8844b120d43f07458d3c  install_common_skill.py
93c68853ed03e0e1b01b31344e80777e2df0fe655a2bcbec71d569cf1af1ed2b  common_skill_update.py
34853fce6fb0b0311a9f4207eb3ca29066923bbd4384d12065e39a56f801a40b  Aholo3D-cn-1.2.6.zip
```

3. 在临时目录执行以下命令。将路径参数替换为宿主加载 Skill 的实际绝对父目录。仅当用户明确提供邀请码时才追加 `--invite-code` 参数，不要回显邀请码。

```sh
python3 -B install_common_skill.py --archive "Aholo3D-cn-1.2.6.zip" --skills-dir "/absolute/path/to/skills"
```

4. 核对安装回执中的版本为 `1.2.6`、地区为 `cn`，并检查 `aholo3d/SKILL.md`。按需重载宿主，报告安装路径和 Skill 实际加载状态。未加载时说明下一步。
5. 首次使用时按完整 URL 复用 `https://api.aholo3d.cn/lux3d-mcp/mcp` 的 Streamable HTTP 连接。缺少时注册为 `aholo3d`。若名称被其他地址占用，先报告冲突。由宿主管理 OAuth，使用只读余额查询验证账号。
