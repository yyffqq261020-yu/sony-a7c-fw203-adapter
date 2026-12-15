"""Offline release checks using only the distributed ZIPs."""
from hashlib import sha256
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
BASE = "A7C-v0.5.0-FW2.03-Runtime-SC001-Candidate.zip"
UPDATE = "A7C-v0.5.1-FW2.03-Update-Only.zip"
ROLLBACK = "A7C-v0.5.1-FW2.03-Rollback-to-v0.5.0.zip"
PAIR = {"mods/ScreenCal.mod", "mods/MenuTouchFull.mod"}


def checksums(raw):
    return {n: h for h, n in (line.split("  ", 1) for line in raw.decode("ascii").splitlines())}


class ReleaseCheck(unittest.TestCase):
    def test_published_archives(self):
        checks = checksums((ART / "SHA256SUMS.txt").read_bytes())
        info = json.loads((ROOT / "SOURCES.json").read_text(encoding="utf8"))["v0.5.1"]
        for name in (UPDATE, ROLLBACK):
            self.assertEqual(sha256((ART / name).read_bytes()).hexdigest(), checks[name])
            self.assertEqual(checks[name], info["published_zip_sha256"][name])
            with ZipFile(ART / name) as z:
                self.assertIsNone(z.testzip())
                expected = PAIR | {"README_FW203.md", "LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md",
                                   "SHA256SUMS.txt", "checksums/v050-SD.sha256", "checksums/v051-SD.sha256",
                                   "checksums/optional.sha256"}
                self.assertCountEqual(z.namelist(), expected)
                hashes = {p: sha256(z.read(p)).hexdigest() for p in PAIR}
                self.assertEqual(hashes, checksums(z.read("SHA256SUMS.txt")))
                if name == UPDATE:
                    self.assertEqual(hashes, info["fw203_modules_sha256"])

    def test_sd_update_and_rollback(self):
        with ZipFile(ART / BASE) as base, ZipFile(ART / UPDATE) as new, ZipFile(ART / ROLLBACK) as old:
            files = {n.removeprefix("sd_card_files/"): base.read(n) for n in base.namelist()
                     if n.startswith("sd_card_files/") and not n.endswith("/")}
            self.assertEqual(len(files), 10)
            original = files.copy()
            for name in ("v050-SD.sha256", "v051-SD.sha256", "optional.sha256"):
                self.assertEqual(old.read("checksums/" + name), new.read("checksums/" + name))
            for package, version in ((new, "v051"), (old, "v050")):
                for p in PAIR:
                    self.assertNotEqual(files[p], package.read(p))
                    files[p] = package.read(p)
                self.assertEqual({n: sha256(b).hexdigest() for n, b in files.items()},
                                 checksums(package.read(f"checksums/{version}-SD.sha256")))
            self.assertEqual(files, original)
            with ZipFile(ART / "A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip") as extra:
                data = extra.read("sd_card_files/mods/SoftSkinMenu.mod")
                self.assertEqual(checksums(new.read("checksums/optional.sha256")),
                                 {"mods/SoftSkinMenu.mod": sha256(data).hexdigest()})
