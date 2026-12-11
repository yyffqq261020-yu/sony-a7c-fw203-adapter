"""Isolated core V1_ANCHOR computation/mprotect-range regression, no syscalls.

Runs the actual short Thumb instruction sequences in Unicorn, stopping before
the external helper call and before SVC respectively. Does not touch profiles,
released artifacts, a device, or a filesystem outside this research evidence.
"""
from pathlib import Path
import hashlib
import json
import sys

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R7, UC_ARM_REG_SP

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adapter import apply_bytes
from smod import repair_checksums

PATH = ROOT / "output/v0.4.0-fw203-final/payloads/boot_shell/core.bin"
CODE = 0x09000000
STACK = 0x20000000


def engine(payload):
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    uc.mem_map(CODE, 0x4000)
    uc.mem_write(CODE, payload)
    uc.mem_map(STACK, 0x2000)
    uc.reg_write(UC_ARM_REG_SP, STACK + 0x1000)
    return uc


def probe(payload, bias):
    uc = engine(payload)
    uc.reg_write(UC_ARM_REG_R0, bias)
    uc.reg_write(UC_ARM_REG_R1, 8)
    uc.emu_start((CODE + 0xEC) | 1, CODE + 0xF8, count=6)
    anchor = uc.reg_read(UC_ARM_REG_R0)
    assert uc.reg_read(UC_ARM_REG_R1) == 8
    # Run real ml_make_rwx address rounding, stopping before Linux mprotect SVC.
    uc.emu_start((CODE + 0xE76) | 1, CODE + 0xE8C, count=16)
    assert uc.reg_read(UC_ARM_REG_R7) == 125
    return {"bias": hex(bias), "anchor_argument": hex(anchor),
            "mprotect_page": hex(uc.reg_read(UC_ARM_REG_R0)),
            "mprotect_length": uc.reg_read(UC_ARM_REG_R1),
            "mprotect_protection": uc.reg_read(UC_ARM_REG_R2),
            "stopped_before_external_call_and_svc": True}


def main():
    source = PATH.read_bytes()
    before_sha = hashlib.sha256(source).hexdigest()
    assert before_sha == "049109962d9924f5d03a47ec1dabaa1f97c4fcdf6ff5f4f710e6bba9114fd312"
    assert source[0xF4:0xF8] == bytes.fromhex("00f5aa60")
    data = bytearray(source)
    data[0xF4:0xF8] = bytes.fromhex("00f5f850")
    target = repair_checksums("payloads/boot_shell/core.bin", bytes(data))
    spec = {"path": "payloads/boot_shell/core.bin", "sha256_before": before_sha,
            "sha256_after": hashlib.sha256(target).hexdigest(),
            "edits": [{"offset": 0xF4, "before": "00f5aa60", "after": "00f5f850",
                       "reason": "core_init derived V1_ANCHOR mprotect argument: 0x16384550 -> 0x16385f00; 3 ADD instructions preserved"}]}
    assert apply_bytes(source, spec) == target
    comparisons = []
    for bias in (0, 0x10000, 0xFFFF0000):
        old, new = probe(source, bias), probe(target, bias)
        expected_old = (bias + 0x16384550) & 0xFFFFFFFF
        expected_new = (bias + 0x16385F00) & 0xFFFFFFFF
        assert int(old["anchor_argument"], 16) == expected_old
        assert int(new["anchor_argument"], 16) == expected_new
        assert int(new["mprotect_page"], 16) == expected_new & ~4095
        assert int(old["mprotect_page"], 16) != int(new["mprotect_page"], 16)
        assert old["mprotect_length"] == new["mprotect_length"] == 4096
        comparisons.append({"original": old, "candidate": new})
    report = {"scope": "read-only isolated native Thumb instruction regression; no Linux SVC executed", "syscalls_executed": 0,
              "source_sha256": before_sha, "candidate_sha256": spec["sha256_after"],
              "comparisons": comparisons, "conclusion": "Confirmed stale mprotect argument, not a measured cause of menu latency",
              "runtime_unknown": "New anchor is in writable mapping page-tail padding; actual hardware mapping, ownership and latency remain unobserved."}
    (ROOT / "research/ss001_address_core_anchor_profile.json").write_text(json.dumps({"files": [spec], "deployment_blocked": True}, indent=2) + "\n")
    (ROOT / "evidence/ss001-core-anchor-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
