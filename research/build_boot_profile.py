"""Reproduce the reviewed v0.4.0 -> FW2.03 boot/runtime profile, offline."""
from pathlib import Path
import hashlib
import json
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from smod import repair_checksums, validate_payload
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / 'upstream/release/v0.3-sd-boot'
DONOR = ROOT / 'evidence/donor-v1.2.1/build_fw203'
FW = ROOT / 'firmware203/unpacked/firmware.tar_unpacked/0700_part_image/dev'


def sha(b): return hashlib.sha256(b).hexdigest()


def spec(name, edits=(), replacement=None):
    rel = 'payloads/boot_shell/' + name
    b = (UP / rel).read_bytes()
    validate_payload(rel, b)
    changes = []
    out = bytearray(b)
    for off, old, new, why in edits:
        if isinstance(old, int): old, new = struct.pack('<I', old), struct.pack('<I', new)
        assert b[off:off+len(old)] == old, (name, hex(off), b[off:off+len(old)].hex(), old.hex())
        assert len(old) == len(new)
        out[off:off+len(old)] = new
        changes.append(dict(offset=off, before=old.hex(), after=new.hex(), reason=why))
    result = repair_checksums(rel, bytes(out))
    obj = dict(path=rel, sha256_before=sha(b), sha256_after=sha(result), edits=changes)
    if replacement:
        data = (DONOR / replacement).read_bytes()
        assert b'39119_08.2026013101' in data and b'39119_05.2021111501' not in data
        dst = ROOT / 'support/fw203' / replacement
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        obj.update(sha256_after=sha(data), replacement_file=dst.relative_to(ROOT).as_posix(),
                   reason='Reuse the hash-pinned donor FW2.03 WBI-aware boot component; source in reference/fw202_src/boot. This intentionally includes bsa_server support/local-SD fallback.')
    return obj


def vread(path, v, n):
    with path.open('rb') as f:
        e=ELFFile(f)
        for s in e.iter_segments():
            if s['p_type']=='PT_LOAD' and s['p_vaddr'] <= v and v+n <= s['p_vaddr']+s['p_filesz']:
                f.seek(s['p_offset']+v-s['p_vaddr']); return f.read(n)
    raise ValueError(hex(v))


