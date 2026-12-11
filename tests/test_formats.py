"""Real release regression checks and malformed-container rejection tests."""

from __future__ import annotations

import hashlib
from pathlib import Path
import struct
import sys
import unittest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
import smod


RELEASE = PROJECT / "upstream/release/v0.3-sd-boot"
MOD = "sd_card_files/mods/AspectCrop.mod"
CORE = "payloads/boot_shell/core.bin"
REQ = "payloads/boot_shell/mlv2.req"
LUT = "sd_card_files/ZVC/a7c_extra_11.bin"


def put(data: bytes, offset: int, value: int, fmt: str = "<I") -> bytes:
    result = bytearray(data)
    struct.pack_into(fmt, result, offset, value)
    return bytes(result)


def toggle(data: bytes, offset: int) -> bytes:
    result = bytearray(data)
    result[offset] ^= 1
    return bytes(result)


def submenu_fixture() -> bytes:
    """An independently encoded SMOD with a one-item SMNU trailer."""
    code = bytes.fromhex("704700bf")  # Thumb return + NOP, entry offset 1.
    header = struct.pack("<III32s6I", 0x444F4D53, 2, 32, b"Submenu Test",
                         len(code), smod.fnv1a_32(code), 8, 1, 1, 0)
    options = b"Off".ljust(18, b"\0") + b"On".ljust(18, b"\0") + bytes(4 * 18)
    trailer = (struct.pack("<IBBHI", 0x554E4D53, 1, 4, 0, 1)
               + struct.pack("<BB2x24s", 2, 0, b"Mode") + options)
    return header + code + trailer + struct.pack("<I", smod.fnv1a_32(trailer))


