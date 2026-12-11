"""Execute only the reviewed core MENU-post fragment inside Unicorn memory.

No camera, USB, Sony function body, system call, or ARM host execution is used.
The three external APIs are two-byte return stubs that record ABI arguments.
This proves the fragment's address arithmetic and call arguments under the
declared stubs; it does not prove the real firmware's ABI or hardware behavior.
Requires the optional research dependency unicorn==2.1.4.
"""

from __future__ import annotations

import json
from pathlib import Path
import struct
import sys
import unittest

import importlib.util
if importlib.util.find_spec("unicorn") is None:
    raise unittest.SkipTest("Optional Unicorn research dependency is not installed")
from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                              UC_ARM_REG_R3, UC_ARM_REG_R4, UC_ARM_REG_R5,
                              UC_ARM_REG_R6, UC_ARM_REG_R7, UC_ARM_REG_R8,
                              UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11,
                              UC_ARM_REG_R12, UC_ARM_REG_SP, UC_ARM_REG_LR,
                              UC_ARM_REG_PC, UC_ARM_REG_CPSR)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapter import apply_bytes
from smod import repair_checksums, validate_payload


CORE_PATH = "payloads/boot_shell/core.bin"
CODE_BASE = 0x00100000
MGR_SLOT = 0x071A5210
OP_NEW = 0x05E20C41
CTOR = 0x065B82E9
PUSH = 0x065B9895
MANAGER = 0x00300100
EVENT = 0x00300200
MENU_EVENT = 0x150100F2
OLD_NEW_ARITHMETIC = bytes.fromhex("a3f19c73a3f6cf13")
REGISTERS = [UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
             UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
             UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11,
             UC_ARM_REG_R12, UC_ARM_REG_SP, UC_ARM_REG_LR]


def u32(value: int) -> int:
    return value & 0xFFFFFFFF


