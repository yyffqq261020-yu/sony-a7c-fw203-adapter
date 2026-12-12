from pathlib import Path
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import adapter


@unittest.skipUnless((ROOT / "upstream/release/v0.3-sd-boot").is_dir(), "Prepare local release inputs first")
class AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = adapter.load_profile(ROOT / 'profiles/v0.4.0-fw203.json')
        cls.source = ROOT / 'upstream/release/v0.3-sd-boot'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_real_full_profile_and_source_are_valid(self):
        report = adapter.audit(self.source, self.profile)
        self.assertTrue(report['offline_patch_ready'])
        self.assertEqual(len(report['files']), 11)
        for spec in self.profile['files']:
            raw = (self.source / spec['path']).read_bytes()
            result = adapter.apply_bytes(raw, spec)
            self.assertEqual(hashlib.sha256(result).hexdigest(), spec['sha256_after'])
            self.assertEqual(hashlib.sha256((self.source / spec['path']).read_bytes()).hexdigest(), spec['sha256_before'])

    def test_build_is_deterministic_and_reaudit_detects_target(self):
        one, two = self.root / 'one', self.root / 'two'
        r = adapter.build(self.source, one, self.profile)
        adapter.build(self.source, two, self.profile)
        self.assertFalse(r['camera_verified'])
        self.assertFalse(r['automatic_installation'])
        self.assertEqual((one / 'MANIFEST.sha256').read_bytes(), (two / 'MANIFEST.sha256').read_bytes())
        self.assertEqual(len([p for p in (one / 'sd_card_files').rglob('*') if p.is_file()]), 9)
        self.assertEqual(hashlib.sha256((one / 'sd_card_files/mods/ShutterSound.mod').read_bytes()).hexdigest(),
                         '5d1c7eac295e466ef1579fff37f746b9f7e02496a1c033cd2805c94df11d270b')
        target = adapter.audit(one, self.profile)
        self.assertTrue(target['offline_patch_ready'])
        self.assertTrue(all(x['status'] == 'already-target' or x['path'].endswith('a7c_extra_11.bin') for x in target['files']))
        adapter.build(one, self.root / 'three', self.profile)
        self.assertEqual((one / 'MANIFEST.sha256').read_bytes(), (self.root / 'three/MANIFEST.sha256').read_bytes())

    def test_unknown_future_update_stops_without_output(self):
        src = self.root / 'src'
        shutil.copytree(self.source, src)
        p = src / 'sd_card_files/mods/LookPicker.mod'
        raw = bytearray(p.read_bytes())
        raw[160] ^= 1
        p.write_bytes(adapter.repair_checksums(str(p), bytes(raw)))
        self.assertFalse(adapter.audit(src, self.profile)['offline_patch_ready'])
        with self.assertRaises(adapter.AdaptError):
            adapter.build(src, self.root / 'out', self.profile)
        self.assertFalse((self.root / 'out').exists())

    def test_extra_unknown_plugin_is_not_silently_dropped(self):
        src = self.root / 'src'
        shutil.copytree(self.source, src)
        shutil.copyfile(src / 'sd_card_files/mods/LookPicker.mod', src / 'sd_card_files/mods/New.mod')
        report = adapter.audit(src, self.profile)
        self.assertEqual(report['unknown_mods'], ['New.mod'])
        with self.assertRaises(adapter.AdaptError):
            adapter.build(src, self.root / 'out', self.profile)

    def test_existing_output_and_source_overlap_are_refused(self):
        (self.root / 'out').mkdir()
        marker = self.root / 'out/keep.txt'
        marker.write_text('user data')
        with self.assertRaises(adapter.AdaptError):
            adapter.build(self.source, self.root / 'out', self.profile)
        self.assertEqual(marker.read_text(), 'user data')
        with self.assertRaises(adapter.AdaptError):
            adapter.build(self.source, self.source / 'new', self.profile)

    def test_zip_supported_without_executing_contents(self):
        archive = self.root / 'release.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for p in self.source.rglob('*'):
                if p.is_file(): z.write(p, 'release/' + p.relative_to(self.source).as_posix())
        dest = self.root / 'extract'
        dest.mkdir()
        adapter.extract_zip(archive, dest)
        self.assertTrue(adapter.audit(adapter.find_release(dest), self.profile)['offline_patch_ready'])

    def test_archive_traversal_duplicate_and_symlink_rejected(self):
        for names in [('../escape',), ('/absolute',), ('a/../../escape',), ('x\\evil',), ('C:/evil',), ('a', 'A')]:
            with self.subTest(names=names):
                archive = self.root / 'bad.zip'
                with zipfile.ZipFile(archive, 'w') as z:
                    for n in names:
                        info = zipfile.ZipInfo(n)
                        info.filename = info.orig_filename = n
                        z.writestr(info, b'bad')
                with self.assertRaises(adapter.AdaptError): adapter.extract_zip(archive, self.root / 'extract')
        archive = self.root / 'link.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            info = zipfile.ZipInfo('link')
            info.external_attr = 0o120777 << 16
            z.writestr(info, 'target')
        with self.assertRaises(adapter.AdaptError): adapter.extract_zip(archive, self.root / 'extract')

    def test_profile_overlapping_edits_rejected(self):
        spec = dict(self.profile['files'][2])
        edit = spec['edits'][0]
        spec['edits'] = [edit, edit]
        with self.assertRaises(adapter.AdaptError):
            adapter.apply_bytes((self.source / spec['path']).read_bytes(), spec)


if __name__ == '__main__': unittest.main()
