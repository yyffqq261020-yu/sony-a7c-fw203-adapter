"""Port all embedded libInfraFsys resolvers after the SMOD/boot profiles.

Offline generator. Fixed input digests and exact source instructions are checked.
The symbolic runner executes only the resolver's address/signature-success path,
not ARM code; it validates every native signature and final API pointer store.
"""
from __future__ import annotations
import hashlib
import json
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_REG, ARM_OP_IMM, ARM_OP_MEM, ARM_REG_PC, ARM_REG_SP

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adapter import apply_bytes
from smod import repair_checksums, validate_payload
from analyze_smod_mapping import Library

RELEASE = ROOT / "upstream/release/v0.3-sd-boot"
LIB_REL = "unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib/libInfraFsys.so"
NATIVE = {v: Library(ROOT / ("firmware" + v) / LIB_REL) for v in ("200", "203")}
MD = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
MD.detail = True
BASE = 0x30000000

APIS = {
    "Fsys_GetMountDrives": (0x188A0, 0x18A0C),
    "Fsys_Close": (0x18E54, 0x18FC0),
    "Fsys_Read": (0x18F1C, 0x19088),
    "Fsys_Write": (0x19138, 0x192A4),
    "Fsys_FindFirst": (0x19D1C, 0x19E88),
    "Fsys_FindNext": (0x19F08, 0x1A074),
    "Fsys_Remove": (0x1A070, 0x1A1DC),
    "Fsys_Mkdir": (0x1A774, 0x1A8E0),
    "Fsys_Open": (0x1E410, 0x1E57C),
}


def fnv(data):
    value = 2166136261
    for byte in data:
        value = ((value ^ byte) * 16777619) & 0xFFFFFFFF
    return value


def one(data, offset):
    return next(MD.disasm(data[offset:offset + 4], offset, count=1))


def regnumber(instruction, operand=0):
    text = instruction.reg_name(instruction.operands[operand].reg)
    return {"sb": 9, "sl": 10, "fp": 11, "ip": 12, "sp": 13, "lr": 14, "pc": 15}.get(text, int(text[1:]) if text.startswith("r") else -1)


def addw(rd, rn, immediate):
    assert 0 <= immediate <= 4095
    return struct.pack("<HH", 0xF200 | rn | ((immediate >> 11) << 10),
                       ((immediate >> 8) & 7) << 12 | rd << 8 | (immediate & 255))


def expand(imm12):
    low = imm12 & 255
    if imm12 >> 10 == 0:
        selector = imm12 >> 8
        return (low, (low << 16) | low, (low << 24) | (low << 8), low * 0x01010101)[selector]
    value, rotate = 0x80 | (imm12 & 127), (imm12 >> 7) & 31
    return ((value >> rotate) | (value << (32 - rotate))) & 0xFFFFFFFF


def add_modified(rd, rn, immediate):
    encodings = [i for i in range(4096) if expand(i) == immediate]
    assert encodings, hex(immediate)
    imm12 = encodings[0]
    return struct.pack("<HH", 0xF100 | rn | ((imm12 >> 11) << 10),
                       ((imm12 >> 8) & 7) << 12 | rd << 8 | (imm12 & 255))


