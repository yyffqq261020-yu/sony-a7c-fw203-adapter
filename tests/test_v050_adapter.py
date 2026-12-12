"""v0.5.0 migration regression checks against the pinned original release."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import adapter
from install_fw203 import InstallError, verify_local
from smod import validate_payload

SOURCE = ROOT / "upstream-v050/release/v0.3-sd-boot"
PROFILE = ROOT / "profiles/v0.5.0-fw203.json"
OLD = ROOT / "profiles/v0.4.0-fw203.json"
SCREEN = "sd_card_files/mods/ScreenCal.mod"


class V050PublicRegression(unittest.TestCase):
    """Keep the SC-001 fix auditable in a clean checkout."""

    def test_constructor_fix_without_private_inputs(self):
        profile = adapter.load_profile(PROFILE)
        proof = json.loads((ROOT / "evidence/v050-screencal-port-proof.json").read_text(encoding="utf-8"))
        case = proof["sc001_constructor_fix"]
        spec = next(s for s in profile["files"] if s["path"] == SCREEN)
        edits = {e["offset"]: e for e in spec["edits"]}
        self.assertNotIn("hardware_hold", profile)
        self.assertEqual(spec["sha256_after"], proof["target_mod_sha256"])
        self.assertEqual(edits[108 + 0x2F32]["before"], "aaf5f21a")
        self.assertEqual(edits[108 + 0x2F32]["after"], "5ff88ca4")
        self.assertEqual(edits[108 + 0x2F38]["before"], "aaf6766a")
        self.assertEqual(edits[108 + 0x2F38]["after"], "0af2900a")
        self.assertEqual(int(case["old_layer_set_active_rva"], 16) -
                         int(case["old_panel_ctor_rva"], 16), 0x1E4E76)
        self.assertNotEqual(int(case["new_layer_set_active_rva"], 16) - 0x1E4E76,
                            int(case["new_panel_ctor_rva"], 16))
        self.assertEqual(int(case["new_panel_dtor_rva"], 16) + 0x90,
                         int(case["new_panel_ctor_rva"], 16))


@unittest.skipUnless((SOURCE / SCREEN).is_file(), "Prepare pinned v0.5.0 input first")
class V050Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = adapter.load_profile(PROFILE)
        cls.old = adapter.load_profile(OLD)

    def test_only_new_runtime_is_screencal(self):
        old = {s["path"]: s for s in self.old["files"]}
        new = {s["path"]: s for s in self.profile["files"]}
        self.assertEqual(set(new) - set(old), {SCREEN})
        self.assertEqual(len(new), 12)
        for name, spec in old.items():
            self.assertEqual(new[name], spec)
            self.assertEqual(hashlib.sha256((SOURCE / name).read_bytes()).hexdigest(), spec["sha256_before"])

    def test_screen_profile_and_neighbor_hook(self):
        spec = next(s for s in self.profile["files"] if s["path"] == SCREEN)
        raw = (SOURCE / SCREEN).read_bytes()
        new = adapter.apply_bytes(raw, spec)
        self.assertEqual(hashlib.sha256(new).hexdigest(), "a0ba0775114c5fb183d748015bf546b7361d10b8ea8a3b1d4766e44e003534e6")
        screen = validate_payload(SCREEN, new)
        look_spec = next(s for s in self.profile["files"] if s["path"].endswith("LookPicker.mod"))
        look = validate_payload(look_spec["path"], adapter.apply_bytes((SOURCE / look_spec["path"]).read_bytes(), look_spec))
        for a in screen["hooks"]:
            for b in look["hooks"]:
                self.assertFalse(a["target"] < b["target"] + b["patch_size"] and b["target"] < a["target"] + a["patch_size"])
        self.assertEqual(screen["hooks"][0]["target"], 0x65A18B2)

    def test_first_open_constructor_address_survives_library_rebase(self):
        spec = next(s for s in self.profile["files"] if s["path"] == SCREEN)
        raw = (SOURCE / SCREEN).read_bytes()
        fixed = adapter.apply_bytes(raw, spec)
        proof = json.loads((ROOT / "evidence/v050-screencal-port-proof.json").read_text(encoding="utf-8"))
        case = proof["sc001_constructor_fix"]
        old_layer = int(case["old_layer_set_active_rva"], 16)
        old_ctor = int(case["old_panel_ctor_rva"], 16)
        new_layer = int(case["new_layer_set_active_rva"], 16)
        new_ctor = int(case["new_panel_ctor_rva"], 16)
        new_dtor = int(case["new_panel_dtor_rva"], 16)
        self.assertEqual(old_layer - old_ctor, 0x1E4E76)
        self.assertNotEqual(new_layer - 0x1E4E76, new_ctor)
        self.assertEqual(new_dtor + 0x90, new_ctor)
        code_off = 108
        self.assertEqual(raw[code_off + 0x2F32:code_off + 0x2F36].hex(), "aaf5f21a")
        self.assertEqual(raw[code_off + 0x2F38:code_off + 0x2F3C].hex(), "aaf6766a")
        self.assertEqual(fixed[code_off + 0x2F32:code_off + 0x2F36].hex(), "5ff88ca4")
        self.assertEqual(fixed[code_off + 0x2F38:code_off + 0x2F3C].hex(), "0af2900a")
        screen = validate_payload(SCREEN, fixed)
        self.assertTrue(any(r["offset"] == 0x2AA8 and r["value"] == 0x05D00000 + new_dtor
                            for r in screen["rlc"]["relocations"]))
        # The patched PC-relative load uses the existing RLC1 literal, so it
        # also works if the loader maps libObj.so at a different runtime base.
        self.assertEqual((0x2F32 + 2) & ~3, 0x2F34)
        self.assertEqual(0x2F34 - 0x48C, 0x2AA8)
        for bias in (0, 0x100000, -0x20000):
            self.assertEqual(0x05D00000 + bias + new_dtor + 0x90,
                             0x05D00000 + bias + new_ctor)

    @unittest.skipUnless(importlib.util.find_spec("unicorn"), "Optional ARM emulator not installed")
    def test_first_open_thumb_sequence_reaches_real_constructor(self):
        from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
        from unicorn.arm_const import UC_ARM_REG_R5, UC_ARM_REG_R10

        spec = next(s for s in self.profile["files"] if s["path"] == SCREEN)
        source = (SOURCE / SCREEN).read_bytes()
        fixed = adapter.apply_bytes(source, spec)
        for label, blob in (("stale", source), ("fixed", fixed)):
            code = blob[108:108 + struct.unpack_from("<I", blob, 44)[0]]
            for bias in (0, 0x100000, -0x20000):
                emulator = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
                emulator.mem_map(0x100000, 0x10000)
                emulator.mem_write(0x100000 + 0x2F32, code[0x2F32:0x2F3C])
                # The real loader relocates this already-listed RLC1 literal.
                emulator.mem_write(0x100000 + 0x2AA8,
                                   struct.pack("<I", 0x05D00000 + 0x1641E1 + bias))
                emulator.reg_write(UC_ARM_REG_R10, 0x05D00000 + 0x615423 + bias)
                emulator.reg_write(UC_ARM_REG_R5, 0)
                emulator.emu_start(0x100000 + 0x2F33, 0x100000 + 0x2F3C)
                target = emulator.reg_read(UC_ARM_REG_R10)
                constructor = 0x05D00000 + 0x164271 + bias
                if label == "stale":
                    self.assertEqual(target, 0x05D00000 + 0x4305AD + bias)
                    self.assertNotEqual(target, constructor)
                else:
                    self.assertEqual(target, constructor)

    def test_full_candidate_build_and_unknown_screen_rejected(self):
        report = adapter.audit(SOURCE, self.profile)
        self.assertTrue(report["offline_patch_ready"])
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = root / "package"
            adapter.build(SOURCE, result, self.profile)
            self.assertTrue(result.exists())
            verified = verify_local(result, PROFILE)
            self.assertEqual(len(verified.sd), 10)
            self.assertEqual(hashlib.sha256(verified.sd["mods/ScreenCal.mod"]).hexdigest(),
                             "a0ba0775114c5fb183d748015bf546b7361d10b8ea8a3b1d4766e44e003534e6")
            changed = root / "changed"
            shutil.copytree(SOURCE, changed)
            data = bytearray((changed / SCREEN).read_bytes())
            data[200] ^= 1
            (changed / SCREEN).write_bytes(data)
            bad = adapter.audit(changed, self.profile)
            self.assertFalse(bad["offline_patch_ready"])
            self.assertEqual(next(x for x in bad["files"] if x["path"] == SCREEN)["status"], "invalid")
            with self.assertRaises(adapter.AdaptError):
                adapter.build(changed, root / "must-not-exist", self.profile)
            self.assertFalse((root / "must-not-exist").exists())


if __name__ == "__main__":
    unittest.main()
