"""Manage updates for an installed Common Skill using its registered Git source."""

from argparse import ArgumentParser
from contextlib import contextmanager, nullcontext
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from zipfile import BadZipFile

from install_common_skill import UPDATE_DIRECTORY, checked_path, installation_lock, snapshot, verify_archive, write_staged_skill


INDEX = "dist/common/update/stable.json"
SOURCES = {
    "github": "https://github.com/manycore-research/Aholo-Lux3D.git",
}
CHECK_INTERVAL = 24 * 60 * 60
FOLDERS = {"cn": "cn", "international": "intl"}


class ReleaseUnavailable(RuntimeError):
    pass


def version_key(version):
    if not isinstance(version, str) or not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError("Expected a Common stable release version")
    return tuple(map(int, version.split(".")))


def validate_registration(source, ecosystem, version, region):
    if source not in SOURCES or ecosystem != "common" or region not in FOLDERS:
        raise ValueError("The update manager requires a regional Common package from a trusted source")
    version_key(version)


def archive_path(version, region):
    version_key(version)
    folder = FOLDERS[region]
    return f"dist/common/history/{version}/regional-candidates/{folder}/Aholo3D-{folder}-{version}.zip"


def read_record(path):
    return json.loads(checked_path(path).read_bytes())


def atomic_write(path, data):
    path = checked_path(path)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def save_record(manager, record):
    atomic_write(manager / "installation.json", (json.dumps(record, indent=2) + "\n").encode())


