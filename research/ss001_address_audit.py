"""Read-only SS-001 native address/ABI audit. No camera, output patch or profile mutation."""
from __future__ import annotations
import hashlib
import json
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evidence"))
from analyze_smod_mapping import Library

REL = "unpacked/firmware.tar_unpacked/0700_part_image/dev"
SOURCE_MOD = ROOT / "upstream/release/v0.3-sd-boot/sd_card_files/mods/ShutterSound.mod"
TARGET_MOD = ROOT / "output/v0.4.0-fw203-final/sd_card_files/mods/ShutterSound.mod"
CO = 68
QUERIES = [
    "_ZN3MWF6ObjPin4SendEjPNS_6ObjMsgE",
    "_ZNK3MWF6ObjMsg13GetCategoryIdEv",
    "_ZNK3MWF6ObjMsg12GetMessageIdEv",
    "_ZN3MWF6ObjMsgC1Ejj",
    "_ZN3MWF6ObjMsgD1Ev",
    "_ZN3MWF6ObjMsg8AddParamEjRKNS_5ParamE",
    "_ZN3MWF17ParamStd_TemplateIjLNS_5Param4TypeE8EEC1Ej",
    "_ZN3MWF17ParamStd_TemplateIjLNS_5Param4TypeE8EED1Ev",
    "_ZN3MWF5ObjIf17IssueCommandAsyncEPvPNS_6ObjMsgE",
    "_ZN3MWF5ObjIf11GetInstanceEPKciPPv",
]
EVENT = "_ZN12EventManager4pushEP5Eventb"


def arm_immediate(word):
    value, rotate = word & 255, ((word >> 8) & 15) * 2
    return ((value >> rotate) | (value << (32 - rotate))) & 0xFFFFFFFF if rotate else value


def plt_target(lib, address):
    raw = lib.read_va(address, 12)
    if raw is None:
        return None
    first, second, third = struct.unpack("<III", raw)
    if first & 0x0FFFF000 != 0x028FC000 or second & 0x0FFFF000 != 0x028CC000 or third & 0x0FFFF000 != 0x05BCF000:
        return None
    got = address + 8 + arm_immediate(first) + arm_immediate(second) + (third & 4095)
    return got


def relocation_inventory(path):
    result = []
    with path.open("rb") as handle:
        elf = ELFFile(handle)
        for section in elf.iter_sections():
            if section["sh_type"] not in ("SHT_REL", "SHT_RELA"):
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                result.append({"section": section.name, "rva": rel["r_offset"], "type": rel["r_info_type"],
                               "symbol": table.get_symbol(rel["r_info_sym"]).name})
    return result


