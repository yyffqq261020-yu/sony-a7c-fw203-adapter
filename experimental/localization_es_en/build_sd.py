"""Build experimental SD-module translations offline; never access a device."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
from formats import require
from inputs import LICENSE_FILES, provenance, verify_file
from localize import catalog, localize, read_translations, validate_catalog

VERSION = '0.1.0-alpha.2-sd-only'
STAMP = (2026, 12, 31, 0, 0, 0)


def read_release_inputs(main_path, optional_path):
    """Read hash-pinned release ZIPs as data, without extraction or execution."""
    meta = provenance()
    archives = []
    for path, expected in ((main_path, meta['main_asset_sha256']),
                           (optional_path, meta['optional_asset_sha256'])):
        raw = Path(path).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, 'Original release ZIP hash mismatch')
        archives.append(raw)
    output = {}
    with zipfile.ZipFile(io.BytesIO(archives[0])) as main, zipfile.ZipFile(io.BytesIO(archives[1])) as optional:
        for spec in meta['files']:
            key = spec['path']
            if key.startswith('base/'):
                archive, member = main, 'sd_card_files/' + key[5:]
            elif key.startswith('boot/'):
                archive, member = main, 'payloads/boot_shell/' + key[5:]
            elif key.startswith('optional/mods/'):
                archive, member = optional, 'mods/' + key[len('optional/mods/'):]
            elif key in LICENSE_FILES:
                archive, member = main, key
            else:
                raise ValueError('Unexpected provenance member')
            require(key not in output, 'Duplicate input')
            output[key] = verify_file(archive.read(member), spec)
    return output


def package_members(language, originals):
    require(language in ('es', 'en'), 'Unsupported language')
    require(not validate_catalog(), 'Translation catalog invalid')
    translations, members, changes = read_translations(), {}, {}
    for key, spec in catalog()['files'].items():
        # The persistent loader has text too, but this entry point never changes
        # it or emits it. Only SMOD files are produced.
        if not key.endswith('.mod'):
            continue
        data, evidence = localize(originals[key], spec, language, translations)
        prefix = 'optional_mods/' if key.startswith('optional/') else 'sd_card_files/mods/'
        member = prefix + Path(key).name
        require(member not in members, 'Duplicate output module')
        members[member], changes[member] = data, evidence
    require(len(members) == 12, 'Expected ten default and two optional modules')
    for name in LICENSE_FILES:
        members['upstream_licenses/' + name] = originals[name]
    members['LOCALIZATION_NOTICE.txt'] = (ROOT / 'NOTICE').read_bytes()
    candidate = {
        'version': VERSION, 'language': language, 'target_model': 'ILCE-7C',
        'target_firmware': '2.03', 'adapter': 'v1.2.0',
        'experimental': True, 'approved_for_general_installation': False,
        'persistent_base_included': False, 'camera_or_SD_writer_included': False,
        'hardware_evidence': 'One owner-reported Spanish SD-only boot/menu success; English hardware validation pending.',
        'limits': ['Not every feature hardware-tested', 'No verified boot-failure recovery',
                   'Optional modules remain optional', 'Original OpenGate restrictions unchanged'],
    }
    members['CANDIDATE.json'] = (json.dumps(candidate, indent=2) + '\n').encode()
    members['LOCALIZATION.json'] = (json.dumps(changes, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    members['READ_FIRST.txt'] = (
        'EXPERIMENTAL / EXPERIMENTAL. Use at your own risk; no warranty.\n'
        'Sony original ILCE-7C FW 2.03, working adapter v1.2.0 required.\n'
        'Modules only. No base, firmware, USB installer or SD writer.\n'
        'Choose ONE language on the PC. Keep optional_mods separate.\n'
        'Do not use these modules in the original base installer or alter its manifest.\n'
        'Read docs/LOCALIZATION_ES_EN.md in the adapter repository first.\n'
        'Back up existing modules, verify original hashes and preserve personal files.\n'
        'A working Spanish menu on one camera is not complete hardware validation.\n'
        'English, full recovery and all feature combinations remain unverified.\n'
    ).encode('ascii')
    members['SHA256SUMS.txt'] = ''.join(
        hashlib.sha256(data).hexdigest() + '  ' + name + '\n'
        for name, data in sorted(members.items())).encode('ascii')
    return members


def zip_bytes(members):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(members.items()):
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--main', required=True, type=Path, help='Original v1.2.0 sd-boot FW2.03 ZIP')
    parser.add_argument('--optional', required=True, type=Path, help='Original v1.2.0 optional-mods FW2.03 ZIP')
    parser.add_argument('--lang', choices=('es', 'en', 'all'), required=True)
    parser.add_argument('--out', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    originals = read_release_inputs(args.main, args.optional)
    languages = ('es', 'en') if args.lang == 'all' else (args.lang,)
    packages = [(args.out / f'a7c-fw203-{lang}-{VERSION}.zip', zip_bytes(package_members(lang, originals))) for lang in languages]
    # Refuse an existing destination before writing any package.
    require(all(not path.exists() for path, _ in packages), 'Output already exists; choose a new output directory')
    args.out.mkdir(parents=True, exist_ok=True)
    for path, data in packages:
        with path.open('xb') as output:
            output.write(data)
        print(path.name + '  sha256=' + hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    main()
