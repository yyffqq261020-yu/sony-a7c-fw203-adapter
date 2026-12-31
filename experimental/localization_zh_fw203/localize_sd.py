#!/usr/bin/env python3
"""Offline Chinese text patch for the ILCE-7C FW 2.03 v1.2.0 SD modules.

Input is the unmodified official v1.2.0 Chinese all-mods ZIP. Output is a new
folder with ten SD modules. Only the four display-name slots and GalleryTouch's
five SMNU setting rows / option values change. No camera or card is accessed.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import smod  # noqa: E402  (the adapter's existing read-only validator)

DEFAULT_INPUT = ROOT / "artifacts/a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip"
INPUT_SHA256 = "cfd989dfbefb02249613e6d40fe0c51debcfc2b85847d18709d77cb9923143b1"
NAME_OFFSET, NAME_BYTES = 12, 32
SMNU_ITEMS_START, SMNU_ITEM_BYTES, SMNU_TRAILER_BYTES = 12, 136, 696

ORIGINAL_SHA256 = {
    "AspectCrop.mod": "da331a6b992e4bd79d918da79fdf7f352480226dcf33e4ee57aef4440f300600",
    "FocusBracket.mod": "85f6c80f1e1d8fe9621f14b40b21d47784cc31f9eb99692bc0a99ecb43082ae6",
    "GalleryTouch.mod": "cb228ead22ce93faccdd42805191f0782fdaaaa4f1b98cc408869315c956d346",
    "HistLevel.mod": "714811110e74b3cdf76fbc3dfaf71a5bea8354d6f7d3a3ad1d8aca738bbd6c04",
    "LookPicker.mod": "62e1179e43a23fc2617cd9810e961620e01426c051ca21e3c261d4665c90dfe1",
    "MenuTouchFull.mod": "11167ce6e5e803d2ac975b159c03057b2811b81f6cf6fb908a38dfefd4740e3e",
    "RearLcd60fps.mod": "810f5ef6e73bbaf5802ceab7e6df82a9752f819ae131cddf71f6f9bfaad3a5b0",
    "RecTally.mod": "7c5b56a1bab4ce3ad997d52650cb98ba50001ad232b59832209d61a264c745a1",
    "ScreenCal.mod": "dc89167911d8f2a6d6b7a51605b1757edb37c43f230d35f3354f5520b9f254d2",
    "ShutterSound.mod": "c5692a69c5b06b14e53cbad9adce6ffc6afc8ee65e544fc97697e9265e323dda",
}
FINAL_SHA256 = {
    **ORIGINAL_SHA256,
    "AspectCrop.mod": "36153e354db4f41e1b24fe2bfa44e884be99f08ba0b4d4c933ba02d0330220c2",
    "GalleryTouch.mod": "801d41dc1f076f9b99b7979bb41c5d7b73573c8da7382ca4b5469c3e30757e6e",
    "LookPicker.mod": "858ddded2225ba100b532a851089047072a2c94c52ea3a435c61483b02a8a981",
    "MenuTouchFull.mod": "e82c1ac5f0f76060653154eb3e90cf584ed012b114b5c0dc7a065ae56d5745f7",
}
DISPLAY_NAMES = {
    "AspectCrop.mod": ("Aspect Crop", "构图裁切"),
    "LookPicker.mod": ("Look Picker", "创意滤镜"),
    "MenuTouchFull.mod": ("Menu Touch Full", "菜单触控"),
}
GALLERY_NAME = ("Gallery Touch", "回放触控")
# Original label -> (Chinese label, [(original value, Chinese value), ...]).
# Order is the on-disk SMNU order and is never changed.
GALLERY_MENU = {
    "Pinch speed": ("双指缩放速度", [
        ("Classic", "经典"), ("Fine", "精细"), ("Smooth", "平滑"), ("Fast", "快速")]),
    "Double tap": ("双击操作", [("On", "开启"), ("Off", "关闭")]),
    "Pinch start": ("双指起始", [("Low", "最低"), ("Native", "原生"), ("Ratio", "比例")]),
    "Left edge": ("左边缘", [("Normal", "标准"), ("Wide", "加宽")]),
    "Index swipe": ("索引滑动", [("Page", "翻页"), ("Rows", "逐行")]),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _put_text(slot: memoryview, value: str) -> None:
    encoded = value.encode("utf-8")
    if not encoded or len(encoded) > len(slot) - 1:
        raise ValueError(f"text {value!r} does not fit a {len(slot)}-byte NUL-terminated slot")
    slot[:] = encoded + b"\0" * (len(slot) - len(encoded))


def _patch_name(data: bytes, old: str, new: str) -> bytes:
    slot = memoryview(data)[NAME_OFFSET:NAME_OFFSET + NAME_BYTES]
    if bytes(slot) != old.encode("ascii").ljust(NAME_BYTES, b"\0"):
        raise ValueError(f"unexpected original display name {bytes(slot)!r}")
    out = bytearray(data)
    _put_text(memoryview(out)[NAME_OFFSET:NAME_OFFSET + NAME_BYTES], new)
    return bytes(out)


def _patch_gallery_menu(data: bytes) -> bytes:
    start = len(data) - SMNU_TRAILER_BYTES
    if start < 0 or data[start:start + 4] != b"SMNU":
        raise ValueError("GalleryTouch SMNU trailer not found")
    table = bytearray(data[start:])
    seen = []
    for index in range(len(GALLERY_MENU)):
        at = SMNU_ITEMS_START + index * SMNU_ITEM_BYTES
        count, default, reserved = table[at], table[at + 1], table[at + 2:at + 4]
        label = bytes(table[at + 4:at + 28]).split(b"\0", 1)[0].decode("ascii")
        if reserved != b"\0\0" or label not in GALLERY_MENU or label in seen:
            raise ValueError(f"unexpected SMNU row {index}: {label!r}")
        seen.append(label)
        new_label, pairs = GALLERY_MENU[label]
        if count != len(pairs) or not 0 <= default < count:
            raise ValueError(f"unexpected option count/default for {label}")
        old_values = [bytes(table[at + 28 + n * 18:at + 28 + (n + 1) * 18]).split(b"\0", 1)[0].decode("ascii")
                      for n in range(count)]
        if old_values != [old for old, _ in pairs]:
            raise ValueError(f"unexpected options for {label}: {old_values}")
        _put_text(memoryview(table)[at + 4:at + 28], new_label)
        for n, (_, new_option) in enumerate(pairs):
            _put_text(memoryview(table)[at + 28 + n * 18:at + 28 + (n + 1) * 18], new_option)
    if seen != list(GALLERY_MENU):
        raise ValueError("unexpected GalleryTouch row order")
    out = bytearray(data)
    out[start:] = table
    # Recomputes only this module's declared FNV-1a checksum and then validates it.
    return smod.repair_checksums("GalleryTouch.mod", bytes(out))


def localize(data_by_name: dict[str, bytes]) -> dict[str, bytes]:
    if set(data_by_name) != set(ORIGINAL_SHA256):
        raise ValueError("expected exactly the ten official v1.2.0 Chinese modules")
    result = {}
    for name in sorted(ORIGINAL_SHA256):
        original = data_by_name[name]
        if sha256(original) != ORIGINAL_SHA256[name]:
            raise ValueError(f"{name}: input is not the pinned official v1.2.0 Chinese module")
        smod.validate_payload(name, original)
        patched = original
        if name == "GalleryTouch.mod":
            patched = _patch_gallery_menu(_patch_name(patched, *GALLERY_NAME))
        elif name in DISPLAY_NAMES:
            patched = _patch_name(patched, *DISPLAY_NAMES[name])
        if sha256(patched) != FINAL_SHA256[name]:
            raise ValueError(f"{name}: unexpected localized SHA-256")
        info = smod.validate_payload(name, patched)
        before = smod.validate_payload(name, original)
        for key in ("version", "flags", "bss_size", "on_offset", "off_offset", "code_offset",
                    "code_size", "hooks", "rlc"):
            if info.get(key) != before.get(key):
                raise ValueError(f"{name}: non-text metadata changed in {key}")
        # The parsed menu includes its text items; compare only layout/callback fields.
        if info.get("submenu") is not None or before.get("submenu") is not None:
            if (info.get("submenu") is None or before.get("submenu") is None
                    or {k: v for k, v in info["submenu"].items() if k != "items"}
                    != {k: v for k, v in before["submenu"].items() if k != "items"}):
                raise ValueError(f"{name}: non-text metadata changed in submenu")
        result[name] = patched
    return result


def build(input_zip: Path, out_dir: Path) -> dict[str, str]:
    input_zip, out_dir = Path(input_zip), Path(out_dir)
    if sha256(input_zip.read_bytes()) != INPUT_SHA256:
        raise ValueError("input is not the pinned official v1.2.0 Chinese all-mods ZIP")
    if out_dir.exists():
        raise FileExistsError(f"output already exists: {out_dir}")
    with zipfile.ZipFile(input_zip) as archive:
        originals = {name: archive.read(f"mods/{name}") for name in ORIGINAL_SHA256}
    localized = localize(originals)
    mods = out_dir / "mods"
    mods.mkdir(parents=True)
    hashes = {}
    for name in sorted(localized):
        (mods / name).write_bytes(localized[name])
        hashes[name] = sha256((mods / name).read_bytes())
    (out_dir / "SHA256SUMS.txt").write_text(
        "".join(f"{hashes[name]}  mods/{name}\n" for name in sorted(hashes)), encoding="ascii")
    return hashes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    hashes = build(args.input, args.out)
    for name in sorted(hashes):
        print(f"{hashes[name]}  mods/{name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
