#!/usr/bin/env python3
"""Prepare pinned local inputs. Never executes downloads or contacts a camera."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapter import AdaptError, audit, extract_zip, find_release, load_profile
from fw203_transport import TOOLKIT_COMMIT, TOOLKIT_HASHES

RELEASE_NAME = "a7c-open-plugin-v0.4.0-sd-boot.zip"
RELEASE_SHA256 = "6647d712de4dbbe25ed249880e2997b2718224f436d36c4a0907b33a6c66c6aa"
# The upstream asset was repacked on 2026-12-11. All 79 file contents are
# identical; see evidence/dependency-archive-validation.json. Unknown ZIPs
# remain rejected, and the eleven runtime inputs still pass the profile audit.
RELEASE_SHA256S = (
    RELEASE_SHA256,
    "db0f7108f0bef9a3743b6ea0897aa80dff4d24d480f01e8cb5a391721ef4ee09",
)
RELEASE_URL = ("https://github.com/waisiwei17/sony-a7c-open-plugin/"
               "releases/download/v0.4.0/" + RELEASE_NAME)


def checked(data: bytes, expected: str | tuple[str, ...], name: str) -> bytes:
    accepted = (expected,) if isinstance(expected, str) else expected
    actual = hashlib.sha256(data).hexdigest()
    if actual not in accepted:
        html = data.lstrip()[:512].lower().startswith((b"<!doctype html", b"<html"))
        hint = "\nResponse looks like HTML, not the expected dependency file." if html else ""
        raise ValueError(
            f"SHA-256 mismatch: {name}\n"
            f"  Expected: {', '.join(accepted)}\n"
            f"  Received: {actual}\n"
            f"  Bytes: {len(data)}{hint}\n"
            "Stop and retain this diagnostic; do not bypass the hash check."
        )
    return data


def download(url: str, expected: str | tuple[str, ...], limit: int) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "A7C-FW203-source-input-preparer"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Download exceeds size limit: {url}")
    return checked(data, expected, url)


def save(path: Path, data: bytes) -> None:
    if path.is_symlink():
        raise ValueError(f"Refusing symlink: {path}")
    if path.exists():
        if not path.is_file() or path.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite different local input: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def prepare_release(data: bytes) -> None:
    checked(data, RELEASE_SHA256S, RELEASE_NAME)
    cached = ROOT / "inputs" / RELEASE_NAME
    if cached.is_symlink() or (cached.exists() and not cached.is_file()):
        raise ValueError(f"Refusing unsafe local archive: {cached}")
    if cached.is_file():
        checked(cached.read_bytes(), RELEASE_SHA256S, str(cached))
    with tempfile.TemporaryDirectory(prefix="a7c-release-input-") as temp:
        base = Path(temp)
        archive = base / RELEASE_NAME
        archive.write_bytes(data)
        extracted = base / "extracted"
        extracted.mkdir()
        extract_zip(archive, extracted)
        release = find_release(extracted)
        report = audit(release, load_profile(ROOT / "profiles/v0.4.0-fw203.json"))
        if not report["offline_patch_ready"]:
            raise ValueError("Pinned release failed the adapter's input audit")
        target = ROOT / "upstream/release/v0.3-sd-boot"
        files = sorted(p for p in release.rglob("*") if p.is_file())
        # Preflight before copying, including parent symlinks and unknown files.
        planned = {p.relative_to(release) for p in files}
        if target.exists():
            for existing in target.rglob("*"):
                if existing.is_symlink() or (existing.is_file() and existing.relative_to(target) not in planned):
                    raise ValueError(f"Unknown local input: {existing}")
        for source in files:
            dest = target / source.relative_to(release)
            if any(p.is_symlink() for p in (dest, *dest.parents) if p != ROOT.parent):
                raise ValueError(f"Refusing symlink parent: {dest}")
            if dest.exists() and (not dest.is_file() or dest.read_bytes() != source.read_bytes()):
                raise ValueError(f"Refusing to replace local input: {dest}")
        for source in files:
            save(target / source.relative_to(release), source.read_bytes())
    # Keep either reviewed archive variant without replacing an existing cache.
    if not cached.exists():
        save(cached, data)
    print(f"Verified release archive SHA-256: {hashlib.sha256(data).hexdigest()}")
    print("Prepared verified v0.4.0 release (including local PMCA vendor source).")


def prepare_toolkit(local: Path | None, allow_download: bool) -> None:
    if local is not None:
        local = local.resolve()
        if not (local / "host").is_dir():
            local = local / "linux"
    prepared = {}
    for relative, expected in TOOLKIT_HASHES.items():
        dest = ROOT / "transport-toolkit/linux" / relative
        if local is not None:
            data = checked((local / relative).read_bytes(), expected, relative)
        elif dest.is_file() and not dest.is_symlink():
            data = checked(dest.read_bytes(), expected, relative)
        elif allow_download:
            url = f"https://raw.githubusercontent.com/dino2048/zv-e10-toolkit/{TOOLKIT_COMMIT}/linux/{relative}"
            data = download(url, expected, 4 * 1024 * 1024)
        else:
            raise ValueError("Transport inputs missing; use --toolkit PATH or --download")
        if any(p.is_symlink() for p in (dest, *dest.parents)):
            raise ValueError(f"Refusing symlink parent: {dest}")
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite local toolkit: {dest}")
        prepared[dest] = data
    for dest, data in prepared.items():
        save(dest, data)
    print(f"Prepared {len(prepared)} verified toolkit files at commit {TOOLKIT_COMMIT}.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Explicitly allow pinned public downloads")
    parser.add_argument("--release-zip", type=Path, help="Use an existing original full v0.4.0 ZIP")
    parser.add_argument("--toolkit", type=Path, help="Use an existing pinned toolkit checkout")
    args = parser.parse_args(argv)
    try:
        archive = args.release_zip or ROOT / "inputs" / RELEASE_NAME
        if archive.is_file():
            data = checked(archive.read_bytes(), RELEASE_SHA256S, str(archive))
        elif args.download and args.release_zip is None:
            data = download(RELEASE_URL, RELEASE_SHA256S, 4 * 1024 * 1024)
        else:
            raise ValueError("Release input missing; use --release-zip PATH or --download")
        prepare_release(data)
        prepare_toolkit(args.toolkit, args.download)
    except (OSError, ValueError, AdaptError) as error:
        print(f"Input preparation stopped: {error}", file=sys.stderr)
        return 1
    print("Local inputs ready. Nothing was executed, installed, or sent to a camera.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
