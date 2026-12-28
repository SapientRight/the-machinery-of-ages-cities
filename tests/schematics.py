"""Checks the import of WorldEdit schematics and structure files, without the game.

From the project folder: python -B tmoa-mods/cities/tests/schematics.py [folder with mods]
Writes a small house as Sponge schematic version 2, version 3 and as a structure file, then broken and hostile files, and
reads all of them with the mod. With a folder of mods it also reads the .schem and Create's .nbt files inside the jars.
"""
import gzip
import json
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build  # noqa: E402

BYTE, SHORT, INT, BYTES, TEXT, LIST, MAP, INTS = 1, 2, 3, 7, 8, 9, 10, 11
W, H, D, MARGIN = 14, 28, 12, 3


def pay(kind, v):
    if kind in (BYTE, SHORT, INT):
        return struct.pack({BYTE: '>b', SHORT: '>H', INT: '>i'}[kind], v)
    if kind == BYTES:
        return struct.pack('>i', len(v)) + bytes(v)
    if kind == INTS:
        return struct.pack(f'>i{len(v)}i', len(v), *v)
    if kind == TEXT:
        return struct.pack('>H', len(v.encode())) + v.encode()
    if kind == LIST:
        inner, items = v
        return struct.pack('>bi', inner if items else 0, len(items)) + b''.join(pay(inner, i) for i in items)
    return b''.join(bytes([k]) + pay(TEXT, name) + pay(k, x) for name, (k, x) in v.items()) + b'\0'


def nbt(root, name=''):
    return b'\x0a' + pay(TEXT, name) + pay(MAP, root)


def house():
    """Basement in layers 0 to 4, ground floor from 5, three equal floors from 10, flat roof from 25. The door is in the east."""
    cells = {}
    for y in range(H):
        for z in range(D):
            for x in range(W):
                edge = x in (0, W - 1) or z in (0, D - 1)
                slab = y in (0, 4, 5, 10, 15, 20, 25)
                wall = edge and y < 27
                cells[x, y, z] = 'minecraft:stone' if slab else 'minecraft:bricks' if wall else 'minecraft:air'
    for y in (1, 2, 3):
        cells[2 + y, y, 5] = 'minecraft:stone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'
    for x in (4, 5, 6):
        cells[x, 4, 5] = cells[x, 5, 5] = 'minecraft:air'
    cells[6, 4, 5] = 'minecraft:stone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'
    for half, y in (('lower', 6), ('upper', 7)):
        cells[W - 1, y, 6] = f'minecraft:oak_door[facing=west,half={half},hinge=left,open=false,powered=false]'
    cells[3, 6, 3] = 'minecraft:chest[facing=north,type=single,waterlogged=false]'
    cells[4, 6, 3] = 'minecraft:command_block[conditional=false,facing=up]'
    cells[5, 6, 1] = 'minecraft:oak_wall_sign[facing=south,waterlogged=false]'
    cells[6, 6, 3] = 'minecraft:grass'
    cells[7, 6, 3] = 'missingmod:lamp'
    cells[7, 27, 7] = 'minecraft:bricks'
    return cells


def entities():
    line = json.dumps({'text': 'SHOP', 'clickEvent': {'action': 'run_command', 'value': '/op me'}})
    side = (MAP, {'messages': (LIST, (TEXT, [line, '""', '""', '""'])), 'color': (TEXT, 'black'), 'has_glowing_text': (BYTE, 0)})
    loot = (LIST, (MAP, [{'id': (TEXT, 'minecraft:diamond'), 'Count': (BYTE, 64), 'Slot': (BYTE, 0)}]))
    return [((3, 6, 3), 'minecraft:chest', {'Items': loot}), ((4, 6, 3), 'minecraft:command_block', {'Command': (TEXT, '/op me')}),
            ((5, 6, 1), 'minecraft:sign', {'front_text': side, 'back_text': side})]


