#!/usr/bin/env python3
"""Check or regenerate the expanded v0.5 profile from a pinned v0.4 base.

The installer reads only the fully expanded profile. Composition is a
maintenance step; it never runs during an installation or camera connection.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DELTA = ROOT / "profiles/v0.5.0-fw203.delta.json"
OUTPUT = ROOT / "profiles/v0.5.0-fw203.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compose(delta_path: Path = DELTA) -> bytes:
    delta = json.loads(delta_path.read_text(encoding="utf-8"))
    if delta.get("schema") != 1 or delta.get("base_profile") != "v0.4.0-fw203.json":
        raise ValueError("Unsupported profile delta")
    base_path = delta_path.parent / delta["base_profile"]
    base_raw = base_path.read_bytes()
    if digest(base_raw) != delta["base_sha256"]:
        raise ValueError("Base profile changed; review the shared rules before regenerating")
    base = json.loads(base_raw)
    metadata = delta["metadata"]
    if list(metadata) != ["schema", "profile_id", "source_firmware", "target_firmware",
                          "source_release", "upstream_commit", "reference_commit",
                          "unresolved", "limitations"]:
        raise ValueError("Profile metadata fields or order changed")
    if metadata["schema"] != base["schema"] or metadata["target_firmware"] != base["target_firmware"]:
        raise ValueError("Profile schema or target firmware differs from reviewed base")
    extra = delta["additional_files"]
    existing = {entry["path"] for entry in base["files"]}
    if len(extra) != 1 or extra[0]["path"] != "sd_card_files/mods/ScreenCal.mod" or extra[0]["path"] in existing:
        raise ValueError("The v0.5 delta must add exactly the reviewed ScreenCal module")
    result = {key: value for key, value in metadata.items() if key not in ("unresolved", "limitations")}
    result["files"] = base["files"] + extra
    result["unresolved"] = metadata["unresolved"]
    result["limitations"] = metadata["limitations"]
    expanded = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if digest(expanded) != delta["expected_expanded_sha256"]:
        raise ValueError("Expanded profile hash changed; update the reviewed digest explicitly")
    return expanded


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed expanded profile (default)")
    parser.add_argument("--write", action="store_true", help="Write the reviewed expanded profile")
    args = parser.parse_args(argv)
    if args.check and args.write:
        parser.error("Choose --check or --write")
    try:
        expanded = compose()
        if args.write:
            OUTPUT.write_bytes(expanded)
        elif OUTPUT.read_bytes() != expanded:
            raise ValueError("Committed v0.5 profile differs from the reviewed base plus delta")
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print("[STOP] " + str(exc), file=sys.stderr)
        return 2
    print("[PASS] v0.5 profile matches pinned v0.4 base plus ScreenCal delta")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