def simulate(data, config, version):
    """Restricted success-path symbolic check using the real instruction bytes."""
    regs = {"r" + str(i): None for i in range(13)}
    regs.update({"sp": 0x20000000, "sb": None, "sl": None, "fp": None, "ip": None})
    for name in config["base_regs"]:
        regs[name] = BASE
    stack = {}
    checks, stores = [], []
    pc, steps, equal = config["start"], 0, False

    def value(op):
        if op.type == ARM_OP_IMM:
            return op.imm & 0xFFFFFFFF
        if op.type == ARM_OP_REG:
            name = MD.reg_name(op.reg)
            return pc + 4 if op.reg == ARM_REG_PC else regs.get(name)
        raise AssertionError("unsupported symbolic operand")

    while pc < config["stop"]:
        steps += 1
        assert steps < 250
        ins = one(data, pc)
        mnemonic = ins.mnemonic
        ops = ins.operands
        next_pc = pc + ins.size
        if mnemonic in ("add", "add.w", "addw", "adds"):
            name = ins.reg_name(ops[0].reg)
            if len(ops) == 2:
                left, right = regs[name], value(ops[1])
            else:
                left, right = value(ops[1]), value(ops[2])
            regs[name] = (left + right) & 0xFFFFFFFF if left is not None and right is not None else None
        elif mnemonic in ("mov", "movs", "mov.w"):
            regs[ins.reg_name(ops[0].reg)] = value(ops[1])
        elif mnemonic in ("orr", "orr.w"):
            left, right = value(ops[1]), value(ops[2])
            regs[ins.reg_name(ops[0].reg)] = left | right if left is not None and right is not None else None
        elif mnemonic.startswith("ldr"):
            assert ops[1].type == ARM_OP_MEM
            mem = ops[1].mem
            if mem.base == ARM_REG_PC:
                addr = ((pc + 4) & ~3) + mem.disp
                loaded = struct.unpack_from("<I", data, addr)[0]
            elif mem.base == ARM_REG_SP:
                loaded = stack.get(mem.disp, 0x10000000 if mem.disp == 0 else None)
            else:
                raise AssertionError((hex(pc), mnemonic, ins.op_str))
            regs[ins.reg_name(ops[0].reg)] = loaded
        elif mnemonic.startswith("str"):
            stored = value(ops[0])
            mem = ops[1].mem
            if mem.base == ARM_REG_SP:
                stack[mem.disp] = stored
            elif stored is not None and BASE < stored < BASE + 0x70000:
                stores.append({"instruction_offset": hex(pc), "value": hex(stored), "rva": hex(stored - BASE),
                               "instruction": mnemonic + " " + ins.op_str})
        elif mnemonic == "bl":
            assert ops[0].imm == config["compare_helper"]
            address = regs["r0"] & ~1
            found = [(name, pair) for name, pair in APIS.items() if address == BASE + pair[0 if version == "200" else 1]]
            assert len(found) == 1, (hex(pc), hex(address))
            name, pair = found[0]
            actual = NATIVE[version].read_va(address - BASE, 8)
            if config.get("core"):
                expected = struct.pack("<II", regs["r1"], regs["r2"])
                regs["r1"] = actual[7]
                regs["r3"] = 32
            else:
                pointer = regs["r1"]
                expected = bytes(data[pointer:pointer + 8])
                regs["r2"] = actual[7]
                regs["r3"] = 8
            assert actual == expected, (hex(pc), name, actual.hex(), expected.hex())
            checks.append({"call_offset": hex(pc), "symbol": name, "rva": hex(address - BASE), "guard_bytes": expected.hex()})
            regs["r0"] = 1
            equal = False
        elif mnemonic == "cmp":
            equal = value(ops[0]) == value(ops[1])
        elif mnemonic == "cbnz":
            if value(ops[0]) != 0:
                next_pc = ops[1].imm
        elif mnemonic == "cbz":
            if value(ops[0]) == 0:
                next_pc = ops[1].imm
        elif mnemonic in ("beq", "beq.w"):
            if equal:
                next_pc = ops[0].imm
        elif mnemonic in ("bne", "bne.w"):
            if not equal:
                next_pc = ops[0].imm
        elif mnemonic in ("b", "b.w"):
            next_pc = ops[0].imm
        else:
            raise AssertionError((hex(pc), mnemonic, ins.op_str))
        pc = next_pc
    expected_names = config["apis"]
    assert [item["symbol"] for item in checks] == expected_names
    # Every checked function is stored with the Thumb bit, in the unchanged API
    # struct field sequence. This catches register-reuse errors at Open/Remove.
    expected_values = {BASE + APIS[name][0 if version == "200" else 1] + 1 for name in expected_names}
    assert {int(item["value"], 16) for item in stores} == expected_values
    return {"signature_checks": checks, "api_pointer_stores": stores, "steps": steps,
            "scope": "Only the resolver's all-signatures-match control path, not hardware execution or filesystem operations."}


