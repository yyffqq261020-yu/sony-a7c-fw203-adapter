"""Independently apply and validate the generated SMOD-only profile in memory."""
from pathlib import Path
import hashlib
import json
import struct

from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "upstream/release/v0.3-sd-boot"
TARGET = ROOT / "firmware203/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib"


def fnv(data):
    value = 2166136261
    for byte in data:
        value ^= byte
        value = value * 16777619 & 0xFFFFFFFF
    return value


def mapped_bytes(name, rva, size):
    with (TARGET / name).open("rb") as handle:
        elf = ELFFile(handle)
        for segment in elf.iter_segments():
            if segment["p_type"] == "PT_LOAD" and segment["p_vaddr"] <= rva and rva + size <= segment["p_vaddr"] + segment["p_filesz"]:
                handle.seek(segment["p_offset"] + rva - segment["p_vaddr"])
                return handle.read(size)
    raise AssertionError((name, hex(rva), size))


def main():
    profile = json.loads((ROOT / "profiles/smod-v040-fw203.json").read_text(encoding="utf-8"))
    report = {"mode": "offline-only", "files": [], "hardware_tested": False}
    for item in profile["files"]:
        original = (RELEASE / item["path"]).read_bytes()
        assert hashlib.sha256(original).hexdigest() == item["sha256_before"]
        patched = bytearray(original)
        previous_end = 0
        for edit in item["edits"]:
            offset = edit["offset"]
            before, after = bytes.fromhex(edit["before"]), bytes.fromhex(edit["after"])
            assert offset >= previous_end and before and len(before) == len(after)
            assert patched[offset:offset + len(before)] == before
            patched[offset:offset + len(before)] = after
            previous_end = offset + len(before)
        assert len(patched) == len(original) == item["bytes"]
        assert hashlib.sha256(patched).hexdigest() == item["sha256_after"]
        hdr = struct.unpack_from("<III32s6I", patched)
        assert hdr[0] == 0x444F4D53 and hdr[1] == 2 and hdr[2] & 4
        code_offset, code_size = 68 + hdr[-1] * 40, hdr[4]
        code = patched[code_offset:code_offset + code_size]
        assert fnv(code) == hdr[5]
        reloc = code_offset + code_size
        magic, nlib, nwords = struct.unpack_from("<IHH", patched, reloc)
        assert magic == 0x31434C52 and 0 < nlib <= 8 and nwords <= 1024
        trailer_size = 8 + nlib * 32 + nwords * 4
        assert reloc + trailer_size + 4 == len(patched)
        assert fnv(patched[reloc:reloc + trailer_size]) == struct.unpack_from("<I", patched, reloc + trailer_size)[0]
        assert patched[reloc:] == original[reloc:]
        libs = [struct.unpack_from("<II24s", patched, reloc + 8 + i * 32) for i in range(nlib)]
        for i in range(nwords):
            word = struct.unpack_from("<I", patched, reloc + 8 + nlib * 32 + i * 4)[0]
            index, offset = word >> 24, word & 0xFFFFFF
            assert index < nlib and offset % 4 == 0 and offset + 4 <= code_size
            value = struct.unpack_from("<I", code, offset)[0]
            base, limit, raw_name = libs[index]
            assert base <= value < limit
        for i in range(hdr[-1]):
            address, size, fixup, expected, template = struct.unpack_from("<IBB2x16s16s", patched, 68 + 40 * i)
            candidates = [(lo, name.rstrip(b"\0").decode()) for lo, hi, name in libs if lo <= address < hi]
            assert len(candidates) == 1
            base, name = candidates[0]
            assert mapped_bytes(name, address - base, size) == expected[:size]
            assert size == 12 and address % 4 == 0 and fixup == 8
            assert template[:8] == bytes.fromhex("dff804f000bf00bf")
        # Header labels, flags, lifecycle offsets, BSS sizes and hook templates
        # are preserved. All code edits are four-byte literal addresses/FNVs.
        assert original[:44] == patched[:44]
        assert original[52:68] == patched[52:68]
        for i in range(hdr[-1]):
            assert original[72 + 40 * i:108 + 40 * i] == patched[72 + 40 * i:108 + 40 * i]
        report["files"].append({"path": item["path"], "sha256": item["sha256_after"],
                                "edits": len(item["edits"]), "changed_bytes": sum(a != b for a, b in zip(original, patched)),
                                "hook_original_bytes_match_official_fw203": True,
                                "code_fnv": True, "rlc1_fnv": True, "rlc1_words": nwords,
                                "layout_unchanged": True, "source_unmodified": hashlib.sha256((RELEASE / item["path"]).read_bytes()).hexdigest() == item["sha256_before"]})
    path = ROOT / "evidence/smod-profile-validation.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
