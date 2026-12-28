"""Checks finished buildings: block ids and states exist, every storey and the roof can be reached on foot, containers and
spawners stay within the rules, every style has enough choice per zone. Usage: python -B midcity_check.py [name prefixes]
"""
import glob
import gzip
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

from kit import DATA

ROOT = Path(__file__).resolve().parents[3]
FREE = {'waterlogged', 'powered', 'in_wall', 'persistent', 'distance', 'lit', 'signal_fire', 'inverted', 'power', 'occupied', 'level', 'enabled', 'candles', 'rotation'}
OPEN = ('air', '_carpet', '_door', '_sign', '_banner', 'button', 'plate', 'pressure_plate', 'ceiling_light', 'door_mat', 'doorbell', 'vine', 'metal_railing')


def states():
    out = {}
    jars = [Path.home() / 'curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar', *map(Path, glob.glob(str(Path.home() / 'curseforge/minecraft/Instances/The Machinery of Ages/mods/*.jar'))),
            *map(Path, glob.glob(str(ROOT / 'tmoa-mods/cities/extra-mods/*.jar')))]
    for jar in jars:
        z = zipfile.ZipFile(jar)
        for n in z.namelist():
            m = re.match(r'assets/(.+?)/blockstates/(.+)\.json$', n)
            if m and m[1] in ('minecraft', 'tfmg', 'i_architecture', 'factory_blocks', 'create_new_furnitures', 'create', 'refurbished_furniture'):
                out.setdefault(f'{m[1]}:{m[2]}', (z, n))
    return out


def props(entry):
    z, n = entry
    j, p = json.loads(z.read(n)), {}

    def add(k, v):
        p.setdefault(k, set()).update(str(v).lower().split('|'))

    def cond(w):
        for k, v in w.items():
            if k in ('OR', 'AND'):
                for x in v:
                    cond(x)
            else:
                add(k, v)
    for k in j.get('variants', {}):
        for kv in k.split(','):
            if '=' in kv:
                add(*kv.split('='))
    for part in j.get('multipart', []):
        cond(part.get('when', {}))
    return p


def read(path):
    data, at = gzip.decompress(Path(path).read_bytes()), 0

    def take(fmt):
        nonlocal at
        v = struct.unpack_from('>' + fmt, data, at)
        at += struct.calcsize('>' + fmt)
        return v[0]

    def text():
        nonlocal at
        n = take('H')
        s = data[at:at + n].decode()
        at += n
        return s

    def value(kind):
        if kind == 8:
            return text()
        if kind == 9:
            k, n = take('b'), take('i')
            return [value(k) for _ in range(n)]
        if kind == 10:
            out = {}
            while (k := take('b')):
                key = text()
                out[key] = value(k)
            return out
        return take({1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}[kind])
    take('b'), text()
    root = value(10)
    pal = [(s['Name'], s.get('Properties', {})) for s in root['palette']]
    return root['size'], {tuple(b['pos']): pal[b['state']] for b in root['blocks']}


def passable(b):
    return b is None or b[0].endswith(OPEN) and not b[0].endswith('_trapdoor') or b[0].endswith('trapdoor') and b[1].get('open') == 'true' and False


def walk(cells, w, h, d, sink):
    """Cells that can be reached from the street, and roofed cells that cannot."""
    get = lambda x, y, z: cells.get((x, y, z))
    out = lambda x, z: not (0 <= x < w and 0 <= z < d)
    climb = ('_stairs', '_slab')

    def stand(x, y, z):
        if out(x, z):
            return y == sink + 1
        under = get(x, y - 1, z)
        return under is not None and not passable(under) and passable(get(x, y, z)) and passable(get(x, y + 1, z))
    side = {(0, 1): ('south', 'north'), (0, -1): ('north', 'south'), (1, 0): ('east', 'west'), (-1, 0): ('west', 'east')}

    def fenced(x, y, z, face):
        """A railing stands on the edges of its cell."""
        return any(b and b[0].endswith('_railing') and b[1].get(face) == 'true' for b in (get(x, y, z), get(x, y - 1, z)))
    seen = {(-1, sink + 1, -1)}
    todo = list(seen)
    while todo:
        x, y, z = todo.pop()
        ladder = get(x, y, z) and get(x, y, z)[0].endswith('ladder')
        if get(x, y + 1, z) and get(x, y + 1, z)[0].endswith('ladder') or ladder:
            for c in ((x, y + 1, z), (x, y - 1, z)):
                if c not in seen:
                    seen.add(c)
                    todo.append(c)
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, c = x + dx, z + dz
            if not (-1 <= a <= w and -1 <= c <= d):
                continue
            if fenced(x, y, z, side[dx, dz][0]) or fenced(a, y, c, side[dx, dz][1]):
                continue
            n = get(a, y, c)
            if n and n[0].endswith('ladder') and (a, y, c) not in seen:
                seen.add((a, y, c))
                todo.append((a, y, c))
            for b in (y + 1, y, y - 1, y - 2, y - 3):
                if not stand(a, b, c):
                    if not passable(get(a, b, c)) and b <= y:
                        break
                    continue
                if b > y:
                    under, mine = get(a, b - 1, c), get(x, y - 1, z)
                    step = under and under[0].endswith(climb) or mine and mine[0].endswith(climb)
                    if not step or not passable(get(x, y + 2, z)):
                        continue
                elif b < y and not passable(get(a, y + 1, c)):
                    continue
                if (a, b, c) not in seen:
                    seen.add((a, b, c))
                    todo.append((a, b, c))
                break
    lost, groups = set(), []
    for (x, y, z), b in cells.items():
        c = (x, y + 1, z)
        if not passable(b) and stand(*c) and c not in seen and not b[0].endswith(climb):
            if b[0].startswith(('refurb', 'create_new')) or b[0].endswith(('_bed', '_wool', 'shelf', '_wall', '_fence', '_pane', '_bars', 'leaves', '_hedge')) or 'potted' in b[0] or b[0].endswith('candle'):
                continue
            lost.add(c)
    left = set(lost)
    while left:
        todo, group = [left.pop()], []
        while todo:
            x, y, z = todo.pop()
            group.append((x, y, z))
            for c in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1)):
                if c in left:
                    left.discard(c)
                    todo.append(c)
        level = group[0][1] - 1
        ground = sum((x, level, z) in cells and not passable(cells[x, level, z]) for x in range(w) for z in range(d))
        if len(group) >= 3 and ground > .7 * w * d:
            groups.append(sorted(group))
    return seen, groups