def main():
    common = ["Fsys_GetMountDrives", "Fsys_Close", "Fsys_Read", "Fsys_FindFirst", "Fsys_FindNext", "Fsys_Open"]
    configs = {
        "LookPicker.mod": dict(path="sd_card_files/mods/LookPicker.mod", profile="smod-v040-fw203.json", length=0x1E20,
                               hash=0x1E2C, inverse_hash=True, lows=[(0x1D46, 0xA0, 0x20C), (0x1D6A, 0x54, 0x1C0),
                                  (0x1D7C, 0x11C, 0x288), (0x1D92, 0x11C, 0x288), (0x1DA8, 0x108, 0x274)],
                               open=(0x1DBC, 0x1DC0, 6, 5, 0x5400, 0xF4),
                               start=0x1D3E, stop=0x1E0A, base_regs=["r4"], compare_helper=0xBF8, apis=common),
        "ShutterSound.mod": dict(path="sd_card_files/mods/ShutterSound.mod", profile="smod-v040-fw203.json", length=0x1B08,
                                 hash=0x1B10, lows=[(0x1A2E, 0xA0, 0x20C), (0x1A58, 0x54, 0x1C0),
                                  (0x1A6C, 0x11C, 0x288), (0x1A82, 0x11C, 0x288), (0x1A98, 0x108, 0x274)],
                                 open=(0x1AAA, 0x1AAE, 6, 5, 0x5400, 0xF4),
                                 start=0x1A26, stop=0x1B02, base_regs=["r0", "r4"], compare_helper=0xDEA, apis=common),
        "AspectCrop.mod": dict(path="sd_card_files/mods/AspectCrop.mod", profile="smod-v040-fw203.json", length=0x280C,
                               hash=0x2818, lows=[(0x27E0, 0xA0, 0x20C), (0x2834, 0x54, 0x1C0),
                                (0x2846, 0x11C, 0x288), (0x285E, 0x138, 0x2A4), (0x2874, 0x11C, 0x288),
                                (0x288C, 0x108, 0x274), (0x28B6, 0x174, 0x2E0)],
                               remove=(0x289E, 0x28A2, 5, 6, 0x100, 0x68),
                               open=(0x28CC, 0x28D0, 4, 5, 0x4300, 0xA0),
                               start=0x27DA, stop=0x293E, base_regs=["r8"], compare_helper=0x232A,
                               apis=common[:3] + ["Fsys_Write", "Fsys_FindFirst", "Fsys_FindNext", "Fsys_Remove", "Fsys_Mkdir", "Fsys_Open"]),
        "core.bin": dict(path="payloads/boot_shell/core.bin", profile="boot-v040-fw203.json", length=0x1CC0,
                         hash=0x1CC8, core=True, lows=[(0x1BA2, 0xA0, 0x20C), (0x1BCE, 0x54, 0x1C0),
                          (0x1BE6, 0x11C, 0x288), (0x1C00, 0x11C, 0x288), (0x1C16, 0x108, 0x274)],
                         open=(0x1C2A, 0x1C2E, 6, 5, 0x5400, 0xF4),
                         start=0x1B9E, stop=0x1C82, base_regs=["r4"], compare_helper=0x8C4, apis=common),
    }
    assert len(NATIVE["200"].data) == 427984 and fnv(NATIVE["200"].data[:4096]) == 0x01E02C42
    assert len(NATIVE["203"].data) == 428492 and fnv(NATIVE["203"].data[:4096]) == 0x6AD1D18A
    native_proofs = {}
    for name, (before, after) in APIS.items():
        source = NATIVE["200"].by_name[name]
        target = NATIVE["203"].by_name[name]
        assert len(source) == len(target) == 1 and source[0]["value"] == before | 1 and target[0]["value"] == after | 1
        assert source[0]["size"] == target[0]["size"]
        signature = NATIVE["200"].read_va(before, 8)
        assert signature == NATIVE["203"].read_va(after, 8)
        native_proofs[name] = {"source_rva": hex(before), "target_rva": hex(after), "function_size": source[0]["size"],
                               "identical_prologue": signature.hex()}

    profile = {"schema": 1, "id": "fsys-v040-fw203", "target_firmware": "39119_08.2026013101",
               "apply_after": ["smod-v040-fw203.json", "boot-v040-fw203.json"], "files": [], "unknowns": [],
               "runtime_unknowns": ["Native SD import/sync/crop writes/audio file reads remain untested on a physical camera."],
               "evidence": {v: {"sha256": lib.sha256, "size": len(lib.data), "fnv4096": hex(fnv(lib.data[:4096]))} for v, lib in NATIVE.items()}}
    proof_output = {"native_functions": native_proofs, "components": {}}
    for name, cfg in configs.items():
        prior = json.loads((ROOT / "profiles" / cfg["profile"]).read_text(encoding="utf-8"))
        spec = next(item for item in prior["files"] if item["path"] == cfg["path"])
        original = (RELEASE / cfg["path"]).read_bytes()
        source = apply_bytes(original, spec)
        assert hashlib.sha256(source).hexdigest() == spec["sha256_after"]
        data = bytearray(source)
        edits = []

        def edit(offset, after, reason):
            before = source[offset:offset + len(after)]
            assert data[offset:offset + len(after)] == before
            edits.append({"offset": offset, "before": before.hex(), "after": after.hex(), "reason": reason})
            data[offset:offset + len(after)] = after

        assert struct.unpack_from("<I", source, cfg["length"])[0] == 427984
        edit(cfg["length"], struct.pack("<I", 428492), "Exact libInfraFsys.so file size from official FW2.03 ELF")
        old_hash, new_hash = 0x01E02C42, 0x6AD1D18A
        if cfg.get("inverse_hash"):
            inverse = pow(16777619, -1, 2 ** 32)
            old_hash, new_hash = old_hash * inverse & 0xFFFFFFFF, new_hash * inverse & 0xFFFFFFFF
        assert struct.unpack_from("<I", source, cfg["hash"])[0] == old_hash
        edit(cfg["hash"], struct.pack("<I", new_hash), "FNV4096 comparison value" + (" in the compiler's pre-final-multiply domain" if cfg.get("inverse_hash") else ""))

        for offset, before_imm, after_imm in cfg["lows"]:
            ins = one(source, offset)
            assert ins.size == 4 and ins.mnemonic in ("add.w", "addw") and ins.operands[-1].imm == before_imm
            after = addw(regnumber(ins, 0), regnumber(ins, 1), after_imm)
            check = one(after, 0)
            assert check.mnemonic == "addw" and check.operands[-1].imm == after_imm
            edit(offset, after, f"Fsys native RVA: preserve high anchor, change low ADD immediate 0x{before_imm:x}->0x{after_imm:x}")

        for kind in ("remove", "open"):
            if kind not in cfg:
                continue
            high, low, rd, rn, high_imm, low_imm = cfg[kind]
            hi_ins, lo_ins = one(source, high), one(source, low)
            assert hi_ins.mnemonic == "add.w" and hi_ins.size == 4 and lo_ins.mnemonic == "adds" and lo_ins.size == 2
            assert regnumber(hi_ins, 0) == regnumber(lo_ins, 0) == rd
            hi_after = addw(rd, rn, high_imm) if kind == "remove" else add_modified(rd, rn, high_imm)
            lo_after = struct.pack("<H", 0x3000 | rd << 8 | low_imm)
            check = one(hi_after, 0)
            assert regnumber(check, 0) == rd and regnumber(check, 1) == rn and check.operands[-1].imm == high_imm
            edit(high, hi_after, f"Fsys_{kind.title()} address: reuse already checked callee-saved API pointer as affine base; no code growth")
            edit(low, lo_after, f"Fsys_{kind.title()} address low immediate = 0x{low_imm:x}; preserves original 16-bit ADDS width")

        patched = repair_checksums(cfg["path"], bytes(data))
        checksum_offset = 12 if cfg.get("core") else 48
        checksum_bytes = patched[checksum_offset:checksum_offset + 4]
        edit(checksum_offset, checksum_bytes, "Recompute payload code FNV after native Fsys instruction/literal changes")
        assert bytes(data) == patched
        validate_payload(cfg["path"], patched)
        assert len(patched) == len(source)
        before_trace = simulate(source, cfg, "200")
        after_trace = simulate(patched, cfg, "203")
        before_fields = [item["instruction_offset"] for item in before_trace["api_pointer_stores"]]
        after_fields = [item["instruction_offset"] for item in after_trace["api_pointer_stores"]]
        assert before_fields == after_fields
        proof_output["components"][name] = {"source": before_trace, "target": after_trace,
                                            "hash_comparison": {"file_offset": hex(cfg["hash"]), "source": hex(old_hash), "target": hex(new_hash), "pre_multiply_domain": bool(cfg.get("inverse_hash"))}}
        profile["files"].append({"path": cfg["path"], "bytes": len(source), "sha256_before": hashlib.sha256(source).hexdigest(),
                                 "sha256_after": hashlib.sha256(patched).hexdigest(), "edits": sorted(edits, key=lambda item: item["offset"])})

    out = ROOT / "profiles/fsys-v040-fw203.json"
    out.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "evidence/fsys-port-proofs.json").write_text(json.dumps(proof_output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"profile": str(out), "components": [{"path": f["path"], "edits": len(f["edits"]), "sha256_after": f["sha256_after"]} for f in profile["files"]]}, indent=2))


if __name__ == "__main__":
    main()
