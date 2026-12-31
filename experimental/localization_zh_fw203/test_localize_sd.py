"""Offline checks for the FW 2.03 v1.2.0 SD-only Chinese text patch."""
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    from . import localize_sd as loc
except ImportError:
    import localize_sd as loc


class LocalizeSdTests(unittest.TestCase):
    def test_build_matches_verified_text_only_variant(self):
        with tempfile.TemporaryDirectory(prefix="a7c-zh-") as tmp:
            out = Path(tmp) / "result"
            hashes = loc.build(loc.DEFAULT_INPUT, out)
            self.assertEqual(hashes, loc.FINAL_SHA256)
            self.assertEqual(sorted(p.name for p in (out / "mods").iterdir()), sorted(hashes))
            with zipfile.ZipFile(loc.DEFAULT_INPUT) as original_zip:
                originals = {name: original_zip.read("mods/" + name) for name in hashes}
            for name in hashes:
                before, after = originals[name], (out / "mods" / name).read_bytes()
                self.assertEqual(len(before), len(after))
                changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
                if name == "GalleryTouch.mod":
                    trailer = len(before) - loc.SMNU_TRAILER_BYTES
                    self.assertTrue(all(12 <= i < 44 or i >= trailer for i in changed))
                    info = loc.smod.validate_payload(name, after)
                    self.assertEqual(info["name"], "回放触控")
                    self.assertEqual([(it["label"], it["options"]) for it in info["submenu"]["items"]], [
                        ("双指缩放速度", ["经典", "精细", "平滑", "快速"]),
                        ("双击操作", ["开启", "关闭"]),
                        ("双指起始", ["最低", "原生", "比例"]),
                        ("左边缘", ["标准", "加宽"]),
                        ("索引滑动", ["翻页", "逐行"]),
                    ])
                    self.assertEqual(info["checksums"][-1]["stored"], info["checksums"][-1]["calculated"])
                elif name in loc.DISPLAY_NAMES:
                    self.assertTrue(changed and all(12 <= i < 44 for i in changed))
                    self.assertEqual(loc.smod.validate_payload(name, after)["name"],
                                     loc.DISPLAY_NAMES[name][1])
                else:
                    self.assertEqual(changed, [])
            manifest = (out / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
            self.assertEqual(len(manifest), 10)
            for line in manifest:
                digest, relative = line.split("  ", 1)
                self.assertEqual(loc.sha256((out / relative).read_bytes()), digest)

    def test_rejects_other_input_and_existing_output(self):
        with tempfile.TemporaryDirectory(prefix="a7c-zh-") as tmp:
            bad = Path(tmp) / "wrong.zip"
            with zipfile.ZipFile(bad, "w") as archive:
                archive.writestr("mods/AspectCrop.mod", b"not the official module")
            with self.assertRaises(ValueError):
                loc.build(bad, Path(tmp) / "out")
            existing = Path(tmp) / "existing"
            existing.mkdir()
            with self.assertRaises(FileExistsError):
                loc.build(loc.DEFAULT_INPUT, existing)


if __name__ == "__main__":
    unittest.main()
