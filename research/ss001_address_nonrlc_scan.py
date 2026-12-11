"""Bounded old-address scan. Matches are candidates, not automatically patches."""
from pathlib import Path
import hashlib
import json
import struct
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_MEM, ARM_REG_PC
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evidence"))
from analyze_smod_mapping import Library


def main():
    definitions = {}
    rel = "unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib"
    for name in ("libObj.so", "viewUnified2.so", "CautionConfig.so"):
        old = Library(ROOT / "firmware200" / rel / name)
        new = Library(ROOT / "firmware203" / rel / name)
        moved = {}
        for name_, symbols in old.by_name.items():
            for sym in symbols:
                if sym["type"] not in ("STT_FUNC", "STT_OBJECT") or not sym["value"]:
                    continue
                others = new.by_name.get(name_, [])
                if len(others) != 1 or others[0]["value"] == sym["value"]:
                    continue
                moved.setdefault(sym["value"], []).append({"symbol": name_, "target_rva": others[0]["value"]})
        definitions[name] = {"moved": moved, "source_sha256": old.sha256, "target_sha256": new.sha256}

    final = ROOT / "output/v0.4.0-fw203-final"
    items = [(final / "payloads/boot_shell/core.bin", 20, len((final / "payloads/boot_shell/core.bin").read_bytes()),
              {"libObj.so": 0x05D18000, "viewUnified2.so": 0x155E6000})]
    for p in sorted((final / "sd_card_files/mods").glob("*.mod")):
        if p.name == "ShutterSound.mod":
            continue  # Independently audited by the callback agent.
        b = p.read_bytes()
        h = struct.unpack_from("<III32s6I", b)
        co = 68 + h[-1] * 40
        bases = {"libObj.so": 0x05D00000, "viewUnified2.so": 0x155E6000, "CautionConfig.so": 0x17000000}
        items.append((p, co, co + h[4], bases))
    result = {"scope": "core and three non-ShutterSound module code: aligned u32 exact moved exported symbol RVA/absolute; PC-relative LDR candidates",
              "limitations": ["Does not cover private functions, field offsets, negative constants, MOVW/MOVT or arithmetic-derived pointers",
                              "An exact numerical match can be data or an instruction; no automatic patching",
                              "A relocated current pointer may equal a different old symbol; requires data-flow review"],
              "libraries": {k: {n: v for n, v in x.items() if n != "moved"} for k, x in definitions.items()}, "files": []}
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    for p, lo, hi, bases in items:
        b = p.read_bytes()
        original = (ROOT / "upstream/release/v0.3-sd-boot" / p.relative_to(final)).read_bytes()
        loads = {}
        for at in range(lo, hi - 1, 2):
            seq = list(md.disasm(b[at:at+4], at, count=1))
            if not seq:
                continue
            i = seq[0]
            if not i.mnemonic.startswith("ldr") or len(i.operands) < 2 or i.operands[1].type != ARM_OP_MEM or i.operands[1].mem.base != ARM_REG_PC:
                continue
            lit = ((i.address + 4) & ~3) + i.operands[1].mem.disp
            loads.setdefault(lit, []).append(hex(at))
        hits = []
        for off in range(lo, hi - 3, 4):
            value = struct.unpack_from("<I", b, off)[0]
            for lib, base in bases.items():
                for form, rva in (("rva", value), ("absolute", value - base)):
                    if rva in definitions[lib]["moved"]:
                        origin_value = struct.unpack_from("<I", original, off)[0]
                        origin_rva = origin_value if form == "rva" else origin_value - base
                        mapped = [x for x in definitions[lib]["moved"].get(origin_rva, []) if x["target_rva"] == rva]
                        hits.append({"file_offset": hex(off), "value": hex(value), "form": form, "library": lib,
                                     "matches": definitions[lib]["moved"][rva], "ldr_candidates": loads.get(off, []),
                                     "source_value": hex(origin_value), "correctly_migrated_from_symbols": mapped,
                                     "classification": "already-correct migration; current value coincides with unrelated old symbol" if mapped else "requires review"})
        result["files"].append({"path": p.relative_to(final).as_posix(), "sha256": hashlib.sha256(b).hexdigest(),
                                "hits": hits, "literal_hits": [h for h in hits if h["ldr_candidates"]]})
    path = ROOT / "evidence/ss001-nonrlc-bounded-scan.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps([{ "path": x["path"], "hits": len(x["hits"]), "literal_hits": x["literal_hits"]} for x in result["files"]], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
