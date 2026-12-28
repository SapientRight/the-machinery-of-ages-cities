"""The large lone places: laboratory, prison, private hospital and university. Writes the buildings and the files in cities/place.

python -B tmoa-mods/cities/design/landmarks.py, then basements.py lone_laboratory for what lies below it.
A place is a plot with strips painted on its ground (Strip.java) and several buildings on it.
"""
import math

from kit import DATA, full
from lone import place
from rural_lib import *

FB = 'factory_blocks:'
ASPHALT, LINE, PAVING = ['tfmg:asphalt', 'tfmg:asphalt', 'minecraft:gray_concrete'], 'minecraft:white_concrete', ['minecraft:smooth_stone', 'minecraft:stone', 'minecraft:andesite']
X_BARS, Z_BARS = ('minecraft:iron_bars[east={0},north={1},south={1},waterlogged=false,west={0}]'.format(*s) for s in (('true', 'false'), ('false', 'true')))


# ---------------------------------------------------------------- the ground

def strip(x, z, w, d, blocks, **more):
    return dict(x=x, z=z, size=[w, d], blocks=blocks, **more)


def road(x, z, w, d):
    """Asphalt with a broken line in the middle."""
    line = strip(x + w // 2, z, 1, d, LINE, every=[4, 5], wear=.35) if d > w else strip(x, z + d // 2, w, 1, LINE, every=[4, 5], wear=.35)
    return [strip(x, z, w, d, ASPHALT, wear=.02), line]


def bays(x, z, n, deep=6):
    """A row of n parking bays, each four wide."""
    return [strip(x, z, 4 * n + 1, deep, ASPHALT, wear=.02)] + [strip(x + 4 * i, z, 1, deep, LINE, wear=.2) for i in range(n + 1)]


def fence(x, z, w, d, gate, high=3, block=None, wall=1):
    """A fence of bars, or a wall of block, with a gate in its northern side: (first, wide)."""
    if block:
        out = [strip(x, z, w, d, block, y=1, high=high, ring=True)]
        out += [strip(x + 1, zz, w - 2, 1, X_BARS, y=high + 1, wear=.2) for zz in (z, z + d - 1)] + [strip(xx, z + 1, 1, d - 2, Z_BARS, y=high + 1, wear=.2) for xx in (x, x + w - 1)]
    else:
        out = [strip(x, zz, w, 1, X_BARS, y=1, high=high, wear=.06) for zz in (z, z + d - 1)] + [strip(xx, z, 1, d, Z_BARS, y=1, high=high, wear=.06) for xx in (x, x + w - 1)]
        out += [strip(x, zz, w, 1, 'tfmg:concrete', y=1, high=high + 1, every=[1, 7]) for zz in (z, z + d - 1)] + [strip(xx, z, 1, d, 'tfmg:concrete', y=1, high=high + 1, every=[1, 7]) for xx in (x, x + w - 1)]
    first, wide = gate
    return out + [strip(first, z, wide, 1, 'minecraft:air', y=1, high=high + 1), strip(first - 1, z, 1, 1, 'tfmg:yellow_concrete', y=1, high=high + 1), strip(first + wide, z, 1, 1, 'tfmg:yellow_concrete', y=1, high=high + 1)]


# ---------------------------------------------------------------- plans put together from rooms

class Sketch:
    """A storey for B.plan: outer walls with windows, then rooms by their inner corners. A blank room stays open to the storey below."""

    def __init__(self, w, d, front=2, back=0, doors=(), window='WW', every=5):
        self.g = [['.'] * w for _ in range(d)]
        for z in range(front):
            self.g[z] = ['_' if doors else ' '] * w
        for z in range(d - back, d):
            self.g[z] = [' '] * w
        last = d - 1 - back
        for z in (front, last):
            self.g[z] = ['#'] * w
            for x in range(2, w - 1 - len(window), every):
                self.g[z][x:x + len(window)] = window
        for z in range(front, last + 1):
            for x in (0, w - 1):
                if z not in (front, last):
                    self.g[z][x] = 'W' if (z - front) % 5 in (2, 3) and z < last - 1 else '#'
        for x in (0, w - 1):
            self.g[front][x] = self.g[last][x] = '+'
        for x, z in doors:
            for k in (-1, 1):
                if self.g[z][x + k] == 'W':
                    self.g[z][x + k] = '#'
            self.g[z][x] = 'D'

    def box(self, x0, z0, x1, z1, text=None, *doors):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if not (x0 <= x <= x1 and z0 <= z <= z1) and self.g[z][x] == '.':
                    self.g[z][x] = '%'
        return self.put(x0, z0, text).door(*doors)

    def door(self, *doors):
        for x, z, *kind in doors:
            self.g[z][x] = kind[0] if kind else 'd'
        return self

    def put(self, x, z, text):
        for dz, row in enumerate((text or '').strip('\n').split('\n') if text else ()):
            for dx, c in enumerate(row):
                self.g[z + dz][x + dx] = c
        return self

    def blank(self, x0, z0, x1, z1):
        for z in range(z0, z1 + 1):
            self.g[z][x0:x1 + 1] = ' ' * (x1 - x0 + 1)
        return self

    def rows(self):
        return [''.join(r) for r in self.g]


def kit(p):
    """Letters only these buildings use."""
    def screen(x, y, z, face):
        p.set(x, y, z, p.pal['counter']), p.set(x, y + 1, z, f'{RF}computer[facing={face},powered=false]')

    def bench(x, y, z, face):
        n = (x * 5 + z * 3) % 7
        p.set(x, y, z, f'{RF}white_kitchen_sink[facing={OPP[face]}]' if n == 3 else f'{RF}white_kitchen_drawer[facing={OPP[face]},open=false]')
        top = {0: f'{RF}computer[facing={face},powered=false]', 1: f'{RF}birch_storage_jar[facing={face}]', 2: 'light_blue_candle[candles=3,lit=false]', 4: 'flower_pot', 5: f'create:clipboard[face=floor,facing={face},written=true]'}.get(n)
        if top:
            p.set(x, y + 1, z, top)

    def tank(x, y, z, face):
        p.set(x, y, z, IA + 'iron_sheetmetal'), p.set(x, y + 3, z, IA + 'iron_sheetmetal')
        broken = (x + z) % 5 == 0
        for k in (1, 2):
            p.set(x, y + k, z, 'air' if broken and k == 2 else 'glass' if broken else 'lime_stained_glass' if (x + z) % 2 else 'light_blue_stained_glass')

    def server(x, y, z, face):
        for k in range(3):
            p.set(x, y + k, z, FB + ('circuit' if (x + k) % 2 else 'metalbox'))

    def scanner(x, y, z, face):
        p.set(x, y, z, 'white_concrete'), p.set(x, y + 1, z, 'light_gray_concrete'), p.set(x, y + 2, z, 'smooth_quartz_slab[type=bottom]')

    def drip(x, y, z, face):
        p.set(x, y, z, 'iron_bars'), p.set(x, y + 1, z, 'iron_bars')

    def board(x, y, z, face):
        """A blackboard on the wall."""
        p.set(x, y + 1, z, f'dark_oak_trapdoor[facing={face},half=bottom,open=true]'), p.set(x, y + 2, z, f'dark_oak_trapdoor[facing={face},half=bottom,open=true]')
    return {'@': screen, '*': bench, '$': tank, '&': server, '^': scanner, ':': drip, '?': board}


def upstairs(p, x, z, y=1, wall='iron_bars', west=True):
    """A flight two wide to the north, five up, with a rail around the hole above. (x, z) is its lowest step."""
    p.flight(x, y, z, 'north', 5, width=2)
    p.rails(y + 5, [((x - 1) if west else x + 2, k) for k in range(z - 3, z + 1)] + [(x, z + 1), (x + 1, z + 1)], wall)


def lamps(p, y, step=7, x0=3, z0=4):
    """Dead lamps wherever a ceiling allows it and nothing hangs or stands so high."""
    for x in range(x0, p.w - 2, step):
        for z in range(z0, p.d - 2, step):
            above, here = p.get(x, y, z), p.get(x, y - 1, z)
            if above and is_solid(above) and here in (None, 'minecraft:air'):
                p.lamp(x, y, z)


PALE = dict(sill=None, band='light_gray_concrete', post='tfmg:concrete', base='stone_bricks', roofing='light_gray_concrete', cap='smooth_stone_slab', porch='smooth_stone', steps='tfmg:concrete_stairs',
            fence='iron_bars', chest='birch', wood='birch')
OFFICE = '''
w.w.w.hh
c.c.c...
........
......a.
w.w...a.
c.c..e.p
........
'''
MEETING = '''
p......TT..hhh
..cccccc.....p
..tttttt......
..cccccc......
..............
aa....ss..KnfF
e...........x.
'''


# ---------------------------------------------------------------- the gate house of all of them

def guard_post():
    p = B(10, 8, 9, **{**PALE, 'wall': 'white_concrete', 'inner': 'white_concrete', 'floor': 'smooth_stone', 'door': 'spruce_door', 'color': 'gray', 'bed': 'gray', 'counter': 'spruce_planks'})
    p.plan(1, 4, [
        '__________',
        '+#VVV##D#+',
        'V.@@.....#',
        'V..c....G#',
        'V.......G#',
        '#%%d%%...#',
        '#v..q%.xC#',
        '+#W###WW#+'], extra=kit(p))
    p.cover('flat', 0, 1, 9, 7, 5)
    p.fill(1, 6, 1, 8, 6, 1, 'smooth_stone_slab[type=bottom]')
    p.notice(1, 3, 0, 'north', 'STOP', 'Papers ready', 'Engine off')
    lamps(p, 5, 4)
    done(p, 'guard_post', category='police', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


# ---------------------------------------------------------------- laboratory

LAB_HALL = '''
**..***..***..***
.................
.................
**..****....****.
**..****....****.
.....c........c..
.................
$..$..$....***.**
...........***.**
.................
$..$..$..........
...........w..w.J
..........cc..c.J
*................
****.*****.xX..CX
'''
LAB_SMALL = '''
*****..***..**.x
................
..****...****...
..****...****...
....c......c....
................
$.$.$..**..***.C
'''


def lab_roof(p):
    """What such a house blows out and listens to: ducts, three stacks, a mast and a dish. Outside only."""
    duct = IA + 'iron_sheetmetal'
    p.fill(8, 11, 25, 33, 12, 26, duct), p.fill(20, 11, 14, 21, 12, 24, duct)
    for x in range(10, 33, 4):
        p.set(x, 12, 25, IA + 'metal_vent')
    for x in (10, 15, 26):
        p.fill(x, 11, 22, x + 1, 15, 23, 'light_gray_concrete'), p.fill(x, 14, 22, x + 1, 14, 23, 'cyan_concrete')
        p.fill(x, 16, 22, x + 1, 16, 23, 'iron_bars'), p.fill(x, 11, 24, x + 1, 11, 24, duct)
    p.fill(38, 11, 24, 38, 18, 24, 'iron_bars'), p.set(38, 19, 24, 'redstone_lamp[lit=false]')
    p.fill(37, 11, 23, 39, 11, 25, 'light_gray_concrete')
    p.fill(36, 11, 13, 37, 13, 14, 'light_gray_concrete')
    for dy, row in enumerate(('.ooo.', 'ooooo', 'ooooo', 'ooooo', '.ooo.')):
        for dx, c in enumerate(row):
            if c == 'o':
                p.set(34 + dx, 13 + dy, 12, 'smooth_quartz' if 0 < dy < 4 and 0 < dx < 4 else 'white_concrete')
    p.set(36, 15, 11, 'iron_bars'), p.set(36, 15, 10, 'light_gray_concrete')


def laboratory():
    """Reception and offices in front, two halls with benches behind; the stairs in the middle lead up, and down to where it began."""
    p = B(44, 20, 30, **{**PALE, 'wall': 'white_concrete', 'wains': 'cyan_concrete', 'inner': 'white_concrete', 'floor': IA + 'ceramic_floortiles', 'door': IA + 'metal_door', 'idoor': IA + 'metal_door', 'color': 'cyan',
                         'bed': 'cyan', 'carpet': 'cyan_carpet', 'counter': 'smooth_quartz'})
    p.most, extra = 6, kit(p)

    def frame(doors=()):
        s = Sketch(44, 30, doors=doors)
        s.box(1, 11, 42, 12)
        return s
    s = frame([(21, 2), (22, 2)])
    s.box(18, 3, 26, 9, '''
p.......p
.........
..@u@u...
...c.....
.........
m.......m
m.......m''', (21, 10), (22, 10))
    s.box(12, 3, 16, 9, 'GG.GG\n.....\n.....\nJ....\nJ....\n....w\nR...c', (17, 6), (14, 10))
    s.box(1, 3, 10, 9, OFFICE, (5, 10))
    s.box(28, 3, 42, 9, MEETING, (33, 10))
    s.box(1, 14, 18, 28, LAB_HALL, (9, 13), (10, 13))
    s.box(20, 14, 25, 28, None, (22, 13, 'o'), (23, 13, 'o')).put(20, 26, 'x..x.X\nX.....\nXx.R..'.replace('R', 'p'))
    s.box(27, 14, 42, 20, LAB_SMALL, (32, 13))
    s.box(27, 22, 34, 28, '&.&.&.&.\n&.&.&.&.\n........\n........\n&.&.&.&.\n&.&.&.&.\n......w.', (26, 25))
    s.box(36, 22, 42, 28, 'J.J.J.X\n.......\nJ.J.J..\n.......\n.......\nX.x....\nXX...C.'.replace('C', 'S'), (35, 25))
    p.plan(1, 5, s.rows(), extra=extra)
    s = frame()
    for x0, x1 in ((1, 10), (12, 20), (22, 30), (32, 42)):
        s.box(x0, 3, x1, 9, OFFICE, (x0 + 4, 10))
    s.box(1, 14, 18, 28, '\n'.join(['hh.hh.hh.hh.hh.hh', 'hh.hh.hh.hh.hh.hh', '.................', '.................'] * 2 + ['hh.hh.hh.........', 'hh.hh.hh..ctc.ctc', '..........ctc.ctc', '.................', 'JJ.JJ.JJ.........', '.............C..p']), (9, 13), (10, 13))
    s.box(20, 14, 25, 28, None, (22, 13, 'o'), (23, 13, 'o')).put(20, 27, 'p....p\nmm..mm')
    s.box(27, 14, 42, 20, 'KnfKF.....tt.tt.\n..........cc.cc.\n................\n................\n.tt.tt.tt.......\n.cc.cc.cc...ss.p\n................', (35, 13))
    s.box(27, 22, 34, 28, 'B.B..B.G\nb.b..b.G\n........\n........\n........\nl.G..M.Q\n..G..C..', (26, 25))
    s.box(36, 22, 42, 28, 'Z.Z.Z.q\n.......\n......q\n.......\n.......\n.......\nv.v.v..', (35, 25))
    p.plan(6, 4, s.rows(), extra=extra, floor='light_gray_concrete')
    p.fill(20, 5, 15, 25, 5, 15, 'light_gray_concrete')
    upstairs(p, 24, 20)
    p.rails(1, [(22, z) for z in range(16, 20)] + [(20, 20), (21, 20)], 'iron_bars')
    lamps(p, 5), lamps(p, 10)
    p.cover('flat', 0, 2, 43, 29, 10)
    for x in (6, 14, 30):
        p.ac(x, 11, 20)
    p.solar(6, 5, 18, 10, 11)
    lab_roof(p)
    # the emblem of the firm on a tall slab, two strands that turn around each other
    p.fill(29, 0, 1, 37, 15, 1, 'white_concrete')
    for y in range(1, 11):
        for x in range(30, 37):
            if 'glass' in (p.get(x, y, 2) or ''):
                p.set(x, y, 2, 'white_concrete')
    for y in range(1, 15):
        a, b = (round(33 + k * 2.6 * math.cos(y * math.pi / 6)) for k in (1, -1))
        if y % 3 == 1:
            p.fill(min(a, b), y, 1, max(a, b), y, 1, 'light_gray_concrete')
        p.set(a, y, 1, 'cyan_concrete'), p.set(b, y, 1, 'gray_concrete')
    # the porch and the name
    p.fill(17, 5, 0, 26, 5, 1, 'cyan_concrete'), p.fill(17, 1, 0, 17, 4, 0, 'white_concrete'), p.fill(26, 1, 0, 26, 4, 0, 'white_concrete')
    p.notice(20, 2, 1, 'north', 'HELIX', 'Life, improved.', 'Visitors: badge', 'at all times')
    p.notice(21, 2, 14, 'south', 'LEVEL -1', 'Closed', 'by order of', 'nobody left')
    done(p, 'lone_laboratory', category='industrial', loot='laboratory', tiers=['alone'], styles=['*'], zones=['*'], weight=0, basement_chance=1,
         variants=[{}, {full('cyan_concrete'): full('orange_concrete')}, {full('cyan_concrete'): full('lime_concrete')}])
    place('laboratory', 6, ['forest', 'temperate', 'taiga', 'snow'], squares='large', slope=8, size=[84, 74], threat=9, ruin=.45, spawners=.8, loot=.35, empty_containers=.2,
          strips=[*road(33, -26, 7, 46), strip(12, 20, 60, 8, ASPHALT, wear=.02), *bays(14, 14, 4), *bays(48, 14, 5), strip(38, 26, 8, 6, PAVING), strip(14, 62, 56, 1, PAVING),
                  *fence(2, 4, 80, 68, (33, 7))],
          pieces=[{'building': 'lone_laboratory', 'x': 20, 'z': 30}, {'building': 'guard_post', 'x': 22, 'z': 5}])


# ---------------------------------------------------------------- prison

STONE = {**PALE, 'wall': 'stone_bricks', 'wains': 'polished_andesite', 'inner': 'light_gray_concrete', 'floor': 'smooth_stone', 'door': IA + 'metal_door', 'idoor': IA + 'metal_door', 'pane': 'iron_bars', 'color': 'orange', 'bed': 'gray',
         'carpet': 'orange_carpet', 'counter': 'polished_andesite', 'unit': 'light_gray', 'wood': 'spruce', 'chest': 'spruce'}
CELLS = ('B..q\nb..v\n....\nc...', 'B..q\nb..v\n..M.\n....', 'B.lq\nb..v\n....\n..Q.', 'B..q\nb..v\nc...\nw...')


def stern(p, x0, z0, x1, z1, floors, roof):
    """The outside of a prison: pillars, higher barred windows with pale frames, and wire on the edge of the roof."""
    wall = [(x, z) for x in range(x0, x1 + 1) for z in (z0, z1)] + [(x, z) for z in range(z0 + 1, z1) for x in (x0, x1)]
    glazed = {(x, z) for x, z in wall for y in range(1, roof) if 'iron_bars' in (p.get(x, y, z) or '') or '_door' in (p.get(x, y, z) or '')}
    for x, z in wall:
        along = (x if z in (z0, z1) else z)
        beside = ((x - 1, z), (x + 1, z)) if z in (z0, z1) else ((x, z - 1), (x, z + 1))
        if (x, z) not in glazed and any(c in glazed for c in beside) and is_solid(p.get(x, 1, z) or ''):
            p.fill(x, 1, z, x, roof - 1, z, 'tfmg:concrete')
        for y in floors:
            if 'iron_bars' in (p.get(x, y + 1, z) or ''):
                p.set(x, y + 2, z, 'iron_bars'), p.set(x, y, z, 'polished_andesite'), p.set(x, y + 3, z, 'light_gray_concrete')
        # a full block carries the wire, two high, with a post every five blocks
        p.set(x, roof + 2, z, 'polished_andesite')
        post = along % 5 == 1 or (x in (x0, x1) and z in (z0, z1))
        p.fill(x, roof + 3, z, x, roof + 4, z, 'tfmg:concrete' if post else 'iron_bars')


def gate(p, x0, x1, z, top, bars):
    """A gate as high as the house: two heavy pillars, a lintel and a raised grille."""
    for a in (x0, x1 - 1):
        p.fill(a, 1, z, a + 1, top, z, 'polished_andesite')
        p.fill(a, 1, z, a + 1, 1, z, 'tfmg:yellow_concrete')
    p.fill(x0, top - 1, z, x1, top, z, 'polished_andesite')
    p.fill(x0 + 2, bars, z, x1 - 2, top - 2, z, 'iron_bars')
    for x in range(x0, x1 + 1, 2):
        p.set(x, top + 1, z, 'polished_andesite')


def prison_block():
    """Cells on two storeys around a hall with galleries. The locks were opened from the control desk, all at once."""
    w, d = 44, 27
    p = B(w, 16, d, **STONE)
    p.most, p.swarm, extra = 3, 2, kit(p)

    def cells(s, n, skip=()):
        for i in range(8):
            x = 1 + 5 * i + (i > 3) * 3
            for z, door, text in ((2, 6, CELLS[(i + n) % 4]), (22, 21, '\n'.join(CELLS[(i * 3 + n + 1) % 4].split('\n')[::1]))):
                if (i, z) not in skip:
                    s.box(x, z, x + 3, z + 3, text, (x + 1, door))
        return s
    s = cells(Sketch(w, d, front=1, doors=[(21, 1), (22, 1)]), 0)
    s.box(21, 2, 22, 5, None, (21, 6, 'o'), (22, 6, 'o'))
    s.box(21, 22, 22, 25, '.J\n.J\n..\nRX', (21, 21))
    s.put(25, 11, 'ctttc..ctttc\nctttc..ctttc\n............\nctttc..ctttc\nctttc..ctttc')
    s.put(3, 13, 'JJ..JJ\n......\n2..mmm').put(20, 14, 'uuuu\nu@.u\nuuo.'.replace('o', '.'))
    s.put(38, 12, 'S')
    p.plan(1, 5, s.rows(), extra=extra)
    s = cells(Sketch(w, d, front=1), 2)
    s.box(21, 2, 22, 5, 'JJ\n..\n..\n.X', (21, 6)).box(21, 22, 22, 25, '..\n..\n..\nCS', (21, 21))
    s.blank(1, 10, 18, 17).blank(25, 10, 42, 17)
    rows = s.rows()
    p.plan(6, 4, rows, extra=extra)
    # bars instead of walls towards the hall, and an open door in each
    for y, h in ((1, 5), (6, 4)):
        for z in (6, 21):
            for x in range(1, w - 1):
                pillar = x in (5, 10, 15, 20, 23, 28, 33, 38)
                b = p.get(x, y, z) or ''
                if '_door' in b:
                    p.fill(x, y + 2, z, x, y + h - 1, z, 'iron_bars')
                    if x not in (21, 22):
                        p.door(x, y, z, 'south' if z == 6 else 'north', 'iron_door', open_=True)
                elif not pillar and x not in (20, 21, 22, 23) and is_solid(b):
                    p.fill(x, y, z, x, y + h - 1, z, 'iron_bars')
    p.flight(14, 1, 10, 'east', 5, width=2)
    open_ = {(x, z) for z in range(10, 18) for x in [*range(1, 19), *range(25, 43)]}
    edge = {(x + dx, z + dz) for x, z in open_ for dx, dz in SIDES.values()} - open_
    p.rails(6, [c for c in edge if 1 <= c[0] <= 42 and c not in ((19, 10), (19, 11))], 'iron_bars')
    p.cover('flat', 0, 1, w - 1, d - 1, 10)
    p.fill(5, 10, 12, 38, 10, 15, lambda x, y, z: 'light_gray_concrete' if x % 6 == 0 else 'glass')
    lamps(p, 5, 6), lamps(p, 10, 6)
    stern(p, 0, 1, w - 1, d - 1, (1, 6), 10)
    gate(p, 16, 27, 0, 8, 5)
    p.notice(20, 3, 0, 'north', 'BLOCK', 'All doors open', '06:14, by order.', 'God help us')
    done(p, 'prison_block', category='police', loot='prison', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def prison_main():
    """Visitors and staff in front, behind them kitchen, dining hall, sick bay and the weapon room."""
    w, d = 44, 26
    p = B(w, 12, d, **STONE)
    p.most, extra = 6, kit(p)
    s = Sketch(w, d, doors=[(21, 2), (22, 2), (21, 25), (22, 25)])
    s.box(1, 11, 42, 12)
    s.box(17, 3, 27, 9, 'p.........p\n...........\n...u@uu@u..\n.....c.....\n...........\nmm.......mm\n...........', (21, 10), (22, 10))
    s.box(1, 3, 15, 9, '''
c.c.c.c.c.c...p
t.t.t.t.t.t....
%%%%%%%%%%%%...
t.t.t.t.t.t....
c.c.c.c.c.c....
...............
mmmm....mmmm..x''', (16, 7), (7, 10))
    s.box(29, 3, 34, 9, 'hh..w.\n....c.\n......\n.a....\n.e...G\n......\np....C', (31, 10))
    s.box(36, 3, 42, 9, 'GG.GG.G\n.......\n..mmm..\n.......\nZ.Z...q\n.......\nv.v...q', (39, 10))
    s.box(1, 14, 14, 24, 'F.KKffKKnKn...\n..............\n..KKuuKK....JJ\n............JJ\n%%%uuuu%%%%o%%\n..............\nttttt...ttttt.\nccccc...ccccc.\n..............\nttttt...ttttt.\nccccc...ccccc.', (12, 13))
    s.box(16, 14, 19, 18, 'J..J\n....\n....\nJ..J\nC..C', (17, 13))
    s.box(16, 20, 19, 24, 'X.x.\n....\nJJ..\n....\nR.XX', (20, 22))
    s.box(21, 14, 23, 24, None, (21, 13, 'o'), (22, 13, 'o')).put(23, 15, 'p')
    s.box(25, 14, 34, 24, 'B.B.B.B..G\nb:b.b:b..G\n..........\n..........\n........wC\nB.B.....c.\nb:b.......\n..........\n%%%%%d%%%%\n^...%....q\n......v...'.replace('^...%....q', '^........q'), (24, 17))
    s.box(36, 14, 42, 24, 'nK..nKn\n.......\n.......\nX.X.X.X\n.......\n.......\nJJ.JJ..\nJJ.JJ..\n.......\n......S\nRx..X..', (39, 13))
    p.plan(1, 5, s.rows(), extra=extra)
    for x in range(1, 12):  # the wall between prisoner and visitor: planks below, glass above
        p.fill(x, 1, 5, x, 1, 5, 'spruce_planks'), p.fill(x, 2, 5, x, 5, 5, 'glass')
    p.door(17, 1, 13, 'south', 'iron_door', open_=True)  # the last shift left it like this
    p.notice(16, 2, 12, 'north', 'ARMOURY', 'Two officers', 'at all times')
    p.cover('flat', 0, 2, w - 1, d - 1, 6)
    lamps(p, 6, 6)
    p.ac(8, 7, 14), p.ac(30, 7, 16), p.solar(14, 5, 26, 9, 7)
    stern(p, 0, 2, w - 1, d - 1, (1,), 6)
    p.fill(15, 6, 1, 28, 7, 1, 'polished_andesite')
    gate(p, 15, 28, 0, 9, 5)
    p.notice(20, 2, 1, 'north', 'STATE PRISON', 'Visitors:', 'Sundays only')
    for (x, y, z), b in p.cells.items():
        if split(b)[0] in ('minecraft:chest', 'minecraft:barrel'):
            p.stocks[x, y, z] = 'weapon_room' if x < 20 and z < 19 else 'medical' if 24 < x < 35 and z > 13 else 'prison'
    done(p, 'prison_main', category='police', loot='prison', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def prison_tower():
    p = B(9, 19, 9, **{**STONE, 'pane': 'glass_pane'})
    p.plan(1, 10, ['', '', '  +###+  ', '  #...#  ', '  #...#  ', '  #...#  ', '  +#D#+  '])
    top = 11
    for x in range(9):
        for z in range(9):
            p.set(x, top, z, 'polished_andesite')
    p.rails(top + 1, [(x, z) for x in range(9) for z in range(9) if x in (0, 8) or z in (0, 8)], 'iron_bars')
    p.plan(top + 1, 4, ['', ' +VVVVV+ ', ' V.....V ', ' V.....V ', ' V....wV ', ' V....cV ', ' VR....V ', ' +##D##+ '])
    p.ladder(4, 1, 3, top, 'south')
    p.set(4, top + 1, 3, 'air')
    p.cover('flat', 1, 1, 7, 7, top + 5)
    p.set(4, 1, 6, 'air'), p.set(4, 2, 6, 'air')
    p.levels = {1, top + 1}
    done(p, 'prison_tower', category='police', loot='prison', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def prison():
    W, D = 124, 108
    court = [strip(48, 88, 28, 12, 'minecraft:orange_terracotta', wear=.05), strip(48, 88, 28, 12, LINE, ring=True, wear=.15), strip(62, 89, 1, 10, LINE, wear=.15),
             strip(48, 94, 1, 1, 'minecraft:iron_bars', y=1, high=3), strip(75, 94, 1, 1, 'minecraft:iron_bars', y=1, high=3)]
    place('prison', 6, ['open', 'temperate', 'savanna', 'desert', 'badlands', 'taiga', 'snow'], squares='large', slope=11, water=.06, size=[W, D], threat=10, ruin=.4, spawners=.7, loot=.25, empty_containers=.3,
          strips=[*road(58, -28, 7, 46), strip(8, 16, W - 16, 7, ASPHALT, wear=.02), *bays(12, 10, 7), strip(8, 50, W - 16, 5, PAVING, wear=.05), strip(59, 22, 6, 30, PAVING), strip(56, 54, 12, 34, PAVING, wear=.05), *court,
                  strip(14, 88, 26, 12, 'minecraft:coarse_dirt', wear=.3), strip(84, 88, 26, 12, 'minecraft:coarse_dirt', wear=.3),
                  *fence(6, 6, W - 12, D - 12, (58, 7), high=6, block=['tfmg:concrete', 'tfmg:concrete', 'minecraft:light_gray_concrete'])],
          pieces=[{'building': 'prison_main', 'x': 40, 'z': 24}, {'building': 'prison_block', 'x': 10, 'z': 57}, {'building': 'prison_block', 'x': 70, 'z': 57}, {'building': 'guard_post', 'x': 70, 'z': 7},
                  {'building': 'prison_tower', 'x': 2, 'z': 2, 'turn': 3}, {'building': 'prison_tower', 'x': W - 11, 'z': 2, 'turn': 1}, {'building': 'prison_tower', 'x': 2, 'z': D - 11, 'turn': 3},
                  {'building': 'prison_tower', 'x': W - 11, 'z': D - 11, 'turn': 1}])


# ---------------------------------------------------------------- private hospital

SUITE = '''
.b.:.G
.B...G
l.....
...a..
p..e..
%%d%%%
v..Z.q
'''.replace('.b.:.G\n.B...G', 'B..:.G\nb....G')
SUITE_BACK = '''
v..Z.q
%%d%%%
p..e..
...a..
l.....
b....G
B..:.G
'''


def private_hospital():
    """Three storeys of glass and larch: a hall like that of a hotel, treatment rooms, and rooms for one patient each."""
    w, d = 46, 30
    p = B(w, 20, d, **{**PALE, 'wall': 'smooth_quartz', 'wains': None, 'band': 'stripped_birch_wood[axis=x]', 'post': 'stripped_birch_log', 'inner': 'white_concrete', 'floor': 'birch_planks', 'door': 'create:framed_glass_door',
                       'idoor': 'birch_door', 'color': 'green', 'bed': 'lime', 'carpet': 'green_carpet', 'counter': 'birch_planks', 'pane': 'light_blue_stained_glass_pane'})
    p.most, p.swarm, extra = 7, 2, kit(p)
    s = Sketch(w, d, doors=[(22, 2), (23, 2)], window='VVV')
    s.box(1, 11, 44, 13)
    s.box(17, 3, 28, 9, 'pss......ssp\n.e........e.\naa........aa\n............\n..u@uuuu@u..\n....c..c....\n............', (18, 10, 'o'), (19, 10, 'o'), (26, 10, 'o'), (27, 10, 'o'))
    s.box(1, 3, 15, 9, 'ct.tc.ct.tc..p.\n...............\nct.tc.ct.tc....\n...............\nuuuiuuuu.......\n...............\nKnfKFhh..p.C...'.replace('C', 'x'), (16, 6), (12, 10))
    s.box(30, 3, 36, 9, 'w..B..G\nc..b...\n.......\n...:...\nhh.....\n.......\nv....pC', (32, 10))
    s.box(38, 3, 44, 9, 'w..B..G\nc..b...\n.......\n...:...\nhh.....\n.......\nv....p.', (40, 10))
    s.box(1, 15, 12, 21, '*...........\n*...:..:....\n*....Bb.....\n....:..:...v\n...........v\nGG.........x\nGG..***....C', (5, 14))
    s.box(14, 15, 19, 21, 'J.g..J\nJ....J\n......\ngg..gg\n......\nuuu...\n.....C', (17, 14))
    s.box(1, 23, 12, 28, '^^....@@....\n^^.....c....\n............\n....p.......\n......%%%%%%\nm..m....v..q'.replace('%%%%%%', '......'), (13, 25))
    s.box(14, 23, 19, 28, 'X.X..x\n......\n......\nJJ..JJ\nJJ..JJ\nS.....', (17, 22))
    s.box(21, 15, 26, 28, None, (22, 14, 'o'), (23, 14, 'o'), (24, 14, 'o')).put(21, 26, 'p....p\n......\nmm..mm')
    s.box(28, 15, 35, 21, 'B.:B.:B.\nb..b..b.\n........\n........\nb..b....\nB.:B.:..\n........', (29, 14))
    s.box(37, 15, 44, 21, '*......G\n*......G\n...Bb...\n..:.:...\n........\n.......v\n***..x.v', (40, 14))
    s.box(28, 23, 44, 28, 'w..w..w...nK.JJJJ\nc..c..c..........\n.................\n.................\nhh..ss..tt.......\nhh..e...cc..GGG.C', (27, 25))
    p.plan(1, 5, s.rows(), extra=extra)
    for n, y in enumerate((6, 11)):
        s = Sketch(w, d, window='VV')
        s.box(1, 11, 44, 13)
        for i, x in enumerate((1, 8, 32, 39)):
            s.box(x, 3, x + 5, 9, SUITE, (x + 2, 10))
        s.box(15, 3, 30, 9, ('..ss........ss..\n...e.........e..\n................\np......@@@.....p\n......u..cu.....\n................\n................' if n else
                             'p.tt..tt..tt...p\n..cc..cc..cc....\n................\n.......@@@......\nhh....u..cu...ss\nhh.............e\n................'), *[(x, 10, 'o') for x in (18, 19, 20, 25, 26, 27)])
        for i, x in enumerate((1, 8, 32, 39)):
            s.box(x, 15, x + 5, 21, SUITE_BACK, (x + 2, 14))
        s.box(15, 15, 19, 21, 'GG.JJ\n.....\n.....\nnK..C\n.....\n.....\nX.x.X', (17, 14))
        s.box(28, 15, 30, 21, 'q.v\n...\n...\nq.v\n...\n...\nx.X', (29, 14))
        s.box(1, 23, 19, 28, 'Z..Z..Z.:......zz.G\n..................G\n...................\n..aa...aa...aa.....\n..e....e....e.....p\np..................' if n else
              'TT..............hh.\n...................\n.sss.....tt..tt....\n..e......cc..cc....\n...................\np..aa..........x..p', (20, 25))
        s.box(28, 23, 44, 28, 'w..w..Bb..Bb..GG.\nc..c.............\n.................\n.....Bb...Bb.....\n.................\nhhh...p......S..x'.replace('S', 'S' if n else '.'), (27, 25))
        s.box(21, 15, 26, 28, None, *[(x, 14, 'o') for x in (22, 23, 24)]).put(21, 27, 'p....p')
        if n:
            s.put(1, 3, 'M..M.Q').put(1, 4, '......')
        p.plan(y, 5 if y == 6 else 4, s.rows(), extra=extra, floor='birch_planks')
        for x0, x1, a, b in ((1, 6, 9, 9), (8, 13, 9, 9), (32, 37, 9, 9), (39, 44, 9, 9), (1, 6, 15, 15), (8, 13, 15, 15), (32, 37, 15, 15), (39, 44, 15, 15)):
            p.tiles(x0, a, x1, b, IA + 'ceramic_floortiles', y - 1)
    upstairs(p, 25, 21), upstairs(p, 21, 21, 6, west=False)
    for x0, z0, x1, z1 in ((1, 15, 12, 21), (14, 15, 19, 21), (28, 15, 44, 21), (1, 23, 12, 28)):
        p.tiles(x0, z0, x1, z1, IA + 'ceramic_floortiles')
    lamps(p, 5, 6), lamps(p, 10, 6), lamps(p, 15, 6)
    p.cover('flat', 0, 2, w - 1, d - 1, 15)
    p.ac(8, 16, 18), p.ac(34, 16, 18), p.solar(5, 5, 18, 10, 16), p.solar(27, 5, 40, 10, 16)
    # a canopy over the drive, above it a green cross on a white board
    p.fill(16, 5, 0, 29, 5, 0, 'stripped_birch_wood[axis=x]'), p.fill(16, 5, 1, 29, 5, 1, 'birch_slab[type=top]')
    for x in (16, 29):
        p.fill(x, 1, 0, x, 4, 0, 'stripped_birch_log')
    p.fill(19, 7, 1, 26, 14, 1, 'white_concrete')
    p.fill(22, 8, 1, 23, 13, 1, 'green_concrete'), p.fill(20, 10, 1, 25, 11, 1, 'green_concrete')
    p.notice(21, 2, 1, 'north', 'BIRCHWOOD', 'CLINIC', 'By appointment', 'only')
    p.stocks.update({c: 'cafe' for c, b in p.cells.items() if split(b)[0] == 'minecraft:chest' and c[0] < 16 and c[1] == 1 and c[2] < 10})
    done(p, 'private_hospital', category='medical', tiers=['alone'], styles=['*'], zones=['*'], weight=0,
         variants=[{}, {full(f'stripped_birch_{k}'): full(f'stripped_dark_oak_{k}') for k in ('log', 'wood')}])
    W, D = 104, 84
    place('private_hospital', 6, ['forest', 'temperate', 'taiga', 'savanna'], squares='large', slope=8, size=[W, D], threat=8, ruin=.4, spawners=.8, loot=.3, empty_containers=.35,
          strips=[*road(24, -28, 7, 52), strip(24, 24, 56, 8, ASPHALT, wear=.02), *bays(4, 8, 5), *bays(4, 20, 5), *bays(33, 12, 6), strip(46, 30, 12, 6, PAVING),
                  # the garden: paths, a pond, benches of stone
                  strip(76, 10, 3, 66, PAVING, wear=.08), strip(12, 70, 84, 3, PAVING, wear=.08), strip(78, 44, 18, 3, PAVING, wear=.08), strip(82, 26, 14, 12, PAVING, wear=.05), strip(83, 27, 12, 10, 'minecraft:water'),
                  strip(62, 10, 12, 10, 'minecraft:coarse_dirt', wear=.5), strip(80, 50, 1, 8, 'minecraft:smooth_quartz', y=1, every=[2, 2]), strip(20, 74, 40, 1, 'minecraft:oak_leaves[distance=1,persistent=true,waterlogged=false]', y=1, wear=.25),
                  strip(2, 2, 20, 1, 'minecraft:oak_leaves[distance=1,persistent=true,waterlogged=false]', y=1, high=2, wear=.12), strip(33, 2, 69, 1, 'minecraft:oak_leaves[distance=1,persistent=true,waterlogged=false]', y=1, high=2, wear=.12)],
          pieces=[{'building': 'private_hospital', 'x': 29, 'z': 34}])


# ---------------------------------------------------------------- university

BRICK = {**PALE, 'wall': 'bricks', 'wains': 'stone_bricks', 'band': 'smooth_sandstone', 'post': 'cut_sandstone', 'inner': 'birch_planks', 'floor': 'oak_planks', 'cap': 'stone_brick_slab', 'roof': 'deepslate_tile_stairs',
         'verge': 'stone_brick_stairs', 'roofing': 'smooth_stone', 'door': 'dark_oak_door', 'idoor': 'oak_door', 'wood': 'oak', 'chest': 'oak', 'color': 'blue', 'bed': 'blue', 'carpet': 'blue_carpet', 'counter': 'oak_planks',
         'steps': 'stone_brick_stairs'}


def mansard(p, x0, z0, x1, z1, y, steps=5):
    """Slopes on all sides and a flat top, so that a deep house does not carry a mountain."""
    p.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, p.pal['inner'])
    for i in range(steps):
        a, b, c, e = x0 + i, z0 + i, x1 - i, z1 - i
        for x in range(a, c + 1):
            p.set(x, y + i, b, f"{p.pal['roof']}[facing=south,half=bottom]"), p.set(x, y + i, e, f"{p.pal['roof']}[facing=north,half=bottom]")
        for z in range(b + 1, e):
            p.set(a, y + i, z, f"{p.pal['roof']}[facing=east,half=bottom]"), p.set(c, y + i, z, f"{p.pal['roof']}[facing=west,half=bottom]")
    i = steps
    p.fill(x0 + i, y + i - 1, z0 + i, x1 - i, y + i - 1, z1 - i, p.pal['roofing'])
    p.ring(x0 + i, y + i, z0 + i, x1 - i, y + i, z1 - i, p.pal['cap'] + '[type=bottom]')
    for x in (x0 + i + 3, x1 - i - 4):
        p.chimney(x, z1 - i - 3, y + i, y + i + 2)


def lecture(front):
    """Rows of desks that look at the blackboard on the north or the south wall."""
    seats = ['.w.w.w..w.w.w', '.c.c.c..c.c.c', '.............', '.w.w.w..w.w.w', '.c.c.c..c.c.c']
    rows = ['....?????....', '..p...3....u.', '.............', *seats, '.............']
    return '\n'.join(rows if front == 'north' else rows[::-1])


def faculty():
    """A corridor with three rooms on either side, twice; one of them is a laboratory, one was a hiding place."""
    w, d = 46, 26
    p = B(w, 20, d, **BRICK)
    p.most, p.swarm, extra = 4, 2, kit(p)
    for y in (1, 6):
        s = Sketch(w, d, doors=[(22, 2), (23, 2)] if y == 1 else ())
        s.box(1, 13, 44, 14)
        s.box(1, 3, 13, 11, lecture('north'), (3, 12)).box(32, 3, 44, 11, lecture('north'), (42, 12))
        s.box(1, 16, 13, 24, lecture('south') if y == 1 else 'M.M..X.....hh\n...........hh\nMQ.M......x..\n......N......\n....M.......C\n.....M.......\nwwwwwwwwww..S\n.............\nx.X..L...ccc.', (3, 15))
        s.box(32, 16, 44, 24, '****.*****.**\n.............\n.***.***.***.\n.***.***.***.\n..c...c...c..\n.............\n.***.***.***.\n.............\nhh.x..C.v..GG' if y == 1 else lecture('south'), (42, 15))
        if y == 1:
            s.box(15, 3, 30, 11, 'p......__......p'.replace('_', '.') + '\n................\nhh............mm\nhh............mm\n................\n!..............!\n................\n................\n................'.replace('!', 'p'), *[(x, 12, 'o') for x in range(20, 26)])
        else:
            s.box(15, 3, 30, 11, 'w..w..w..w..w..w\nc..c..c..c..c..c\n................\n......tttt......\nhh....cccc....hh\nhh............hh\n................\nss..............\ne.........C....p', (22, 12))
        s.box(15, 16, 20, 24, 'q.q.q.\n......\n......\n......\n......\n......\n......\nv.v.v.\n......', (18, 15))
        s.box(22, 16, 30, 24, None, (24, 15, 'o'), (25, 15, 'o')).put(27, 22, 'mmmm\n....\nX.xp')
        p.plan(y, 5 if y == 1 else 4, s.rows(), extra=extra)
    p.fill(22, 5, 16, 30, 5, 17, 'oak_planks')
    upstairs(p, 23, 22)
    lamps(p, 5, 6), lamps(p, 10, 6)
    mansard(p, 0, 2, w - 1, d - 1, 10)
    p.fill(19, 5, 0, 26, 5, 1, 'smooth_sandstone')
    for x in (19, 26):
        p.fill(x, 1, 0, x, 4, 0, 'cut_sandstone')
    p.notice(21, 2, 1, 'north', 'FACULTY OF', 'SCIENCES', 'Exams: cancelled')
    done(p, 'university_faculty', category='civic', loot='university', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def university_hall():
    """The old main building: the great lecture hall behind the clock tower, offices and the canteen beside it."""
    w, d = 46, 32
    p = B(w, 36, d, **BRICK)
    p.most, extra = 4, kit(p)
    s = Sketch(w, d, front=5, doors=[(22, 5), (23, 5)], window='VV')
    s.box(1, 12, 44, 13)
    s.box(16, 6, 29, 10, 'p............p\n..............\nm............m\nm............m\np............p', *[(x, 11, 'o') for x in (18, 19, 22, 23, 26, 27)])
    s.box(1, 6, 14, 10, 'w..w..w..hh..p\nc..c..c.......\n..............\nuu@uu@uu......\n..........C...', (12, 11))
    s.box(31, 6, 44, 10, 'KnfKF.........\n........tt.tt.\nuiuuu...cc.cc.\n..............\n.........tt.tt', (33, 11))
    rows = ['..............................'] * 16
    s.box(8, 15, 37, 30, None, (12, 14), (33, 14))
    for z in (16, 18, 20, 22, 24):
        s.put(10, z, 'jjjjjjjjjjj....jjjjjjjjjjj')
    s.put(13, 29, '????????????????????').put(21, 27, '3').put(24, 27, 'uuu')
    s.box(1, 15, 6, 22, None, (3, 14, 'o'), (4, 14, 'o')).box(1, 24, 6, 30, 'JJ..JJ\n......\n......\nX.x..X\n......\nJJ..JJ\nR.....', (3, 23))
    s.box(39, 15, 44, 30, 'q.q.q.\n......\n......\n......\nv.v.v.\n%%%d%%\nX.x..X\n......\nJJ..JJ\n......\n......\nJJ..JJ\n......\n......\n......\nX.S..x', (42, 14))
    p.plan(1, 5, s.rows(), extra=extra)
    s = Sketch(w, d, front=5)
    s.box(1, 12, 44, 13)
    s.box(16, 6, 29, 10, '.hhhhh..hhhhh.\n..............\n.....tttt.....\n.....cccc.....\np............p', (22, 11), (23, 11))
    for x in (1, 8, 31, 38):
        s.box(x, 6, x + 5 + (x in (8, 38)), 10, 'w..hh.\nc.....\n....a.\n....e.\np.....', (x + 2, 11))
    s.box(8, 15, 37, 30).blank(8, 15, 37, 30)
    s.box(1, 15, 6, 30, None, (3, 14, 'o'), (4, 14, 'o')).put(1, 25, 'hh..hh\nhh..hh\n......\n......\nhh..hh\nhhC.hh')
    s.box(39, 15, 44, 30, 'w.w.w.\nc.c.c.\n......\nhh....\nhh....\n......\nw.w.w.\nc.c.c.\n......\n......\nss..ss\n.e..e.\n......\n......\nhhhhhh\n......'.replace('hhhhhh\n......', '......\nhhhhhh'), (42, 14))
    p.plan(6, 4, s.rows(), extra=extra)
    p.fill(1, 5, 15, 6, 5, 16, 'oak_planks')
    upstairs(p, 1, 21, west=False)
    # the lecture hall reaches up to the roof; its stage
    p.fill(9, 0, 26, 36, 0, 30, 'spruce_planks')
    lamps(p, 5, 6), lamps(p, 10, 6)
    mansard(p, 0, 5, w - 1, d - 1, 10)
    # the clock tower stands on four pillars before the door
    x0, x1, z0, z1 = 18, 27, 0, 8
    for x in (x0, x1 - 1):
        p.fill(x, 0, z0, x + 1, 9, z0 + 1, 'cut_sandstone')
    p.fill(x0, 5, z0, x1, 5, 4, 'smooth_sandstone')
    p.fill(x0, 6, z0, x1, 9, 4, 'bricks'), p.fill(x0 + 1, 6, z0 + 1, x1 - 1, 9, 4, 'air')
    p.fill(22, 6, 5, 23, 7, 5, 'air')  # from the reading room into the tower
    p.set(20, 6, 1, 'lectern[facing=south,has_book=false,powered=false]'), p.set(25, 6, 1, 'gray_carpet'), p.set(25, 6, 2, 'white_candle[candles=3,lit=false]')
    p.fill(x0, 10, z0, x1, 27, z1, 'bricks'), p.fill(x0 + 1, 11, z0 + 1, x1 - 1, 26, z1 - 1, 'air')
    for y in (10, 18, 27):
        p.ring(x0, y, z0, x1, y, z1, 'smooth_sandstone')
    for x in (x0, x1):
        for z in (z0, z1):
            p.fill(x, 10, z, x, 27, z, 'cut_sandstone')
    for z in (z0, z1):
        for x, y in disc_cells(22.5, 22.5, 3.2):
            p.set(x, y, z, 'smooth_quartz')
        for x, y in ((22, 22), (22, 23), (22, 24), (23, 22), (24, 22)):
            p.set(x, y, z, 'black_concrete')
        for x in (20, 25):
            p.fill(x, 13, z, x, 15, z, 'glass_pane')
    i = 0
    while x0 + i <= x1 - i and z0 + i <= z1 - i:
        p.fill(x0 + i, 28 + i, z0 + i, x1 - i, 28 + i, z1 - i, 'deepslate_tiles')
        i += 1
    p.fill(22, 28 + i, 4, 23, 30 + i, 4, 'iron_bars')
    p.notice(21, 2, 4, 'north', 'UNIVERSITY', 'founded 1874', 'closed for', 'the summer')
    p.levels, p.attic = {1, 6}, 10
    done(p, 'university_hall', category='civic', loot='university', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def disc_cells(cx, cy, r):
    return [(x, y) for x in range(int(cx - r), int(cx + r) + 2) for y in range(int(cy - r), int(cy + r) + 2) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r]


def university_library():
    w, d = 34, 26
    p = B(w, 20, d, **{**BRICK, 'color': 'green', 'carpet': 'green_carpet'})
    p.most, extra = 3, kit(p)
    shelves = 'hhhh.hhhh.hhhh'
    for y in (1, 6):
        s = Sketch(w, d, doors=[(16, 2), (17, 2)] if y == 1 else (), window='VV')
        for z in (12, 13, 16, 17, 20, 21):
            s.put(2, z, shelves[:9]), s.put(23, z, shelves[:9])
        s.put(1, 24, 'hhhhh.hhhh').put(23, 24, 'hhhh.hhhhh')
        for x in (3, 9, 21, 27):
            s.put(x, 5, 'cttc\ncttc')
        if y == 1:
            s.put(13, 8, 'u@uuu@uu\nu.c...c.\nu.......').put(1, 9, 'ss.p').put(29, 9, 'p.ss')
        else:
            s.put(13, 8, '3......3').put(1, 9, 'M.Mx').put(29, 9, 'X.C.').put(14, 23, 'S')
        p.plan(y, 5 if y == 1 else 4, s.rows(), extra=extra)
    p.fill(13, 5, 14, 20, 5, 15, 'oak_planks')
    upstairs(p, 16, 20)
    p.rails(6, [(18, z) for z in range(17, 21)], 'iron_bars')
    p.rug(12, 4, 21, 6), p.rug(13, 11, 20, 13, 6)
    lamps(p, 5, 6), lamps(p, 10, 6)
    mansard(p, 0, 2, w - 1, d - 1, 10)
    p.notice(15, 2, 1, 'north', 'LIBRARY', 'Silence', 'saves lives')
    p.set(3, 1, 3, 'chest[facing=south,type=single]')
    done(p, 'university_library', category='civic', loot='university', tiers=['alone'], styles=['*'], zones=['*'], weight=0)


def university():
    W, D = 158, 136
    lawn = [strip(73, 8, 12, 84, PAVING, wear=.04), strip(42, 62, 74, 6, PAVING, wear=.04), strip(42, 28, 5, 66, PAVING, wear=.05), strip(111, 28, 5, 66, PAVING, wear=.05), strip(20, 90, 118, 5, PAVING, wear=.05),
            strip(70, 56, 18, 18, PAVING, wear=.03), strip(74, 60, 10, 10, 'minecraft:stone_bricks', y=1, ring=True), strip(75, 61, 8, 8, 'minecraft:water'), strip(78, 64, 2, 2, 'minecraft:cut_sandstone', y=0, high=4)]
    hedge = 'minecraft:oak_leaves[distance=1,persistent=true,waterlogged=false]'
    lawn += [strip(x, z, 1, 22, hedge, y=1, wear=.2) for x in (71, 86) for z in (30, 76)] + [strip(x, 34, 2, 20, 'minecraft:stone_brick_stairs[facing={},half=bottom,shape=straight,waterlogged=false]'.format(f), y=1, every=[3, 5])
                                                                                               for x, f in ((66, 'east'), (90, 'west'))]
    place('university', 6, ['open', 'forest', 'temperate', 'taiga', 'savanna'], squares='large', slope=14, water=.08, size=[W, D], threat=9, ruin=.4, spawners=.7, loot=.25, empty_containers=.35,
          strips=[*road(75, -28, 7, 38), strip(16, 10, 126, 8, ASPHALT, wear=.02), *bays(18, 18, 6), *bays(118, 18, 6), *bays(18, 4, 12), *bays(92, 4, 12), *lawn],
          pieces=[{'building': 'university_hall', 'x': 56, 'z': 97}, {'building': 'university_faculty', 'x': 14, 'z': 38, 'turn': 1}, {'building': 'university_faculty', 'x': 118, 'z': 38, 'turn': 3},
                  {'building': 'university_library', 'x': 16, 'z': 98}, {'building': 'city_cafe', 'x': 114, 'z': 99}])


def make():
    guard_post(), laboratory()
    prison_block(), prison_main(), prison_tower(), prison()
    private_hospital()
    faculty(), university_hall(), university_library(), university()


if __name__ == '__main__':
    make()
