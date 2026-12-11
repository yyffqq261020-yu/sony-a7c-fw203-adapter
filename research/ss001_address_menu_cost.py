"""Reproducible offline call-site/cost inventory; does not execute camera APIs."""
from pathlib import Path
import hashlib
import json
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = Path(__file__).resolve().parent.parent
FINAL = ROOT / "output/v0.4.0-fw203-final"
ORIGINAL = ROOT / "upstream/release/v0.3-sd-boot"
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)


def instructions(blob, lo, hi):
    return [{"file_offset": hex(i.address), "bytes": i.bytes.hex(),
             "instruction": i.mnemonic + " " + i.op_str}
            for i in md.disasm(blob[lo:hi], lo)]


def main():
    core = (FINAL / "payloads/boot_shell/core.bin").read_bytes()
    menu = (FINAL / "sd_card_files/mods/MenuTouchFull.mod").read_bytes()
    original_menu = (ORIGINAL / "sd_card_files/mods/MenuTouchFull.mod").read_bytes()
    assert hashlib.sha256(core).hexdigest() == "049109962d9924f5d03a47ec1dabaa1f97c4fcdf6ff5f4f710e6bba9114fd312"
    inventory = []
    for path in sorted((FINAL / "sd_card_files/mods").glob("*.mod")):
        data = path.read_bytes()
        header = struct.unpack_from("<III32s6I", data)
        offset = 68 + 40 * header[-1] + header[4]
        magic, libs, refs = struct.unpack_from("<IHH", data, offset)
        assert magic == 0x31434C52
        trailer_bytes = 12 + 32 * libs + 4 * refs
        assert len(data) == offset + trailer_bytes and refs <= 64
        inventory.append({"name": path.name, "sha256": hashlib.sha256(data).hexdigest(),
                          "code_bytes": header[4], "hook_records": header[-1],
                          "rlc_libraries": libs, "rlc_words": refs,
                          "parse_metadata_bytes": 68 + 40 * header[-1] + trailer_bytes,
                          "minimum_parse_read_calls": 1 + header[-1] + 4})
    assert sum(i["parse_metadata_bytes"] for i in inventory) == 1416
    assert sum(i["minimum_parse_read_calls"] for i in inventory) == 24
    assert sum(i["rlc_words"] for i in inventory) == 178

    # This native refresh sequence really is in v0.4.0: no source-version guess.
    assert menu[0x94:0xB8] == original_menu[0x94:0xB8]
    anchor = struct.unpack_from("<I", menu, 0xB8)[0]
    assert anchor == 0x15DE68E0
    prefix = instructions(menu, 0x94, 0xB8)
    calls = [i for i in prefix if i["instruction"] in ("blx r3", "bx r3")]
    assert len(calls) == 3
    native_targets = {"binding": anchor + 0x2D, "tabs": anchor + 0x971,
                      "rows": anchor + 0x719}
    assert native_targets == {"binding": 0x15DE690D, "tabs": 0x15DE7251, "rows": 0x15DE6FF9}
    assert struct.unpack_from("<I", menu, 0x1138)[0] == native_targets["binding"]
    assert struct.unpack_from("<I", menu, 0x113C)[0] == native_targets["rows"]

    funcs = {"refresh_rows": (0xAAE, 0xD74), "menu_switch_view": (0xD74, 0xE66),
             "maps_bases": (0xF00, 0x10C2), "reloc_apply": (0x1218, 0x1384),
             "parse_mod": (0x1384, 0x1600), "core_before_enter": (0x277C, 0x2AB0),
             "process_reload": (0x2AB0, 0x2D88), "core_before_set_root": (0x2D88, 0x3210),
             "core_after_refresh": (0x3210, 0x3290)}
    excerpts = {name: instructions(core, *bounds) for name, bounds in funcs.items()}
    (ROOT / "evidence/ss001-menu-cost-disassembly.json").write_text(
        json.dumps(excerpts, indent=2) + "\n", encoding="utf-8")
    result = {"mode": "static; no hardware timing or API emulation", "camera_touched": False,
              "core_sha256": hashlib.sha256(core).hexdigest(), "core_code_offset": 20,
              "modules": inventory,
              "root_scan_cost": {"default_modules": 4, "parse_metadata_bytes": 1416,
                  "minimum_mod_read_calls": 24, "relocation_words": 178,
                  "maps_file_opens": 4, "maps_bytes_formula": "4 * actual /proc/self/maps byte length",
                  "maps_read_calls_formula": "4 * (ceil(L/512)+1), assuming full reads before EOF",
                  "directory_io_not_included": True, "mod_code_bodies_not_read_by_parse": True},
              "refresh_rows": {"file_offset": "0xaae", "max_rows": 6,
                  "SetText_clear_unused_1": 13, "SetText_clear_unused_0": "1+2*visible_rows (nonempty)",
                  "default_four_mods_SetText_clear_unused_0": 9,
                  "per_callback_not_per_physical_touch": True},
              "menu_sync_refresh_full": {"entry_file_offset": "0x94", "same_instructions_as_original_v040": True,
                  "instructions": prefix, "native_calls_per_invocation": 3,
                  "native_targets": {k: hex(v) for k, v in native_targets.items()},
                  "direct_call_file_offsets": ["0xd40", "0xe9e", "0xf84"]},
              "menu_changed_row_selection": {"instructions": instructions(menu, 0xFF4, 0x1024),
                  "native_refresh_calls_before_enter_event": 2,
                  "native_targets": {k: hex(native_targets[k]) for k in ("binding", "rows")}},
              "core_callback_entry_files": {"before_set_root": "0x2d88", "before_enter": "0x277c",
                  "after_refresh": "0x3210"},
              "unknowns": ["Callbacks actually invoked per user action; physical touch/key differences",
                  "Process maps byte length and read latency in either firmware",
                  "Native text rasterization and event scheduling wall time",
                  "Whether ShutterSound hooks were active during the slow-menu report",
                  "Whether errors or pending reloads changed the nominal fast path"]}
    out = ROOT / "evidence/ss001-menu-cost-audit.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out), "metadata_bytes": 1416, "maps_opens_per_root_scan": 4,
                      "native_sync_refresh_calls": 3, "changed_row_refresh_calls": 2,
                      "measured_runtime_latency": False}, indent=2))


if __name__ == "__main__":
    main()