def main():
    view=FW/'nflasha15_unpacked/lib/viewUnified2.so'
    guard_pairs=[(0xdd4,0xe3a00e2e,0xe3060bc0),(0xe04,0xe3050308,0xe3060460),
        (0x10b0,0xe3a03e2e,0xe3063bc0),(0x111c,0xe3003718,0xe3063ff8),
        (0x1148,0xe3003cdc,0xe30735bc),(0x1174,0xe3053308,0xe3063460),
        (0x11a0,0xe3053388,0xe30634e0),(0x1478,0xe3058308,0xe3068460),
        (0x147c,0xe3055388,0xe30654e0),(0x1494,0xe3a09e2e,0xe3069bc0),
        (0x1498,0xe300e718,0xe306eff8),(0x149c,0xe3000cdc,0xe30705bc),
        (0x16a4,0xe30532d8,0xe3063430),(0x16e0,0xe3058308,0xe3068460),
        (0x170c,0xe3053358,0xe30634b0),(0x1740,0xe3055388,0xe30654e0)]
    guard_edits=[(*x, 'ARM immediate for view hook/rectangle offset; reference mlv2_guard.c A7C branch; exact donor guard cross-check') for x in guard_pairs]
    g=spec('mlv2_guard', guard_edits)
    assert g['sha256_after']==sha((DONOR/'mlv2_guard_compact.elf').read_bytes())
    for v, orig in [(0x800bc0,'044600af51b100f5c23303f52b731960'),(0x800ff8,'2de9f04f9bb006af044607f120004ff0'),(0x8015bc,'00f5c23303f52c732de9f043')]:
        assert vread(view,v,len(bytes.fromhex(orig)))==bytes.fromhex(orig)
    def mov(reg, imm, top=False):
        return struct.pack('<HH',(0xf2c0 if top else 0xf240)|(((imm>>11)&1)<<10)|((imm>>12)&15),(((imm>>8)&7)<<12)|(reg<<8)|(imm&255))
    opnew=mov(3,0x0c41)+mov(3,0x05e2,True)
    decoded=[(i.mnemonic,i.op_str) for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(opnew,0)]
    assert decoded==[('movw','r3, #0xc41'),('movt','r3, #0x5e2')]
    core=spec('core.bin', [
        (0x26c,0x16384550,0x16385f00,'MLV2_V1_ANCHOR from paired A7C headers; reference base 0x155e6000'),
        (0xa64,0x071a0ea0,0x071a5210,'g_pEvtMgr dynsym; core libObj reference base is 0x05d18000'),
        (0xa68,0x065b0b11,0x065b82e9,'EventC1Emhh dynsym + core reference base'),
        (0xa70,0x065b20bd,0x065b9895,'EventManager::push dynsym + core reference base'),
        (0xd34,0x15767c85,0x157681ed,'SetText source macro 0x181c84 -> 0x1821ec; Thumb bit preserved'),
        (0x2a90,0x15767c85,0x157681ed,'Second independently loaded SetText literal'),
        (0xa34,bytes.fromhex('a3f19c73a3f6cf13'),opnew,'Replace old anchor-derived operator new calculation with MOVW/MOVT 0x05e20c41; 8 bytes, same registers/flags and no layout change'),
    ])
    req=spec('mlv2.req', [
        (0x338,0x1576eb7d,0x1576f10d,'MLV2_SET_MODE_OFF 0x188b7c -> 0x18910c, source and target function identity'),
        (0x390,0x15de02f1,0x15de6bd1,'set_root continuation +0x11, paired hook bytes'),
        (0x394,0x15de02fd,0x15de6bdd,'set_root branch continuation +0x1d'),
        (0x3ac,0x15de0727,0x15de7007,'refresh continuation +0x0f'),
        (0x3e0,0x15de0ce5,0x15de75c5,'openLevel2Popup continuation +9'),
    ])
    # Reuse the published target driver delta, independently verify every stock
    # RTOS prologue and the gamma-site branch destination against the supplied image.
    old=(UP/'payloads/boot_shell/zvc_fl4.ko').read_bytes();new=(DONOR/'zvc_fl4_fw203.ko').read_bytes()
    assert len(old)==len(new)==14252
    edits=[]
    for off in range(0,len(old)-3,4):
        if old[off:off+4]!=new[off:off+4]:
            edits.append((off,old[off:off+4],new[off:off+4],'Published donor FW2.03 RTOS address/branch/prologue delta; stock patch sites checked in av-cam.bin'))
    ko=spec('zvc_fl4.ko',edits)
    assert ko['sha256_after']==sha(new)
    av=(FW/'nflasha3_unpacked/av-cam.bin').read_bytes(); load=0x635c6000
    checked=[]
    for n,a,o,l in [('gamma',0x63e3c01a,0x19b4,4),('pgamma',0x63e2f24c,0x19b8,14),('cave',0x63b9b968,0x19c6,12),('grid',0x63e00e84,0x19d2,12),('coord',0x63dfd206,0x19de,12)]:
        assert av[a-load:a-load+l]==new[o:o+l], (n,hex(a))
        checked.append(dict(site=n,address=hex(a),original=new[o:o+l].hex()))
    branch=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(new[0x19b0:0x19b4],0x63e3c01a))
    assert branch.mnemonic=='b.w' and branch.op_str=='#0x63b9b968'
    # v0.4.0 already has bsa_server/WBI support and plan_a_plus/sd-fsys-sync.
    # Preserve these shipped components; donor's older bootd lacks those paths.
    boot_specs=[]
    for name in ('a7c_preload.so','a7c_bootd.elf'):
        data=(UP/'payloads/boot_shell'/name).read_bytes()
        old=b'39119_05.2021111501';new=b'39119_08.2026013101'
        assert data.count(old)==1
        boot_specs.append(spec(name,[(data.index(old),old,new,'Exact same-length embedded firmware lock; retain shipped v0.4.0 bsa_server and plan_a_plus behavior')]))
    specs=[*boot_specs,core,req,g,ko]
    (ROOT/'profiles/boot-v040-fw203.json').write_text(json.dumps(dict(files=specs,rtos_originals=checked,limitations=[
        'Static prologue, branch and symbol checks do not prove firmware ABI or hardware behavior.',
        'Guard rectangle tables are initialized by firmware at runtime; static image contains zero table bytes. The guard retains original runtime validation.',
        'The two shipped v0.4.0 boot ELFs are retained with only their exact embedded firmware version changed. Their Linux syscall startup behavior still needs physical verification.',
        'No camera execution, driver loading or USB write was performed.'
    ]),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Wrote six-component boot profile; verified 3 guard hooks, 5 RTOS originals and gamma branch.')


if __name__=='__main__':main()
