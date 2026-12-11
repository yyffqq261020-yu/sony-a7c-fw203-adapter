"""Combine reviewed component profiles; no camera operations."""
from pathlib import Path
import json
import hashlib
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from adapter import apply_bytes
def main():
    boot=json.loads((ROOT/'profiles/boot-v040-fw203.json').read_text(encoding='utf8'))
    mods=json.loads((ROOT/'profiles/smod-v040-fw203.json').read_text(encoding='utf8'))
    fsys=json.loads((ROOT/'profiles/fsys-v040-fw203.json').read_text(encoding='utf8'))
    specs=boot['files']+mods['files']
    for extra in fsys['files']:
        index=next(i for i,spec in enumerate(specs) if spec['path']==extra['path'])
        original=specs[index]
        raw=(ROOT/'upstream/release/v0.3-sd-boot'/original['path']).read_bytes()
        intermediate=apply_bytes(raw,original)
        final=apply_bytes(intermediate,extra)
        checksum=12 if original['path'].endswith('core.bin') else 48
        merged=[e for e in original['edits'] if e['offset']!=checksum]
        occupied={o for e in merged for o in range(e['offset'],e['offset']+len(bytes.fromhex(e['before'])))}
        for edit in extra['edits']:
            if edit['offset']==checksum:continue
            old=bytes.fromhex(edit['before']);off=edit['offset']
            assert raw[off:off+len(old)]==old, (original['path'],hex(off),'unexpected staged preimage')
            assert not occupied.intersection(range(off,off+len(old))), 'Overlapping semantic edits'
            occupied.update(range(off,off+len(old)))
            merged.append(edit)
        combined=dict(original,edits=sorted(merged,key=lambda e:e['offset']),sha256_after=extra['sha256_after'],intermediate_sha256=original['sha256_after'])
        assert apply_bytes(raw,combined)==final
        specs[index]=combined
    path='sd_card_files/ZVC/a7c_extra_11.bin'
    h=hashlib.sha256((ROOT/'upstream/release/v0.3-sd-boot'/path).read_bytes()).hexdigest()
    profile=dict(schema=1,profile_id='ilce7c-v0.4.0-fw203-local-1',source_firmware='39119_05.2021111501',
        target_firmware='39119_08.2026013101',source_release='waisiwei17/sony-a7c-open-plugin v0.4.0',
        upstream_commit='953e7a5a0a4f5737d0cf2e9d2b463e5134f8742c',
        reference_commit='631068c03e4a43734347eb66503d55797da798a6',
        files=specs+[dict(path=path,sha256_before=h,sha256_after=h,edits=[])],
        unresolved=mods['unknowns']+fsys['unknowns'], limitations=mods['runtime_unknowns']+fsys['runtime_unknowns']+boot['limitations']+[
          'The core V1 anchor uses RW tail-page padding inferred from ELF layout; live mapping, initial state and other-mod occupancy remain physical-camera checks.',
          'Jiritsu transport and persistent installation are offline/mock tested only, not physically verified on this camera.',
          'New releases reuse only unchanged hash-pinned components. Changed code stops for profile review; there is no universal firmware delta.',
          'All upstream notices and licenses are preserved; this build is for local noncommercial research.'
        ])
    (ROOT/'profiles/v0.4.0-fw203.json').write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Combined',len(profile['files']),'artifacts;',sum(len(f.get('edits',[])) for f in profile['files']),'edits;',len(profile['unresolved']),'unresolved static items.')
if __name__=='__main__':main()
