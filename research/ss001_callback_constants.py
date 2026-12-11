"""Bounded static inventory of reachable ShutterSound literals and immediates.

Read-only research. This is not a proof that computed branches or every possible
callback was recovered. Seeds come from the lifecycle, registered callbacks and
already traced internal entry points; every unresolved jump remains recorded.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_CC_AL, ARM_CC_INVALID, ARM_OP_IMM, ARM_OP_MEM, ARM_REG_PC

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from smod import validate_payload
from ss001_callback_probe import OLD, PORTED, candidate_bytes, word

SEEDS = [0x2B70, 0x1454, 0x18C0, 0x28F8, 0x42C, 0x398, 0x69C, 0x15F0,
         0x16EC, 0x1BE8, 0x2804, 0x2812, 0x282A, 0x2896, 0x28B4]


def inspect(data: bytes) -> dict:
    info = validate_payload("ShutterSound.mod", data)
    code = data[info["code_offset"]:info["code_offset"] + info["code_size"]]
    reloc = {entry["offset"] for entry in info["rlc"]["relocations"]}
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    pending = SEEDS[:]
    seen, constants, unresolved, bad, movs, spans = set(), {}, [], [], [], []
    while pending:
        address = pending.pop()
        if address in seen or not (0 <= address < len(code)) or address % 2:
            continue
        for ins in md.disasm(code[address:], address):
            if ins.address in seen:
                break
            seen.add(ins.address)
            mnemonic = ins.mnemonic
            spans.append({"start": ins.address, "end": ins.address + ins.size,
                          "instruction": f"{mnemonic} {ins.op_str}"})
            if mnemonic.startswith("ldr") and len(ins.operands) > 1:
                operand = ins.operands[1]
                if operand.type == ARM_OP_MEM and operand.mem.base == ARM_REG_PC and not operand.mem.index:
                    offset = ((ins.address + 4) & ~3) + operand.mem.disp
                    if offset % 4 == 0 and offset + 4 <= len(code):
                        entry = constants.setdefault(offset, {"offset": hex(offset), "value": hex(word(code, offset)),
                                                              "rlc": offset in reloc, "uses": []})
                        entry["uses"].append({"pc": hex(ins.address), "instruction": f"{mnemonic} {ins.op_str}"})
            if mnemonic in ("movw", "movt"):
                movs.append({"pc": hex(ins.address), "instruction": f"{mnemonic} {ins.op_str}",
                             "immediate": ins.operands[-1].imm if ins.operands[-1].type == ARM_OP_IMM else None})
            if mnemonic in ("cbz", "cbnz"):
                pending.append(ins.operands[-1].imm)
            elif mnemonic in ("bl", "blx"):
                if ins.operands[-1].type == ARM_OP_IMM:
                    pending.append(ins.operands[-1].imm & ~1)
            elif mnemonic.startswith("b") and mnemonic not in ("bic", "bics", "bfi", "bfc", "bkpt"):
                if mnemonic in ("bx", "bxj"):
                    if ins.op_str != "lr":
                        unresolved.append({"pc": hex(ins.address), "instruction": f"{mnemonic} {ins.op_str}",
                                           "kind": "register-tail-call"})
                    break
                if ins.operands and ins.operands[-1].type == ARM_OP_IMM:
                    pending.append(ins.operands[-1].imm & ~1)
                    if ins.cc in (ARM_CC_AL, ARM_CC_INVALID):
                        break
            if mnemonic in ("tbb", "tbh"):
                unresolved.append({"pc": hex(ins.address), "instruction": f"{mnemonic} {ins.op_str}",
                                   "kind": "table-branch; four known cases at 0x280a also seeded explicitly"})
                break
            if mnemonic.startswith("pop") and any(op.type != ARM_OP_IMM and op.reg == ARM_REG_PC for op in ins.operands):
                break
            if mnemonic.startswith("ldr") and ins.operands and ins.operands[0].type != ARM_OP_IMM and ins.operands[0].reg == ARM_REG_PC:
                unresolved.append({"pc": hex(ins.address), "instruction": f"{mnemonic} {ins.op_str}",
                                   "kind": "memory-target-jump"})
                break
        else:
            bad.append(hex(address))
    return {"sha256": hashlib.sha256(data).hexdigest(), "seeds": [hex(seed) for seed in SEEDS],
            "reachable_instruction_starts": len(seen), "pc_literal_word_count": len(constants),
            "pc_literals": sorted(constants.values(), key=lambda entry: int(entry["offset"], 16)),
            "movw_movt": movs, "unresolved_branches": unresolved, "decoder_end_without_explicit_return": bad,
            "instruction_spans": spans,
            "limitations": ["Bounded static CFG, not an emulator trace or complete callback recovery.",
                            "Register indirect calls are not resolved; indirect tail calls and table branches remain explicit.",
                            "Raw data or unknown dynamic callback registration outside selected seeds can remain unexamined."]}


def classified_inventory(data: bytes, scan: dict) -> dict:
    """Classify every non-RLC high word in the 315-item selected CFG inventory."""
    categories = {}

    def group(offsets, classification, evidence):
        for offset in offsets:
            categories[offset] = {"classification": classification, "evidence": evidence}

    group([0x25C, 0x40C, 0x410, 0x414, 0x418, 0x11C8, 0x11CC,
           0x1E1C, 0x1E20, 0x1E24, 0x1E28, 0x1E38, 0x1E3C],
          "firmware-relative-literal-fixed-by-candidate", "Exact official ELF base/GOT/PLT/dynsym pairing; ss001_candidate_profile.json.")
    group([0x1CC], "page-alignment-mask", "AND mask 0xfffff000 in mmap alignment helper code+0x18c.")
    group([0x408, 0x1E18], "elf-magic", "Compared with the first word of a mapped ELF header, not used as an address.")
    group([0x57C], "generic-memory-range-limit", "code+0x546 compares pointer-minus-0x100000 with 0x3fefffff; pointer validity guard.")
    group([0x66C], "loader-status-magic", "FSL1 status tag at code+0x58c, same shared ABI as core status_text.")
    group([0xB24, 0xB28, 0xB30, 0xB34, 0xB38, 0xB3C, 0xB64],
          "ui-float-bits", "Values are moved/loaded into VFP scalar registers for UI geometry; not called or dereferenced as addresses.")
    group([0x13E4], "integer-time-conversion-multiplier", "0x431bde83 is used in time-conversion arithmetic at code+0x13ca, not as a pointer.")
    group([0x15A4, 0x2B38, 0x2E50], "module-state-magic", "SS21 state marker compared with BSS+0x14.")
    group([0x15A8, 0x15AC, 0x15B0, 0x15B4, 0x15B8, 0x15BC, 0x15C0, 0x15D4],
          "event-identifier", "Compared with Event+4 values by event wrapper; source key constants, not runtime addresses.")
    group([0x778], "object-loop-negative-bound", "-0x207c == -11*0x2f4; descending cleanup of 11 label objects.")
    group([0x780], "object-loop-negative-bound", "-0x1b58 == -10*0x2bc; descending cleanup of 10 panel objects.")
    group([0x16CC], "module-local-pc-displacement", "0x1620 + signed(0xffffee0d) == code+0x42d.")
    group([0x1E94], "module-local-pc-displacement", "0x1db2 + signed(0xffffe67b) == code+0x42d.")
    group([0x1EA0], "module-local-pc-displacement", "0x1dde + signed(0xfffffae3) == code+0x18c1.")
    group([0x2ECC], "module-local-pc-displacement", "0x2dee + signed(0xfffffb0b) == code+0x28f9.")
    group([0x1AC4], "fsys-file-length-already-ported", "428492 bytes; existing fsys-port-proofs.json and official target library length.")
    group([0x1AC8, 0x278C], "fnv-offset-basis", "0x811c9dc5 FNV-1a seed.")
    group([0x1AD8, 0x2508, 0x2788], "fnv-prime", "0x01000193 FNV-1a prime used by multiplication in hash loops.")
    group([0x1ACC], "fsys-page-fingerprint-already-ported", "0x6ad1d18a target libInfraFsys first-4096-byte FNV; existing FSYS proof.")
    group([0x1244, 0x277C], "audio-memory-header-marker", "0x10602 compared with mapped audio metadata fields at code+0x1216/+0x2568. Not a function/GOT/PLT address; physical audio-layout compatibility is separate.")
    group([0x2500], "linux-open-flags", "0x101002 passed as r1 to SVC open('/dev/mem'): O_RDWR | O_SYNC.")
    group([0x2504, 0x2784], "audio-cache-header-magic", "SSRC magic compared/written in cache metadata and FNV validation, not an address.")
    group([0x2780], "physical-audio-memory-bound", "0x0427ffe0 bounds /dev/mem audio-region scanning. This is a physical data address, not an old library RVA; hardware compatibility is not proved by classification.")
    group([0x2E54], "bss-clear-length", "0x14ea8 byte count passed to internal memzero; fits declared 0x18000 BSS.")
    group([0x2E70, 0x2E74, 0x2EBC, 0x2EC4], "font-resource-identifier",
          "Font/resource IDs assembled into UI parameters, not code pointers or firmware offsets.")
    high = [item for item in scan["pc_literals"] if not item["rlc"] and int(item["value"], 16) >= 0x10000]
    if {int(item["offset"], 16) for item in high} != set(categories):
        raise AssertionError("High non-RLC literal inventory changed; review classifications")
    classified = [{**item, **categories[int(item["offset"], 16)]} for item in high]
    info = validate_payload("ShutterSound.mod", data)
    code = data[info["code_offset"]:info["code_offset"] + info["code_size"]]
    pc = {int(item["offset"], 16): item for item in scan["pc_literals"]}
    reloc = {entry["offset"] for entry in info["rlc"]["relocations"]}
    words = []
    # Exhaust every aligned code word for the old library's exported reference
    # range and the important old GOT/PLT ranges (including exclusive ends).
    def region(value):
        return (0x05D00000 <= value < 0x07190000 or 0x13CEFA8 <= value <= 0x13D8F40
                or 0x1076B4 <= value <= 0x10F50C or 0x8000 <= value < 0xCCA8
                or 0x15000 <= value < 0x15518 or 0x1B88C <= value <= 0x1E1A4
                or 0x43098 <= value <= 0x43FF4)
    for offset in range(0, len(code) - 3, 4):
        value = word(code, offset)
        if not region(value):
            continue
        record = {"code_offset": hex(offset), "file_offset": hex(offset + info["code_offset"]), "word": hex(value)}
        if offset in reloc:
            record["classification"] = "RLC-covered-address"
        elif offset in pc:
            record.update(categories[offset])
        else:
            owners = [span for span in scan["instruction_spans"] if span["start"] < offset + 4 and span["end"] > offset]
            covered = {byte for span in owners for byte in range(span["start"], span["end"])}
            if all(byte in covered for byte in range(offset, offset + 4)):
                record.update(classification="instruction-encoding-coincidence", instructions=owners)
            else:
                record["classification"] = "unclassified-data"
        words.append(record)
    unresolved = [item for item in words if item["classification"] == "unclassified-data"]
    mov_purposes = {
        0x91A: "UI widget/resource scalar identifier 0x19d, passed as r1 to internal UI builder.",
        0x12A6: "open flags 0x441: write/create/append diagnostic log.",
        0x2086: "Fsys scanning API argument flags 0x101, not used as a target address.",
        0x222C: "Module-local BSS array offset 0x4bec + index*0x58.",
        0x266C: "open flags 0x241: write/create/truncate cache.",
        0x13BC: "ARM EABI clock_gettime syscall number 0x107 via internal syscall helper.",
        0x16A0: "open flags 0x241 in diagnostics/cleanup.",
        0x17DA: "MWF audio message scalar identifier 0x3410.",
        0x1824: "MWF message parameter/tag scalar 0x1001.",
        0x1832: "MWF message parameter/tag scalar 0x1002.",
        0x490: "Audio/event packet scalar field comparison 0x200a.",
        0x498: "Audio/event packet scalar field comparison 0x1026.",
        0x29E4: "Mouse-coordinate int16 sentinel 0x7fff stored on stack.",
        0x18CC: "Actual im.elf ARM PLT address; repaired from 0x9118 to 0x8fe8.",
        0x2CEE: "UI object initialization loop upper byte count 0x1b58 == 10*0x2bc.",
    }
    if {int(item["pc"], 16) for item in scan["movw_movt"]} != set(mov_purposes):
        raise AssertionError("MOVW/MOVT inventory changed; review every constructed value")
    return {"high_non_rlc_count": len(high), "classified_high_non_rlc_literals": classified,
            "aligned_code_words_examined": len(code) // 4, "raw_address_range_hits": words,
            "unclassified_raw_address_range_hits": unresolved,
            "movw_movt_count": len(scan["movw_movt"]),
            "classified_movw_movt": [{**item, "purpose": mov_purposes[int(item["pc"], 16)]} for item in scan["movw_movt"]],
            "movw_movt_classification": "15 reachable MOVW, no MOVT. Only code+0x18cc constructs an im.elf address; other immediates are scalar IDs, flags, bounds or syscall number. No decoded internal BX PC or immediate BLX ARM target.",
            "scope": "Complete within the aligned-code-word range scan and the 315-literal selected CFG inventory; dynamic indirect targets, physical audio ABI and unseeded callbacks remain outside proof."}


def main():
    source, ported = OLD.read_bytes(), PORTED.read_bytes()
    candidate, _ = candidate_bytes(ported)
    outputs = {name: inspect(data) for name, data in [("source200", source), ("ported203", ported), ("candidate203", candidate)]}
    (ROOT / "evidence/ss001-callback-constant-scan.json").write_text(json.dumps(outputs, indent=2), encoding="utf8")
    classified = classified_inventory(ported, outputs["ported203"])
    (ROOT / "evidence/ss001-callback-constant-classification.json").write_text(json.dumps(classified, indent=2), encoding="utf8")
    print("Reachable instruction starts:", {name: result["reachable_instruction_starts"] for name, result in outputs.items()})
    for entry in outputs["ported203"]["pc_literals"]:
        value = int(entry["value"], 16)
        if not entry["rlc"] and (0x8000 <= value <= 0x02000000 or value >= 0xFF000000):
            print(entry["offset"], entry["value"], ", ".join(use["pc"] for use in entry["uses"]))


if __name__ == "__main__":
    main()
