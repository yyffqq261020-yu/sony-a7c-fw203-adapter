#!/usr/bin/env python3
"""Build an isolated, offline SS-001 ShutterSound candidate from a known package.

This tool never imports the connection layer, opens USB, prepares an SD card,
installs camera files, or changes the shared installation hold. It accepts a
single-component adapter-style patch profile and emits a separate verification
profile for the complete eleven-component candidate package.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapter import apply_bytes, safe_rel
from install_fw203 import RUNTIME_NAMES, verify_local

TARGET = "sd_card_files/mods/ShutterSound.mod"
EXPECTED_INPUT_SHA = "c45174b9f1d79602f6c7d8d40cb785919ee00033259ff53e5c166dd5db2b49a8"
FIRMWARE = "39119_08.2026013101"
PROFILE_NAME = "SS001_CANDIDATE_PROFILE.json"
REPORT_NAME = "SS001_CANDIDATE_REPORT.json"
INCOMPLETE_NAME = ".SS001_INCOMPLETE"
MAX_FILES = 5000
MAX_TOTAL_BYTES = 100 * 1024 * 1024
RESERVED_NAMES = {PROFILE_NAME, REPORT_NAME, INCOMPLETE_NAME,
                  "BASE_MANIFEST.sha256", "BASE_ADAPTATION_REPORT.json", "BASE_READ_ME_FIRST.txt"}


class CandidateError(ValueError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _assert_exportable_metadata(value) -> None:
    """Fail rather than silently publishing a caller's local/user paths."""
    if isinstance(value, str):
        if (re.search(r"(?i)(?<![A-Za-z0-9])[a-z]:[\\/]", value)
                or re.search(r"\\\\[^\\\r\n ]+\\", value)
                or re.search(r"/(?:Users|home)/[^/\s]+/", value)):
            raise CandidateError("Candidate metadata contains an absolute drive/user path; redact the reviewed profile first")
    elif isinstance(value, dict):
        for key, child in value.items():
            _assert_exportable_metadata(key)
            _assert_exportable_metadata(child)
    elif isinstance(value, list):
        for child in value:
            _assert_exportable_metadata(child)


def _reparse(path: Path) -> bool:
    info = path.lstat()
    return (stat.S_ISLNK(info.st_mode)
            or bool(getattr(info, "st_file_attributes", 0) & 0x400))


def _canonical(path: Path, *, exists: bool, directory: bool = False) -> Path:
    if ".." in path.parts:
        raise CandidateError("Use normalized paths without '..'")
    absolute = path.absolute()
    for component in reversed((absolute, *absolute.parents)):
        if os.path.lexists(component) and _reparse(component):
            raise CandidateError(f"Symlink/reparse paths are not accepted: {component}")
    resolved = absolute.resolve()
    if exists:
        if not resolved.exists() or (directory and not resolved.is_dir()) or (not directory and not resolved.is_file()):
            raise CandidateError(f"Missing regular {'directory' if directory else 'file'}: {path}")
    return resolved


def _read_json(path: Path) -> tuple[dict, bytes]:
    if path.stat().st_size > 2 * 1024 * 1024:
        raise CandidateError("Profile exceeds 2 MiB")
    raw = path.read_bytes()
    result = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(result, dict):
        raise CandidateError("Profile must be a JSON object")
    return result, raw


