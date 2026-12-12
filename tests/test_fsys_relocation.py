"""Exercise the native Fsys address constructors on real release bytes."""
from pathlib import Path
import importlib.util
import json
import struct
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
if not all((ROOT / ("firmware"+v) / "unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib/libInfraFsys.so").is_file() for v in ("200","203")):
    raise unittest.SkipTest("Optional Sony firmware research inputs are not included")
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'evidence'))
import adapter
from smod import repair_checksums
spec=importlib.util.spec_from_file_location('fsys_builder',ROOT/'evidence/build_fsys_profile.py')
fsys=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fsys)


class FsysTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master=adapter.load_profile(ROOT/'profiles/v0.4.0-fw203.json')
        cls.extra=json.loads((ROOT/'profiles/fsys-v040-fw203.json').read_text())
        cls.proofs=json.loads((ROOT/'evidence/fsys-port-proofs.json').read_text())

    def test_final_profile_matches_both_stages_without_overlapping_checksums(self):
        for extra in self.extra['files']:
            with self.subTest(path=extra['path']):
                previous='boot-v040-fw203.json' if extra['path'].endswith('core.bin') else 'smod-v040-fw203.json'
                first=json.loads((ROOT/'profiles'/previous).read_text())
                before=next(x for x in first['files'] if x['path']==extra['path'])
                combined=next(x for x in self.master['files'] if x['path']==extra['path'])
                raw=(ROOT/'upstream/release/v0.3-sd-boot'/extra['path']).read_bytes()
                sequential=adapter.apply_bytes(adapter.apply_bytes(raw,before),extra)
                if extra['path'].endswith('ShutterSound.mod'):
                    ss001=json.loads((ROOT/'profiles/ss001-14site-candidate.json').read_text())['files'][0]
                    sequential=adapter.apply_bytes(sequential,ss001)
                self.assertEqual(adapter.apply_bytes(raw,combined),sequential)

    def test_all_native_function_targets_and_fingerprints(self):
        self.assertEqual(len(self.proofs['native_functions']),9)
        self.assertEqual(len(fsys.NATIVE['203'].data),428492)
        self.assertEqual(fsys.fnv(fsys.NATIVE['203'].data[:4096]),0x6ad1d18a)
        total=0
        for component in self.proofs['components'].values():
            targets=component['target']['signature_checks']
            total+=len(targets)
            self.assertEqual(len(component['source']['signature_checks']),len(targets))
            self.assertEqual([x['instruction_offset'] for x in component['source']['api_pointer_stores']],
                             [x['instruction_offset'] for x in component['target']['api_pointer_stores']])
        self.assertEqual(total,27)
        for extra in self.extra['files']:
            raw=(ROOT/'upstream/release/v0.3-sd-boot'/extra['path']).read_bytes()
            combined=next(x for x in self.master['files'] if x['path']==extra['path'])
            out=adapter.apply_bytes(raw,combined)
            size_edit=next(e for e in extra['edits'] if 'file size' in e['reason'])
            self.assertEqual(struct.unpack_from('<I',out,size_edit['offset'])[0],428492)
            hash_edit=next(e for e in extra['edits'] if 'FNV4096 comparison' in e['reason'])
            expected=0x6ad1d18a
            if 'pre-final-multiply' in hash_edit['reason']:
                expected=(expected*pow(16777619,-1,2**32))&0xffffffff
                self.assertEqual(expected,0xaaca868e)
            self.assertEqual(struct.unpack_from('<I',out,hash_edit['offset'])[0],expected)

    def test_boot_elves_keep_original_startup_logic(self):
        for name in ('a7c_preload.so','a7c_bootd.elf'):
            raw=(ROOT/'upstream/release/v0.3-sd-boot/payloads/boot_shell'/name).read_bytes()
            rule=next(x for x in self.master['files'] if x['path'].endswith('/'+name))
            self.assertEqual(len(rule['edits']),1)
            self.assertNotIn('replacement_file',rule)
            target=adapter.apply_bytes(raw,rule)
            self.assertEqual(target,raw.replace(b'39119_05.2021111501',b'39119_08.2026013101'))
            if name=='a7c_bootd.elf':
                self.assertIn(b'sd-fsys-sync',target)
                self.assertIn(b'plan_a_plus',target)


if __name__=='__main__':unittest.main()