@unittest.skipUnless((ROOT / "upstream/release/v0.3-sd-boot" / CORE_PATH).is_file(), "Prepare local release inputs first")
class CoreRelocationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.original = (ROOT / "upstream/release/v0.3-sd-boot" / CORE_PATH).read_bytes()
        profile = json.loads((ROOT / "profiles/boot-v040-fw203.json").read_text(encoding="utf-8"))
        cls.spec = next(spec for spec in profile["files"] if spec["path"] == CORE_PATH)
        cls.adapted = apply_bytes(cls.original, cls.spec)
        cls.code_offset = validate_payload(CORE_PATH, cls.adapted)["code_offset"]

    @classmethod
    def pc(cls, file_offset: int) -> int:
        """Map a file offset to the actual raw-code image, excluding MLCR header."""
        return CODE_BASE + file_offset - cls.code_offset

    def new_machine(self, data: bytes | None = None) -> Uc:
        data = self.adapted if data is None else data
        code = data[self.code_offset:]
        machine = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        machine.mem_map(CODE_BASE, (len(code) + 4095) & ~4095)
        machine.mem_write(CODE_BASE, code)
        return machine

    def run_fragment(self, bias: int, *, manager: int = MANAGER,
                     allocation: int = EVENT, data: bytes | None = None) -> dict:
        machine = self.new_machine(data)
        pages: set[int] = set()

        def map_page(address: int) -> None:
            page = address & ~4095
            if page not in pages:
                machine.mem_map(page, 4096)
                pages.add(page)

        slot = u32(MGR_SLOT + bias)
        functions = {u32(OP_NEW + bias): "new", u32(CTOR + bias): "ctor",
                     u32(PUSH + bias): "push"}
        map_page(slot)
        machine.mem_write(slot, struct.pack("<I", manager))
        map_page(MANAGER)
        for address in functions:
            map_page(address & ~1)
            machine.mem_write(address & ~1, b"\x70\x47")  # bx lr
        for index, register in enumerate(REGISTERS):
            machine.reg_write(register, 0x00A00000 + index * 0x100)
        machine.reg_write(UC_ARM_REG_R5, u32(bias))
        machine.reg_write(UC_ARM_REG_SP, 0x00300F00)
        calls = []
        stop = []

        def record(uc: Uc, address: int, size: int, user_data: object) -> None:
            if address in (self.pc(0xA28), self.pc(0xA62)):
                stop.append(address)
                uc.emu_stop()  # Do not execute epilogue outside the selected fragment.
                return
            name = functions.get(address | 1)
            if name is None:
                return
            args = [uc.reg_read(reg) for reg in (UC_ARM_REG_R0, UC_ARM_REG_R1,
                                                UC_ARM_REG_R2, UC_ARM_REG_R3)]
            calls.append({"name": name, "address": address | 1, "args": args})
            if name == "new":
                uc.reg_write(UC_ARM_REG_R0, allocation)
            # ctor/push execute only BX LR. Arguments above are captured before it.

        machine.hook_add(UC_HOOK_CODE, record)
        try:
            machine.emu_start(self.pc(0xA2C) | 1, self.pc(0xA64), count=100)
        except UcError as exc:
            exc.fragment_pc = machine.reg_read(UC_ARM_REG_PC)
            exc.fragment_calls = calls
            raise
        return {"calls": calls, "stop": stop, "result": machine.reg_read(UC_ARM_REG_R0),
                "bias": machine.reg_read(UC_ARM_REG_R5),
                "manager": machine.reg_read(UC_ARM_REG_R7)}

    def test_new_veneer_and_event_calls_at_zero_positive_and_negative_bias(self) -> None:
        for bias in (0, 0x10000, -0x18000):
            with self.subTest(bias=bias):
                result = self.run_fragment(bias)
                self.assertEqual([call["name"] for call in result["calls"]], ["new", "ctor", "push"])
                new, ctor, push = result["calls"]
                self.assertEqual(new["address"], u32(OP_NEW + bias))
                self.assertEqual(new["args"][0], 16)
                self.assertEqual(ctor["address"], u32(CTOR + bias))
                self.assertEqual(ctor["args"], [EVENT, MENU_EVENT, 4, 1])
                self.assertEqual(push["address"], u32(PUSH + bias))
                self.assertEqual(push["args"][:3], [MANAGER, EVENT, 1])
                self.assertEqual(result["manager"], MANAGER)
                self.assertEqual(result["bias"], u32(bias))
                self.assertEqual(result["result"], 1)
                self.assertEqual(result["stop"], [self.pc(0xA62)])

    def test_absent_manager_returns_zero_without_calls(self) -> None:
        for bias in (0, 0x10000, -0x18000):
            with self.subTest(bias=bias):
                result = self.run_fragment(bias, manager=0)
                self.assertEqual(result["calls"], [])
                self.assertEqual(result["result"], 0)
                self.assertEqual(result["stop"], [self.pc(0xA28)])

    def test_failed_allocation_does_not_construct_or_push(self) -> None:
        for bias in (0, 0x10000, -0x18000):
            with self.subTest(bias=bias):
                result = self.run_fragment(bias, allocation=0)
                self.assertEqual([call["name"] for call in result["calls"]], ["new"])
                self.assertEqual(result["result"], 0)
                self.assertEqual(result["stop"], [self.pc(0xA28)])

    def test_eight_byte_rewrite_preserves_flags_and_other_registers(self) -> None:
        # All NZCV combinations, not merely the flags left by CMP manager, #0.
        for nzcv in range(16):
            with self.subTest(nzcv=nzcv):
                machine = self.new_machine()
                cpsr = 0x30 | (nzcv << 28)  # Select mode before initializing banked SP/LR.
                machine.reg_write(UC_ARM_REG_CPSR, cpsr)
                initial = {register: 0x00200000 + index * 0x100 for index, register in enumerate(REGISTERS)}
                initial[UC_ARM_REG_R3] = MGR_SLOT
                for register, value in initial.items():
                    machine.reg_write(register, value)
                machine.emu_start(self.pc(0xA34) | 1, self.pc(0xA3C), count=2)
                self.assertEqual(machine.reg_read(UC_ARM_REG_R3), OP_NEW)
                self.assertEqual(machine.reg_read(UC_ARM_REG_CPSR) & 0xF0000000, cpsr & 0xF0000000)
                for register, value in initial.items():
                    if register != UC_ARM_REG_R3:
                        self.assertEqual(machine.reg_read(register), value)
                self.assertEqual(machine.reg_read(UC_ARM_REG_PC), self.pc(0xA3C))

    def test_old_anchor_subtractions_fail_with_new_manager_slot(self) -> None:
        # A slot-only update produces the wrong new() address. This negative
        # regression test demonstrates why the instruction rewrite is required.
        broken = bytearray(self.adapted)
        broken[0xA34:0xA3C] = OLD_NEW_ARITHMETIC
        broken = repair_checksums(CORE_PATH, bytes(broken))
        validate_payload(CORE_PATH, broken)
        wrong_new = MGR_SLOT - 0x1380000 - 0x9CF
        self.assertEqual(wrong_new, 0x05E24841)
        self.assertNotEqual(wrong_new, OP_NEW)
        for bias in (0, 0x10000, -0x18000):
            with self.subTest(bias=bias):
                with self.assertRaises(UcError) as caught:
                    self.run_fragment(bias, data=broken)
                self.assertEqual(caught.exception.fragment_pc, u32(wrong_new + bias) & ~1)
                self.assertEqual(caught.exception.fragment_calls, [])


if __name__ == "__main__":
    unittest.main()
