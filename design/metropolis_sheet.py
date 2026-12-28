"""Low, wide buildings: rooms are pasted on a sheet, the facade comes from a skin and a relief function."""
from metropolis_lib import *


class Sheet:
    """Floor plan put together from rooms. All coordinates are cells of the part."""

    def __init__(self, w, d):
        self.w, self.d = w, d
        self.g = [['.'] * w for _ in range(d)]
        self.doors, self.wells, self.cores = {}, [], []

    def put(self, x, z, text):
        for dz, row in enumerate(text.removeprefix('\n').removesuffix('\n').split('\n')):
            for dx, c in enumerate(row):
                if c != ' ':
                    self.g[z + dz][x + dx] = c
        return self

    def room(self, x0, z0, x1, z1, text='', *doors):
        """Inner bounds, contents, doors as (x, z) or (x, z, letter). Walls go around it."""
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if (x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)) and 0 <= x < self.w and 0 <= z < self.d and self.g[z][x] != '*':
                    self.g[z][x] = '+'
        rows = text.removeprefix('\n').removesuffix('\n').split('\n') if text else []
        if len(rows) > z1 - z0 + 1 or any(len(r) > x1 - x0 + 1 for r in rows):
            raise ValueError(f'room {x0},{z0} is {x1 - x0 + 1} x {z1 - z0 + 1}, text is {max(map(len, rows))} x {len(rows)}')
        self.put(x0, z0, text) if text else None
        for d in doors:
            self.doors[d[0], d[1]] = d[2] if len(d) > 2 else 'd'
        return self

    def gap(self, x0, z0, x1, z1, letter=':'):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.doors[x, z] = letter
        return self

    def well(self, x, z, walk=-1, width=2, rows=6):
        self.wells.append((x, z, walk, width))
        for i in range(rows):
            for a in range(x - (walk < 0), x + width + (walk > 0)):
                self.g[z + i][a] = '*'
        return self

    def core(self, x, z):
        self.cores.append((x, z))
        for a in range(9):
            for b in range(8):
                self.g[z + b][x + a] = '*'
        return self

    def text(self):
        g = [r[:] for r in self.g]
        for (x, z), c in self.doors.items():
            g[z][x] = c
        return '\n'.join(''.join(r) for r in g)


def flip(text):
    """The same room with its rows in reverse order, for the other side of a corridor."""
    return '\n'.join(reversed(text.removeprefix('\n').removesuffix('\n').split('\n')))


def turn(text):
    return '\n'.join(r[::-1] for r in text.removeprefix('\n').removesuffix('\n').split('\n'))


def level(sheet, mask, skin, seed, h=4, relief=None, below=None, up=True, corewall=T + 'light_gray_concrete', **pal):
    """One storey from a sheet."""
    p = Tower(sheet.w, h, sheet.d)
    for x, z in sheet.cores:
        p.core(x, z, 0, h, up, below, wall=corewall, seed=seed)
    p.shell(0, h, mask, skin)
    p.plan(0, sheet.text(), seed, h, clip=mask - edge(mask), **pal)
    for x, z, walk, width in sheet.wells:
        if below and below > h:
            for a in range(x - (walk < 0), x + width + (walk > 0)):
                for i in range(h, below + 2):
                    p.rooms[0].add((a, z + i))
        p.well(x, z, 'south', h=h, up=up, below=below, width=width, walk=walk)
        if below and below > h:
            p.down(x, z + 1, 'south', below, width)
            if up:
                p.up(x, z + 1, 'south', 0, h, width)
    if relief:
        trim(p, 0, h, mask, relief, corners=True)
    return p


def entry(p, xs, z, side='north', kind=C + 'framed_glass_door', pave=T + 'concrete', open_=3):
    """Doors in the outer wall at depth z and paving to the edge of the lot."""
    reach = range(0, z + 1) if side == 'north' else range(z, p.d)
    for i, x in enumerate(xs):
        for zz in reach:
            p.fill(x, 1, zz, x, 2, zz, None)
            p.set(x, 0, zz, pave)
            p.rooms.setdefault(0, set()).add((x, zz))
        p.door(x, 1, z, OPP[side], kind, hinge='right' if i % 2 else 'left', open_=x % open_ == 0)


def write(p, x, y, z, text, block, dx=1):
    """Sign letters of blocks, 3 wide and 5 high. dx = -1 for a sign read from the other side."""
    glyphs = dict(H='101101111101101', P='110101110100100', M='101111111101101', A='010101111101101', L='100100100100111', S='111100111001111', O='111101101101111',
                  T='111010010010010', E='111100110100111', C='111100100100111', I='111010010010111', R='110101110101101', K='101101110101101', X='101101010101101', B='110101110101110',
                  G='111100101101111', U='101101101101111', N='101111111111101', D='110101101101110', F='111100110100100', Y='101101010010010', V='101101101101010')
    for i, c in enumerate(text):
        for k, bit in enumerate(glyphs.get(c, '0' * 15)):
            if bit == '1':
                p.set(x + dx * (i * 4 + k % 3), y + 4 - k // 3, z, block)
