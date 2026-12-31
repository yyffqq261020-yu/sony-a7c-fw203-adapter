"""Partial ARM checks against the unchanged v1.2.0 loader; no camera I/O."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools'), str(ROOT / 'tests')]
from build_sd import read_release_inputs
from localize import build_language
from formats import parse


def validate(original):
    import arm_checks as arm
    core = arm.body(original['boot/core.bin'], parse(original['boot/core.bin']))
    source_mods = {k:d for k,d in original.items() if k.endswith('.mod')}
    baseline = {k:arm.parse_module(core,k,d,0x10000) for k,d in source_mods.items()}
    result = {'loader_sha256':hashlib.sha256(original['boot/core.bin']).hexdigest(), 'languages':{}}
    for lang in ('es','en'):
        translated = build_language(lang, original)[0]
        modules = {k:d for k,d in translated.items() if k.endswith('.mod')}
        states = {k:arm.parse_module(core,k,d,0x10000) for k,d in modules.items()}
        for key in modules:
            arm.compare_records(key,baseline[key],states[key],modules[key])
        # Back/status/empty-state text belongs to the unchanged English loader.
        menus = arm.menu_scenarios('en',core,modules,states)
        entries = 0
        for key,data in source_mods.items():
            spec = parse(data)
            for entry,enabled in [('on',1),('off',0)]:
                if not spec.metadata[entry]:continue
                offset = spec.metadata[entry] & ~1
                look = key.endswith('/LookPicker.mod') and entry == 'on'
                first = arm.entry_prefix(data,offset,enabled,look_names=look)
                second = arm.entry_prefix(modules[key],offset,enabled,look_names=look)
                first.pop('raw_instructions'); second.pop('raw_instructions')
                arm.check_equal(first,second,lang+' '+key+' '+entry)
                entries += 1
        result['languages'][lang] = {'parsed_modules':len(states),'menu_scenarios':menus,'entry_prefixes':entries}
    result['limits'] = 'Mocked text sink/SD and firmware boundaries; not a full boot, Sony renderer or physical recovery test.'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--main',required=True,type=Path)
    parser.add_argument('--optional',required=True,type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(read_release_inputs(args.main,args.optional)),indent=2))