def varint(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def sponge(version, **other):
    """As the published format describes it; the keyword arguments spoil single fields."""
    cells, w, h, d = house(), W + 2 * MARGIN, H + 2 * MARGIN, D + 2 * MARGIN
    names, data = {'minecraft:air': 0}, bytearray()
    # More than 127 names, so that some numbers need two bytes.
    names |= {f'minecraft:light[level={i % 16},unused={i}]': i + 1 for i in range(140)}
    for y in range(h):
        for z in range(d):
            for x in range(w):
                block = cells.get((x - MARGIN, y - MARGIN, z - MARGIN), 'minecraft:air')
                data += varint(names.setdefault(block, len(names)))
    palette = (MAP, {k: (INT, v) for k, v in names.items()})
    where = lambda p: (INTS, [c + MARGIN for c in p])
    data = other.get('data', bytes(data))
    root = {'Version': (INT, version), 'DataVersion': (INT, 3465), 'Width': (SHORT, w), 'Height': (SHORT, h), 'Length': (SHORT, d),
            'Offset': (INTS, [0, 0, 0]), 'Metadata': (MAP, {'WEOffsetX': (INT, 0)})}
    if version == 3:
        listed = (LIST, (MAP, [{'Pos': where(p), 'Id': (TEXT, i), 'Data': (MAP, more)} for p, i, more in entities()]))
        root['Blocks'] = (MAP, {'Palette': palette, 'Data': (BYTES, data), 'BlockEntities': listed})
    else:
        listed = (LIST, (MAP, [{'Pos': where(p), 'Id': (TEXT, i), **more} for p, i, more in entities()]))
        root |= {'PaletteMax': (INT, len(names)), 'Palette': palette, 'BlockData': (BYTES, data), 'BlockEntities': listed}
    root |= other.get('root', {})
    return nbt({'Schematic': (MAP, root)}) if version == 3 else nbt(root, 'Schematic')


def structure():
    names, blocks, data = {}, [], {p: {'id': (TEXT, i), **more} for p, i, more in entities()}
    for p, block in house().items():
        entry = {'pos': (LIST, (INT, list(p))), 'state': (INT, names.setdefault(block, len(names)))}
        blocks.append(entry | ({'nbt': (MAP, data[p])} if p in data else {}))
    palette = []
    for name in names:
        ident, _, props = name.rstrip(']').partition('[')
        table = {k: (TEXT, v) for k, v in (x.split('=') for x in props.split(',') if x)}
        palette.append({'Name': (TEXT, ident)} | ({'Properties': (MAP, table)} if table else {}))
    return nbt({'size': (LIST, (INT, [W, H, D])), 'palette': (LIST, (MAP, palette)), 'blocks': (LIST, (MAP, blocks)),
                'entities': (LIST, (MAP, [])), 'DataVersion': (INT, 3465)})


def bad(folder):
    """The name of each file up to a dash or dot is the answer that is expected."""
    folder.mkdir()
    pack = lambda name, raw: (folder / name).write_bytes(gzip.compress(raw, 1))
    pack('old_schematic.schematic', sponge(2))
    pack('schematic_version-1.schem', sponge(1))
    pack('schematic_version-4.schem', sponge(4))
    pack('whole_too_large.schem', sponge(3, root={'Width': (SHORT, 65535), 'Height': (SHORT, 65535), 'Length': (SHORT, 65535)}))
    pack('whole_too_large-cells.schem', sponge(2, root={'Width': (SHORT, 500), 'Height': (SHORT, 500), 'Length': (SHORT, 500)}))
    pack('broken_schematic-short.schem', sponge(2, data=b'\0' * 50))
    pack('broken_schematic-long.schem', sponge(3, data=b'\0' * 90000))
    pack('broken_schematic-endless.schem', sponge(3, data=b'\xff' * 90000))
    pack('broken_schematic-number.schem', sponge(3, data=b'\xff\x7f' * 12240))
    size = (W + 2 * MARGIN) * (H + 2 * MARGIN) * (D + 2 * MARGIN)
    pack('nothing_inside.schem', sponge(3, data=b'\0' * size))
    pack('no_structure.schem', nbt({'some': (INT, 1)}))
    pack('no_structure-chunk.nbt', nbt({'some': (INT, 1)}))
    pack('no_structure-zero.schem', sponge(3, root={'Width': (SHORT, 0)}))
    (folder / 'unreadable-plain.schem').write_bytes(b'hello')
    (folder / 'unreadable-empty.schem').write_bytes(b'')
    whole = gzip.compress(sponge(2))
    (folder / 'unreadable-half.schem').write_bytes(whole[:len(whole) // 2])
    wide = 60
    pack('whole_too_wide.schem', nbt({'Version': (INT, 2), 'DataVersion': (INT, 3955), 'Width': (SHORT, wide), 'Height': (SHORT, 2),
                                      'Length': (SHORT, 5), 'Palette': (MAP, {'minecraft:stone': (INT, 0)}), 'BlockData': (BYTES, b'\0' * wide * 10)}))
    # 300 MB of nothing in a file of 300 KB.
    with gzip.open(folder / 'too_much_inside.schem', 'wb', 6) as f:
        f.write(b'\x0a\0\0' + b'\x07' + pay(TEXT, 'x') + struct.pack('>i', 300 << 20))
        for _ in range(300):
            f.write(b'\0' * (1 << 20))
    with open(folder / 'file_too_large.schem', 'wb') as f:
        f.truncate(33 << 20)
    # Compounds inside compounds until a careless reader runs out of stack.
    pack('unreadable-deep.nbt', b'\x0a\0\0' + b'\x0a\0\1a' * 20000)
    pack('unreadable-deep.schem', b'\x0a\0\0' + b'\x0a\0\1a' * 20000)


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for name, raw in (('house2.schem', sponge(2)), ('house3.schem', sponge(3)), ('house.nbt', structure())):
            (t / name).write_bytes(gzip.compress(raw))
        bad(t / 'bad')
        arguments = [t]
        if len(sys.argv) > 1:
            (t / 'others').mkdir()
            arguments.append(t / 'others')
            for jar in Path(sys.argv[1]).glob('*.jar'):
                with zipfile.ZipFile(jar) as z:
                    for i, n in enumerate(z.namelist()):
                        if n.endswith('.schem') or n.endswith('.nbt') and jar.name.startswith('create-1'):
                            (t / 'others' / f'{i}_{Path(n).name}').write_bytes(z.read(n))
        out = t / 'classes'
        out.mkdir()
        path = ';'.join(j.as_posix() for j in [build.current(), *build.classpath()])
        (t / 'compile.args').write_text(f'-proc:none -nowarn -encoding UTF-8 -d "{out.as_posix()}" -cp "{path}" "{(HERE / "tests/Schematics.java").as_posix()}"')
        subprocess.run([str(build.JAVAC), f'@{t / "compile.args"}'], check=True)
        listed = ' '.join(f'"{a.as_posix()}"' for a in arguments)
        (t / 'run.args').write_text(f'-Xmx2G -cp "{out.as_posix()};{path}" dev.tmoa.cities.design.Schematics {listed}')
        sys.exit(subprocess.run([str(build.JAVAC.with_name('java.exe')), f'@{t / "run.args"}']).returncode)


if __name__ == '__main__':
    main()
