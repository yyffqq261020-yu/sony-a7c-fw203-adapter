"""Identity checks for the exact upstream files included in a review package."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / 'vendor/fw203'
LICENSE_FILES = ('LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def provenance(vendor=VENDOR):
    return json.loads((vendor / 'PROVENANCE.json').read_text(encoding='utf-8-sig'))


def verify_file(data, spec):
    if len(data) != spec['bytes'] or digest(data) != spec['sha256']:
        raise ValueError(f"Original payload mismatch: {spec['path']}")
    return data


def read_verified_inputs(vendor=VENDOR):
    """Read only the declared inputs, validating the bytes that will be packaged."""
    files = {}
    for spec in provenance(vendor)['files']:
        relative = spec['path']
        path = vendor / relative
        if relative in files or not path.resolve().is_relative_to(vendor.resolve()):
            raise ValueError(f'Unexpected provenance path: {relative}')
        files[relative] = verify_file(path.read_bytes(), spec)
    return files
