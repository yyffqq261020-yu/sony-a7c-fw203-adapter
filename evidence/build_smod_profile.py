"""Generate the exact v0.4.0 SMOD port profile from both official Sony images.

Requires the private local firmware extracts; the resulting JSON contains only
source digests, narrow edits, and the supporting public symbol/offset facts.
This generator does not install anything or execute ARM code.
"""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_IMM
from elftools.elf.elffile import ELFFile

from analyze_smod_mapping import Library, load_smod

ROOT = Path(__file__).resolve().parent.parent
LIB_REL = Path("unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib")
SOURCE = ROOT / "firmware200" / LIB_REL
TARGET = ROOT / "firmware203" / LIB_REL
RELEASE = ROOT / "upstream/release/v0.3-sd-boot"


def fnv(data: bytes) -> int:
    value = 0x811C9DC5
    for byte in data:
        value = ((value ^ byte) * 0x01000193) & 0xFFFFFFFF
    return value


def disassemble(lib: Library, address: int, size: int):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    data = lib.read_va(address & ~1, size)
    assert data is not None
    return list(md.disasm(data, address & ~1))


def compare_prefix(old: Library, new: Library, old_address: int, new_address: int, size: int) -> dict:
    left = disassemble(old, old_address, size)
    right = disassemble(new, new_address, size)
    assert len(left) == len(right) and left, (old_address, new_address)
    changes = []
    for a, b in zip(left, right):
        assert a.address - (old_address & ~1) == b.address - (new_address & ~1)
        assert a.mnemonic == b.mnemonic and a.size == b.size
        if a.bytes == b.bytes:
            continue
        # Direct calls may point to relocated callees/PLT stubs. Memory offsets,
        # loads, stores, register operands and arithmetic must remain identical.
        assert a.mnemonic in ("bl", "blx", "b.w"), (a.mnemonic, a.op_str, b.op_str)
        assert a.operands[-1].type == b.operands[-1].type == ARM_OP_IMM
        changes.append({"offset": hex(a.address - (old_address & ~1)), "instruction": a.mnemonic,
                        "source_target": hex(a.operands[-1].imm), "target_target": hex(b.operands[-1].imm)})
    return {"kind": "instruction-prefix-comparison", "source_rva": hex(old_address),
            "target_rva": hex(new_address), "requested_bytes": size,
            "decoded_bytes": sum(a.size for a in left), "instruction_count": len(left),
            "changed_direct_branches": changes,
            "scope": "The selected prefix has the same register/memory/arithmetic instructions; direct call targets are recorded separately."}


def rtti_name(lib: Library, address_point: int) -> str:
    rtti = struct.unpack("<I", lib.read_va(address_point - 4, 4))[0]
    name = struct.unpack_from("<I", lib.read_va(rtti, 8), 4)[0]
    return lib.read_va(name, 80).split(b"\0", 1)[0].decode("ascii")


