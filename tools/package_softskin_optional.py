"""Create the standalone, optional FW 2.03 SoftSkinMenu candidate ZIP.

Only the exact locally rebuilt module is accepted. This never writes an SD card
or modifies the default five-module runtime artifacts.
"""

from __future__ import annotations

import argparse
import hashlib
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MODULE_SHA = "03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181"
DEFAULT_OUTPUT = ROOT / "artifacts/A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip"


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def package(module_path: Path, output_path: Path) -> str:
    module = module_path.read_bytes()
    if len(module) != 304 or digest(module) != EXPECTED_MODULE_SHA:
        raise ValueError("SoftSkinMenu.mod is not the short-tested FW 2.03 candidate")
    source_files = {
        "README.md": ROOT / "docs/SOFTSKIN_FW203_OPTIONAL.md",
        "TEST_RECORD.md": ROOT / "docs/SOFTSKIN_FW203_TEST_RECORD.md",
        "LICENSE": ROOT / "LICENSE",
        "NOTICE": ROOT / "NOTICE",
        "THIRD_PARTY_NOTICES.md": ROOT / "THIRD_PARTY_NOTICES.md",
    }
    members = {name: path.read_bytes() for name, path in source_files.items()}
    members["sd_card_files/mods/SoftSkinMenu.mod"] = module
    members["MANIFEST.sha256"] = "".join(
        f"{digest(blob)}  {name}\n" for name, blob in sorted(members.items())
    ).encode("ascii")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w") as archive:
        for name, blob in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, blob, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(output_path) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC verification failed")
        for name, blob in members.items():
            if archive.read(name) != blob:
                raise ValueError(f"ZIP readback failed: {name}")
    return digest(output_path.read_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=Path, required=True, help="locally rebuilt FW 2.03 SoftSkinMenu.mod")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(f"{package(args.module, args.output)}  {args.output}")


if __name__ == "__main__":
    main()
