"""SS-001: execute the real, syscall-free EventManager hook installer in Unicorn.

Research only. No camera or USB access. No external API is stubbed: execution is
limited to internal bytecode that reads/writes declared sandbox memory. The full
UI/audio lifecycle and real ELF loader state are explicitly outside this probe.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
import struct
import sys

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R4,
                              UC_ARM_REG_R5, UC_ARM_REG_SP, UC_ARM_REG_LR)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from smod import repair_checksums, validate_payload

MOD_REL = "sd_card_files/mods/ShutterSound.mod"
OLD = ROOT / "upstream/release/v0.3-sd-boot" / MOD_REL
PORTED = ROOT / "output/v0.4.0-fw203-final" / MOD_REL
LIB_REL = "unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib/libObj.so"
BASE = 0x00100000
REF_LIB = 0x05D00000
STACK = 0x00400000
RETURN = 0x00600000
MAGIC = 0x53533231
EVENT_PUSH_NAME = "_ZN12EventManager4pushEP5Eventb"
SEND_NAME = "_ZN3MWF6ObjPin4SendEjPNS_6ObjMsgE"
AUDIO_SLOTS = {200: {"send": 0x13D0264, "dlsym": 0x13D08D4, "wait": 0x13D0E04},
               203: {"send": 0x13D405C, "dlsym": 0x13D46D4, "wait": 0x13D4C0C}}
FACTS = {
    200: {"get_instance": 0x61CA71, "got": 0x13D04C0, "plt_lo": 0x1076B4,
          "plt_hi": 0x10F50C, "push": 0x89A0BD},
    203: {"get_instance": 0x617025, "got": 0x13D42BC, "plt_lo": 0x107E0C,
          "plt_hi": 0x10FD0C, "push": 0x8A1895},
}


def u32(value: int) -> int:
    return value & 0xFFFFFFFF


def word(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


@lru_cache(maxsize=2)
def official_facts(version: int) -> dict:
    """Bind the narrow candidate values to actual local official ELF metadata."""
    path = ROOT / f"firmware{version}" / LIB_REL
    with path.open("rb") as handle:
        elf = ELFFile(handle)
        plt = elf.get_section_by_name(".plt")
        symbols = elf.get_section_by_name(".dynsym")
        push = symbols.get_symbol_by_name(EVENT_PUSH_NAME)
        getter = symbols.get_symbol_by_name("_ZN2ux6wgtsys12WidgetSystem15sys_getInstanceEv")
        relocation = elf.get_section_by_name(".rel.plt")
        rel_symbols = elf.get_section(relocation["sh_link"])
        slots = [{"index": index, "offset": entry["r_offset"], "type": entry["r_info_type"]}
                 for index, entry in enumerate(relocation.iter_relocations())
                 if rel_symbols.get_symbol(entry["r_info_sym"]).name == EVENT_PUSH_NAME]
        result = {"get_instance": getter[0]["st_value"], "push": push[0]["st_value"],
                  "got": slots[0]["offset"], "plt_lo": plt["sh_addr"],
                  "plt_hi": plt["sh_addr"] + plt["sh_size"]}
        if result != FACTS[version] or len(slots) != 1 or slots[0]["type"] != 22:
            raise AssertionError((version, result, slots))
        handle.seek(0)
        result.update(elf_header=handle.read(4096), relocation=slots[0], path=str(path))
        return result


def candidate_bytes(data: bytes, *, base_only: bool = False,
                    audio_got: bool = True) -> tuple[bytes, list[dict]]:
    """Create an in-memory, explicitly incomplete research candidate; no output mod."""
    info = validate_payload(MOD_REL, data)
    code = info["code_offset"]
    entries = [
        (0x25C, 0xFF9E358F, u32(-FACTS[203]["get_instance"]),
         "The relocated WidgetSystem anchor must subtract its target RVA, not its FW2.00 RVA."),
        (0x40C, FACTS[200]["got"], FACTS[203]["got"], "Exact EventManager::push R_ARM_JUMP_SLOT."),
        (0x410, FACTS[200]["plt_lo"], FACTS[203]["plt_lo"], "Actual libObj .plt lower bound."),
        (0x414, FACTS[200]["plt_hi"], FACTS[203]["plt_hi"], "Actual libObj .plt upper bound."),
        (0x418, FACTS[200]["push"], FACTS[203]["push"], "Exact exported EventManager::push Thumb RVA."),
        (0x18CC, 0x1418F249, 0x74E8F648,
         "MOVW r4,#0x9118 -> #0x8fe8: FW2.03 im.elf osal_wai_sem_tmo ARM PLT; stale entry reaches dlopen GOT."),
    ]
    if audio_got:
        entries += [
            (0x11C8, 0x13D0264, 0x13D405C, "Audio maps validation lower GOT bound: exact MWF::ObjPin::Send slot."),
            (0x11CC, 0x13D0E08, 0x13D4C10, "Audio maps validation upper bound: exclusive end of semaphore slot."),
            (0x1E1C, 0x13D0268, 0x13D4060, "Audio installer: exclusive end of MWF::ObjPin::Send GOT slot."),
            (0x1E20, 0x13D0E08, 0x13D4C10, "Audio installer: exclusive end of semaphore GOT slot."),
            (0x1E24, 0x13D08D4, 0x13D46D4, "Audio resolver: exact dlsym R_ARM_JUMP_SLOT."),
            (0x1E28, 0x13D08D8, 0x13D46D8, "Audio resolver: exclusive end of dlsym GOT slot."),
            (0x1E38, 0x13D0264, 0x13D405C, "Audio installer: exact MWF::ObjPin::Send R_ARM_JUMP_SLOT."),
            (0x1E3C, 0x13D0E04, 0x13D4C0C, "Audio installer: exact osal_wai_sem_tmo R_ARM_JUMP_SLOT."),
        ]
    changes = []
    out = bytearray(data)
    for offset, before, after, reason in entries[:1] if base_only else entries:
        if word(data, code + offset) != before:
            raise AssertionError((hex(offset), hex(word(data, code + offset)), hex(before)))
        struct.pack_into("<I", out, code + offset, after)
        changes.append({"offset": code + offset, "before": struct.pack("<I", before).hex(),
                        "after": struct.pack("<I", after).hex(), "reason": reason})
    return repair_checksums(MOD_REL, bytes(out)), changes


@lru_cache(maxsize=2)
def audio_facts(firmware: int) -> dict:
    path = ROOT / f"firmware{firmware}" / LIB_REL
    with path.open("rb") as handle:
        elf = ELFFile(handle)
        rel = elf.get_section_by_name(".rel.plt")
        syms = elf.get_section(rel["sh_link"])
        names = {SEND_NAME: "send", "dlsym": "dlsym", "osal_wai_sem_tmo": "wait"}
        slots = {names[syms.get_symbol(r["r_info_sym"]).name]: r["r_offset"]
                 for r in rel.iter_relocations() if syms.get_symbol(r["r_info_sym"]).name in names}
        if slots != AUDIO_SLOTS[firmware]:
            raise AssertionError((firmware, slots))
        loads = [(seg["p_vaddr"], seg["p_vaddr"] + seg["p_filesz"], seg["p_flags"])
                 for seg in elf.iter_segments() if seg["p_type"] == "PT_LOAD"]
    dlpath = ROOT / f"firmware{firmware}" / LIB_REL.replace("nflasha15_unpacked/lib/libObj.so", "nflasha7_unpacked/lib/libdl-2.11.2.so")
    with dlpath.open("rb") as handle:
        elf = ELFFile(handle)
        symbol = elf.get_section_by_name(".dynsym").get_symbol_by_name("dlsym")[0]
        if symbol["st_value"] != 0xC49:
            raise AssertionError((firmware, symbol["st_value"]))
    return {"slots": slots, "loads": loads, "dlsym_rva": 0xC49}


class CallbackProbe:
    """Real module instructions plus official header and controlled GOT memory."""

    def __init__(self, data: bytes, firmware: int, bias: int = 0, *, unresolved_plt: bool = False,
                 readable_wrong_base: bool = True):
        self.info = validate_payload(MOD_REL, data)
        self.facts = official_facts(firmware)
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        self.pages = set()
        self.library = u32(REF_LIB + bias)
        self.state = BASE + self.info["code_size"]
        self.wrapper = BASE + 0x1455
        self.event_slot = self.library + self.facts["got"]
        self.original = (self.library + self.facts["plt_lo"] + 20
                         if unresolved_plt else self.library + self.facts["push"])
        self.returned = False
        self.observed = []
        code = bytearray(data[self.info["code_offset"]:self.info["code_offset"] + self.info["code_size"]])
        for entry in self.info["rlc"]["relocations"]:
            struct.pack_into("<I", code, entry["offset"], u32(entry["value"] + bias))
        self.map(BASE, self.info["code_size"] + self.info["bss_size"])
        self.uc.mem_write(BASE, bytes(code))
        self.map(STACK, 4096)
        self.map(RETURN, 4096)
        self.map(self.library, 4096)
        self.uc.mem_write(self.library, self.facts["elf_header"])
        # The stale old slot is now a different relocation in FW2.03. Its actual
        # resolved value is unknown. A declared sentinel distinguishes its writes
        # from writes to the exact target EventManager slot; no function executes.
        self.stale_slot = self.library + FACTS[200]["got"]
        self.map(self.stale_slot, 4)
        self.write(self.stale_slot, 0x12345679)
        self.map(self.event_slot, 4)
        self.write(self.event_slot, self.original)
        wrong_base = u32(self.library + FACTS[203]["get_instance"] - FACTS[200]["get_instance"])
        if readable_wrong_base:
            self.map(wrong_base, 4)  # Zero sandbox bytes, explicitly not an observed camera mapping.

        def stop(uc, address, size, user_data):
            self.observed.append(address - BASE if BASE <= address < self.state else address)
            if address == RETURN:
                self.returned = True
                uc.emu_stop()

        self.uc.hook_add(UC_HOOK_CODE, stop)

    def map(self, address: int, size: int) -> None:
        for page in range(address & ~4095, (address + size + 4095) & ~4095, 4096):
            if page not in self.pages:
                self.uc.mem_map(page, 4096)
                self.pages.add(page)

    def read(self, address: int) -> int:
        return struct.unpack("<I", self.uc.mem_read(address, 4))[0]

    def write(self, address: int, value: int) -> None:
        self.uc.mem_write(address, struct.pack("<I", u32(value)))

    def call(self, offset: int, arg: int = 1) -> int:
        self.uc.reg_write(UC_ARM_REG_SP, STACK + 4080)
        self.uc.reg_write(UC_ARM_REG_LR, RETURN | 1)
        self.uc.reg_write(UC_ARM_REG_R0, arg)
        self.returned = False
        self.uc.emu_start((BASE + offset) | 1, RETURN + 2, timeout=500000, count=20000)
        if not self.returned:
            raise AssertionError("Internal function exceeded its declared probe boundary")
        return self.uc.reg_read(UC_ARM_REG_R0)

    def lifecycle_prefix(self, *, initialized: bool) -> dict:
        """Execute the actual selector/memzero, then STOP before SD scan 0x1fd8.

        This does not stub the scan, audio hooks, or widget constructors, and does
        not claim execution of an entire menu click.
        """
        if initialized:
            self.write(self.state + 0x14, MAGIC)
            self.write(self.state + 0x18, 1)
            self.write(self.state + 0x104, 0x00800100)
        reached = []

        def boundary(uc, address, size, user_data):
            if address == BASE + 0x1FD8:
                reached.append(address)
                uc.emu_stop()

        hook = self.uc.hook_add(UC_HOOK_CODE, boundary)
        self.observed.clear()
        self.uc.reg_write(UC_ARM_REG_SP, STACK + 4080)
        self.uc.reg_write(UC_ARM_REG_LR, RETURN | 1)
        self.uc.reg_write(UC_ARM_REG_R0, 1)
        self.uc.emu_start(BASE + 0x2B71, RETURN + 2, timeout=500000, count=150000)
        self.uc.hook_del(hook)
        if not reached:
            raise AssertionError("Lifecycle prefix did not reach the declared SD-scan boundary")
        return {"initialization_branch": 0x2C06 in self.observed,
                "reuse_branch": 0x2BC4 in self.observed,
                "state_magic": self.read(self.state + 0x14),
                "stopped_before": "SD scan at code+0x1fd8; no scan or later lifecycle execution"}


def wait_handoff(data: bytes, firmware: int, *, saved_original: bool = False) -> dict:
    """Run the real Thumb wrapper and the actual official im.elf ARM PLT.

    GOT values are declared sandbox control inputs. Stop BEFORE the target
    function's first instruction. Neither dlopen nor the semaphore implementation
    is stubbed or executed; this only establishes the actual call destination and
    forwarded registers in the unresolved/cached branches.
    """
    probe = CallbackProbe(data, firmware)
    path = ROOT / f"firmware{firmware}" / LIB_REL.replace("lib/libObj.so", "bin/im.elf")
    with path.open("rb") as handle:
        elf = ELFFile(handle)
        for segment in elf.iter_segments():
            if segment["p_type"] == "PT_LOAD":
                probe.map(segment["p_vaddr"], segment["p_memsz"])
                probe.uc.mem_write(segment["p_vaddr"], segment.data())
        relocations = elf.get_section_by_name(".rel.plt")
        symbols = elf.get_section(relocations["sh_link"])
        got = {symbols.get_symbol(entry["r_info_sym"]).name: entry["r_offset"]
               for entry in relocations.iter_relocations()}
    destinations = {0x00700000: "osal_wai_sem_tmo", 0x00710000: "dlopen"}
    for address, symbol in destinations.items():
        probe.map(address, 4096)
        probe.write(got[symbol], address)
    if saved_original:
        probe.write(probe.state + 0x9C, 0x00700000)
    # state+0x7c remains zero: the pending-audio drain is outside this probe.
    args = [0x1234, 17, 0xAABBCCDD, 0x11223344]
    from unicorn.arm_const import UC_ARM_REG_R3, UC_ARM_REG_CPSR
    regs = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
    for register, value in zip(regs, args):
        probe.uc.reg_write(register, value)
    probe.uc.reg_write(UC_ARM_REG_SP, STACK + 4080)
    probe.uc.reg_write(UC_ARM_REG_LR, RETURN | 1)
    seen = []
    handoff = []

    def boundary(uc, address, size, user_data):
        seen.append(address)
        if address in destinations:
            handoff.append({"symbol": destinations[address], "address": hex(address),
                            "args": [uc.reg_read(reg) for reg in regs],
                            "thumb_mode": bool(uc.reg_read(UC_ARM_REG_CPSR) & 0x20)})
            uc.emu_stop()

    hook = probe.uc.hook_add(UC_HOOK_CODE, boundary)
    probe.uc.emu_start(BASE + 0x18C1, RETURN + 2, timeout=500000, count=1000)
    probe.uc.hook_del(hook)
    if len(handoff) != 1:
        raise AssertionError((firmware, seen, handoff))
    return {"firmware": firmware, "cached_original": saved_original, "input_args": args,
            "handoff": handoff[0], "instruction_count": len(seen) - 1,
            "arm_plt_trace": [hex(address) for address in seen if 0x8000 <= address < 0xD000],
            "got": {symbol: hex(got[symbol]) for symbol in destinations.values()},
            "external_function_instructions_executed": 0,
            "limitations": "Pending-audio flag is zero; target function body and real semaphore timing are not executed."}


def audio_resolver_handoff(data: bytes, firmware: int, bias: int = 0) -> dict:
    """Execute real bounds/slot selection instructions up to the first dlsym call.

    Declared inputs represent a valid process-map selection and a resolved dlsym
    pointer. Stop before external lookup or error logging. Record actual emulated
    memory reads, not just constants computed by this Python probe.
    """
    probe = CallbackProbe(data, firmware, bias)
    facts = audio_facts(firmware)
    library = probe.library
    dlbase = 0x20000000
    pointer = dlbase + facts["dlsym_rva"]
    stack = STACK + 2048
    rx_end = library + next(end for start, end, flags in facts["loads"] if flags & 1)
    rw = next((library + (start & ~4095), library + ((end + 4095) & ~4095))
              for start, end, flags in facts["loads"] if flags & 2)
    for name in ("send", "dlsym", "wait"):
        for version in (200, 203):
            address = library + AUDIO_SLOTS[version][name]
            probe.map(address, 4)
            probe.write(address, 0x12345679)
    probe.write(library + facts["slots"]["dlsym"], pointer)
    probe.uc.reg_write(UC_ARM_REG_R4, library)
    probe.uc.reg_write(UC_ARM_REG_SP, stack)
    probe.uc.reg_write(UC_ARM_REG_LR, RETURN | 1)
    for offset, value in [(0x20, rx_end), (0x24, rw[0]), (0x28, rw[1]), (0x2C, dlbase)]:
        probe.write(stack + offset, value)
    stops, reads, trace = [], [], []
    relevant = {library + slots[name] for slots in AUDIO_SLOTS.values() for name in slots}

    def memory_read(uc, access, address, size, value, user_data):
        if address in relevant:
            reads.append({"address": hex(address), "rva": hex(address - library), "size": size})

    def boundary(uc, address, size, user_data):
        trace.append(address - BASE)
        if address in (BASE + 0x1C6E, BASE + 0x1C8C, BASE + 0x1C9A):
            stops.append(address - BASE)
            uc.emu_stop()

    memhook = probe.uc.hook_add(UC_HOOK_MEM_READ, memory_read)
    codehook = probe.uc.hook_add(UC_HOOK_CODE, boundary)
    probe.uc.emu_start(BASE + 0x1C2D, RETURN + 2, timeout=500000, count=1000)
    probe.uc.hook_del(memhook)
    probe.uc.hook_del(codehook)
    if len(stops) != 1:
        raise AssertionError((firmware, trace, stops))
    return {"firmware": firmware, "bias": bias, "stop_code_offset": hex(stops[0]),
            "outcome": {0x1C6E: "bounds-rejected", 0x1C8C: "dlsym-slot-rejected", 0x1C9A: "before-first-dlsym"}[stops[0]],
            "send_slot_rva": hex(probe.read(stack + 4) - library),
            "wait_slot_rva": hex(probe.read(stack + 8) - library),
            "actual_got_memory_reads": reads,
            "selected_dlsym": hex(probe.uc.reg_read(UC_ARM_REG_R5)),
            "expected_dlsym": hex(pointer), "instruction_count": len(trace) - 1,
            "external_api_instructions_executed": 0,
            "limitations": "Process-map output and GOT pointers are controlled inputs. Full /proc scan, dlsym, audio initialization and later hook stores are not executed."}


def latency_report(old: bytes, ported: bytes, candidate: bytes) -> dict:
    """Reproducible instruction counts, explicitly not elapsed camera timing."""
    counts, waits = [], []
    for label, data, firmware in [("original-fw200", old, 200), ("ported-fw203-broken", ported, 203),
                                   ("fourteen-site-candidate", candidate, 203)]:
        for unresolved in (False, True):
            probe = CallbackProbe(data, firmware, unresolved_plt=unresolved)
            for attempt in (1, 2):
                probe.observed.clear()
                result = probe.call(0x398)
                counts.append({"case": label, "plt_unresolved": unresolved, "attempt": attempt,
                               "instructions_including_return_boundary": len(probe.observed),
                               "return": hex(result), "external_api_calls": 0})
        for cached in (False, True):
            result = wait_handoff(data, firmware, saved_original=cached)
            result["case"] = label
            waits.append(result)
    return {"event_hook_installer_counts": counts, "semaphore_wrapper_handoffs": waits,
            "candidate_sha256": hashlib.sha256(candidate).hexdigest(),
            "limitations": ["Instruction counts are deterministic control-flow measurements, not camera timing.",
                            "Pending-audio drain flag is zero in semaphore probes.",
                            "No audio rendering, syscall, complete click, real semaphore wait, real dlopen, or ordinary Mods navigation is executed."]}


def main() -> None:
    old, ported = OLD.read_bytes(), PORTED.read_bytes()
    candidate, edits = candidate_bytes(ported)
    base_only, _ = candidate_bytes(ported, base_only=True)
    results = []
    for bias in (0, 0x10000):
        for label, data, version in [("original-fw200", old, 200), ("ported-fw203-before", ported, 203),
                                      ("base-only-incomplete", base_only, 203), ("fourteen-site-candidate", candidate, 203)]:
            probe = CallbackProbe(data, version, bias)
            base = probe.call(0x250)
            first = probe.call(0x398)
            first_slot = probe.read(probe.event_slot)
            second = probe.call(0x398)
            results.append({"case": label, "bias": bias, "actual_library": hex(probe.library),
                            "derived_library": hex(base), "first_result": hex(first), "second_result": hex(second),
                            "correct_event_slot_after_first": hex(first_slot),
                            "correct_event_slot_after_second": hex(probe.read(probe.event_slot)),
                            "stale_slot_after_second": hex(probe.read(probe.stale_slot)),
                            "hook_active": probe.read(probe.state + 0xCC),
                            "saved_original": hex(probe.read(probe.state + 0xA0)),
                            "expected_wrapper": hex(probe.wrapper)})
    profile = {"schema": 1, "research_only": True, "deployment_blocked": True, "issue": "SS-001",
               "files": [{"path": MOD_REL, "sha256_before": hashlib.sha256(ported).hexdigest(),
                          "sha256_after": hashlib.sha256(candidate).hexdigest(), "edits": edits}],
               "unresolved": ["Candidate fixes five EventManager/base literals, one im.elf semaphore PLT instruction and eight audio GOT/boundary literals.",
                              "Dynamic audio hooks, pending audio drain and real wait timing remain unverified.",
                              "Full first/second click, widgets, audio and hardware crash are not reproduced.",
                              "SS-001 hold remains in effect; no production profile or output was changed."]}
    (ROOT / "research/ss001_candidate_profile.json").write_text(json.dumps(profile, indent=2), encoding="utf8")
    facts = {str(version): {key: value for key, value in official_facts(version).items() if key != "elf_header"}
             for version in (200, 203)}
    waits = [wait_handoff(data, firmware, saved_original=cached)
             for data, firmware in [(old, 200), (ported, 203), (candidate, 203)]
             for cached in (False, True)]
    six_site, _ = candidate_bytes(ported, audio_got=False)
    audio = []
    for label, data, firmware in [("original-fw200", old, 200), ("ported-fw203-broken", ported, 203),
                                   ("six-site-incomplete", six_site, 203), ("fourteen-site-candidate", candidate, 203)]:
        for bias in (0, 0x10000):
            record = audio_resolver_handoff(data, firmware, bias)
            record["case"] = label
            audio.append(record)
    (ROOT / "evidence/ss001-callback-probe.json").write_text(json.dumps(
        {"firmware_facts": facts, "results": results, "semaphore_handoffs": waits,
         "audio_resolver_handoffs": audio, "external_api_stubs": 0,
         "limitations": profile["unresolved"]}, indent=2), encoding="utf8")
    (ROOT / "evidence/ss001-callback-latency.json").write_text(
        json.dumps(latency_report(old, ported, candidate), indent=2), encoding="utf8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