def installed_state(version, archive_sha, files):
    return {
        "version": version,
        "archiveSha256": archive_sha,
        "files": {name.as_posix(): hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
    }


def matches_installation(target, installed):
    files = snapshot(target, {PurePosixPath(name) for name in installed["files"]})
    return installed_state(installed["version"], installed["archiveSha256"], files) == installed


def register_installation(parent, source, version, region, digest, files):
    manager = checked_path(parent / UPDATE_DIRECTORY)
    manager.mkdir(exist_ok=True)
    installed = installed_state(version, digest, files)
    record_path = checked_path(manager / "installation.json")
    if record_path.exists():
        record = read_record(record_path)
        if (record["source"], record["region"], record["installed"]) != (source, region, installed) or record.get("transaction"):
            raise ValueError("The existing update registration differs from this installation")
    else:
        if not matches_installation(parent / "aholo3d", installed):
            raise ValueError("The Skill changed before its update registration could be written")
        record = {"source": source, "region": region, "installed": installed, "auto": False}
    for name in ("common_skill_update.py", "install_common_skill.py"):
        destination = manager / name
        script = Path(__file__).with_name(name)
        if script.resolve() != destination.resolve():
            atomic_write(destination, script.read_bytes())
    save_record(manager, record)
    return manager / "common_skill_update.py"


@contextmanager
def git_release(repository):
    """Read release files at one Git commit with the host's configured Git auth."""
    with TemporaryDirectory(prefix="aholo3d-release-") as directory:
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
        for name in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
            env.pop(name, None)

        def git(*args):
            try:
                return subprocess.run(
                    ["git", *args], cwd=directory, check=True, timeout=12,
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    env=env,
                ).stdout
            except (OSError, subprocess.SubprocessError) as error:
                raise ReleaseUnavailable("The release source could not be read") from error

        git("init", "--quiet")
        git("remote", "add", "origin", repository)
        git("fetch", "--quiet", "--depth=1", "--filter=blob:none", "--no-tags", "origin", "refs/heads/master")
        commit = git("rev-parse", "--verify", "FETCH_HEAD^{commit}").decode("ascii").strip()
        yield lambda path: git("show", f"{commit}:{path}")


def read_candidate(read_release, record):
    index = json.loads(read_release(INDEX))
    if index["schema"] != 1:
        raise ValueError("Unsupported Common stable index")
    candidate = index["regions"][record["region"]]
    version = candidate["version"]
    if (candidate["archive"] != archive_path(version, record["region"])
            or not re.fullmatch(r"[0-9a-f]{64}", candidate["sha256"])):
        raise ValueError("Invalid Common stable release entry")
    return {key: candidate[key] for key in ("version", "archive", "sha256")}


def write_stable_index(root):
    root = checked_path(root)
    version = read_record(root / "release-manifest.json")["ecosystems"]["common"]["version"]
    version_key(version)
    regions = {}
    for region in FOLDERS:
        relative = archive_path(version, region)
        actual_version, _, actual_region, digest = verify_archive(checked_path(root / relative))
        if (actual_version, actual_region) != (version, region):
            raise ValueError("The regional archives must match the current Common stable release")
        regions[region] = {"version": version, "archive": relative, "sha256": digest}
    path = checked_path(root / INDEX)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write(path, (json.dumps({"schema": 1, "regions": regions}, indent=2) + "\n").encode())
    return path


def clean_transaction_files(manager):
    cleaned = True
    for name in ("previous", "staged"):
        path = checked_path(manager / name)
        if path.exists():
            try:
                shutil.rmtree(path)
            except OSError:
                cleaned = False
    return cleaned


def recover(manager, target, record):
    transaction = record.get("transaction")
    if transaction:
        previous = checked_path(manager / "previous")
        if previous.exists() and not target.exists():
            previous.rename(target)
        elif previous.exists():
            if not matches_installation(target, transaction):
                raise ValueError("Interrupted update requires manual recovery because the active Skill was modified")
            record.update(installed=transaction, offer=None)
        record.pop("transaction")
        save_record(manager, record)
    return clean_transaction_files(manager)


def recover_installation(parent):
    manager = checked_path(parent / UPDATE_DIRECTORY)
    record_path = checked_path(manager / "installation.json")
    if record_path.exists():
        recover(manager, checked_path(parent / "aholo3d"), read_record(record_path))


def apply_update(manager, target, record, candidate, read_release):
    if not clean_transaction_files(manager):
        return {"status": "cleanup_pending", "version": record["installed"]["version"]}
    if not matches_installation(target, record["installed"]):
        return {"status": "local_changes", "version": record["installed"]["version"]}
    with TemporaryDirectory(prefix="aholo3d-download-") as directory:
        archive = Path(directory) / PurePosixPath(candidate["archive"]).name
        payload = read_release(candidate["archive"])
        if hashlib.sha256(payload).hexdigest() != candidate["sha256"]:
            raise ValueError("Download does not match the release index SHA-256")
        archive.write_bytes(payload)
        archive.with_name(archive.name + ".sha256").write_bytes(read_release(candidate["archive"] + ".sha256"))
        version, files, region, _ = verify_archive(archive)
        if (version, region) != (candidate["version"], record["region"]):
            raise ValueError("Download version or region does not match the release index")
    staged = checked_path(manager / "staged")
    previous = checked_path(manager / "previous")
    write_staged_skill(staged, files)
    if not matches_installation(target, record["installed"]):
        clean_transaction_files(manager)
        return {"status": "local_changes", "version": record["installed"]["version"]}
    record["transaction"] = installed_state(version, candidate["sha256"], files)
    save_record(manager, record)
    try:
        target.rename(previous)
        staged.rename(target)
    except OSError:
        recover(manager, target, record)
        raise
    cleaned = recover(manager, target, record)
    return {"status": "updated", "version": version, "reloadRequired": True,
            "autoUpdate": record["auto"], "cleanupPending": not cleaned}


def check_release(manager, target, record, action, force, enable_auto, read_release):
    now = int(time.time())
    if action == "check" and not force and 0 <= now - record.get("lastChecked", 0) < CHECK_INTERVAL:
        offer = record.get("offer")
        if offer and not record["auto"]:
            return {"status": "update_available", "version": record["installed"]["version"], "latest": offer["version"], "cached": True}
        return {"status": "check_deferred", "version": record["installed"]["version"]}
    installed = record["installed"]
    if action == "check":
        record["lastChecked"] = now
        save_record(manager, record)
    try:
        source = git_release(SOURCES[record["source"]]) if read_release is None else nullcontext(read_release)
        with source as read:
            candidate = read_candidate(read, record)
            if action == "apply" and candidate != record.get("offer"):
                return {"status": "check_required", "version": installed["version"]}
            if version_key(candidate["version"]) <= version_key(installed["version"]):
                if candidate["version"] == installed["version"] and candidate["sha256"] != installed["archiveSha256"]:
                    raise ValueError("Same stable version has a different SHA-256")
                record.pop("offer", None)
                save_record(manager, record)
                return {"status": "current", "version": installed["version"]}
            record["offer"] = candidate
            if enable_auto:
                record["auto"] = True
            save_record(manager, record)
            if action == "check" and not record["auto"]:
                return {"status": "update_available", "version": installed["version"], "latest": candidate["version"]}
            return apply_update(manager, target, record, candidate, read)
    except ReleaseUnavailable:
        return {"status": "source_unavailable", "version": installed["version"]}


def manage(parent, action, *, force=False, enable_auto=False, read_release=None):
    parent = checked_path(parent)
    manager = checked_path(parent / UPDATE_DIRECTORY)
    target = checked_path(parent / "aholo3d")
    with installation_lock(parent):
        record = read_record(manager / "installation.json")
        validate_registration(record["source"], "common", record["installed"]["version"], record["region"])
        recover(manager, target, record)
        if action == "disable":
            record["auto"] = False
            save_record(manager, record)
        if action in ("disable", "status", "recover"):
            return {"status": "ready", "region": record["region"], "version": record["installed"]["version"], "autoUpdate": record["auto"]}
        manifest = checked_path(target / "build-info.json")
        active = read_record(manifest) if manifest.is_file() else {}
        if (active.get("ecosystem"), active.get("kind"), active.get("version"), active.get("region")) != (
            "common", "skill", record["installed"]["version"], record["region"],
        ):
            return {"status": "local_changes", "version": active.get("version")}
        return check_release(manager, target, record, action, force, enable_auto, read_release)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "apply", "disable", "status", "recover", "build-index"))
    parser.add_argument("--force", action="store_true", help="Check immediately")
    parser.add_argument("--enable-auto", action="store_true", help="Apply this offer and allow future automatic updates")
    parser.add_argument("--skills-dir", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--repository-root", type=Path, default=Path.cwd(), help="Distribution source for build-index")
    args = parser.parse_args()
    if (args.force and args.action != "check") or (args.enable_auto and args.action != "apply"):
        parser.error("Use --force with check or --enable-auto with apply")
    try:
        result = {"index": str(write_stable_index(args.repository_root))} if args.action == "build-index" else manage(
            args.skills_dir, args.action, force=args.force, enable_auto=args.enable_auto,
        )
    except (KeyError, TypeError, ValueError, OSError, BadZipFile) as error:
        print(json.dumps({"status": "update_error", "message": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
