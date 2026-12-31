"""Read the published, non-encrypted SMOD/MLCR containers as data only.

Format reference: yyffqq261020-yu/sony-a7c-fw203-adapter, smod.py,
commit cb6644f264fcaf77b4bd2fbc2a0c6b4bec4877d6 (PolyForm Noncommercial).
This independent reader never loads ARM code or opens a USB device.
"""
from dataclasses import dataclass, field
import struct


class FormatError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise FormatError(message)


def fnv1a(data):
    value = 0x811C9DC5
    for byte in data:
        value = ((value ^ byte) * 0x01000193) & 0xFFFFFFFF
    return value


def text(data, offset, size):
    raw = data[offset:offset + size]
    require(len(raw) == size and b'\0' in raw, 'Missing text terminator')
    content, padding = raw.split(b'\0', 1)
    require(not any(padding), 'Nonzero text padding')
    result = content.decode('utf-8')
    require(all(c.isprintable() for c in result), 'Nonprintable metadata')
    return result


@dataclass
class Container:
    kind: str
    code_start: int
    code_size: int
    metadata: dict
    checksums: list = field(default_factory=list)
    fields: list = field(default_factory=list)


def parse(data, verify=True):
    require(len(data) >= 20, 'Truncated container')
    if data[:4] == b'MLCR':
        magic, version, size, stored, entry = struct.unpack_from('<5I', data)
        require(version == 2 and 0 < size <= 65536 and size % 4 == 0, 'Invalid MLCR header')
        require(entry == 1 and len(data) == size + 20, 'Invalid MLCR size/entry')
        result = Container('MLCR', 20, size, {'version': version, 'entry': entry})
        result.checksums.append((12, 20, len(data)))
    elif data[:4] == b'SMOD':
        require(len(data) >= 68, 'Truncated SMOD')
        _, version, flags, name, size, _, bss, on, off, hooks = struct.unpack_from('<III32s6I', data)
        require(version == 2 and flags & ~60 == 0, 'Invalid SMOD version/flags')
        require(hooks <= 8 and size > 0 and size % 4 == 0 and size + bss <= 1048576, 'Invalid SMOD bounds')
        require(not (flags & 16 and flags & 32), 'Conflicting SMOD flags')
        require(all(v == 0 or v & 1 and v < size for v in (on, off)), 'Invalid entry offset')
        start = 68 + hooks * 40
        require(start + size <= len(data), 'Truncated SMOD code')
        hook_bytes = data[68:start]
        result = Container('SMOD', start, size, {'version': version, 'flags': flags, 'bss': bss, 'on': on, 'off': off, 'hooks_hex': hook_bytes.hex()})
        result.fields.append({'offset': 12, 'capacity': 31, 'source': text(data, 12, 32), 'role': 'title'})
        result.checksums.append((48, start, start + size))
        position = start + size
        if flags & 4:
            origin = position
            require(position + 8 <= len(data), 'Truncated relocation header')
            marker, libraries, relocations = struct.unpack_from('<IHH', data, position)
            require(marker == 0x31434C52 and 0 < libraries <= 8 and relocations <= 1024, 'Invalid relocation header')
            position += 8 + libraries * 32 + relocations * 4
            require(position + 4 <= len(data), 'Truncated relocation data')
            result.metadata['relocations_hex'] = data[origin:position].hex()
            result.checksums.append((position, origin, position))
            position += 4
        if flags & 32:
            origin = position
            require(position + 12 <= len(data), 'Truncated submenu header')
            marker, items, bss_offset, reserved, callback = struct.unpack_from('<IBBHI', data, position)
            require(marker == 0x554E4D53 and reserved == 0 and 1 <= items <= 8, 'Invalid submenu header')
            require(bss_offset + items <= bss and (callback == 0 or callback & 1 and callback < size), 'Invalid submenu callback')
            result.metadata['submenu_header_hex'] = data[position:position + 12].hex()
            position += 12
            for index in range(items):
                require(position + 136 <= len(data), 'Truncated submenu item')
                count, default, padding = struct.unpack_from('<BBH', data, position)
                require(2 <= count <= 6 and default < count and padding == 0, 'Invalid submenu item')
                result.metadata['submenu_item_' + str(index)] = (count, default, padding)
                result.fields.append({'offset': position + 4, 'capacity': 23, 'source': text(data, position + 4, 24), 'role': 'submenu-label'})
                for option in range(6):
                    offset = position + 28 + option * 18
                    value = text(data, offset, 18)
                    if option < count:
                        result.fields.append({'offset': offset, 'capacity': 17, 'source': value, 'role': 'submenu-option'})
                    else:
                        require(value == '', 'Nonempty inactive option')
                position += 136
            result.checksums.append((position, origin, position))
            position += 4
        require(position == len(data), 'Unexpected trailing data')
    else:
        raise FormatError('Unsupported container magic')
    if verify:
        for offset, start, end in result.checksums:
            require(struct.unpack_from('<I', data, offset)[0] == fnv1a(data[start:end]), 'Checksum mismatch')
    return result


def refresh_checksums(data, container):
    output = bytearray(data)
    for offset, start, end in container.checksums:
        struct.pack_into('<I', output, offset, fnv1a(output[start:end]))
    return bytes(output)


def changed_offsets(before, after):
    require(len(before) == len(after), 'File size changed')
    return {i for i, (a, b) in enumerate(zip(before, after)) if a != b}
