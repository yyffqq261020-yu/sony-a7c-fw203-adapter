"""Dependency integrity and failure diagnostics; never opens USB."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("prepare_inputs", ROOT / "tools/prepare_inputs.py")
inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inputs)


class IntegrityTests(unittest.TestCase):
    def test_mismatch_reports_both_hashes_and_received_size(self):
        data = b"unexpected input"
        with self.assertRaises(ValueError) as caught:
            inputs.checked(data, ("0" * 64, "1" * 64), "fixture.zip")
        message = str(caught.exception)
        for text in ("fixture.zip", "0" * 64, "1" * 64,
                     hashlib.sha256(data).hexdigest(), f"Bytes: {len(data)}"):
            self.assertIn(text, message)

    def test_allowlist_accepts_only_reviewed_digest_variants(self):
        data = b"reviewed fixture"
        sha = hashlib.sha256(data).hexdigest()
        self.assertEqual(inputs.checked(data, ("0" * 64, sha), "fixture"), data)
        with self.assertRaises(ValueError):
            inputs.checked(data + b"changed", ("0" * 64, sha), "fixture")

    def test_html_download_is_explained_without_saving_or_executing_it(self):
        html = b" <!DOCTYPE html><html>proxy error</html>"
        with patch.object(inputs.urllib.request, "urlopen", return_value=io.BytesIO(html)):
            with self.assertRaisesRegex(ValueError, "Response looks like HTML"):
                inputs.download("https://example.invalid/release.zip", "0" * 64, 4096)

    def test_download_size_limit_is_retained(self):
        with patch.object(inputs.urllib.request, "urlopen", return_value=io.BytesIO(b"x" * 10)):
            with self.assertRaisesRegex(ValueError, "size limit"):
                inputs.download("https://example.invalid/release.zip", "0" * 64, 8)

    def test_unknown_local_zip_stops_before_preparing_any_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = root / "unknown.zip"
            archive.write_bytes(b"unreviewed ZIP bytes")
            error = io.StringIO()
            with patch.object(inputs, "ROOT", root), patch.object(inputs, "prepare_release") as prepare:
                with redirect_stderr(error):
                    self.assertEqual(inputs.main(["--version", "v0.4.0", "--release-zip", str(archive)]), 1)
                prepare.assert_not_called()
            self.assertIn(hashlib.sha256(archive.read_bytes()).hexdigest(), error.getvalue())
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["unknown.zip"])

    def test_missing_release_selection_stops_before_io(self):
        error = io.StringIO()
        with patch.object(inputs, "download") as download, patch.object(inputs, "prepare_release") as prepare:
            with redirect_stderr(error):
                self.assertEqual(inputs.main(["--download"]), 1)
        download.assert_not_called()
        prepare.assert_not_called()
        self.assertIn("Select --version", error.getvalue())

    def test_reviewed_digest_does_not_bypass_zip_traversal_guard(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("../outside", b"bad")
        data = archive.getvalue()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(inputs, "ROOT", root), patch.object(inputs, "RELEASE_SHA256S", (hashlib.sha256(data).hexdigest(),)):
                with self.assertRaises(ValueError):
                    inputs.prepare_release(data, "v0.4.0")
            self.assertEqual(list(root.iterdir()), [])


@unittest.skipUnless((ROOT / "inputs" / inputs.RELEASE_NAME).is_file(), "Prepare local release input first")
class ReleaseFixtureTests(unittest.TestCase):
    def test_repacked_fixture_retains_valid_cache_and_all_extracted_bytes(self):
        original = (ROOT / "inputs" / inputs.RELEASE_NAME).read_bytes()
        variant = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(original)) as source, zipfile.ZipFile(variant, "w", zipfile.ZIP_DEFLATED) as dest:
            for entry in source.infolist():
                entry.date_time = (2020, 1, 1, 0, 0, 0)
                dest.writestr(entry, source.read(entry.filename))
        repacked = variant.getvalue()
        self.assertNotEqual(original, repacked)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "profiles").mkdir()
            shutil.copyfile(ROOT / "profiles/v0.4.0-fw203.json", root / "profiles/v0.4.0-fw203.json")
            accepted = tuple(hashlib.sha256(x).hexdigest() for x in (original, repacked))
            with patch.object(inputs, "ROOT", root), patch.object(inputs, "RELEASE_SHA256S", accepted), redirect_stdout(io.StringIO()):
                inputs.prepare_release(original, "v0.4.0")
                first = {p.relative_to(root / "upstream").as_posix(): p.read_bytes()
                         for p in (root / "upstream").rglob("*") if p.is_file()}
                inputs.prepare_release(repacked, "v0.4.0")
            self.assertEqual((root / "inputs" / inputs.RELEASE_NAME).read_bytes(), original)
            second = {p.relative_to(root / "upstream").as_posix(): p.read_bytes()
                      for p in (root / "upstream").rglob("*") if p.is_file()}
            self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
