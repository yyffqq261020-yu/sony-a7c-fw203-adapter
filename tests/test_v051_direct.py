"""Public ZIPs and a mock camera only. Never touch an attached device."""
from hashlib import sha256
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install_fw203 as installer
from inspect_sd import inspect_sd, layout
from tools import prepare_inputs
from test_install_fw203 import MockTransport

ART = ROOT / "artifacts"
CURRENT = "A7C-v0.5.1-FW2.03-Runtime.zip"
PROFILE = ROOT / "profiles/v0.5.1-fw203.json"
OLD = "A7C-v0.4.0-FW2.03-Runtime-SS001-Validated.zip"
DIRECT = "A7C-v0.5.1-FW2.03-From-v0.4.0.zip"
BASE = "A7C-v0.5.0-FW2.03-Runtime-SC001-Candidate.zip"
PAIR = "A7C-v0.5.1-FW2.03-Update-Only.zip"
TOUCH = "mods/MenuTouchFull.mod"
SCREEN = "mods/ScreenCal.mod"


def unzip_sd(name):
    with ZipFile(ART / name) as archive:
        return {n.removeprefix("sd_card_files/"): archive.read(n)
                for n in archive.namelist() if n.startswith("sd_card_files/") and not n.endswith("/")}


def write_files(folder, files):
    for n, b in files.items():
        target = folder / n
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(b)


def digests(files):
    return {n: sha256(b).hexdigest() for n, b in files.items()}


class DirectRoutes(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.card = self.work / "simulated-card"
        self.card.mkdir()
        self.package = self.work / "runtime"
        self.backups = self.work / "backups"
        with ZipFile(ART / CURRENT) as archive:
            archive.extractall(self.package)
        self.verified = installer.verify_local(self.package, PROFILE)

    def test_fresh_install_mock(self):
        self.assertIsNone(inspect_sd(self.card)["sd_version"])
        self.assertEqual(len(self.verified.files), 12)
        installer.prepare_sd(self.verified, self.card, self.backups)
        self.assertEqual(inspect_sd(self.card)["sd_version"], "v0.5.1")
        self.assertEqual(installer.verify_sd_card(self.verified, self.card)["verified_files"], 10)
        transport = MockTransport()
        result = installer.Installer(transport, self.verified, self.backups).install()
        self.assertEqual(result["status"], "installed-readback-verified")
        self.assertTrue(result["preload_active_verified"])
        self.assertEqual(transport.writes[-1], ("copy", installer.PRELOAD_PATH))

    def test_fresh_runtime_equals_two_step_result(self):
        with ZipFile(ART / BASE) as base, ZipFile(ART / PAIR) as update:
            for name, data in self.verified.files.items():
                expected = (update.read(name.removeprefix("sd_card_files/"))
                            if name in {"sd_card_files/" + TOUCH, "sd_card_files/" + SCREEN} else base.read(name))
                self.assertEqual(data, expected)
            self.assertEqual(self.verified.sd, unzip_sd(BASE) | {n: update.read(n) for n in (TOUCH, SCREEN)})
        with self.assertRaises(installer.InstallError):
            installer.verify_local(self.package, ROOT / "profiles/v0.5.0-fw203.json")

    def test_direct_v040_upgrade_and_rollback(self):
        old = unzip_sd(OLD)
        self.assertEqual(digests(old), layout("v0.4.0"))
        write_files(self.card, old)
        self.assertEqual(inspect_sd(self.card)["sd_version"], "v0.4.0")
        with ZipFile(ART / DIRECT) as z:
            self.assertCountEqual([n for n in z.namelist() if n.endswith(".mod")], [TOUCH, SCREEN])
            changed = {n: z.read(n) for n in (TOUCH, SCREEN)}
            self.assertEqual(old | changed, self.verified.sd)
            for filename, files in [("checksums/v040-SD.sha256", old), ("checksums/v051-SD.sha256", self.verified.sd),
                                    ("SHA256SUMS.txt", changed)]:
                sums = {p: h for h, p in (l.split("  ") for l in z.read(filename).decode().splitlines())}
                self.assertEqual(digests(files), sums)
        write_files(self.card, changed)
        self.assertEqual(inspect_sd(self.card)["sd_version"], "v0.5.1")
        (self.card / SCREEN).rename(self.work / "screen-backup")
        write_files(self.card, {TOUCH: old[TOUCH]})
        self.assertEqual(inspect_sd(self.card)["sd_version"], "v0.4.0")

    def test_existing_cards_are_not_initialised(self):
        for name, version in [(BASE, "v0.5.0"), (CURRENT, "v0.5.1")]:
            files = unzip_sd(name)
            write_files(self.card, files)
            self.assertEqual(inspect_sd(self.card)["sd_version"], version)
            with self.assertRaises(installer.InstallError):
                installer.prepare_sd(self.verified, self.card, self.backups)
            self.assertFalse(self.backups.exists())
            self.assertEqual({n: (self.card / n).read_bytes() for n in files}, files)

    def test_unknown_mixed_missing_and_disabled(self):
        files = unzip_sd(BASE)
        files["mods/ShutterSound.mod"] = b"unknown"
        write_files(self.card, files)
        with self.assertRaises(ValueError):
            inspect_sd(self.card)
        with self.assertRaises(installer.InstallError):
            installer.prepare_sd(self.verified, self.card, self.backups)
        write_files(self.card, unzip_sd(BASE))
        write_files(self.card, {TOUCH: self.verified.sd[TOUCH]})
        with self.assertRaises(ValueError):
            inspect_sd(self.card)
        write_files(self.card, self.verified.sd)
        (self.card / SCREEN).unlink()
        with self.assertRaises(ValueError):
            inspect_sd(self.card)
        write_files(self.card, self.verified.sd)
        (self.card / "A7C_OFF").touch()
        with self.assertRaises(ValueError):
            inspect_sd(self.card)

    def test_optional_and_unrecognized_mods(self):
        write_files(self.card, self.verified.sd)
        with ZipFile(ART / "A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip") as z:
            soft = "mods/SoftSkinMenu.mod"
            write_files(self.card, {soft: z.read("sd_card_files/" + soft)})
        self.assertTrue(inspect_sd(self.card)["optional_softskin"])
        write_files(self.card, {"mods/not-reviewed.MOD": b"extra"})
        with self.assertRaises(ValueError):
            inspect_sd(self.card)

    def test_downloads_and_verification_metadata(self):
        info = json.loads((ROOT / "SOURCES.json").read_bytes())["v0.5.1"]
        for name in (CURRENT, DIRECT):
            self.assertEqual(sha256((ART / name).read_bytes()).hexdigest(), info["published_zip_sha256"][name])
        spec = prepare_inputs.RELEASES["v0.5.1"]
        self.assertEqual(spec[1], (info["full_release_zip_sha256"],))
        self.assertEqual(spec[3], PROFILE.name)
        self.assertTrue(all(set(f) == {"path", "sha256_before", "sha256_after"} for f in self.verified.profile["files"]))

    def test_pmca_matches_version_without_actual_usb(self):
        with patch("fw203_transport.run_with_camera", return_value={}) as mock, contextlib.redirect_stdout(io.StringIO()):
            code = installer.main(["--mode", "check-only", "--package", str(self.package), "--profile", str(PROFILE)])
        self.assertEqual(code, 0)
        self.assertEqual(mock.call_args.kwargs["pmca_path"], ROOT / "upstream-v051/release/v0.3-sd-boot/vendor_usb")