def _load_patch(path: Path) -> tuple[dict, dict, bytes]:
    profile, raw = _read_json(path)
    if profile.get("schema") != 1:
        raise CandidateError("Patch profile must use adapter schema 1")
    if profile.get("target_firmware", FIRMWARE) != FIRMWARE:
        raise CandidateError("Patch firmware must be the exact A7C 2.03 build")
    if profile.get("issue", "SS-001") != "SS-001":
        raise CandidateError("This tool only accepts SS-001 profiles")
    files = profile.get("files")
    if not isinstance(files, list) or len(files) != 1 or not isinstance(files[0], dict):
        raise CandidateError("Patch profile must contain exactly one ShutterSound component")
    spec = files[0]
    safe_rel(spec.get("path", ""))
    if spec.get("path") != TARGET:
        raise CandidateError("Only sd_card_files/mods/ShutterSound.mod can be patched")
    if spec.get("sha256_before") != EXPECTED_INPUT_SHA:
        raise CandidateError("Patch must bind the reviewed current ShutterSound SHA-256")
    after = spec.get("sha256_after")
    if (not isinstance(after, str) or len(after) != 64
            or any(c not in "0123456789abcdef" for c in after) or after == EXPECTED_INPUT_SHA):
        raise CandidateError("Patch must declare a different exact target SHA-256")
    if spec.get("replacement_file"):
        raise CandidateError("Only explicit byte edits are allowed; replacement_file is unsupported")
    edits = spec.get("edits")
    if not isinstance(edits, list) or not edits:
        raise CandidateError("Patch must contain explicit byte edits")
    for edit in edits:
        if not isinstance(edit, dict) or type(edit.get("offset")) is not int:
            raise CandidateError("Patch edit offsets must be integers")
        if not isinstance(edit.get("before"), str) or not isinstance(edit.get("after"), str):
            raise CandidateError("Patch edits require before/after hexadecimal strings")
    notes = profile.get("unresolved", [])
    if not isinstance(notes, list) or any(not isinstance(note, str) for note in notes):
        raise CandidateError("Patch unresolved notes must be strings")
    return profile, spec, raw


def _snapshot(root: Path) -> dict[str, bytes]:
    result = {}
    seen = set()
    total = 0
    for current, dirs, files in os.walk(root, followlinks=False):
        directory = Path(current)
        for name in sorted(dirs + files):
            path = directory / name
            if _reparse(path):
                raise CandidateError(f"Package contains a symlink/reparse entry: {path}")
            if not path.resolve().is_relative_to(root):
                raise CandidateError("Package path escapes its root")
            relative = path.relative_to(root).as_posix()
            safe_rel(relative)
            folded = relative.casefold()
            if folded in seen:
                raise CandidateError("Case-insensitive duplicate package path")
            seen.add(folded)
        for name in sorted(files):
            path = directory / name
            if not stat.S_ISREG(path.stat().st_mode):
                raise CandidateError(f"Package entry is not a regular file: {path}")
            relative = path.relative_to(root).as_posix()
            safe_rel(relative)
            total += path.stat().st_size
            if len(result) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                raise CandidateError("Package exceeds the 5000-file / 100 MiB limit")
            data = path.read_bytes()
            if len(data) != path.stat().st_size:
                raise CandidateError("Input package changed while being read")
            result[relative] = data
    return result


def _write_new_tree(root: Path, files: dict[str, bytes]) -> None:
    """Write only into an owned, empty directory using exclusive creation."""
    created = {root}
    for relative, data in sorted(files.items()):
        target = root / safe_rel(relative)
        for directory in reversed(target.parent.parents):
            if directory == root or root in directory.parents:
                if directory not in created:
                    directory.mkdir()
                    created.add(directory)
        if target.parent not in created:
            target.parent.mkdir()
            created.add(target.parent)
        with target.open("xb") as stream:
            stream.write(data)
        if target.read_bytes() != data:
            raise CandidateError(f"Output readback mismatch: {relative}")


