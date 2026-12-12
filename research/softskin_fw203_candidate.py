"""Build the optional FW 2.03 SoftSkinMenu candidate from the upstream 2.00 mod.

This does not install to an SD card or camera and stays outside the default
five-module adapter/profile. It accepts only the exact upstream module and
Sony FW 2.03 library analyzed below.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import smod  # noqa: E402

SOURCE = ROOT / "upstream-v050/experimental/soft_skin_menu_fw200/SoftSkinMenu.mod"
FW203 = ROOT / "firmware203/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib/viewUnified2.so"
OUTPUT = ROOT / "output/softskin-fw203-offline-candidate/SoftSkinMenu.mod"
SOURCE_SHA256 = "cb01b0365fe550f776161b5c57c140f173916a4b2cb8d975db6436a92ca48931"
FW203_SHA256 = "236532d4434ceaf5b575aca284fbdca99c8bb4cf2eea638c3f2064feb3182d77"
PAGE_RVA = 0xD14B78
CHILDREN_RVA = 0xB9659C
COUNT_INSTRUCTION_RVA = 0x3040E8

# Each edit replaces one complete 32-bit Thumb instruction. The BL sites call
# two appended 8-byte helpers because 0x4b78 cannot use the old ADD.W immediate
# encoding. All existing instruction positions and SMOD entry offsets stay fixed.
PATCHES = {
    0x12: ("00f55d50", "00f04bf8"),  # BL add_page_r0 at 0xac
    0x32: ("41f60c01", "44f2e801"),  # MOVW r1, #0x40e8
    0x3A: ("c0f22f01", "c0f23001"),  # MOVT r1, #0x30
    0x48: ("45f23c22", "46f29c52"),  # MOVW r2, #0x659c
    0x4C: ("01f55d51", "00f032f8"),  # BL add_page_r1 at 0xb4
    0x9C: ("00f55d50", "00f006f8"),  # BL add_page_r0 at 0xac
}
HELPERS = bytes.fromhex(
    "44f6783c60447047"  # movw ip,#0x4b78; add r0,ip; bx lr
    "44f6783c61447047"  # movw ip,#0x4b78; add r1,ip; bx lr
)
CHILD_NAMES = (
    "cmnViewSettingNodeRootAntiFlickerShoot",
    "cmnViewSettingNodeRootCustomFaceRecognition",
    "cmnViewSettingNodeRootPriorityOnRegisteredFace",
    "cmnViewSettingNodeRootSoftSkin",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_firmware(path: Path) -> None:
    blob = path.read_bytes()
    if sha(blob) != FW203_SHA256:
        raise ValueError("FW 2.03 viewUnified2.so SHA-256 mismatch")
    if blob[COUNT_INSTRUCTION_RVA:COUNT_INSTRUCTION_RVA + 8] != bytes.fromhex("0322dff8a818f844"):
        raise ValueError("FW 2.03 page constructor instruction sequence differs")
    if (struct.unpack_from("<I", blob, 0x30498C)[0] + 0x3040F2) & 0xFFFFFFFF != PAGE_RVA:
        raise ValueError("FW 2.03 page node address is not derived by the constructor")
    if (struct.unpack_from("<I", blob, 0x304994)[0] + 0x3040F8) & 0xFFFFFFFF != CHILDREN_RVA:
        raise ValueError("FW 2.03 children address is not derived by the constructor")
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        rel = elf.get_section_by_name(".rel.dyn")
        if rel is None:
            raise ValueError("FW 2.03 relocation table missing")
        symbols = elf.get_section(rel["sh_link"])
        names = {}
        for entry in rel.iter_relocations():
            if CHILDREN_RVA <= entry["r_offset"] < CHILDREN_RVA + 16:
                names[entry["r_offset"]] = symbols.get_symbol(entry["r_info_sym"]).name
        if tuple(names.get(CHILDREN_RVA + i * 4) for i in range(4)) != CHILD_NAMES:
            raise ValueError("FW 2.03 four-child page table differs")
        segments = [part for part in elf.iter_segments() if part["p_type"] == "PT_LOAD"]
        if not any(part["p_vaddr"] <= PAGE_RVA < part["p_vaddr"] + part["p_memsz"]
                   and PAGE_RVA >= part["p_vaddr"] + part["p_filesz"] for part in segments):
            raise ValueError("FW 2.03 page node is not in a mapped BSS region")


def build(source: Path, firmware: Path) -> bytes:
    original = source.read_bytes()
    if sha(original) != SOURCE_SHA256:
        raise ValueError("upstream SoftSkinMenu.mod SHA-256 mismatch")
    info = smod.validate_payload(source.name, original)
    if (info["code_size"], info["on_offset"], info["off_offset"], len(info["rlc"]["relocations"])) != (172, 1, 139, 1):
        raise ValueError("unexpected upstream SMOD layout")
    if info["rlc"]["relocations"][0]["offset"] != 0x28:
        raise ValueError("unexpected upstream RLC1 base literal")
    verify_firmware(firmware)

    start = info["code_offset"]
    code = bytearray(original[start:start + info["code_size"]])
    for offset, (before_hex, after_hex) in PATCHES.items():
        before, after = bytes.fromhex(before_hex), bytes.fromhex(after_hex)
        if code[offset:offset + 4] != before or len(after) != 4:
            raise ValueError(f"source instruction differs at code+0x{offset:x}")
        code[offset:offset + 4] = after
    if len(code) != 0xAC:
        raise ValueError("unexpected helper insertion point")
    code.extend(HELPERS)
    result = bytearray(original[:start] + code + original[start + info["code_size"]:])
    struct.pack_into("<I", result, 44, len(code))
    repaired = smod.repair_checksums(source.name, bytes(result))
    final = smod.validate_payload(source.name, repaired)
    if final["code_size"] != 188 or final["rlc"]["relocations"][0]["offset"] != 0x28:
        raise ValueError("candidate SMOD layout mismatch")
    return repaired


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="upstream FW 2.00 SoftSkinMenu.mod")
    parser.add_argument("--firmware", type=Path, required=True, help="user-supplied FW 2.03 viewUnified2.so")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    result = build(args.source, args.firmware)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(result)
    report = {
        "status": "optional-fw203-candidate",
        "model": "ILCE-7C",
        "firmware": "Ver. 2.03",
        "upstream_module_sha256": SOURCE_SHA256,
        "fw203_viewUnified2_sha256": FW203_SHA256,
        "page_rva": hex(PAGE_RVA),
        "children_rva": hex(CHILDREN_RVA),
        "constructor_count_rva": hex(COUNT_INSTRUCTION_RVA),
        "candidate_sha256": sha(result),
        "hardware_validation": "matching SHA short-tested on one previously installed FW 2.03 v0.5.0 base; see docs/SOFTSKIN_FW203_OPTIONAL.md",
        "default_bundle": False,
        "warning": "No controlled same-scene face JPEG comparison, first-install test, or long-term stability evidence.",
    }
    (args.output.parent / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