def main():
    source, target = SOURCE_MOD.read_bytes(), TARGET_MOD.read_bytes()
    result = {"issue": "SS-001", "mode": "read-only-offline", "camera_touched": False,
              "module_identity": {"source_sha256": hashlib.sha256(source).hexdigest(),
                                  "published_sha256": hashlib.sha256(target).hexdigest(),
                                  "source_bytes": len(source), "published_bytes": len(target), "code_offset": CO},
              "firmwares": {}}
    assert result["module_identity"]["published_sha256"] == "c45174b9f1d79602f6c7d8d40cb785919ee00033259ff53e5c166dd5db2b49a8"
    libraries = {}
    for version in ("200", "203"):
        root = ROOT / ("firmware" + version) / REL
        libs = {"libObj.so": Library(root / "nflasha15_unpacked/lib/libObj.so"),
                "libMWF.so": Library(root / "nflasha15_unpacked/lib/libMWF.so"),
                "libosal_uipc.so": Library(root / "nflasha15_unpacked/lib/libosal_uipc.so"),
                "libdl-2.11.2.so": Library(root / "nflasha7_unpacked/lib/libdl-2.11.2.so"),
                "im.elf": Library(root / "nflasha15_unpacked/bin/im.elf")}
        libraries[version] = libs
        entries = {name: {"path": str(lib.path.relative_to(ROOT)), "sha256": lib.sha256, "bytes": len(lib.data)}
                   for name, lib in libs.items()}
        objrel = relocation_inventory(libs["libObj.so"].path)
        entries["libObj.so"]["selected_relocations"] = [r for r in objrel if r["symbol"] in QUERIES + [EVENT]
                                                       or r["rva"] in (0x13D04C0, 0x13D42BC, 0x13CAA74)]
        with libs["libObj.so"].path.open("rb") as handle:
            elf = ELFFile(handle)
            plt = elf.get_section_by_name(".plt")
            entries["libObj.so"]["plt"] = {"start": plt["sh_addr"], "end": plt["sh_addr"] + plt["sh_size"]}
        entries["libObj.so"]["event_push_definition"] = libs["libObj.so"].by_name[EVENT]
        entries["libMWF.so"]["selected_definitions"] = {q: libs["libMWF.so"].by_name.get(q) for q in QUERIES}
        entries["libosal_uipc.so"]["selected_definitions"] = libs["libosal_uipc.so"].by_name["osal_wai_sem_tmo"]
        entries["libdl-2.11.2.so"]["selected_definitions"] = {
            name: libs["libdl-2.11.2.so"].by_name[name] for name in ("dlopen", "dlsym")}
        imrel = relocation_inventory(libs["im.elf"].path)
        sem = [r for r in imrel if r["symbol"] == "osal_wai_sem_tmo" and r["section"] == ".rel.plt"]
        assert len(sem) == 1
        with libs["im.elf"].path.open("rb") as handle:
            plt = ELFFile(handle).get_section_by_name(".plt")
            hits = [address for address in range(plt["sh_addr"], plt["sh_addr"] + plt["sh_size"] - 11, 4)
                    if plt_target(libs["im.elf"], address) == sem[0]["rva"]]
        assert len(hits) == 1
        entries["im.elf"]["semaphore_import"] = {"relocation": sem[0], "arm_plt": hits[0],
                                                   "plt_bytes": libs["im.elf"].read_va(hits[0], 12).hex(),
                                                   "bytes_at_old_0x9118": libs["im.elf"].read_va(0x9118, 12).hex()}
        result["firmwares"][version] = entries

    # Independently validate the known residual literal values in the published module.
    constants = [(0x25C, "negative_libobj_anchor_rva", 0xFF9E358F),
                 (0x40C, "event_push_got_rva", 0x13D04C0),
                 (0x410, "libobj_plt_start", 0x1076B4),
                 (0x414, "libobj_plt_end", 0x10F50C),
                 (0x418, "event_push_fallback_rva", 0x89A0BD)]
    result["residual_constants"] = []
    for offset, name, expected in constants:
        old = struct.unpack_from("<I", source, CO + offset)[0]
        current = struct.unpack_from("<I", target, CO + offset)[0]
        assert old == current == expected, (offset, old, current)
        result["residual_constants"].append({"code_offset": offset, "file_offset": CO + offset,
                                             "name": name, "source": old, "published": current})
    old_anchor = struct.unpack_from("<I", source, CO + 0x258)[0]
    new_anchor = struct.unpack_from("<I", target, CO + 0x258)[0]
    negative = struct.unpack_from("<I", target, CO + 0x25C)[0]
    assert old_anchor == 0x0631CA71 and new_anchor == 0x06317025
    expected_negative = (-libraries["203"]["libObj.so"].by_name["_ZN2ux6wgtsys12WidgetSystem15sys_getInstanceEv"][0]["value"]) & 0xFFFFFFFF
    result["anchor_result"] = {"source_anchor": old_anchor, "published_anchor": new_anchor,
                               "retained_negative": negative, "expected_new_negative": expected_negative,
                               "source_reference_base": (old_anchor + negative) & 0xFFFFFFFF,
                               "published_recovered_base": (new_anchor + negative) & 0xFFFFFFFF,
                               "expected_reference_base": 0x05D00000,
                               "error": -0x5A4C,
                               "current_event_cell_effective_rva": 0x13D04C0 - 0x5A4C}

    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    fallback = next(md.disasm(target[CO + 0x18CC:CO + 0x18CC + 4], CO + 0x18CC))
    assert fallback.mnemonic == "movw" and fallback.op_str == "r4, #0x9118"
    result["semaphore_fallback"] = {"code_offset": 0x18CC, "file_offset": CO + 0x18CC,
                                    "instruction": fallback.mnemonic + " " + fallback.op_str,
                                    "condition": "state+0x9c is zero; otherwise MOVNE r4,r2 selects stored pointer",
                                    "tail_call_file_offset": 0x193C, "old_arm_plt": 0x9118,
                                    "new_arm_plt": result["firmwares"]["203"]["im.elf"]["semaphore_import"]["arm_plt"]}

    # These are separate hard-coded libObj slots/bounds in audio initialization,
    # not the name-resolved libMWF entry points compared below. Endpoints are
    # exclusive (the intended slot+4), not imports of the next named function.
    audio_slots = [
        (0x11C8, 0x13D0264, 0x13D405C, QUERIES[0], 0),
        (0x11CC, 0x13D0E08, 0x13D4C10, "osal_wai_sem_tmo", 4),
        (0x1E1C, 0x13D0268, 0x13D4060, QUERIES[0], 4),
        (0x1E20, 0x13D0E08, 0x13D4C10, "osal_wai_sem_tmo", 4),
        (0x1E24, 0x13D08D4, 0x13D46D4, "dlsym", 0),
        (0x1E28, 0x13D08D8, 0x13D46D8, "dlsym", 4),
        (0x1E38, 0x13D0264, 0x13D405C, QUERIES[0], 0),
        (0x1E3C, 0x13D0E04, 0x13D4C0C, "osal_wai_sem_tmo", 0),
    ]
    result["audio_residual_got_bounds"] = []
    for code_offset, old, new, name, addend in audio_slots:
        for version, expected in (("200", old), ("203", new)):
            records = relocation_inventory(libraries[version]["libObj.so"].path)
            slots = [r for r in records if r["section"] == ".rel.plt" and r["symbol"] == name]
            assert len(slots) == 1 and slots[0]["rva"] + addend == expected, (version, name, slots)
        assert struct.unpack_from("<I", source, CO + code_offset)[0] == old
        assert struct.unpack_from("<I", target, CO + code_offset)[0] == old
        result["audio_residual_got_bounds"].append({
            "code_offset": code_offset, "file_offset": CO + code_offset,
            "old": old, "new": new, "symbol": name, "exclusive_end_addend": addend,
            "before": struct.pack("<I", old).hex(), "after": struct.pack("<I", new).hex(),
        })

    result["libdl_dlsym_literal"] = {
        "source_rva": libraries["200"]["libdl-2.11.2.so"].by_name["dlsym"][0]["value"],
        "target_rva": libraries["203"]["libdl-2.11.2.so"].by_name["dlsym"][0]["value"],
    }
    assert result["libdl_dlsym_literal"] == {"source_rva": 0xC49, "target_rva": 0xC49}

    # Public MWF constructor/parameter interface comparison up to each normal
    # return; embedded PIC literal pools and exception landing pads are excluded.
    spans = {QUERIES[1]: 36, QUERIES[2]: 36, QUERIES[3]: 44, QUERIES[4]: 14,
             QUERIES[5]: 40, QUERIES[6]: 38, QUERIES[7]: 14}
    result["mwf_interface_comparisons"] = []
    for name, span in spans.items():
        old_lib, new_lib = libraries["200"]["libMWF.so"], libraries["203"]["libMWF.so"]
        old_sym, new_sym = old_lib.by_name[name][0], new_lib.by_name[name][0]
        a = old_lib.read_va(old_sym["value"] & ~1, span)
        b = new_lib.read_va(new_sym["value"] & ~1, span)
        left = list(md.disasm(a, old_sym["value"] & ~1))
        right = list(md.disasm(b, new_sym["value"] & ~1))
        assert len(left) == len(right)
        moved_calls = []
        for aa, bb in zip(left, right):
            assert aa.mnemonic == bb.mnemonic and aa.size == bb.size
            if aa.bytes == bb.bytes:
                continue
            assert aa.mnemonic in ("bl", "blx") and aa.operands[0].imm == bb.operands[0].imm, (name, aa.op_str, bb.op_str)
            moved_calls.append({"offset": aa.address - (old_sym["value"] & ~1), "same_plt_target": aa.operands[0].imm})
        result["mwf_interface_comparisons"].append({"name": name, "source_rva": old_sym["value"],
                                                   "target_rva": new_sym["value"], "normal_path_bytes": span,
                                                   "same_register_memory_instructions": True, "moved_direct_calls": moved_calls})
    # The actual semaphore function keeps its value and size, unlike its im.elf PLT.
    a = libraries["200"]["libosal_uipc.so"]
    b = libraries["203"]["libosal_uipc.so"]
    sa, sb = a.by_name["osal_wai_sem_tmo"][0], b.by_name["osal_wai_sem_tmo"][0]
    result["osal_interface"] = {"same_rva": sa["value"] == sb["value"], "same_size": sa["size"] == sb["size"],
                                "complete_body_byte_identical": a.read_va(sa["value"] & ~1, sa["size"]) == b.read_va(sb["value"] & ~1, sb["size"])}
    out = ROOT / "evidence/ss001-address-audit.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out), "published_sha256": result["module_identity"]["published_sha256"],
                      "retained_old_constants": len(constants), "base_error": result["anchor_result"]["error"],
                      "semaphore_fallback": result["semaphore_fallback"],
                      "mwf_interfaces_compared": len(result["mwf_interface_comparisons"]), "osal_interface": result["osal_interface"]}, indent=2))


if __name__ == "__main__":
    main()