def main(prefixes):
    known, cache, table, bad = states(), {}, {}, 0
    for path in sorted((DATA / 'cities/building').glob('*.json')):
        name, info = path.stem, json.loads(path.read_text(encoding='utf-8'))
        if not name.startswith(('small_', 'medium_')) or info.get('weight', 10) == 0:
            continue
        for tier in info['tiers']:
            for style in info['styles']:
                for zone in info['zones']:
                    table.setdefault((style, zone), []).append(name)
        if prefixes and not name.startswith(tuple(prefixes)):
            continue
        notes = []
        parts = {k: [read(DATA / 'structure' / (f.split(':')[1] + '.nbt')) for f in (v if isinstance(v, list) else [v])] for k, v in info['parts'].items()}
        used = set()
        for kind, group in parts.items():
            for i, (_, cells) in enumerate(group):
                used |= {(n, tuple(sorted(p.items()))) for n, p in cells.values()}
                boxes = sum(n in ('minecraft:chest', 'minecraft:barrel') for n, _ in cells.values())
                spawn = sum(n == 'minecraft:spawner' for n, _ in cells.values())
                if boxes > (4 if info.get('role') or parts['base'][0][0][0] > 24 else 3) or spawn > 1:
                    notes.append(f'{kind}{i + 1}: {boxes} containers, {spawn} spawners')
        swaps = info.get('variants', [])
        for n, _ in list(used):
            used |= {(m[n], _) for m in swaps if n in m}
        for n, p in used:
            if n not in known:
                notes.append(f'unknown block {n}')
                continue
            if n not in cache:
                cache[n] = props(known[n])
            for k, v in p:
                if k in ('facing', 'part') and n.endswith(('_bed', '_sign', '_banner', 'chest')) or v == 'none' and n.endswith('_wall') or v == 'false' and 'true' in cache[n].get(k, ()):
                    continue
                if k not in FREE and (k not in cache[n] or v not in cache[n][k]):
                    notes.append(f'bad state {n} {k}={v}')
        floors = parts.get('floors', [])
        for count in ({info.get('min_floors', 1), min(info.get('max_floors', 1), info.get('min_floors', 1) + len(floors))} if floors else {0}):
            stack = [parts['base'][0]] + [floors[k % len(floors)] for k in range(1, count + 1)] + parts.get('roof', [])
            (w, _, d), y, cells = stack[0][0], 0, {}
            for size, part in stack:
                for (x, a, z), b in part.items():
                    if b[0] != 'minecraft:air':
                        cells[x, a + y, z] = b
                y += size[1]
            for g in walk(cells, w, y, d, info.get('sink', 0))[1]:
                roofed = any((g[0][0], a, g[0][2]) in cells for a in range(g[0][1] + 2, y))
                if len({c[2] for c in g}) == 1 and (len(g) > 5 or any(all((c[0], g[0][1] - 1, c[2] + s) not in cells for c in g) for s in (-1, 1))):
                    continue  # window ledge
                if roofed or len(g) > 100:
                    notes.append(f'{count} floors: {len(g)} cells out of reach at y={g[0][1]} {g[0][::2]}..{g[-1][::2]}')
        for note in sorted(set(notes)):
            bad += 1
            print(name, note)
    for style in sorted({s for s, _ in table}):
        print(style, {z: len(table.get((style, z), [])) for z in ('core', 'mid', 'edge')})
    print('problems:', bad)


if __name__ == '__main__':
    main(sys.argv[1:])