def build_candidate(package: Path, patch_profile: Path, base_profile: Path, output: Path) -> dict:
    source = _canonical(Path(package), exists=True, directory=True)
    patch_path = _canonical(Path(patch_profile), exists=True)
    base_path = _canonical(Path(base_profile), exists=True)
    destination = _canonical(Path(output), exists=False)
    if os.path.lexists(destination):
        raise CandidateError("Output already exists; choose a new directory")
    if source == destination or source in destination.parents or destination in source.parents:
        raise CandidateError("Source and output must not overlap or be nested")
    patch, spec, patch_raw = _load_patch(patch_path)
    base_object, base_raw = _read_json(base_path)
    old_files = _snapshot(source)
    reserved = {name.casefold() for name in RESERVED_NAMES}
    collisions = {name for name in old_files if name.casefold() in reserved}
    if collisions:
        raise CandidateError("Input already contains candidate-reserved names: " + ", ".join(sorted(collisions)))
    # The authoritative existing package check binds all eleven hashes,
    # recognized containers, and the four SD runtime aliases before patching.
    validated = verify_local(source, base_path)
    if validated.profile != base_object:
        raise CandidateError("Base profile changed during baseline verification")
    for relative, data in validated.files.items():
        if old_files.get(relative) != data:
            raise CandidateError("Input package changed during baseline verification")
    old_shutter = validated.files[TARGET]
    if sha(old_shutter) != EXPECTED_INPUT_SHA:
        raise CandidateError("Unknown ShutterSound input; the reviewed baseline is required")
    base_spec = next(entry for entry in validated.profile["files"] if entry["path"] == TARGET)
    if base_spec["sha256_after"] != EXPECTED_INPUT_SHA:
        raise CandidateError("Base profile is not the reviewed current adaptation")
    new_shutter = apply_bytes(old_shutter, spec)
    if new_shutter == old_shutter:
        raise CandidateError("Patch produced no component change")

    candidate_profile = copy.deepcopy(validated.profile)
    candidate_profile["files"] = [copy.deepcopy(spec) if entry["path"] == TARGET else copy.deepcopy(entry)
                                  for entry in validated.profile["files"]]
    base_id = str(validated.profile.get("profile_id", "a7c-fw203"))
    candidate_id = base_id + "-ss001-candidate-" + sha(patch_raw)[:12]
    candidate_profile.update(
        profile_id=candidate_id, purpose="offline-verification-of-SS001-candidate",
        target_firmware=FIRMWARE, candidate_input_firmware=FIRMWARE,
        base_profile_id=base_id, base_profile_sha256=sha(base_raw),
        patch_profile_sha256=sha(patch_raw), issue="SS-001",
        issue_status="open-candidate-not-hardware-tested",
        camera_verified=False, deployment_blocked=True,
        installation_enabled=False, automatic_installation=False,
        prepare_sd_enabled=False, unresolved=[],
        unresolved_scope="byte/container verification only; empty does not enable installation",
        candidate_unresolved=copy.deepcopy(patch.get("unresolved", [])),
    )
    candidate_profile["limitations"] = list(candidate_profile.get("limitations", [])) + [
        "SS-001 remains open. This profile verifies bytes/containers only; it does not prove the hardware crash is fixed.",
        "The shared prepare-sd/install pause is unchanged. No USB, SD preparation or camera installation is performed.",
    ]
    new_files = dict(old_files)
    new_files[TARGET] = new_shutter
    for original, saved in (("MANIFEST.sha256", "BASE_MANIFEST.sha256"),
                            ("ADAPTATION_REPORT.json", "BASE_ADAPTATION_REPORT.json"),
                            ("READ_ME_FIRST.txt", "BASE_READ_ME_FIRST.txt")):
        if original in old_files:
            new_files[saved] = old_files[original]
    _assert_exportable_metadata(candidate_profile)
    new_files[PROFILE_NAME] = _json(candidate_profile)
    runtime_paths = set(validated.files) | {"sd_card_files/a7c_boot/" + name for name in RUNTIME_NAMES}
    runtime_hashes = {relative: sha(new_files[relative]) for relative in sorted(runtime_paths)}
    new_files["MANIFEST.sha256"] = "".join(f"{value}  {relative}\n" for relative, value in runtime_hashes.items()).encode("ascii")
    report = {
        "issue": "SS-001", "status": "offline-candidate-only", "profile_id": candidate_id,
        "input_package": "reviewed-current-fw203-runtime-package",
        "output_package": "SS-001-offline-candidate-runtime-package",
        "base_profile": "reviewed-eleven-component-baseline", "base_profile_sha256": sha(base_raw),
        "source_firmware": validated.profile.get("source_firmware"),
        "candidate_input_firmware": FIRMWARE,
        "patch_profile": "reviewed-SS001-single-component-patch", "patch_profile_sha256": sha(patch_raw),
        "component": TARGET, "sha256_before": EXPECTED_INPUT_SHA, "sha256_after": sha(new_shutter),
        "patch_edit_count": len(spec["edits"]), "runtime_changed_paths": [TARGET],
        "other_ten_components_unchanged": True, "runtime_aliases_verified": 4,
        "full_component_count": 11, "sd_layout_file_count": 9,
        "runtime_hashes": runtime_hashes, "manifest_scope": "11 components plus 4 SD runtime aliases",
        "candidate_unresolved": copy.deepcopy(patch.get("unresolved", [])),
        "offline_checks_passed": True, "camera_verified": False, "hardware_issue_resolved": False,
        "deployment_blocked": True, "installation_enabled": False, "prepare_sd_enabled": False,
        "deployment_hold_scope": "Shared prepare-sd/install hold remains in force; verification metadata cannot enable deployment",
        "camera_contact": False, "sd_card_writes": False,
        "input_runtime_sha256": {relative: sha(old_files[relative]) for relative in sorted(runtime_paths)},
        "input_metadata_sha256": {name: sha(old_files[name]) for name in
                                  ("MANIFEST.sha256", "ADAPTATION_REPORT.json", "READ_ME_FIRST.txt") if name in old_files},
    }
    _assert_exportable_metadata(report)
    new_files[REPORT_NAME] = _json(report)
    new_files["ADAPTATION_REPORT.json"] = _json(report)
    new_files["READ_ME_FIRST.txt"] = (
        "SS-001 ShutterSound repair CANDIDATE - OFFLINE ONLY\n"
        "The camera crash is NOT confirmed fixed. SS-001 remains open.\n"
        "Eleven component hashes, container checks and the nine-file SD layout are verified offline.\n"
        "Only ShutterSound.mod runtime bytes differ from the reviewed baseline.\n"
        "The repository prepare-sd/install pause remains in force. This tool does not lift it.\n"
        "An empty profile unresolved list means only byte/container checks can run; it is NOT permission to install.\n"
        "No camera, USB or SD card operation was performed.\n"
        f"Candidate verification profile: {PROFILE_NAME}\n"
        f"Candidate report and unresolved evidence: {REPORT_NAME}\n"
        "Local build output preserves BASE_* history; public release ZIP omits it to avoid local paths.\n"
        "Upstream: https://github.com/waisiwei17/sony-a7c-open-plugin\n"
    ).encode("utf-8")

    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".ss001-", dir=destination.parent)).resolve()
    if stage.parent != destination.parent or not stage.name.startswith(".ss001-"):
        raise CandidateError("Unexpected staging directory")
    try:
        _write_new_tree(stage, new_files)
        candidate = verify_local(stage, stage / PROFILE_NAME)
        if set(candidate.files) != set(validated.files):
            raise CandidateError("Candidate component set changed")
        for relative, old in validated.files.items():
            if relative != TARGET and candidate.files[relative] != old:
                raise CandidateError("A second runtime component changed")
        if patch_path.read_bytes() != patch_raw or base_path.read_bytes() != base_raw or _snapshot(source) != old_files:
            raise CandidateError("Source package or profile changed during the build")
        if os.path.lexists(destination):
            raise CandidateError("Output appeared during the build; no replacement was attempted")
        # Exclusive directory reservation and exclusive file writes preserve any
        # pre-existing output. Interrupted publication leaves a clear marker.
        destination.mkdir()
        with (destination / INCOMPLETE_NAME).open("xb") as stream:
            stream.write(b"Publication incomplete. Do not deploy.\n")
        _write_new_tree(destination, new_files)
        verify_local(destination, destination / PROFILE_NAME)
        (destination / INCOMPLETE_NAME).unlink()
    finally:
        # This is our newly created staging tree, never the input/output tree.
        if stage.exists():
            if stage.resolve().parent != destination.parent or not stage.name.startswith(".ss001-"):
                raise CandidateError("Refusing cleanup outside the owned staging directory")
            shutil.rmtree(stage)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--patch-profile", type=Path, required=True)
    parser.add_argument("--base-profile", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = build_candidate(args.package, args.patch_profile, args.base_profile, args.output)
        print("[PASS] Isolated SS-001 candidate verified offline; hardware fix NOT confirmed.")
        print("[HOLD] Shared prepare-sd/install pause unchanged. No USB or SD operations.")
        print("Output:", args.output.resolve())
        print("Verification profile:", args.output.resolve() / PROFILE_NAME)
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print("[STOP] " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
