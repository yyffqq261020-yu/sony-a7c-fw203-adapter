"""Offline regression checks using owner's original release ZIPs as data."""
import argparse
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build_sd import read_release_inputs, package_members, zip_bytes
from formats import FormatError, changed_offsets, parse
from localize import catalog, validate_catalog
ORIGINALS = None
ARGS = None


class SDPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if ORIGINALS is None:
            raise unittest.SkipTest('Provide original pinned release ZIPs using the documented --main/--optional command')

    def test_two_languages_complete_and_bounded(self):
        self.assertEqual(validate_catalog(), [])
        for lang in ('es', 'en'):
            modules = {p:d for p,d in package_members(lang, ORIGINALS).items() if p.endswith('.mod')}
            self.assertEqual(sum(p.startswith('sd_card_files/') for p in modules), 10)
            self.assertEqual(sum(p.startswith('optional_mods/') for p in modules), 2)
            self.assertTrue(any(p.endswith('OpenGate32.mod') for p in modules))

    def test_only_text_slots_and_checksums_change(self):
        for lang in ('es', 'en'):
            members = package_members(lang, ORIGINALS)
            for key, spec in catalog()['files'].items():
                if not key.endswith('.mod'):
                    continue
                prefix = 'optional_mods/' if key.startswith('optional/') else 'sd_card_files/mods/'
                after, before = members[prefix + Path(key).name], ORIGINALS[key]
                original = parse(before)
                self.assertEqual(parse(after).metadata, original.metadata)
                self.assertEqual(len(after), len(before))
                allowed = set()
                for e in spec['entries']:
                    allowed.update(range(e['offset'], e['offset'] + e['capacity'] + 1))
                    value = after[e['offset']:e['offset']+e['capacity']+1].split(b'\0')[0]
                    self.assertTrue(value.isascii())
                for offset, _, _ in original.checksums:
                    allowed.update(range(offset, offset+4))
                self.assertLessEqual(changed_offsets(before, after), allowed)

    def test_deterministic_manifest_and_no_base_outputs(self):
        for lang in ('es', 'en'):
            members = package_members(lang, ORIGINALS)
            first = zip_bytes(members)
            self.assertEqual(first, zip_bytes(package_members(lang, ORIGINALS)))
            with zipfile.ZipFile(io.BytesIO(first)) as z:
                self.assertFalse(any(p.startswith('payloads/') or p.endswith(('.bin','.elf','.so','.ko','.req','.exe','.bat','.py')) for p in z.namelist()))
                for line in z.read('SHA256SUMS.txt').decode().splitlines():
                    digest, name = line.split('  ', 1)
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(), digest)

    def test_unknown_language_and_wrong_module_rejected(self):
        with self.assertRaises(FormatError):
            package_members('fr', ORIGINALS)
        data = dict(ORIGINALS)
        key = 'optional/mods/OpenGate32.mod'
        data[key] = data[key][:-1] + bytes([data[key][-1] ^ 1])
        with self.assertRaises(FormatError):
            package_members('es', data)

    def test_wrong_zip_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            bad = Path(temp) / 'wrong.zip'
            bad.write_bytes(b'not the pinned release')
            with self.assertRaises(FormatError):
                read_release_inputs(bad, ARGS.optional)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--main', required=True, type=Path)
    parser.add_argument('--optional', required=True, type=Path)
    ARGS, rest = parser.parse_known_args()
    ORIGINALS = read_release_inputs(ARGS.main, ARGS.optional)
    unittest.main(argv=[sys.argv[0], *rest], verbosity=2)
