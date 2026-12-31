"""Execute the pinned FW 2.03 ARM routines with explicit fixtures and no device."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone
import unicorn
from arm_guest import ArmGuest, IMAGE_END

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from formats import parse
from localize import LANGUAGES, build_language, catalog

CORE = 'boot/core.bin'
CORE_FNV = 0x406
CORE_PARSE_MOD = 0x1454
CORE_REFRESH_ROWS = 0x0b20
CORE_TEXT_SINK = 0x157681ed
MOD_SIZE = 0x644
CONTEXT_SIZE = 0x13be0
MOD_TABLE = 0x528
VIEW_COUNT = 0x13a34
VIEW_MAP = 0x13a98
SUBMENU_RECORDS = 0x204
SUBMENU_VALUES = 0x1f8
LOOK_NAMES = 0x110c
LOOK_NAME_COUNT = 19
LOOK_NAME_SIZE = 32
LOOK_NAMES_IN_FILE = 27140
LOOK_NAME_SOURCE_SIZE = 24
LOOK_TEXT_COPY = range(0x228, 0x2ac)


def body(data, spec):
    return data[spec.code_start:spec.code_start + spec.code_size]


def check_equal(actual, expected, context):
    if actual != expected:
        raise AssertionError(f'{context}: expected {expected!r}, got {actual!r}')


def synthetic_maps(spec, bias):
    """The loader sees only library names and address ranges from the release table."""
    if not spec.metadata['flags'] & 4:
        return b''
    table = bytes.fromhex(spec.metadata['relocations_hex'])
    libraries = struct.unpack_from('<H', table, 4)[0]
    lines = []
    for index in range(libraries):
        start, end, raw_name = struct.unpack_from('<II24s', table, 8 + index * 32)
        name = raw_name.split(b'\0', 1)[0].decode('ascii')
        lines.append(f'{start + bias:08x}-{end + bias:08x} r-xp 00000000 00:00 1 /fixture/{name}\n')
    return ''.join(lines).encode('ascii')


def parse_module(core, relative, data, bias, *, accepted=True):
    info = parse(data, verify=accepted)
    path = '/fixture/' + Path(relative).name
    guest = ArmGuest(core, files={path: data, '/proc/self/maps': synthetic_maps(info, bias)})
    filename = guest.put(path.encode('ascii') + b'\0')
    record = guest.put(b'\xff' * MOD_SIZE)
    result = guest.call(CORE_PARSE_MOD, filename, record)
    check_equal(result, int(accepted), f'{relative} ARM parse_mod return')
    if not accepted:
        return None
    check_equal(guest.c_string(record, 32), info.fields[0]['source'], f'{relative} module title')
    state = bytes(guest.uc.mem_read(record, MOD_SIZE))
    check_equal(state[0x8c], 2, relative + ' parsed SMOD version')
    check_equal(state[0x8f], info.metadata['flags'], relative + ' parsed flags')
    check_equal(state[0x91], 1, relative + ' present flag')
    check_equal(struct.unpack_from('<I', state, 0x88)[0], struct.unpack_from('<I', data, 48)[0], relative + ' code checksum field')
    check_equal(struct.unpack_from('<I', state, 0x94)[0], info.code_size, relative + ' parsed body length')
    hooks = bytes.fromhex(info.metadata['hooks_hex'])
    for index in range(0, len(hooks), 40):
        expected = struct.unpack_from('<I', hooks, index)[0] + bias
        check_equal(struct.unpack_from('<I', state, 0xb4 + index)[0], expected, relative + ' relocated hook')
    for offset, start, end in info.checksums:
        pointer = guest.put(data[start:end])
        calculated = guest.call(CORE_FNV, 0x811c9dc5, pointer, end - start)
        check_equal(calculated, struct.unpack_from('<I', data, offset)[0], f'{relative} ARM checksum at {offset}')
    return state


def compare_records(relative, baseline, localized, data):
    """Compare real loader state after allowing only title, checksum and submenu text."""
    original = bytearray(baseline)
    translated = bytearray(localized)
    ranges = [range(0, 32), range(0x88, 0x8c)]
    info = parse(data)
    for index in range(len([key for key in info.metadata if key.startswith('submenu_item_')])):
        start = SUBMENU_RECORDS + index * 136
        ranges.append(range(start + 4, start + 136))
    for region in ranges:
        original[region.start:region.stop] = b'\0' * len(region)
        translated[region.start:region.stop] = b'\0' * len(region)
    check_equal(hashlib.sha256(translated).hexdigest(), hashlib.sha256(original).hexdigest(), relative + ' non-text loader record')


def menu_rows(core, states, *, page, submenu=-1, option_index=None):
    guest = ArmGuest(core)
    context = bytearray(CONTEXT_SIZE)
    struct.pack_into('<I', context, 8, len(states))
    struct.pack_into('<i', context, 0x14, submenu)
    struct.pack_into('<I', context, VIEW_COUNT, len(states))
    for index, state in enumerate(states):
        start = MOD_TABLE + index * MOD_SIZE
        context[start:start + MOD_SIZE] = state
        struct.pack_into('<h', context, VIEW_MAP + index * 2, index)
    if option_index is not None:
        for item, option in option_index.items():
            context[MOD_TABLE + submenu * MOD_SIZE + SUBMENU_VALUES + item] = option
    context_address = guest.put(context)
    menu = bytearray(0x11000)
    struct.pack_into('<II', menu, 0x1f0, 7, page)
    menu_address = guest.put(menu)
    text_calls = []

    def display_text(running_guest, widget, source):
        valid = {0x5470}
        valid.update(0x9350 + row * 0x1118 + delta for row in range(6) for delta in (0x7c8, 0xb60))
        if widget - menu_address not in valid:
            raise AssertionError(f'Guest wrote to an unexpected text widget {widget - menu_address:#x}')
        text_calls.append((widget - menu_address, running_guest.c_string(source)))

    guest.add_text_sink(CORE_TEXT_SINK, display_text)
    guest.call(CORE_REFRESH_ROWS, context_address, menu_address, 1)
    return dict(text_calls)


def expected_gallery_options(data):
    info = parse(data)
    header = bytes.fromhex(info.metadata['submenu_header_hex'])
    count = header[4]
    fields = iter(info.fields[1:])
    items = []
    for index in range(count):
        options, default, _ = info.metadata[f'submenu_item_{index}']
        label = next(fields)['source']
        items.append((label, [next(fields)['source'] for _ in range(options)], default))
    return items


def menu_scenarios(language, core, modules, states):
    ordered = sorted(states, key=lambda key: states[key][:32].split(b'\0', 1)[0])
    records = [states[key] for key in ordered]
    titles = [parse(modules[key]).fields[0]['source'] for key in ordered]
    checked = 0
    for page in (1, 2):
        screen = menu_rows(core, records, page=page)
        check_equal(screen[0x5470], 'Mods', 'main tab')
        labels = [screen[0x9b18 + index * 0x1118] for index in range(6)]
        check_equal(labels, titles[(page - 1) * 6:page * 6], f'{language} menu page {page}')
        checked += 1
    empty = menu_rows(core, [], page=1)
    check_equal(empty[0x9b18], 'Sin modulos' if language == 'es' else 'No mods found', language + ' empty text')
    checked += 1
    gallery = next(key for key in ordered if key.endswith('/GalleryTouch.mod'))
    index = ordered.index(gallery)
    items = expected_gallery_options(modules[gallery])
    first = menu_rows(core, records, page=1, submenu=index)
    check_equal(first[0x5470], titles[index], 'gallery title')
    check_equal(first[0x9b18], '<Atras' if language == 'es' else '< Back', 'gallery back')
    check_equal(first[0x9b18 + 0x1118], 'Estado mod' if language == 'es' else 'Mod Status', 'gallery status')
    checked += 1
    for item, (label, options, default) in enumerate(items):
        page, row = divmod(item + 2, 6)
        label_widget = 0x9b18 + row * 0x1118
        for choice in [None, *range(len(options)), 255]:
            override = None if choice is None else {item: choice}
            screen = menu_rows(core, records, page=page + 1, submenu=index, option_index=override)
            check_equal(screen[label_widget], label, f'gallery option label {item}')
            expected = default if choice is None else (choice if choice < len(options) else 0)
            check_equal(screen[label_widget + 0x398], options[expected], f'gallery option {item} choice {choice}')
            checked += 1
    return checked


def entry_prefix(data, offset, enabled, *, look_names=False):
    info = parse(data)
    guest = ArmGuest(body(data, info), bss_size=info.metadata['bss'], stop_at_boundary=True)
    guest.call(offset, enabled)
    check_equal(bool(guest.trace), True, 'module ARM entry reached')
    bss = bytearray(guest.uc.mem_read(IMAGE_END, info.metadata['bss'])) if info.metadata['bss'] else bytearray()
    raw_instructions = len(guest.trace)
    if look_names:
        for index in range(LOOK_NAME_COUNT):
            source = LOOK_NAMES_IN_FILE + index * LOOK_NAME_SOURCE_SIZE
            start = LOOK_NAMES + index * LOOK_NAME_SIZE
            name = data[source:source + LOOK_NAME_SOURCE_SIZE].split(b'\0', 1)[0]
            expected = name.ljust(LOOK_NAME_SIZE, b'\0')
            check_equal(bytes(bss[start:start + LOOK_NAME_SIZE]), expected, f'Look Picker generated look name {index}')
        bss[LOOK_NAMES:LOOK_NAMES + LOOK_NAME_SIZE * LOOK_NAME_COUNT] = bytes(LOOK_NAME_SIZE * LOOK_NAME_COUNT)
        # Count the text copier independently. ASCII takes a different branch than CJK.
        guest.trace[:] = [pc for pc in guest.trace if pc not in LOOK_TEXT_COPY]
    return {
        'raw_instructions': raw_instructions,
        'compared_instructions': len(guest.trace),
        'trace_sha256': guest.trace_digest(),
        'compared_bss_sha256': hashlib.sha256(bss).hexdigest(),
        'end': list(guest.boundary) if guest.boundary else ['return'],
    }
