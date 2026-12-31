"""Bounded ARMv7-A guest for the offline FW 2.03 localization tests."""
import hashlib
import struct

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from unicorn import (
    UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_INVALID,
    UC_MEM_FETCH_UNMAPPED, UC_MEM_READ_UNMAPPED, UC_MEM_WRITE_UNMAPPED,
    UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE, Uc, UcError,
)
from unicorn import arm_const as reg

PAGE_SIZE = 4096
IMAGE_END = 0x10080000
ARENA = 0x30000000
ARENA_SIZE = 0x500000
STACK = 0x70000000
STACK_SIZE = 0x20000
RETURN = 0x71000000
REGISTERS = tuple(getattr(reg, f'UC_ARM_REG_R{i}') for i in range(13))
MAX_INSTRUCTIONS = 1_000_000
MAX_MICROSECONDS = 3_000_000
BAD_ACCESS = {
    UC_MEM_FETCH_UNMAPPED: 'fetch',
    UC_MEM_READ_UNMAPPED: 'read',
    UC_MEM_WRITE_UNMAPPED: 'write',
}


def rounded(size):
    return (size + PAGE_SIZE - 1) & ~(PAGE_SIZE - 1)


class ArmGuest:
    """Guest syscalls and external calls go only to explicit in-memory fixtures."""

    def __init__(self, image, *, bss_size=0, files=None, stop_at_boundary=False):
        self.image = image
        self.base = IMAGE_END - len(image)
        self.bss_size = bss_size
        self.files = dict(files or {})
        self.handles = {}
        self.next_fd = 10
        self.stop_at_boundary = stop_at_boundary
        self.boundary = None
        self.stub_handlers = {}
        self.stub_pages = set()
        self.trace = []
        self.syscalls = []
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        # Unicorn exposes an ARMv7-A Cortex-A9 model, not the camera's full SoC.
        self.uc.ctl_set_cpu_model(reg.UC_CPU_ARM_CORTEX_A9)
        code_size = rounded(len(image))
        self.uc.mem_map(IMAGE_END - code_size, code_size, UC_PROT_READ | UC_PROT_EXEC)
        self.uc.mem_write(self.base, image)
        if bss_size:
            self.uc.mem_map(IMAGE_END, rounded(bss_size), UC_PROT_READ | UC_PROT_WRITE)
        self.uc.mem_map(ARENA, ARENA_SIZE, UC_PROT_READ | UC_PROT_WRITE)
        self.uc.mem_map(STACK, STACK_SIZE, UC_PROT_READ | UC_PROT_WRITE)
        self.uc.mem_map(RETURN, PAGE_SIZE, UC_PROT_READ | UC_PROT_EXEC)
        self.uc.hook_add(UC_HOOK_CODE, self._instruction)
        self.uc.hook_add(UC_HOOK_INTR, self._interrupt)
        self.uc.hook_add(UC_HOOK_MEM_INVALID, self._invalid_access)
        self.allocation = ARENA

    def put(self, data):
        address = self.allocation
        self.allocation += (len(data) + 15) & ~15
        if self.allocation > ARENA + ARENA_SIZE:
            raise AssertionError('Fixture arena exhausted')
        self.uc.mem_write(address, bytes(data))
        return address

    def add_text_sink(self, entry, sink):
        address = entry & ~1
        if not entry & 1 or self.base <= address < IMAGE_END:
            raise AssertionError('Text sink must be an external Thumb address')
        page = address & ~(PAGE_SIZE - 1)
        if page not in self.stub_pages:
            self.uc.mem_map(page, PAGE_SIZE, UC_PROT_READ | UC_PROT_EXEC)
            self.stub_pages.add(page)
        self.uc.mem_write(address, b'\x70\x47')  # bx lr, no firmware renderer
        self.stub_handlers[address] = sink

    def c_string(self, address, limit=256):
        result = bytearray()
        for offset in range(limit):
            value = self.uc.mem_read(address + offset, 1)[0]
            if not value:
                return bytes(result).decode('utf-8')
            result.append(value)
        raise AssertionError(f'Unterminated guest string within {limit} bytes')

    def _instruction(self, uc, address, size, _):
        if self.base <= address < IMAGE_END and address + size <= IMAGE_END:
            self.trace.append(address - self.base)
            return
        if address in self.stub_handlers:
            self.stub_handlers[address](self, uc.reg_read(REGISTERS[0]), uc.reg_read(REGISTERS[1]))
            return
        raise AssertionError(f'Execution escaped mapped image at {address:#x}')

    def _invalid_access(self, _uc, access, address, size, _value, _):
        if self.stop_at_boundary and access in BAD_ACCESS:
            self.boundary = (BAD_ACCESS[access], address, size)
        return False

    def _interrupt(self, uc, number, _):
        pc = uc.reg_read(reg.UC_ARM_REG_PC)
        if number != 2 or bytes(uc.mem_read(pc - 2, 2)) != b'\x00\xdf':
            raise AssertionError(f'Unexpected ARM interrupt {number}')
        operation = uc.reg_read(reg.UC_ARM_REG_R7)
        if self.stop_at_boundary:
            self.boundary = ('svc', operation)
            uc.emu_stop()
            return
        arg0, arg1, arg2 = (uc.reg_read(register) for register in REGISTERS[:3])
        if operation == 5:  # open
            path = self.c_string(arg0)
            self.syscalls.append(('open', path, arg1))
            if path == '/tmp_bt/mods/mod_loader.log':
                result = -2  # no simulated log destination
            elif arg1 == 0 and path in self.files:
                result = self.next_fd
                self.next_fd += 1
                self.handles[result] = (path, 0)
            else:
                raise AssertionError(f'Unexpected guest open: {path!r} flags={arg1:#x}')
        elif operation == 3:  # read
            path, position = self.handles[arg0]
            data = self.files[path][position:position + arg2]
            uc.mem_write(arg1, data)
            self.handles[arg0] = (path, position + len(data))
            self.syscalls.append(('read', path, position, arg2, len(data)))
            result = len(data)
        elif operation == 19:  # lseek
            path, _position = self.handles[arg0]
            if arg2 != 0 or arg1 > len(self.files[path]):
                raise AssertionError('Unexpected guest seek')
            self.handles[arg0] = (path, arg1)
            self.syscalls.append(('seek', path, arg1))
            result = arg1
        elif operation == 6:  # close
            path, _position = self.handles.pop(arg0)
            self.syscalls.append(('close', path))
            result = 0
        else:
            raise AssertionError(f'Unexpected guest syscall {operation}')
        uc.reg_write(REGISTERS[0], result & 0xffffffff)

    def call(self, offset, *args):
        if offset & 1 or not 0 <= offset < len(self.image):
            raise AssertionError('Invalid Thumb entry offset')
        decoder = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
        if not next(decoder.disasm(self.image[offset:offset + 4], offset, 1), None):
            raise AssertionError('Entry does not decode as Thumb')
        self.boundary = None
        self.trace.clear()
        self.syscalls.clear()
        for i, register in enumerate(REGISTERS):
            self.uc.reg_write(register, args[i] if i < len(args) else 0)
        self.uc.reg_write(reg.UC_ARM_REG_SP, STACK + STACK_SIZE - 32)
        self.uc.reg_write(reg.UC_ARM_REG_LR, RETURN | 1)
        try:
            self.uc.emu_start((self.base + offset) | 1, RETURN, MAX_MICROSECONDS, MAX_INSTRUCTIONS)
        except UcError:
            if self.boundary is None:
                raise
        if self.boundary is None and self.uc.reg_read(reg.UC_ARM_REG_PC) != RETURN:
            raise AssertionError('Guest did not return before its execution limit')
        if self.handles:
            raise AssertionError('Guest left fixture handles open')
        return self.uc.reg_read(REGISTERS[0])

    def trace_digest(self):
        return hashlib.sha256(struct.pack('<' + 'I' * len(self.trace), *self.trace)).hexdigest()
