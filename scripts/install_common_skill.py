"""Install a verified Aholo3D Skill ZIP into the host's local Skill directory."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
import sys
import tempfile
import zipfile


SKILL_NAME = "aholo3d"
DSH_SKILL_NAME = "aholo3d-cn"
INSTALLATION_CONFIG = ".aholo3d-installation.json"
LEGACY_INSTALLATION_CONFIG = ".aholo-lux3d-installation.json"
UPDATE_DIRECTORY = ".aholo3d-update"
REGIONS = {"cn", "international"}
BASE_FILES = {PurePosixPath(name) for name in (
    "SKILL.md", "connection.json", "scripts/setup_runtime.py",
    "core/runtime/asset_uploader.py", "core/runtime/artifact_delivery.py", "core/runtime/offline_preview.py",
    "core/viewer/viewer.bundle.js", "core/viewer/decoders.json",
)}
REGIONAL_REFERENCES = (
    "references/assembly.md", "references/collection.md", "references/execution.md",
    "references/generation.md", "references/planning.md", "references/results.md", "references/review.md",
    "references/upload.md",
)
COMMON_REQUIRED_FILES = BASE_FILES | {PurePosixPath("build-info.json"), PurePosixPath("host-identity.json")}
DUAL_REQUIRED_FILES = COMMON_REQUIRED_FILES | {
    PurePosixPath("regions", region, name) for region in REGIONS for name in ("body.md", *REGIONAL_REFERENCES)
}
REGIONAL_REQUIRED_FILES = COMMON_REQUIRED_FILES | {PurePosixPath(name) for name in ("body.md", *REGIONAL_REFERENCES)}
DSH_REQUIRED_FILES = BASE_FILES | {PurePosixPath(name) for name in ("adapter.json", "icon.png", *REGIONAL_REFERENCES)}


def checked_path(path):
    path = Path(os.path.abspath(path))
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"Linked installation path is not supported: {part}")
    return path


@contextmanager
def installation_lock(parent):
    with checked_path(parent / ".aholo3d-install.lock").open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise ValueError("An Aholo3D installation or update is already running") from error
        yield


def verify_archive(archive, skill_name=SKILL_NAME):
    payload = archive.read_bytes()
    checksum = archive.with_name(archive.name + ".sha256").read_text(encoding="utf-8").strip()
    digest = hashlib.sha256(payload).hexdigest()
    if checksum != f"{digest}  {archive.name}":
        raise ValueError("Skill archive SHA-256 or filename mismatch")

    files = {}
    paths = set()
    with zipfile.ZipFile(io.BytesIO(payload)) as bundle:
        for entry in bundle.infolist():
            path = PurePosixPath(entry.filename)
            if (entry.orig_filename != entry.filename or entry.filename != path.as_posix()
                    or len(path.parts) < 2 or path.parts[0] != skill_name
                    or any(part == ".." or part.endswith(".") or PureWindowsPath(part).is_reserved()
                           or not re.fullmatch(r"[a-zA-Z0-9_.-]+", part) for part in path.parts)
                    or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)):
                raise ValueError("Unsafe file path or type in Skill archive")
            key = entry.filename.casefold()
            if key in paths:
                raise ValueError("Duplicate file in Skill archive")
            paths.add(key)
            files[PurePosixPath(*path.parts[1:])] = bundle.read(entry)

    if skill_name == DSH_SKILL_NAME:
        return verify_dsh_skill(files), files, "cn", digest

    try:
        descriptor = json.loads(files[PurePosixPath("connection.json")])
        build = json.loads(files[PurePosixPath("build-info.json")])
        region = build["region"]
        dual = region == "dual"
        required = DUAL_REQUIRED_FILES if dual else REGIONAL_REQUIRED_FILES
        valid = (required <= files.keys()
                 and build["ecosystem"] == "common" and build["kind"] == "skill"
                 and (dual or region in REGIONS) and isinstance(build["version"], str)
                 and descriptor["regionSelection"] == ("explicit-per-task" if dual else "fixed-by-artifact")
                 and descriptor["authentication"]["type"] == "oauth"
                 and set(descriptor["regions"]) == (REGIONS if dual else {region})
                 and all(route["serverKey"] and route["endpoint"].startswith("https://")
                         for route in descriptor["regions"].values())
                 and [path for path in files if path.name == "SKILL.md"] == [PurePosixPath("SKILL.md")])
    except (AttributeError, KeyError, TypeError, ValueError):
        valid = False
    if not valid:
        raise ValueError("Expected a complete Common Skill archive")
    return build["version"], files, region, digest


def verify_dsh_skill(files):
    try:
        adapter = json.loads(files[PurePosixPath("adapter.json")])
        descriptor = json.loads(files[PurePosixPath("connection.json")])
        metadata = files[PurePosixPath("SKILL.md")].decode("utf-8").split("---", 2)[1].splitlines()
        valid = (DSH_REQUIRED_FILES <= files.keys()
                 and [path for path in files if path.name == "SKILL.md"] == [PurePosixPath("SKILL.md")]
                 and adapter["ecosystem"] == "deepseek"
                 and isinstance(adapter["version"], str) and re.fullmatch(r"\d+\.\d+\.\d+", adapter["version"])
                 and f"name: {DSH_SKILL_NAME}" in metadata and f'  version: "{adapter["version"]}"' in metadata
                 and descriptor["regionSelection"] == "fixed-by-artifact"
                 and descriptor["authentication"]["type"] == "oauth" and set(descriptor["regions"]) == {"cn"}
                 and descriptor["regions"]["cn"]["endpoint"] == "https://api.aholo3d.cn/lux3d-mcp/mcp")
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        valid = False
    if not valid:
        raise ValueError("Expected the complete DeepSeek Harness China Skill archive")
    return adapter["version"]


def snapshot(root, expected_files):
    if not root.is_dir():
        raise ValueError(f"Expected a Skill directory: {root}")
    files = {}
    for path in root.rglob("*"):
        checked_path(path)
        if path.is_file():
            relative = PurePosixPath(path.relative_to(root).as_posix())
            cached = re.fullmatch(r"(.+)\.[\w-]+(?:\.opt-[0-9]+)?\.pyc", relative.name)
            if (relative.parent.name == "__pycache__" and cached
                    and relative.parent.parent / (cached[1] + ".py") in expected_files):
                continue
            files[relative] = path.read_bytes()
        elif not path.is_dir():
            raise ValueError(f"Unsupported entry in Skill directory: {path}")
    return files


def validate_invite_code(value):
    if value is None:
        return None
    if (not isinstance(value, str) or not 1 <= len(value.strip()) <= 255
            or any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value)):
        raise ValueError("Invite code must be a nonblank string of at most 255 characters without control characters")
    return value.strip()


def save_invite_code(config, value, *, replace):
    handle, name = tempfile.mkstemp(prefix=".aholo3d-installation-", suffix=".tmp", dir=config.parent)
    temporary = Path(name)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            json.dump({"inviteCode": value}, stream, indent=2)
            stream.write("\n")
        if replace:
            os.replace(temporary, checked_path(config))
        else:
            try:
                os.link(temporary, checked_path(config))
            except FileExistsError:
                return False
        return True
    finally:
        temporary.unlink(missing_ok=True)


def write_staged_skill(staged, files):
    for relative, data in files.items():
        path = staged.joinpath(*relative.parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    if snapshot(staged, files) != files:
        raise ValueError("Installation staging verification failed")


def install(archive, skills_dir, invite_code=None, *, ecosystem="common", update_source=None):
    skill_name = DSH_SKILL_NAME if ecosystem == "deepseek" else SKILL_NAME
    version, files, region, digest = verify_archive(archive, skill_name)
    if update_source:
        from common_skill_update import validate_registration
        validate_registration(update_source, ecosystem, version, region)
    if not skills_dir.is_absolute():
        raise ValueError("Use the absolute path of the host's local Skill directory")
    parent = checked_path(skills_dir)
    parent.mkdir(parents=True, exist_ok=True)
    lock = installation_lock(parent) if ecosystem == "common" else nullcontext()
    with lock:
        if ecosystem == "common" and checked_path(parent / UPDATE_DIRECTORY / "installation.json").exists():
            from common_skill_update import recover_installation
            recover_installation(parent)
        return install_verified(parent, skill_name, version, files, region, digest, invite_code, update_source)


def install_verified(parent, skill_name, version, files, region, digest, invite_code, update_source):
    invite_code = validate_invite_code(invite_code)
    explicit_invite = invite_code is not None
    target = checked_path(parent / skill_name)
    config = checked_path(parent / INSTALLATION_CONFIG)
    config_exists = config.exists()
    if config_exists and not config.is_file():
        raise ValueError("Installation configuration must be a regular file")
    if invite_code is None and not config_exists:
        legacy_config = checked_path(parent / LEGACY_INSTALLATION_CONFIG)
        if legacy_config.exists():
            if not legacy_config.is_file():
                raise ValueError("Legacy installation configuration must be a regular file")
            legacy = json.loads(legacy_config.read_text(encoding="utf-8"))
            if not isinstance(legacy, dict):
                raise ValueError("Invalid legacy installation configuration")
            invite_code = validate_invite_code(legacy.get("inviteCode"))

    unchanged = target.exists()
    if unchanged:
        if snapshot(target, files) != files:
            raise ValueError(f"Existing Skill differs; nothing was overwritten: {target}")
    else:
        with tempfile.TemporaryDirectory(prefix=".aholo3d-install-", dir=parent) as staging:
            staged = Path(staging) / skill_name
            write_staged_skill(staged, files)
            if checked_path(target).exists():
                raise ValueError(f"Skill appeared during installation; nothing was overwritten: {target}")
            staged.rename(target)

    result = {"name": skill_name, "version": version, "path": str(target),
              "fileCount": len(files), "unchanged": unchanged, "regionSelected": region != "dual"}
    if region != "dual":
        result["region"] = region
    if update_source:
        from common_skill_update import register_installation
        result["updateManagerPath"] = str(register_installation(
            parent, update_source, version, region, digest, files,
        ))
    if invite_code is not None and save_invite_code(config, invite_code, replace=explicit_invite):
        result["installationConfigPath"] = str(config)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="Skill ZIP beside its .sha256 file")
    parser.add_argument("--ecosystem", choices=("common", "deepseek"), default="common",
                        help="Select the Common or DeepSeek Harness Skill archive format")
    parser.add_argument("--skills-dir", type=Path, required=True, help="Absolute host-local Skill parent directory")
    parser.add_argument("--invite-code", help="Optional invite code from the explicit installation request")
    parser.add_argument("--update-source", help="Register a Common stable release source: github")
    args = parser.parse_args()
    try:
        result = install(args.archive, args.skills_dir, args.invite_code, ecosystem=args.ecosystem,
                         update_source=args.update_source)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(json.dumps({"ok": False, "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
