"""Bounded ARM execution checks for the optional FW 2.03 SoftSkinMenu candidate."""

from __future__ import annotations

import struct
import unittest
import hashlib
import zipfile
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_SP

import smod
from research import softskin_fw203_candidate as port


CODE_BASE = 0x30000000
STOP = 0x60000000
CANDIDATE = Path(__file__).resolve().parents[1] / "output/softskin-fw203-offline-candidate/SoftSkinMenu.mod"
ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts/A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip"
EXPECTED_SHA256 = "03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181"


def run_entry(
    blob: bytes,
    base: int,
    entry: str,
    *,
    count: int,
    wrong_instruction: bool = False,
    wrong_children: bool = False,
    missing_child: bool = False,
    uninitialized_page: bool = False,
) -> tuple[int, bytes, bytes]:
    info = smod.validate_payload("SoftSkinMenu.mod", blob)
    code = bytearray(blob[info["code_offset"]:info["code_offset"] + info["code_size"]])
    struct.pack_into("<I", code, info["rlc"]["relocations"][0]["offset"], base)
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    uc.mem_map(CODE_BASE, 0x1000)
    uc.mem_write(CODE_BASE, bytes(code))
    uc.mem_map(0x50000000, 0x2000)
    uc.mem_map(STOP, 0x1000)
    for off in (port.PAGE_RVA, port.CHILDREN_RVA, port.COUNT_INSTRUCTION_RVA):
        uc.mem_map((base + off) & ~0xFFF, 0x1000)

    instruction = b"\x04\x22" if wrong_instruction else b"\x03\x22"
    children = [0x70000000 + 4 * i for i in range(4)]
    if missing_child:
        children[3] = 0
    child_bytes = struct.pack("<4I", *children)
    uc.mem_write(base + port.COUNT_INSTRUCTION_RVA, instruction)
    uc.mem_write(base + port.CHILDREN_RVA, child_bytes)
    child_address = 0 if uninitialized_page else base + port.CHILDREN_RVA + (4 if wrong_children else 0)
    vtable = 0 if uninitialized_page else 0x70001000
    uc.mem_write(base + port.PAGE_RVA, struct.pack("<3I", vtable, child_address, count))
    uc.reg_write(UC_ARM_REG_SP, 0x50002000)
    uc.reg_write(UC_ARM_REG_LR, STOP | 1)
    on = info["on_offset"] if entry == "on" else info["off_offset"]
    uc.emu_start(CODE_BASE + on, STOP, count=500)
    result = struct.unpack("<I", uc.mem_read(base + port.PAGE_RVA + 8, 4))[0]
    return result, bytes(uc.mem_read(base + port.CHILDREN_RVA, 16)), bytes(uc.mem_read(base + port.COUNT_INSTRUCTION_RVA, 2))


class SoftSkinFw203Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if CANDIDATE.is_file():
            cls.blob = CANDIDATE.read_bytes()
        else:
            with zipfile.ZipFile(ARCHIVE) as package:
                cls.blob = package.read("sd_card_files/mods/SoftSkinMenu.mod")
        if hashlib.sha256(cls.blob).hexdigest() != EXPECTED_SHA256:
            raise AssertionError("optional SoftSkinMenu candidate SHA-256 mismatch")

    def test_on_off_and_idempotence_at_three_load_bases(self) -> None:
        for base in (0x155E6000, 0x40000000, 0x42000000):
            with self.subTest(base=hex(base)):
                on, children, instruction = run_entry(self.blob, base, "on", count=3)
                self.assertEqual((on, instruction), (4, b"\x03\x22"))
                self.assertEqual(children, struct.pack("<4I", *(0x70000000 + 4 * i for i in range(4))))
                self.assertEqual(run_entry(self.blob, base, "on", count=4)[0], 4)
                self.assertEqual(run_entry(self.blob, base, "off", count=on)[0], 3)
                self.assertEqual(run_entry(self.blob, base, "off", count=3)[0], 3)

    def test_guards_leave_unmatched_memory_unchanged(self) -> None:
        base = 0x40000000
        for kwargs in (
            {"wrong_instruction": True},
            {"wrong_children": True},
            {"missing_child": True},
            {"uninitialized_page": True, "count": 0},
            {"count": 5},
        ):
            with self.subTest(kwargs=kwargs):
                initial = kwargs.get("count", 3)
                guards = {key: value for key, value in kwargs.items() if key != "count"}
                after = run_entry(self.blob, base, "on", count=initial, **guards)[0]
                self.assertEqual(after, initial)

    @unittest.skipUnless(port.SOURCE.is_file() and port.FW203.is_file(), "local upstream and Sony firmware inputs unavailable")
    def test_exact_input_rebuild_matches_candidate(self) -> None:
        self.assertEqual(port.build(port.SOURCE, port.FW203), self.blob)


if __name__ == "__main__":
    unittest.main()
