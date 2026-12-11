"""Offline transport tests. Never instantiate PyUSB or connect a camera."""
import json
from pathlib import Path
import posixpath
import shlex
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fw203_transport as adapter

ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "transport-toolkit"


class FakeDevice:
    def sendSenserPacket(self, *args):
        raise AssertionError("Old FileControl path must not be used")

    def readTerminal(self, *args):
        raise AssertionError("Old terminal path must not be used")

    def writeTerminal(self, *args):
        raise AssertionError("Old terminal path must not be used")


class FakeCamera:
    def __init__(self, version=adapter.EXPECTED_VERSION, uid=b"Uid:\t0\t0\t0\t0\n"):
        self.dev = FakeDevice()
        self.files = {"/version.txt": version}
        self.uid = uid
        self.calls = []
        self.version_reads = 0
        self.hasp = False

    def readHasp(self):
        self.hasp = True

    def setTerminalEnable(self, value):
        raise AssertionError("Old terminal enable must not be used")

    def _sendAdjustControlPacket(self, block, code, data=b""):
        self.calls.append((block, code))
        if block != 0x1001 or code not in (2, 15, 16, 18):
            raise AssertionError("Unexpected Jiritsu command")
        if code == 15:
            self.target = posixpath.normpath(data[1:-1].decode("ascii"))
        elif code == 16:
            self.files[self.target] = data[3:]
        elif code == 18:
            self.files.pop(self.target, None)
        return struct.pack("<I", 0)

    def read(self, camera, path, maximum):
        assert camera is self
        if path == "/version.txt":
            self.version_reads += 1
        if path.endswith("/ready"):
            return self.uid
        if path not in self.files:
            raise RuntimeError("GET_FILE status 0x10000006")
        value = self.files[path]
        if len(value) > maximum:
            raise RuntimeError("response larger than --max-bytes")
        return value

    def command(self, backend, label, command, timeout=60):
        parts = shlex.split(command)
        if parts[:2] == ["busybox", "cat"]:
            _, _, src, mode, dst = parts
            self.files[dst] = (self.files.get(dst, b"") if mode == ">>" else b"") + self.files[src]
        elif parts[:3] == ["busybox", "mv", "-f"]:
            self.files[parts[4]] = self.files.pop(parts[3])
        elif parts[:3] == ["busybox", "rm", "-f"]:
            self.files.pop(parts[3], None)
        elif command.startswith("cd /; rm -f "):
            for path in command.removeprefix("cd /; rm -f ").split():
                self.files.pop(path, None)
        return {"exit_code": 0, "output": "mock"}


@unittest.skipUnless(TOOLKIT.is_dir(), "Pinned toolkit checkout is required for source-backed mocks")
@unittest.skipUnless((TOOLKIT / "linux/host/zve10_jiritsu.py").is_file(), "Prepare pinned local transport dependencies first")
class CandidateTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.common, cls.jiritsu = adapter._load_toolkit(TOOLKIT)

    def run_mock(self, camera, callback, session):
        def connect(connected, driver):
            connected(camera)

        def command(backend, label, text, timeout=60):
            return camera.command(backend, label, text, timeout)

        with patch.object(self.common, "connect", connect), \
             patch.object(self.jiritsu, "read_file", camera.read), \
             patch.object(self.jiritsu.JiritsuBackend, "command", command):
            return adapter.run_with_camera(callback, TOOLKIT, session_dir=session)

    def test_exact_a7c_version_twice_and_no_old_transport(self):
        camera = FakeCamera()
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_mock(camera, lambda t: t.run_sh("echo camera"), Path(directory) / "session")
            self.assertEqual(result, (0, "mock"))
            self.assertEqual(camera.version_reads, 2)
            self.assertTrue(camera.hasp)
            self.assertTrue(camera.calls)
            self.assertTrue(all(block == 0x1001 for block, _ in camera.calls))
            status = json.loads((Path(directory) / "session/a7c-transport-status.json").read_text())
            self.assertTrue(status["loader_files_removed"])
            self.assertTrue(status["requires_physical_power_removal"])

    def test_wrong_camera_stops_before_mount_or_upload(self):
        camera = FakeCamera(version=b"30110_06.2026060501")
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, "Two exact firmware"):
                self.run_mock(camera, lambda t: self.fail("callback should not run"), Path(directory) / "session")
        self.assertEqual(camera.version_reads, 2)
        self.assertEqual(camera.calls, [])

    def test_non_root_uid_is_rejected(self):
        camera = FakeCamera(uid=b"Uid:\t1000\t1000\t1000\t1000\n")
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "not root"):
                self.run_mock(camera, lambda t: self.fail("callback should not run"), Path(directory) / "session")

    def test_chunked_ram_write_and_final_readback(self):
        camera = FakeCamera()
        payload = bytes(range(256)) * 400
        with tempfile.TemporaryDirectory() as directory:
            def callback(transport):
                transport.write_file("/tmp_bt/a7c_fw203/core.bin", payload)
                return transport.read_file("/tmp_bt/a7c_fw203/core.bin")
            self.assertEqual(self.run_mock(camera, callback, Path(directory) / "session"), payload)
        self.assertFalse(any(".part-" in name for name in camera.files))

    def test_existing_loader_is_preserved(self):
        camera = FakeCamera()
        camera.files["/tmp/jiritsu/libJit.so"] = b"another loader"
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, "Existing loader workspace"):
                self.run_mock(camera, lambda t: self.fail("callback should not run"), Path(directory) / "session")
        self.assertEqual(camera.files["/tmp/jiritsu/libJit.so"], b"another loader")
        self.assertEqual(camera.calls, [(0x1001, 2)])

    def test_bad_partial_readback_does_not_replace_destination(self):
        camera = FakeCamera()
        destination = "/tmp_bt/a7c_fw203/core.bin"
        camera.files[destination] = b"old"
        original_read = camera.read

        def corrupt_read(cam, path, maximum):
            data = original_read(cam, path, maximum)
            return b"bad" if ".part-" in path else data

        camera.read = corrupt_read
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(adapter.TransportError, "destination was not replaced"):
                self.run_mock(camera, lambda t: t.write_file(destination, b"new"), Path(directory) / "session")
        self.assertEqual(camera.files[destination], b"old")


class PathTests(unittest.TestCase):
    def test_canonical_ram_scope(self):
        for value in ["/tmp/x", "/tmp_bt/ble_local_keys", "/tmp_bt/mods/../x", "/tmp_bt//mods/x", "/usr/x"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                adapter._ram_path(value)

    def test_version_override_is_not_a_guard_bypass(self):
        with self.assertRaises(ValueError):
            adapter.run_with_camera(lambda _: None, "not-loaded", expected_version="2.03")


if __name__ == "__main__":
    unittest.main()
