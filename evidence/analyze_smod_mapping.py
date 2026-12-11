"""Offline SMOD -> Sony ELF dynsym mapper. Never executes target code.

Evidence output remains explicit when an address is an anchor rather than a symbol.
Use --source-libs once the original 2.00 firmware has been extracted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from collections import defaultdict
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_LITTLE_ENDIAN
from capstone.arm import ARM_OP_MEM, ARM_OP_REG, ARM_REG_PC
from elftools.elf.elffile import ELFFile

PROJECT = Path(__file__).resolve().parent.parent


class Library:
    def __init__(self, path: Path):
        self.path = path
        self.data = path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest()
        self.by_name = defaultdict(list)
        self.by_value = defaultdict(list)
        self.functions = []
        self.segments = []
        with path.open("rb") as handle:
            elf = ELFFile(handle)
            self.machine = elf.header["e_machine"]
            self.segments = [dict(seg.header) for seg in elf.iter_segments()
                             if seg["p_type"] == "PT_LOAD"]
            section = elf.get_section_by_name(".dynsym")
            if section is None:
                raise ValueError(f"No dynsym in {path}")
            self.symbol_count = section.num_symbols()
            for index, sym in enumerate(section.iter_symbols()):
                if sym["st_shndx"] == "SHN_UNDEF" or not sym.name:
                    continue
                item = {"index": index, "name": sym.name, "value": int(sym["st_value"]),
                        "size": int(sym["st_size"]), "type": sym["st_info"]["type"],
                        "binding": sym["st_info"]["bind"]}
                self.by_name[sym.name].append(item)
                self.by_value[item["value"]].append(item)
                if item["type"] == "STT_FUNC":
                    self.functions.append(item)

    def read_va(self, value: int, size: int) -> bytes | None:
        for seg in self.segments:
            if seg["p_vaddr"] <= value and value + size <= seg["p_vaddr"] + seg["p_filesz"]:
                off = value - seg["p_vaddr"] + seg["p_offset"]
                return self.data[off:off + size]
        return None

    def match(self, target: Library, value: int) -> dict:
        exact = self.by_value.get(value, [])
        # Vtables normally refer to _ZTV + 8, and Thumb pointers have bit 0 set.
        interior = [sym for symbols in self.by_value.values() for sym in symbols
                    if sym["size"] > 0 and sym["value"] < value < sym["value"] + sym["size"]]
        symbols = exact if exact else interior
        candidates = []
        for sym in symbols:
            displacement = value - sym["value"]
            for other in target.by_name.get(sym["name"], []):
                if other["type"] != sym["type"]:
                    continue
                candidate = other["value"] + displacement
                if displacement and displacement >= other["size"]:
                    continue
                candidates.append({"name": sym["name"], "source_symbol_value": hex(sym["value"]),
                                   "source_symbol_size": sym["size"], "target_symbol_value": hex(other["value"]),
                                   "target_symbol_size": other["size"], "intra_symbol_offset": displacement,
                                   "target_value": hex(candidate), "type": sym["type"],
                                   "basis": "exact-dynsym-name" if not displacement else "dynsym-name-and-interior-offset"})
        values = {item["target_value"] for item in candidates}
        return {"status": "unique" if len(values) == 1 else "ambiguous" if values else "unresolved",
                "target_value": next(iter(values)) if len(values) == 1 else None,
                "candidates": candidates}


def load_smod(path: Path) -> dict:
    data = path.read_bytes()
    header = struct.unpack_from("<III32s6I", data)
    if header[0] != 0x444F4D53 or header[1] != 2 or not header[2] & 4:
        raise ValueError(f"Not relocatable SMOD v2: {path}")
    code_offset = 68 + 40 * header[-1]
    code = data[code_offset:code_offset + header[4]]
    reloc_offset = code_offset + header[4]
    magic, library_count, word_count = struct.unpack_from("<IHH", data, reloc_offset)
    if magic != 0x31434C52:
        raise ValueError("RLC1 missing")
    libraries = [struct.unpack_from("<II24s", data, reloc_offset + 8 + 32 * i)
                 for i in range(library_count)]
    words = []
    for i in range(word_count):
        word = struct.unpack_from("<I", data, reloc_offset + 8 + 32 * library_count + 4 * i)[0]
        offset, index = word & 0xFFFFFF, word >> 24
        lo, hi, name = libraries[index]
        literal = struct.unpack_from("<I", code, offset)[0]
        words.append({"code_offset": hex(offset), "file_offset": hex(code_offset + offset),
                      "literal": hex(literal), "library": name.rstrip(b"\0").decode("ascii"),
                      "library_base": hex(lo), "library_offset": hex(literal - lo)})
    # Decode every possible halfword starting position for literal load sites. This
    # prevents embedded data from permanently desynchronizing a linear sweep.
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_LITTLE_ENDIAN)
    md.detail = True
    loads = defaultdict(list)
    for offset in range(0, len(code) - 1, 2):
        instructions = list(md.disasm(code[offset:offset + 4], offset, count=1))
        if not instructions:
            continue
        ins = instructions[0]
        if not ins.mnemonic.startswith("ldr") or len(ins.operands) < 2:
            continue
        operand = ins.operands[1]
        if operand.type == ARM_OP_MEM and operand.mem.base == ARM_REG_PC:
            literal_offset = ((offset + 4) & ~3) + operand.mem.disp
            next_ops = list(md.disasm(code[offset:offset + 24], offset, count=6))
            loads[literal_offset].append({"offset": hex(offset), "bytes": ins.bytes.hex(),
                                         "instruction": ins.mnemonic + " " + ins.op_str,
                                         "context": [{"offset": hex(op.address), "bytes": op.bytes.hex(),
                                                      "instruction": op.mnemonic + " " + op.op_str}
                                                     for op in next_ops]})
    for word in words:
        word["literal_load_candidates"] = loads.get(int(word["code_offset"], 16), [])
    hooks = []
    for i in range(header[-1]):
        address, length, fixup, original, template = struct.unpack_from("<IBB2x16s16s", data, 68 + i * 40)
        hooks.append({"address": hex(address), "length": length, "original": original[:length].hex(),
                      "fixup": fixup, "template": template[:length].hex()})
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "code_offset": code_offset,
            "words": words, "hooks": hooks}


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--target-libs", type=Path, required=True)
    parser.add_argument("--source-libs", type=Path)
    parser.add_argument("--mods", type=Path, default=PROJECT / "upstream/release/v0.3-sd-boot/sd_card_files/mods")
    parser.add_argument("--out", type=Path, default=PROJECT / "evidence/smod-mapping-analysis.json")
    args = parser.parse_args()
    names = ["libObj.so", "viewUnified2.so", "CautionConfig.so", "libInfraFsys.so", "libtestcmd.so"]
    targets = {name: Library(args.target_libs / name) for name in names}
    sources = {name: Library(args.source_libs / name) for name in names} if args.source_libs else {}
    output = {"target_libraries": {name: {"path": str(lib.path), "sha256": lib.sha256,
                                                       "size": len(lib.data), "dynsym_count": lib.symbol_count,
                                                       "segments": lib.segments}
                                    for name, lib in targets.items()}, "mods": {}, "source_libraries": {}}
    output["source_libraries"] = {name: {"path": str(lib.path), "sha256": lib.sha256, "size": len(lib.data)}
                                  for name, lib in sources.items()}
    unique = {}
    for path in sorted(args.mods.glob("*.mod")):
        mod = load_smod(path)
        output["mods"][path.name] = mod
        for word in mod["words"]:
            key = word["library"] + ":" + word["library_offset"]
            if key not in unique:
                mapping = sources[word["library"]].match(targets[word["library"]], int(word["library_offset"], 16)) if sources else {"status": "source-library-unavailable"}
                unique[key] = {"source_literal": word["literal"], "library": word["library"],
                               "library_offset": word["library_offset"], "mapping": mapping, "uses": []}
            unique[key]["uses"].append({"mod": path.name, "code_offset": word["code_offset"]})
    output["unique_values"] = unique
    # Exact key symbol facts expected by the public 2.03 source port.
    key_patterns = ["pViewManager", "g_pEvtMgr", "WidgetSystem", "EventManager4push", "EventC1", "EventQueue4push"]
    output["target_key_symbols"] = {name: [sym for values in lib.by_name.values() for sym in values
                                           if any(pattern in sym["name"] for pattern in key_patterns)]
                                     for name, lib in targets.items()}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    counts = defaultdict(int)
    for item in unique.values():
        counts[item["mapping"]["status"]] += 1
    print(json.dumps({"out": str(args.out), "unique_values": len(unique), "mapping_counts": counts,
                      "libraries": {name: {"sha256": lib.sha256, "size": len(lib.data)} for name, lib in targets.items()}}, indent=2))


if __name__ == "__main__":
    main()