def main() -> None:
    paired = json.loads((ROOT / "evidence/smod-mapping-paired.json").read_text())
    names = ["libObj.so", "viewUnified2.so", "CautionConfig.so"]
    old = {name: Library(SOURCE / name) for name in names}
    new = {name: Library(TARGET / name) for name in names}
    mappings = {}
    proofs = []

    # Every exact exported method is paired by its full mangled name and type.
    for key, item in paired["unique_values"].items():
        match = item["mapping"]
        if match["status"] == "unique":
            mappings[key] = {"value": int(match["target_value"], 16),
                             "reason": "dynsym " + match["candidates"][0]["name"],
                             "basis": match["candidates"]}

    def put(library, source_rva, target_rva, reason, proof):
        key = library + ":" + hex(source_rva)
        mappings[key] = {"value": target_rva, "reason": reason, "basis": proof}

    # Private methods: public source constants + actual official-image prefix
    # comparison. The AspectCrop helper is absent from the donor source and is
    # independently identified by a unique 24-byte prefix and 132-byte body.
    private = [
        ("libObj.so", 0x61E7AF, 0x618D67, 34, "WidgetSystem::destroyLayer (donor FN_WS_DESTROY_LAYER)"),
        ("libObj.so", 0x61B525, 0x615AD9, 132, "Layer viewport helper (unique 24-byte native signature; matching 132-byte body)"),
        ("libObj.so", 0x632555, 0x62CB0D, 32, "Widget inherited mode (donor MT_WGT_INH_MODE)"),
        ("viewUnified2.so", 0x7E26F1, 0x7E8FC1, 28, "PAS_MenuListPopup::isOpen (donor MT_POPUP_OPEN)"),
        ("viewUnified2.so", 0x7F90F5, 0x7FF9D5, 80, "PAS_MenuListTab main_state (donor MT_MENU_MAIN_STATE)"),
        ("viewUnified2.so", 0x7E2F75, 0x7E9845, 32, "PAS_MenuListPopup item count (donor MT_POPUP_GET_COUNT)"),
        ("viewUnified2.so", 0x7E3AA1, 0x7EA371, 52, "PAS_MenuListPopup set row (donor MT_POPUP_SET_ROW)"),
        ("viewUnified2.so", 0x7E2F1B, 0x7E97EB, 64, "PAS_MenuListPopup confirm (donor MT_POPUP_CONFIRM)"),
        ("viewUnified2.so", 0x7FA4D9, 0x800DB9, 68, "PAS_MenuListTab cancel popup (donor MT_POPUP_CANCEL)"),
        ("viewUnified2.so", 0x7FA02D, 0x80090D, 80, "PAS_MenuListTab binding (donor MT_MENU_BINDING)"),
        ("viewUnified2.so", 0x7FA719, 0x800FF9, 96, "PAS_MenuListTab refresh rows (donor MT_MENU_REFRESH)"),
        ("libObj.so", 0x61DA95, 0x61804D, 20, "Mouse release hook continuation +12|1"),
        ("libObj.so", 0x61DBA1, 0x618159, 20, "Mouse press hook continuation +12|1"),
    ]
    for library, source_rva, target_rva, size, reason in private:
        proof = compare_prefix(old[library], new[library], source_rva, target_rva, size)
        if source_rva == 0x61B525:
            signature = old[library].read_va(source_rva & ~1, 24)
            hits = []
            start = 0
            while True:
                start = new[library].data.find(signature, start)
                if start < 0:
                    break
                hits.append(start)
                start += 1
            assert hits == [0x615AD8]
            proof["unique_native_prefix_file_offsets"] = [hex(hit) for hit in hits]
        put(library, source_rva, target_rva, reason, proof)
        proofs.append(proof)

    # Vtable address points are not exported in these viewUnified2 builds.
    # Compare each exact RTTI class name in both images instead.
    for source_rva, target_rva, name in [(0xB132C0, 0xB15570, "15ViewSettingMenu"),
                                       (0xB70E50, 0xB72540, "15PAS_MenuListTab")]:
        assert rtti_name(old["viewUnified2.so"], source_rva) == name
        assert rtti_name(new["viewUnified2.so"], target_rva) == name
        proof = {"kind": "vtable-rtti-name", "source_rva": hex(source_rva),
                 "target_rva": hex(target_rva), "exact_class_name": name}
        put("viewUnified2.so", source_rva, target_rva, "vtable RTTI " + name, proof)
        proofs.append(proof)

    # _Znwj is imported: prove each mixed Thumb/ARM veneer reaches its actual
    # _Znwj JUMP_SLOT rather than matching an arbitrary PLT-sized byte sequence.
    plt_proof = {"kind": "thumb-arm-plt-to-relocation", "symbol": "_Znwj", "images": []}
    for library, offset in [(old["libObj.so"], 0x1084D0), (new["libObj.so"], 0x108C40)]:
        assert library.read_va(offset, 4) == b"\x78\x47\xc0\x46"
        md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
        md.detail = True
        instructions = list(md.disasm(library.read_va(offset + 4, 12), offset + 4))
        assert [ins.mnemonic for ins in instructions] == ["add", "add", "ldr"]
        got = instructions[0].address + 8 + instructions[0].operands[2].imm
        got += instructions[1].operands[2].imm + instructions[2].operands[1].mem.disp
        with library.path.open("rb") as handle:
            elf = ELFFile(handle)
            section = elf.get_section_by_name(".rel.plt")
            dynsym = elf.get_section(section["sh_link"])
            candidates = [rel for rel in section.iter_relocations() if rel["r_offset"] == got]
            assert len(candidates) == 1
            assert dynsym.get_symbol(candidates[0]["r_info_sym"]).name == "_Znwj"
        plt_proof["images"].append({"library_sha256": library.sha256, "thumb_rva": hex(offset | 1),
                                     "got_rva": hex(got), "relocation_symbol": "_Znwj"})
    put("libObj.so", 0x1084D1, 0x108C41, "Thumb/ARM PLT veneer resolves _Znwj", plt_proof)
    proofs.append(plt_proof)

    # These words are compiler-combined anchors. Each retained immediate is
    # checked against multiple exact native symbol pairs (or verified methods).
    anchors = [
        ("libObj.so", 0x435000, 0x163278,
         [(0xF31, "_ZN9GEN_Panel14setColorDirectERKN6stella6CColorE"),
          (0xEFB, "_ZN9GEN_Panel18setEdgeColorDirectERKN6stella6CColorE")]),
        ("libObj.so", 0x619000, 0x6135B4,
         [(0x19D, "_ZN2ux6wgtsys6Widget11setLocalPosERKNS_4core7Vector2E"),
          (0x1F1, "_ZN2ux6wgtsys6Widget13setLocalScaleERKNS_4core7Vector2E"),
          (0x1D5, "_ZN2ux6wgtsys6Widget14setFilterColorERKN6stella6CColorE")]),
        ("libObj.so", 0x1488000, 0x148C370,
         [(0xFDC, "pViewManager"), (0xEA0, "g_pEvtMgr")]),
    ]
    for library, source_rva, target_rva, pairs in anchors:
        checks = []
        for displacement, name in pairs:
            assert any(sym["value"] == source_rva + displacement for sym in old[library].by_name[name])
            assert any(sym["value"] == target_rva + displacement for sym in new[library].by_name[name])
            checks.append({"immediate_retained": hex(displacement), "symbol": name,
                           "source_effective_rva": hex(source_rva + displacement),
                           "target_effective_rva": hex(target_rva + displacement)})
        proof = {"kind": "compiler-anchor-plus-retained-immediates", "source_anchor_rva": hex(source_rva),
                 "target_anchor_rva": hex(target_rva), "symbol_checks": checks}
        put(library, source_rva, target_rva, "compiler anchor: " + ", ".join(name for _, name in pairs), proof)
        proofs.append(proof)

    # The menu helper combines hidden binding and refresh-tabs routines.
    compare_prefix(old["viewUnified2.so"], new["viewUnified2.so"], 0x7FA971, 0x801251, 48)
    proof = {"kind": "compiler-anchor-plus-verified-private-methods", "source_anchor_rva": "0x7fa000",
             "target_anchor_rva": "0x8008e0", "pairs": [
                 {"immediate_retained": "0x2d", "source_rva": "0x7fa02d", "target_rva": "0x80090d"},
                 {"immediate_retained": "0x971", "source_rva": "0x7fa971", "target_rva": "0x801251"}]}
    put("viewUnified2.so", 0x7FA000, 0x8008E0, "menu binding/refresh-tabs compiler anchor", proof)
    proofs.append(proof)

    assert set(mappings) == set(paired["unique_values"]), (set(paired["unique_values"]) - set(mappings))

    profile = {"schema": 1, "id": "smod-v040-fw203", "source_firmware": "39119_05.2021111501",
               "target_firmware": "39119_08.2026013101", "source_release": "v0.4.0",
               "files": [], "unknowns": [],
               "runtime_unknowns": ["Not tested on a physical ILCE-7C; JPEG crop, EVF/LCD overlay, audio, and LUT acceptance remain hardware checks."],
               "evidence": {"paired_libraries": paired["source_libraries"],
                            "target_libraries": paired["target_libraries"],
                            "mapping_file": "evidence/smod-mapping-paired.json",
                            "proof_file": "evidence/smod-port-proofs.json"}}

    hook_rvas = {"AspectCrop.mod": [(0x3F149C, 0x11E404)],
                 "LookPicker.mod": [(0x89A0BC, 0x8A1894)],
                 "MenuTouchFull.mod": [(0x61DA88, 0x618040), (0x61DB94, 0x61814C)],
                 "ShutterSound.mod": []}
    for name, mod in paired["mods"].items():
        source_path = RELEASE / "sd_card_files/mods" / name
        source_data = source_path.read_bytes()
        assert hashlib.sha256(source_data).hexdigest() == mod["sha256"]
        data = bytearray(source_data)
        edits = []

        def edit(offset, replacement, reason):
            before = bytes(data[offset:offset + len(replacement)])
            if before == replacement:
                return
            assert before == source_data[offset:offset + len(replacement)]
            edits.append({"offset": offset, "before": before.hex(), "after": replacement.hex(), "reason": reason})
            data[offset:offset + len(replacement)] = replacement

        for word in mod["words"]:
            key = word["library"] + ":" + word["library_offset"]
            mapping = mappings[key]
            new_literal = int(word["library_base"], 16) + mapping["value"]
            edit(int(word["file_offset"], 16), struct.pack("<I", new_literal), mapping["reason"])

        for index, (source_rva, target_rva) in enumerate(hook_rvas[name]):
            hook = mod["hooks"][index]
            assert int(hook["address"], 16) == 0x05D00000 + source_rva
            assert source_rva % 4 == target_rva % 4  # jump template/fixup alignment stays valid
            expected = bytes.fromhex(hook["original"])
            assert old["libObj.so"].read_va(source_rva, len(expected)) == expected
            assert new["libObj.so"].read_va(target_rva, len(expected)) == expected
            edit(68 + 40 * index, struct.pack("<I", 0x05D00000 + target_rva), "hook target: identical displaced original instructions in both official images")
            proofs.append({"kind": "exact-hook-prologue", "mod": name, "source_rva": hex(source_rva),
                           "target_rva": hex(target_rva), "bytes": expected.hex()})

        if name == "AspectCrop.mod":
            source_literal = old["libObj.so"].read_va(0x3F150C, 4)
            target_literal = new["libObj.so"].read_va(0x11E474, 4)
            displaced_literal = source_data[mod["code_offset"] + 0x5814:mod["code_offset"] + 0x5818]
            assert source_literal == target_literal == displaced_literal == bytes.fromhex("5e030701")
            proofs.append({"kind": "hook-pc-relative-load-replay", "mod": name,
                           "source_literal_rva": "0x3f150c", "target_literal_rva": "0x11e474",
                           "trampoline_code_offset": "0x5814", "unchanged_bytes": "5e030701"})

        code_offset = mod["code_offset"]
        code_size = struct.unpack_from("<I", data, 44)[0]
        edit(48, struct.pack("<I", fnv(data[code_offset:code_offset + code_size])), "SMOD v2 FNV-1a over modified code")
        # RLC1 library descriptors/offsets remain byte-identical; their checksum
        # therefore remains valid and no file bytes or layout are inserted.
        assert len(data) == len(source_data)
        assert source_data[code_offset + code_size:] == data[code_offset + code_size:]
        profile["files"].append({"path": "sd_card_files/mods/" + name,
                                  "bytes": len(data), "sha256_before": hashlib.sha256(source_data).hexdigest(),
                                  "sha256_after": hashlib.sha256(data).hexdigest(),
                                  "edits": sorted(edits, key=lambda item: item["offset"])})

    (ROOT / "profiles").mkdir(exist_ok=True)
    out = ROOT / "profiles/smod-v040-fw203.json"
    out.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "evidence/smod-port-proofs.json").write_text(json.dumps({"mappings": mappings, "proofs": proofs}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"profile": str(out), "files": [{"path": f["path"], "edits": len(f["edits"]),
                                                             "sha256_after": f["sha256_after"]} for f in profile["files"]],
                      "static_unknowns": profile["unknowns"], "runtime_unknowns": profile["runtime_unknowns"]}, indent=2))


if __name__ == "__main__":
    main()