@unittest.skipUnless(RELEASE.is_dir(), "Prepare local release inputs first")
class FormatsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        manifest = RELEASE / "MANIFEST.sha256"
        if not manifest.is_file():
            raise RuntimeError("Clone the upstream v0.4.0 release into upstream/ before running real-payload tests")
        cls.manifest = [line.split(None, 1) for line in manifest.read_text().splitlines() if line.strip()]
        cls.data = {path: (RELEASE / path).read_bytes() for _, path in cls.manifest}
        cls.info = {path: smod.validate_payload(path, data) for path, data in cls.data.items()}

    def assert_rejected(self, path: str, data: bytes, message: str | None = None) -> None:
        if message:
            with self.assertRaisesRegex(smod.PayloadError, message):
                smod.validate_payload(path, data)
        else:
            with self.assertRaises(smod.PayloadError):
                smod.validate_payload(path, data)

    def assert_unrepairable(self, path: str, data: bytes) -> None:
        with self.assertRaises(smod.PayloadError):
            smod.repair_checksums(path, data)

    def test_all_eleven_real_payloads_match_manifest(self) -> None:
        self.assertEqual(len(self.manifest), 11)
        self.assertEqual(sum(i["validation"] == "identity-only" for i in self.info.values()), 4)
        for expected, path in self.manifest:
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256(self.data[path]).hexdigest(), expected)
                self.assertEqual(self.info[path]["size"], len(self.data[path]))
                self.assertEqual(self.info[path]["sha256"], expected)
                self.assertIs(self.info[path]["execution_validated"], False)

    def test_fnv1a_published_vectors(self) -> None:
        for data, expected in [(b"", 0x811C9DC5), (b"hello", 0x4F9F2CAB),
                               (b"foobar", 0xBF9CF968)]:
            self.assertEqual(smod.fnv1a_32(data), expected)

    def test_checksum_repair_is_idempotent_for_all_real_files(self) -> None:
        for path, data in self.data.items():
            with self.subTest(path=path):
                self.assertEqual(smod.repair_checksums(path, data), data)

    def test_recognized_containers_reject_truncation_and_extra_bytes(self) -> None:
        for path, info in self.info.items():
            if info["validation"] == "identity-only":
                continue
            data = self.data[path]
            for length in sorted({0, 1, 3, 19, len(data) // 2, len(data) - 1}):
                with self.subTest(path=path, length=length):
                    self.assert_rejected(path, data[:length])
                    self.assert_unrepairable(path, data[:length])
            self.assert_rejected(path, data + b"\0")
            self.assert_unrepairable(path, data + b"\0")

    def test_bad_fnv_fields_are_rejected_then_repaired(self) -> None:
        for path, info in self.info.items():
            if not info["format"].startswith(("SMOD-", "MLCR-", "ML2Q-")):
                continue
            for checksum in info["checksums"]:
                with self.subTest(path=path, checksum=checksum["offset"]):
                    broken = toggle(self.data[path], checksum["offset"])
                    self.assert_rejected(path, broken, "FNV")
                    self.assertEqual(smod.repair_checksums(path, broken), self.data[path])

    def test_code_patch_repair_changes_only_intended_hash(self) -> None:
        for path in [MOD, CORE, REQ]:
            data, info = self.data[path], self.info[path]
            code_byte = info["code_offset"] + 6  # Neither shim slot nor a declared RLC literal.
            changed = toggle(data, code_byte)
            self.assert_rejected(path, changed, "FNV")
            repaired = smod.repair_checksums(path, changed)
            smod.validate_payload(path, repaired)
            permitted = {code_byte} | set(range(info["checksums"][0]["offset"],
                                               info["checksums"][0]["offset"] + 4))
            self.assertTrue(all(a == b or index in permitted
                                for index, (a, b) in enumerate(zip(data, repaired))))
            end = info["code_offset"] + info["code_size"]
            self.assertEqual(data[end:], repaired[end:])

    def test_header_rejects_unsupported_version_flags_sizes_and_entries(self) -> None:
        for offset, value in [(0, 0), (4, 1), (8, 1), (8, 16 | 32),
                              (44, 0), (44, 3), (52, 1024 * 1024),
                              (56, 2), (60, self.info[MOD]["code_size"] | 1), (64, 9)]:
            with self.subTest(offset=offset, value=value):
                bad = put(self.data[MOD], offset, value)
                self.assert_unrepairable(MOD, bad)

    def test_utf8_display_names_and_strict_ascii_library_names(self) -> None:
        shutter = self.info["sd_card_files/mods/ShutterSound.mod"]
        self.assertEqual(shutter["name"], "快门音效")
        data = bytearray(self.data[MOD])
        data[12] = 0xFF
        self.assert_unrepairable(MOD, bytes(data))
        data = bytearray(self.data[MOD])
        data[12:44] = b"A\0B".ljust(32, b"\0")
        self.assert_unrepairable(MOD, bytes(data))
        data = bytearray(self.data[MOD])
        lib = self.info[MOD]["rlc"]["libraries"][0]
        data[lib["offset"] + 8] = 0xFF
        self.assert_unrepairable(MOD, bytes(data))

    def test_illegal_hook_fields_and_overlaps_are_rejected(self) -> None:
        data, hook = self.data[MOD], self.info[MOD]["hooks"][0]
        pos = hook["offset"]
        for bad in [put(data, pos, hook["target"] | 1),
                    put(data, pos, 0), put(data, pos + 4, 17, "<B"),
                    put(data, pos + 5, 14, "<B"), toggle(data, pos + 6),
                    put(data, pos + 24 + hook["fixup_offset"], 2),
                    toggle(data, pos + 8 + hook["patch_size"])]:
            self.assert_unrepairable(MOD, bad)
        menu = "sd_card_files/mods/MenuTouchFull.mod"
        info = self.info[menu]
        bad = put(self.data[menu], info["hooks"][1]["offset"], info["hooks"][0]["target"])
        self.assert_unrepairable(menu, bad)

    def test_rlc_rejects_invalid_counts_ranges_names_and_magic(self) -> None:
        data, rlc = self.data[MOD], self.info[MOD]["rlc"]
        first, second = rlc["libraries"]
        invalid = [put(data, rlc["offset"], 0),
                   put(data, rlc["offset"] + 4, 9, "<H"),
                   put(data, rlc["offset"] + 6, 1025, "<H"),
                   put(data, first["offset"] + 4, first["ref_lo"]),
                   put(data, second["offset"], first["ref_lo"])]
        duplicate = bytearray(data)
        duplicate[second["offset"] + 8:second["offset"] + 32] = data[first["offset"] + 8:first["offset"] + 32]
        invalid.append(bytes(duplicate))
        badpath = bytearray(data)
        badpath[first["offset"] + 8:first["offset"] + 32] = b"../libObj.so".ljust(24, b"\0")
        invalid.append(bytes(badpath))
        for bad in invalid:
            self.assert_unrepairable(MOD, bad)

    def test_rlc_rejects_duplicate_unaligned_overflow_and_wrong_library_literals(self) -> None:
        data, rlc = self.data[MOD], self.info[MOD]["rlc"]
        first, second = rlc["relocations"][:2]
        invalid = [put(data, second["table_offset"],
                       first["offset"] | (first["library_index"] << 24)),
                   put(data, first["table_offset"], first["offset"] | (8 << 24)),
                   put(data, first["table_offset"], first["offset"] + 1),
                   put(data, first["table_offset"], self.info[MOD]["code_size"]),
                   put(data, self.info[MOD]["code_offset"] + first["offset"], 0)]
        for bad in invalid:
            self.assert_unrepairable(MOD, bad)

    def test_core_header_and_code_constraints(self) -> None:
        for offset, value in [(0, 0), (4, 1), (8, 0), (8, 3), (8, 65540), (16, 3)]:
            self.assert_unrepairable(CORE, put(self.data[CORE], offset, value))

    def test_shim_request_structure_and_relocation_constraints(self) -> None:
        data, info = self.data[REQ], self.info[REQ]
        rel0, rel1 = info["relocations"][:2]
        invalid = [put(data, 0, 0), put(data, 4, 3), put(data, 8, 3),
                   put(data, 12, 2049), put(data, 16, info["shim_address"] - 1),
                   put(data, 20, info["shim_address"] + info["shim_size"] + 1),
                   put(data, 24, info["shim_address"] + 4), put(data, 32, 5),
                   put(data, 36, 1), toggle(data, info["shim_offset"]),
                   put(data, rel0["table_offset"] - 4, 257),
                   put(data, rel0["table_offset"], 2 << 30 | rel0["offset"]),
                   put(data, rel0["table_offset"], 0),
                   put(data, rel0["table_offset"], info["shim_size"]),
                   put(data, rel1["table_offset"], rel0["offset"] | rel0["kind"] << 30)]
        for bad in invalid:
            self.assert_unrepairable(REQ, bad)

    def test_version_one_request_without_relocation_trailer(self) -> None:
        data, info = self.data[REQ], self.info[REQ]
        v1 = put(data[:info["shim_offset"] + info["shim_size"]], 4, 1)
        self.assertEqual(smod.validate_payload(REQ, v1)["format"], "ML2Q-v1")
        self.assertEqual(smod.repair_checksums(REQ, v1), v1)

    def test_submenu_framing_and_checksum(self) -> None:
        data = submenu_fixture()
        info = smod.validate_payload("fixture.mod", data)
        self.assertEqual(info["submenu"]["items"][0]["options"], ["Off", "On"])
        self.assertEqual(smod.repair_checksums("fixture.mod", data), data)
        bad = toggle(data, info["submenu"]["checksum_offset"])
        self.assert_rejected("fixture.mod", bad, "FNV")
        self.assertEqual(smod.repair_checksums("fixture.mod", bad), data)

    def test_submenu_rejects_invalid_counts_reserved_callback_options_and_padding(self) -> None:
        data = submenu_fixture()
        pos = smod.validate_payload("fixture.mod", data)["submenu"]["offset"]
        invalid = [put(data, pos, 0), put(data, pos + 4, 9, "<B"),
                   put(data, pos + 5, 8, "<B"), toggle(data, pos + 6),
                   put(data, pos + 8, 2), put(data, pos + 12, 7, "<B"),
                   put(data, pos + 13, 2, "<B"), toggle(data, pos + 14),
                   toggle(data, pos + 12 + 28 + 2 * 18)]
        for bad in invalid:
            self.assert_unrepairable("fixture.mod", bad)
        for bad in [data[:-1], data + b"\0"]:
            self.assert_unrepairable("fixture.mod", bad)

    def test_lut_crc_checks_are_not_mislabeled_as_hardware_validation(self) -> None:
        data, info = self.data[LUT], self.info[LUT]
        self.assertEqual(info["validation"], "framing-and-crc-only")
        self.assertTrue(info["limitations"])
        self.assert_rejected("a7c_extra_11.bin", toggle(data, 0))
        self.assert_rejected("ZVC/any.bin", toggle(data, 0))
        for checksum in [info["checksums"][0], info["checksums"][-1]]:
            bad = toggle(data, checksum["offset"])
            self.assert_rejected(LUT, bad, "CRC32")
            self.assert_unrepairable(LUT, bad)

    def test_opaque_data_only_reports_identity(self) -> None:
        for path in ["a.elf", "module.ko", "unknown.bin"]:
            info = smod.validate_payload(path, b"opaque")
            self.assertEqual(info["validation"], "identity-only")
            self.assertIs(info["execution_validated"], False)
            self.assertEqual(info["checksums"], [])


if __name__ == "__main__":
    unittest.main()
