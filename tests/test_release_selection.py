"""Release selection checks that run in a public checkout without firmware."""

from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import adapter
import install_fw203
from release_catalog import RELEASES, release_for_profile
from tools.compose_profile import compose


class ReleaseSelectionTests(unittest.TestCase):
    def test_catalog_matches_expanded_profiles_and_card_layouts(self):
        for spec in RELEASES.values():
            with self.subTest(version=spec.version):
                profile = json.loads((ROOT / "profiles" / spec.profile_name).read_text(encoding="utf-8"))
                self.assertEqual(release_for_profile(profile), spec)
                paths = {entry["path"] for entry in profile["files"]}
                self.assertEqual(
                    {path.removeprefix("sd_card_files/") for path in paths if path.startswith("sd_card_files/")},
                    set(spec.sd_names),
                )

    def test_catalog_hashes_match_published_provenance(self):
        sources = json.loads((ROOT / "SOURCES.json").read_text(encoding="utf-8"))
        self.assertEqual(RELEASES["v0.4.0"].source_sha256,
                         tuple(sources["upstream"]["release_archives_sha256"]))
        self.assertEqual(RELEASES["v0.5.0"].source_sha256,
                         (sources["v0.5.0"]["full_release_zip_sha256"],))

    def test_profile_release_identity_does_not_use_suffix_guessing(self):
        with self.assertRaisesRegex(ValueError, "Unrecognized source release"):
            release_for_profile({"source_release": "unreviewed fork v0.5.0"})

    def test_adapter_requires_explicit_profile_before_source_access(self):
        error = io.StringIO()
        with patch.object(adapter, "load_profile") as load_profile, redirect_stderr(error):
            self.assertEqual(adapter.main(["audit", "--source", "missing"]), 2)
        load_profile.assert_not_called()
        self.assertIn("Select --profile", error.getvalue())

    def test_adapter_requires_explicit_source_before_profile_access(self):
        error = io.StringIO()
        with patch.object(adapter, "load_profile") as load_profile, redirect_stderr(error):
            self.assertEqual(adapter.main(["audit", "--profile", "profiles/v0.5.0-fw203.json"]), 2)
        load_profile.assert_not_called()
        self.assertIn("Select --source", error.getvalue())

    def test_installer_requires_both_package_and_profile_before_verification(self):
        for args in ([], ["--package", "missing"], ["--profile", "profiles/v0.5.0-fw203.json"]):
            with self.subTest(args=args):
                error = io.StringIO()
                with patch.object(install_fw203, "verify_local") as verify, redirect_stderr(error):
                    self.assertEqual(install_fw203.main(args), 2)
                verify.assert_not_called()
                self.assertIn("--package and --profile", error.getvalue())

    def test_v050_common_rules_are_exact_v040_rules_plus_screen_cal(self):
        old = json.loads((ROOT / "profiles/v0.4.0-fw203.json").read_text(encoding="utf-8"))
        new = json.loads((ROOT / "profiles/v0.5.0-fw203.json").read_text(encoding="utf-8"))
        old_by_path = {entry["path"]: entry for entry in old["files"]}
        new_by_path = {entry["path"]: entry for entry in new["files"]}
        self.assertEqual({path: new_by_path[path] for path in old_by_path}, old_by_path)
        self.assertEqual(set(new_by_path) - set(old_by_path), {"sd_card_files/mods/ScreenCal.mod"})

    def test_composed_v050_profile_is_byte_identical_to_reviewed_profile(self):
        self.assertEqual(compose(), (ROOT / "profiles/v0.5.0-fw203.json").read_bytes())

    def test_composition_rejects_tampered_base(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "v0.4.0-fw203.json").write_bytes(b"{}")
            (folder / "v0.5.0-fw203.delta.json").write_bytes(
                (ROOT / "profiles/v0.5.0-fw203.delta.json").read_bytes()
            )
            with self.assertRaisesRegex(ValueError, "Base profile changed"):
                compose(folder / "v0.5.0-fw203.delta.json")


if __name__ == "__main__":
    unittest.main()
