"""Offline candidate packaging tests; no transport or camera use."""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapter import repair_checksums
from install_fw203 import verify_local
from tools import patch_ss001_candidate as tool

PACKAGE = ROOT / "output/v0.4.0-fw203-final"
BASE_PROFILE = ROOT / "profiles/v0.4.0-fw203.json"


@unittest.skipUnless(PACKAGE.is_dir() and BASE_PROFILE.is_file(), "Reviewed baseline package required")
class SS001CandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "package"
        shutil.copytree(PACKAGE, self.package)
        self.base = self.root / "base-profile.json"
        self.base.write_bytes(BASE_PROFILE.read_bytes())
        original = (self.package / tool.TARGET).read_bytes()
        self.assertEqual(tool.sha(original), tool.EXPECTED_INPUT_SHA)
        before = original[672:676]
        self.assertEqual(before.hex(), "8f359eff")
        changed = bytearray(original)
        changed[672:676] = bytes.fromhex("db8f9eff")
        result = repair_checksums(tool.TARGET, bytes(changed))
        # A known anchor literal is sufficient to exercise packaging and
        # checksum handling. It is not a complete SS-001 hardware fix.
        self.patch_object = {
            "schema": 1, "issue": "SS-001", "research_only": True,
            "deployment_blocked": True,
            "files": [{"path": tool.TARGET, "sha256_before": tool.EXPECTED_INPUT_SHA,
                       "sha256_after": tool.sha(result),
                       "edits": [{"offset": 672, "before": before.hex(), "after": "db8f9eff",
                                  "reason": "Known reference-base literal; packaging fixture only"}]}],
            "unresolved": ["Packaging fixture is not a complete fix", "No hardware verification"],
        }
        self.patch = self.root / "patch-profile.json"
        self.write_patch()
        self.output = self.root / "candidate"

    def write_patch(self):
        self.patch.write_text(json.dumps(self.patch_object, indent=2), encoding="utf-8")

    def build(self):
        return tool.build_candidate(self.package, self.patch, self.base, self.output)

    def test_full_candidate_verifies_and_only_shutter_runtime_changes(self):
        before = {p.relative_to(self.package).as_posix(): p.read_bytes() for p in self.package.rglob("*") if p.is_file()}
        report = self.build()
        candidate = verify_local(self.output, self.output / tool.PROFILE_NAME)
        baseline = verify_local(self.package, self.base)
        changed = [name for name in baseline.files if baseline.files[name] != candidate.files[name]]
        self.assertEqual(changed, [tool.TARGET])
        self.assertEqual(len(candidate.sd), 9)
        self.assertEqual(report["runtime_changed_paths"], [tool.TARGET])
        self.assertFalse(report["camera_verified"])
        self.assertFalse(report["hardware_issue_resolved"])
        self.assertTrue(report["deployment_blocked"])
        self.assertEqual(report["candidate_unresolved"], self.patch_object["unresolved"])
        for relative, raw in before.items():
            self.assertEqual((self.package / relative).read_bytes(), raw)
        new_profile = json.loads((self.output / tool.PROFILE_NAME).read_text())
        old_profile = json.loads(self.base.read_text())
        self.assertEqual(new_profile["source_firmware"], old_profile["source_firmware"])
        self.assertEqual(new_profile["source_firmware"], "39119_05.2021111501")
        self.assertEqual(new_profile["candidate_input_firmware"], tool.FIRMWARE)
        self.assertEqual(report["source_firmware"], old_profile["source_firmware"])
        self.assertEqual(report["candidate_input_firmware"], tool.FIRMWARE)
        self.assertNotIn("input_files_sha256", report)
        for name in (tool.PROFILE_NAME, tool.REPORT_NAME, "ADAPTATION_REPORT.json"):
            exported = (self.output / name).read_text()
            self.assertNotIn(str(self.package), exported)
            self.assertNotIn(str(self.base), exported)
            self.assertNotIn(str(self.patch), exported)
            self.assertNotRegex(exported, r"[A-Za-z]:[\\/]")
        for old in old_profile["files"]:
            if old["path"] != tool.TARGET:
                self.assertEqual(next(row for row in new_profile["files"] if row["path"] == old["path"]), old)
        self.assertFalse((self.output / tool.INCOMPLETE_NAME).exists())
        self.assertEqual((self.output / "BASE_MANIFEST.sha256").read_bytes(), before["MANIFEST.sha256"])

    def test_manifest_contains_all_fifteen_runtime_files_with_matching_hashes(self):
        self.build()
        lines = (self.output / "MANIFEST.sha256").read_text().splitlines()
        self.assertEqual(len(lines), 15)
        for line in lines:
            expected, relative = line.split("  ", 1)
            self.assertEqual(tool.sha((self.output / relative).read_bytes()), expected)

    def test_unknown_other_component_rejected_without_output(self):
        target = self.package / "payloads/boot_shell/core.bin"
        original = bytearray(target.read_bytes())
        original[40] ^= 1
        target.write_bytes(repair_checksums(str(target), bytes(original)))
        with self.assertRaisesRegex((tool.CandidateError, RuntimeError), "SHA-256"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_unknown_shutter_source_profile_rejected(self):
        self.patch_object["files"][0]["sha256_before"] = "0" * 64
        self.write_patch()
        with self.assertRaisesRegex(tool.CandidateError, "reviewed current"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_bad_old_edit_bytes_rejected_without_output(self):
        self.patch_object["files"][0]["edits"][0]["before"] = "00000000"
        self.write_patch()
        with self.assertRaisesRegex(ValueError, "Original bytes differ"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_bad_target_hash_rejected_without_output(self):
        self.patch_object["files"][0]["sha256_after"] = "0" * 64
        self.write_patch()
        with self.assertRaisesRegex(ValueError, "Patched hash differs"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_second_component_and_traversal_profiles_rejected(self):
        self.patch_object["files"].append(copy.deepcopy(self.patch_object["files"][0]))
        self.write_patch()
        with self.assertRaisesRegex(tool.CandidateError, "exactly one"):
            self.build()
        self.patch_object["files"] = self.patch_object["files"][:1]
        self.patch_object["files"][0]["path"] = "sd_card_files/mods/../ShutterSound.mod"
        self.write_patch()
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_replacement_profile_and_wrong_firmware_rejected(self):
        self.patch_object["files"][0]["replacement_file"] = "../../other"
        self.write_patch()
        with self.assertRaisesRegex(tool.CandidateError, "replacement_file"):
            self.build()
        self.patch_object["files"][0].pop("replacement_file")
        self.patch_object["target_firmware"] = "39119_05.2021111501"
        self.write_patch()
        with self.assertRaisesRegex(tool.CandidateError, "firmware"):
            self.build()

    def test_absolute_user_path_in_profile_metadata_is_rejected(self):
        self.patch_object["unresolved"].append(r"Evidence at C:\Users\private-owner\camera\proof.json")
        self.write_patch()
        with self.assertRaisesRegex(tool.CandidateError, "absolute drive/user path"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_existing_output_and_nested_output_are_not_written(self):
        self.output.mkdir()
        sentinel = self.output / "owner.txt"
        sentinel.write_bytes(b"preserve existing output")
        with self.assertRaisesRegex(tool.CandidateError, "already exists"):
            self.build()
        self.assertEqual(sentinel.read_bytes(), b"preserve existing output")
        self.output = self.package / "nested-candidate"
        with self.assertRaisesRegex(tool.CandidateError, "nested"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_package_reparse_entry_is_rejected(self):
        original = tool._reparse
        leaf = self.package / "NOTICE"
        with patch.object(tool, "_reparse", side_effect=lambda p: p == leaf or original(p)):
            with self.assertRaisesRegex(tool.CandidateError, "symlink/reparse"):
                self.build()
        self.assertFalse(self.output.exists())

    def test_cli_does_not_change_installation_pause_or_import_transport(self):
        installer = (ROOT / "install_fw203.py").read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            code = tool.main(["--package", str(self.package), "--patch-profile", str(self.patch),
                              "--base-profile", str(self.base), "--output", str(self.output)])
        self.assertEqual(code, 0)
        self.assertEqual((ROOT / "install_fw203.py").read_bytes(), installer)
        for mode in ("install", "prepare-sd"):
            with contextlib.redirect_stderr(io.StringIO()):
                import install_fw203
                self.assertEqual(install_fw203.main(["--mode", mode]), 2)
        command = [sys.executable, "-c",
                   "import sys; from tools import patch_ss001_candidate; assert 'fw203_transport' not in sys.modules; print('offline-import-only')"]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("offline-import-only", result.stdout)


if __name__ == "__main__":
    unittest.main()
