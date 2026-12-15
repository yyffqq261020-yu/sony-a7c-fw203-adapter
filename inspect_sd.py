"""Read-only SD layout identification for the ILCE-7C FW 2.03 port.

Only the known runtime paths and immediate plugin names are inspected.
This cannot determine the body firmware or whether a camera has a loader.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys

from adapter import load_profile

ROOT = Path(__file__).resolve().parent
VERSIONS = ("v0.4.0", "v0.5.0", "v0.5.1")
BOOT = ("core.bin", "mlv2.req", "mlv2_guard", "zvc_fl4.ko")
SOFT = "mods/SoftSkinMenu.mod"
SOFT_HASH = "03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181"


def layout(version: str) -> dict[str, str]:
    if version not in VERSIONS:
        raise ValueError("Unsupported SD release")
    profile = load_profile(ROOT / "profiles" / (version + "-fw203.json"))
    files = {x["path"]: x["sha256_after"] for x in profile["files"]}
    result = {p.removeprefix("sd_card_files/"): h for p, h in files.items() if p.startswith("sd_card_files/")}
    result.update({"a7c_boot/" + name: files["payloads/boot_shell/" + name] for name in BOOT})
    if len(result) != (9 if version == "v0.4.0" else 10):
        raise ValueError("Incomplete verification profile")
    return result


def present(path: Path, directory: bool = False) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Link or junction: {path.name}")
    if not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)):
        raise ValueError(f"Unexpected file type: {path.name}")
    return True


def inspect_sd(sd_dir: Path) -> dict:
    if not present(sd_dir, directory=True):
        raise ValueError("Select an existing card root")
    root = sd_dir.resolve()
    if (root / "A7C_OFF").exists() or (root / "A7C_OFF").is_symlink():
        raise ValueError("A7C_OFF marker found; confirm card state first")
    versions = {v: layout(v) for v in VERSIONS}
    known = set().union(*versions.values(), {SOFT})
    folders = {p.split("/")[0] for p in known}
    existing = {p for p in folders if present(root / p, directory=True)}
    if "mods" in existing:
        for entry in (root / "mods").iterdir():
            if entry.name.lower().endswith(".mod") and "mods/" + entry.name not in known:
                raise ValueError(f"Unknown plugin: {entry.name}")
    actual = {}
    for name in sorted(known):
        path = root / name
        if present(path):
            if path.stat().st_size > 16 * 1024 * 1024:
                raise ValueError(f"Unexpected file size: {name}")
            actual[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    soft = actual.pop(SOFT, None)
    if soft is not None and soft != SOFT_HASH:
        raise ValueError("Unrecognized SoftSkinMenu.mod")
    if not actual and not soft and not existing:
        return {"sd_version": None, "matched_files": 0, "note": "No recognized card layout. Confirm camera history independently."}
    for version, expected in versions.items():
        if actual == expected:
            return {"sd_version": version, "matched_files": len(actual), "optional_softskin": bool(soft)}
    differences = {v: sorted(k for k in set(actual) | set(e) if actual.get(k) != e.get(k))
                   for v, e in versions.items()}
    raise ValueError("Incomplete, mixed or unknown card. Differences by version: " + json.dumps(differences))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sd-dir", type=Path, required=True)
    try:
        print(json.dumps(inspect_sd(parser.parse_args().sd_dir), indent=2))
    except (ValueError, KeyError, OSError) as exc:
        print(f"[STOP] {exc}", file=sys.stderr)
        raise SystemExit(2)
