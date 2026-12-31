"""Deterministic, offline localization of pinned Sony a7C FW 2.03 data.

No USB, subprocess, camera transport, installation, network or firmware flashing.
Only reviewed text slots and their declared noncryptographic container checksums
can change. The ARM payloads are never executed by this program.
"""
from pathlib import Path
import hashlib
import json
import re
from formats import changed_offsets, parse, refresh_checksums, require

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ('es', 'en')


def read_translations(path=None):
    values = {}
    path = path or ROOT / 'locales/translations.txt'
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        source, rest = line.split(' => ', 1)
        spanish, english = rest.split(' || ', 1)
        source = source.strip()
        require(source not in values, f'Duplicate translation at line {number}: {source}')
        values[source] = {'es': spanish.strip(), 'en': english.strip()}
    return values


def catalog():
    return json.loads((ROOT / 'locales/catalog.json').read_text(encoding='utf-8'))


def render(entry, language, translations):
    require(language in LANGUAGES, 'Unsupported language')
    source = entry['source']
    key = source.strip()
    require(key in translations, f'Missing translation: {entry["id"]} {key!r}')
    prefix = source[:len(source) - len(source.lstrip(' '))]
    suffix = source[len(source.rstrip(' ')):]
    value = prefix + translations[key][language] + suffix
    overrides_path = ROOT / 'locales/overrides.json'
    overrides = json.loads(overrides_path.read_text(encoding='utf-8')) if overrides_path.is_file() else {}
    value = overrides.get(entry['id'], {}).get(language, value)
    require(value.isascii() and all(32 <= ord(c) <= 126 for c in value), f'Use printable ASCII in camera text: {key}')
    encoded = value.encode('ascii')
    require(len(encoded) <= entry['capacity'], f'Text too long ({language}): {key!r} -> {value!r}, {len(encoded)} > {entry["capacity"]}')
    # No format substitutions are added, removed, or re-ordered.
    fmt = r'%(?:[-+ #0]*\d*(?:\.\d+)?[diuoxXfFeEgGcs]|%)'
    require(re.findall(fmt, source) == re.findall(fmt, value), 'Format tokens changed')
    return value


def localize(data, spec, language, translations):
    require(hashlib.sha256(data).hexdigest() == spec['sha256'], 'Unapproved input SHA-256')
    require(len(data) == spec['bytes'], 'Unapproved input size')
    before = parse(data)
    output = bytearray(data)
    allowed = set()
    patches = []
    for entry in spec['entries']:
        offset, capacity = entry['offset'], entry['capacity']
        original = bytes.fromhex(entry['original_hex'])
        require(0 <= offset and offset + capacity + 1 <= len(data), 'Text slot out of bounds')
        require(len(original) == capacity + 1 and data[offset:offset + capacity + 1] == original, 'Text slot changed')
        slot = set(range(offset, offset + capacity + 1))
        require(not allowed.intersection(slot), 'Overlapping text slots')
        allowed.update(slot)
        value = render(entry, language, translations)
        encoded = value.encode('ascii')
        output[offset:offset + capacity + 1] = encoded + b'\0' * (capacity + 1 - len(encoded))
        patches.append({'id': entry['id'], 'offset': offset, 'capacity': capacity, 'source': entry['source'], 'translation': value, 'role': entry['role']})
    result = refresh_checksums(bytes(output), before)
    for offset, _, _ in before.checksums:
        allowed.update(range(offset, offset + 4))
    changed = changed_offsets(data, result)
    require(changed <= allowed, 'Byte changed outside text/checksum allowlist')
    after = parse(result)
    require(before.metadata == after.metadata and before.code_start == after.code_start and before.code_size == after.code_size, 'Firmware metadata changed')
    return result, {'sha256_before': spec['sha256'], 'sha256_after': hashlib.sha256(result).hexdigest(), 'bytes': len(result), 'changed_bytes': len(changed), 'metadata_unchanged': True, 'changes_within_allowlist': True, 'patches': patches}


def build_language(language, originals=None):
    entries, translations = catalog(), read_translations()
    output, evidence = {}, {}
    for relative, spec in entries['files'].items():
        data = (ROOT / 'vendor/fw203' / relative).read_bytes() if originals is None else originals[relative]
        output[relative], evidence[relative] = localize(data, spec, language, translations)
    return output, evidence


def validate_catalog():
    entries, translations = catalog(), read_translations()
    errors = []
    for language in LANGUAGES:
        for spec in entries['files'].values():
            for entry in spec['entries']:
                try:
                    render(entry, language, translations)
                except ValueError as error:
                    errors.append(str(error))
    return errors


if __name__ == '__main__':
    errors = validate_catalog()
    print(json.dumps({'valid': not errors, 'errors': errors}, ensure_ascii=True, indent=2))
    raise SystemExit(bool(errors))
