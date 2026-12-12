"""Installer transaction tests against a stateful camera mock; no USB."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install_fw203 as install

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "upstream/release/v0.3-sd-boot"


def fixture(directory: Path):
    package = directory / "package"
    specs = []
    for relative in sorted(install.EXPECTED_PATHS):
        source = (SOURCE / relative).read_bytes()
        target = source.replace(b"39119_05.2021111501", install.VERSION) if relative.endswith(("a7c_preload.so", "a7c_bootd.elf")) else source
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(target)
        specs.append({"path": relative, "sha256_before": install.sha(source), "sha256_after": install.sha(target)})
    for name in install.RUNTIME_NAMES:
        alias = package / "sd_card_files/a7c_boot" / name
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.write_bytes((package / "payloads/boot_shell" / name).read_bytes())
    profile = directory / "profile.json"
    profile.write_text(json.dumps({"schema": 1, "profile_id": "offline-test-fixture",
                                   "source_release": "waisiwei17/sony-a7c-open-plugin v0.4.0",
                                   "target_firmware": install.VERSION.decode(), "files": specs, "unresolved": []}))
    return install.verify_local(package, profile), profile


class MockTransport:
    def __init__(self):
        self.files = {"/version.txt": install.VERSION}
        self.directories = {"/setting", "/etc", "/tmp_bt"}
        self.writes = []
        self.ram_writes = []
        self.fail_destination = None
        self.failed_once = False
        self.version_reads = 0

    def read_file(self, path, maximum=32 * 1024 * 1024):
        if path == "/version.txt":
            self.version_reads += 1
        if path not in self.files:
            raise RuntimeError("GET_FILE status 0x10000006")
        data = self.files[path]
        if len(data) > maximum:
            raise RuntimeError("File exceeds read bound")
        return data

    def write_ram_file(self, path, data):
        if not path.startswith("/tmp_bt/a7c_fw203/"):
            raise AssertionError("Unexpected RAM path")
        self.files[path] = data
        self.ram_writes.append(path)

    def run_sh(self, command):
        if command == "busybox --list":
            return 0, "cat ls mkdir cp mv chmod sync rm"
        if command == "busybox cat /proc/version":
            return 0, "Linux version 3.0.27_nl-rt106+ mock"
        if command == "busybox cat /proc/mounts":
            return 0, "tmpfs /tmp_bt tmpfs rw,relatime 0 0\n"
        if command == "busybox cat /proc/modules":
            return 0, ""
        if command.startswith("if [ -L "):
            path = re.search(r"if \[ -L '([^']+)'", command)[1]
            return 0, "A7C_FILE" if path in self.files else "A7C_OTHER" if path in self.directories else "A7C_ABSENT"
        if command.startswith("busybox ls -ldn "):
            return 0, "-rwxr-xr-x 1 0 0 10 Dec 11 10:00 fixture"
        copy = re.search(r"busybox cp '([^']+)' '([^']+)'", command)
        if copy:
            source, destination = copy.groups()
            self.writes.append(("copy", destination))
            if self.fail_destination == destination and not self.failed_once:
                self.failed_once = True
                self.files[destination] = b"partial"
                return 1, "mock write error"
            self.files[destination] = self.files[source]
            return 0, ""
        remove = re.search(r"busybox rm -f '([^']+)'", command)
        if remove:
            destination = remove[1]
            self.writes.append(("remove", destination))
            self.files.pop(destination, None)
            return 0, ""
        mkdir = re.search(r"busybox mkdir -p '([^']+)'", command)
        if mkdir:
            self.directories.add(mkdir[1])
            empty = re.search(r": > '([^']+)'", command)
            if empty:
                self.files[empty[1]] = b""
            return 0, ""
        raise AssertionError("Unexpected shell command: " + command)


@unittest.skipUnless(SOURCE.is_dir(), "Upstream container fixtures are needed")
class InstallerTests(unittest.TestCase):
    def test_success_backs_up_seven_paths_and_activates_preload_last(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            operation = install.Installer(transport, package, directory / "backups")
            result = operation.install()
            self.assertEqual(transport.version_reads, 2)
            self.assertEqual(result["status"], "installed-readback-verified")
            self.assertEqual(transport.writes[-1], ("copy", install.PRELOAD_PATH))
            self.assertEqual({dest for _, dest in transport.writes}, install.DEST_ALLOWLIST)
            self.assertEqual(transport.files[install.PRELOAD_PATH], install.PRELOAD_LINE + b"\n")
            manifest = json.loads((operation.backup_dir / "manifest.json").read_text())
            self.assertEqual(len(manifest["files"]), 7)
            self.assertTrue(all(not entry["present"] for entry in manifest["files"]))

    def test_mid_component_failure_never_activates_preload(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            transport.fail_destination = install.BOOT_ROOT + "/core.bin"
            operation = install.Installer(transport, package, directory / "backups")
            with self.assertRaises(install.InstallError):
                operation.install()
            self.assertNotIn(install.PRELOAD_PATH, transport.files)
            self.assertFalse(operation.record["preload_activation_attempted"])
            self.assertNotIn(("copy", install.PRELOAD_PATH), transport.writes)
            self.assertEqual(operation.record["status"], "failed-before-activation")

    def test_wrong_version_has_no_business_writes(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            transport.files["/version.txt"] = b"39119_05.2021111501"
            with self.assertRaisesRegex(install.InstallError, "Two exact"):
                install.Installer(transport, package, directory / "backups").install()
            self.assertEqual(transport.version_reads, 2)
            self.assertEqual(transport.writes, [])
            self.assertEqual(transport.ram_writes, [])

    def test_old_local_sd_fallback_blocks_install_before_staging(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            transport.directories.add(install.BOOT_ROOT + "/sd")
            with self.assertRaisesRegex(install.InstallError, "takes priority"):
                install.Installer(transport, package, directory / "backups").install()
            self.assertEqual(transport.writes, [])
            self.assertEqual(transport.ram_writes, [])

    def test_uninstall_keeps_unknown_files_and_foreign_preload_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            transport.files.update(package.boot)
            guard = install.BOOT_ROOT + "/mlv2_guard"
            transport.files[guard] = b"owner unknown guard"
            foreign = b"  /setting/another/library.so\n# retained comment\n"
            transport.files[install.PRELOAD_PATH] = foreign + install.PRELOAD_LINE + b"\n"
            result = install.Installer(transport, package, directory / "backups").uninstall()
            self.assertEqual(transport.files[install.PRELOAD_PATH], foreign)
            self.assertEqual(transport.files[guard], b"owner unknown guard")
            self.assertEqual(result["retained_unknown"][0]["path"], guard)
            self.assertEqual(len(result["removed"]), 5)
            self.assertFalse(result["recursive_delete"])

    def test_explicit_rollback_restores_actual_backup_with_preload_last(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            transport = MockTransport()
            originals = {install.BOOT_ROOT + "/" + name: (SOURCE / "payloads/boot_shell" / name).read_bytes() for name in install.BOOT_NAMES}
            originals[install.PRELOAD_PATH] = install.PRELOAD_LINE + b"\n"
            transport.files.update(originals)
            transport.fail_destination = install.BOOT_ROOT + "/core.bin"
            operation = install.Installer(transport, package, directory / "backups")
            with self.assertRaises(install.InstallError):
                operation.install(rollback_on_failure=True)
            self.assertEqual(operation.record["rollback"]["status"], "verified")
            self.assertEqual(transport.writes[-1], ("copy", install.PRELOAD_PATH))
            for path, expected in originals.items():
                self.assertEqual(transport.files[path], expected)

    def test_sd_nine_files_backup_and_missing_runtime_check(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, _ = fixture(directory)
            card = directory / "card"
            (card / "mods").mkdir(parents=True)
            (card / "mods/LookPicker.mod").write_bytes(b"old card plugin")
            (card / "DCIM").mkdir()
            (card / "DCIM/photo.JPG").write_bytes(b"photo preserved")
            report = install.prepare_sd(package, card, directory / "backups")
            self.assertEqual(report["verification"]["verified_files"], 9)
            self.assertEqual(len(report["files"]), 9)
            self.assertEqual((Path(report["backup_dir"]) / "files/mods/LookPicker.mod").read_bytes(), b"old card plugin")
            self.assertEqual((card / "DCIM/photo.JPG").read_bytes(), b"photo preserved")
            (card / "a7c_boot/mlv2.req").unlink()
            with self.assertRaisesRegex(install.InstallError, "nine-file layout"):
                install.verify_sd_card(package, card)

    def test_default_local_mode_does_not_enter_usb(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, profile = fixture(directory)
            with patch("fw203_transport.run_with_camera", side_effect=AssertionError("Must stay offline")), contextlib.redirect_stdout(io.StringIO()):
                result = install.main(["--package", str(package.root), "--profile", str(profile)])
            self.assertEqual(result, 0)

    def test_tampered_package_stops_before_camera(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            package, profile = fixture(directory)
            (package.root / "payloads/boot_shell/core.bin").write_bytes(b"tampered")
            with self.assertRaisesRegex(install.InstallError, "SHA-256 mismatch"):
                install.verify_local(package.root, profile)

    def test_missing_package_sd_runtime_alias_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            package, profile = fixture(Path(td))
            (package.root / "sd_card_files/a7c_boot/mlv2_guard").unlink()
            with self.assertRaisesRegex(install.InstallError, "SD boot runtime alias"):
                install.verify_local(package.root, profile)

    def test_unresolved_profile_is_rejected_offline(self):
        with tempfile.TemporaryDirectory() as td:
            package, profile = fixture(Path(td))
            content = json.loads(profile.read_text())
            content["unresolved"] = ["missing firmware evidence"]
            profile.write_text(json.dumps(content))
            with self.assertRaisesRegex(install.InstallError, "unresolved"):
                install.verify_local(package.root, profile)


class ValidatedProfileGateTests(unittest.TestCase):
    def test_missing_package_stops_before_usb_or_sd(self):
        with patch("fw203_transport.run_with_camera", side_effect=AssertionError("No USB")) as usb, \
                patch.object(install, "prepare_sd", side_effect=AssertionError("No SD write")) as prepare, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(install.main(["--package", "missing-ss001-package", "--mode", "install", "--confirm-install"]), 2)
        usb.assert_not_called()
        prepare.assert_not_called()

    def test_old_runtime_rejected_by_current_profile(self):
        current = ROOT / "profiles/v0.4.0-fw203.json"
        old = ROOT / "output/v0.4.0-fw203-final"
        if not old.is_dir():
            self.skipTest("historical runtime input unavailable")
        with self.assertRaisesRegex(install.InstallError, "Target SHA-256 mismatch: sd_card_files/mods/ShutterSound.mod"):
            install.verify_local(old, current)


if __name__ == "__main__":
    unittest.main()
