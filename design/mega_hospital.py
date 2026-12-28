"""The main hospital of a mega city: a whole block with an ambulance yard, a kitchen house and three storeys below (deep.py).

Every storey appears once: entrance and emergency, theatres, wards, children, intensive care, and the ward that held out.
"""
from metropolis_services import CHILDREN, EXAM, GLASS, LAB, LIGHT, GRAY, OFFICE, WARD, WARD_FULL, WC, WHITE
from metropolis_sheet import *

W = D = 46
MAIN, KITCHEN_HOUSE = rect(1, 4, 44, 29), rect(1, 34, 18, 45)
BLUE = T + 'cyan_concrete'
COLUMNS = ((2, 8), (10, 16), (18, 27), (29, 35), (37, 43))
FRONT_HALL, BACK_HALL = (11, 12), (21, 22)  # rows of the two corridors
WINGS = (16, 30)  # where a corridor leaves the hall with the lifts

THEATRE = """
KKk.L.f
..L.L..
...Bb.x
..L.L..
i....wq
"""
SCRUB = """
ww.ww.q
.......
R.....R
R.....i
f.....i
"""
RECOVERY = """
nBb.nBb..nBb.V
...Y...Y......
..............
..............
nBb.nBb..nBb.f
C...l.....x...
"""
INTENSIVE = """
nBb..nBb..nBbL
...G....G.....
..............
.....PHP......
nBb...C.nBb.xf
...........w.q
"""
PLAYROOM = """
jj..V..SSS.j.h
...,,,,,,..j.h
j..,,TT,,.....
...,,TT,,..C..
m....C....TCTC
M..j....p.CT..
"""
DAYROOM = """
hhh.V..L.CTC.p
....c..a.CTC..
.a.....a......
.a............
p..SSS....CTTC
...ccc....CTTC
"""
CAMP = """
mM..mM..mM.l.i
..........g..i
..g...........
............mM
mM..g...mM..%.
..l..g....mM.x
"""
STERILE = """
iii...iii
i.......i
i..iii..i
i..iii..i
i.......&
KKk....ww
"""
NURSES = """
HPf..RR.N
C.......h
.......,h
SS..a....
c......KF
p......Kk
"""
RECEPTION = """
fHPH.SSS.p
..C....c..
..........
--X---....
..........
"""
WAITING = """
SSS.SSS.Lp
..........
..c....c..
..........
V.CC.CC..x
"""
LOBBY = """
S......
Sc.....
S......
p..-X--
...PCH.
"""
PHARMACY = """
iii.iii
i..C..&
i.....i
..-X---
.......
"""
EMERGENCY = """
nBb.nBb.nBb.KkK
...Y...Y...Y...
.....C.........
Bb..PHP......Bb
x.f.......w.L.%
"""
WAY_THROUGH = """
f.....p
.......
......g
.......
S....SS
"""
CANTEEN = """
p.CTTC..........
..CTTC......CTTC
............CTTC
.CTTC..CTTC.....
.CTTC..CTTC....V
................
---X-----d++++++
..........+F.iii
KkOOKK.KK.:....i
iF.....KKk+x.$.i
"""


def skin(x, y, z, side, u):
    if y == 0:
        return WHITE
    if side in ('north', 'south'):
        if side == 'north' and 17 <= u <= 28:
            return BLUE if u in (17, 28) else M + 'cyan_stained_glass'
        return WHITE if y == 1 or u % 9 == 0 else LIGHT if u % 9 == 5 else GLASS
    return GLASS if z in (11, 12, 21, 22) else WHITE if y == 1 or u % 5 == 0 else LIGHT if u % 5 in (1, 4) else GLASS


def relief(x, y, z, side, u):
    if side == 'north' and 16 <= u <= 29:
        return BLUE if u in (16, 29) else None
    return slab(WHITE, 'top') if y == 0 and side in ('north', 'south') else slab(LIGHT) if y == 2 and side in ('north', 'south') and u % 9 == 0 else None


def sheet(front, left, right, rear):
    """Two rows of rooms on two corridors; between them the hall with the lifts, a wide room and the back stairs."""
    s = Sheet(W, D).core(19, 13)
    for i, (a, b) in enumerate(COLUMNS):
        if i != 2:
            s.room(a, 5, b, 9, front[i], (a + 3, 10))
        if rear[i] is not None:
            s.room(a, 24, b, 28, flip(rear[i]) if i != 2 else rear[i], (a + 3, 23))
    s.put(18, 5, front[2])
    s.room(2, 14, 15, 19, left, (5, 13), (9, 20)).room(35, 14, 43, 19, right, (38, 13), (40, 20))
    s.room(31, 14, 33, 19, '', (31, 13), (31, 20)).well(32, 14)
    return s


def access(p, x, z0, out):
    """Staff door across a corridor two wide: an iron door that opens with a button on either side, never with a key.
    out is the side of the hall, 1 for east."""
    door, wall = z0, z0 + 1
    facing = 'west' if out > 0 else 'east'
    p.fill(x, 0, door, x, 0, wall, T + 'concrete')
    p.fill(x, 1, wall, x, 3, wall, WHITE)
    p.set(x, 3, door, M + 'redstone_lamp[lit=false]')
    p.fill(x, 1, door, x, 2, door, None)
    p.door(x, 1, door, facing, M + 'iron_door')
    for side in (-1, 1):
        for z in (door, wall):
            p.set(x + side, 0, z, M + ('yellow_concrete' if (z + side) % 2 else 'black_concrete'))
        for y in (1, 2, 3):
            p.set(x + side, y, wall, None), p.set(x + side, y, door, None)
        p.set(x + side, 2, wall, f'{M}stone_button[face=wall,facing={"east" if side > 0 else "west"},powered=false]')
    p.notice(x + out, 3, wall, 'east' if out > 0 else 'west', 'STAFF ONLY', 'Card please', '(it is broken,', 'just press)')


def wings(p, floor, stripe):
    """Behind the staff doors floor and walls have another colour."""
    for row in (*FRONT_HALL, *BACK_HALL):
        for x in [*range(2, WINGS[0]), *range(WINGS[1] + 1, 44)]:
            if p.get(x, 0, row) and 'yellow' not in p.get(x, 0, row) and 'black' not in p.get(x, 0, row):
                p.set(x, 0, row, floor)
            for z in (row - 1, row + 1):
                if p.get(x, 1, z) == M + 'white_concrete':
                    p.set(x, 1, z, stripe)


def ambulance(p, x, z, nose=-1):
    """Two wide and six long, with a lime stripe. nose is the direction along z it looks to."""
    for a in range(6):
        cz = z + a if nose < 0 else z + 5 - a
        for cx in (x, x + 1):
            p.set(cx, 1, cz, M + 'black_concrete' if a in (1, 4) else M + ('lime_concrete' if a == 3 else 'white_concrete'))
            if a:
                p.set(cx, 2, cz, M + 'black_stained_glass' if a == 1 else M + 'white_concrete')
            if a > 1:
                p.set(cx, 3, cz, slab(M + 'smooth_quartz'))


def ground():
    s = sheet((EXAM, WC, '\n'.join(['.' * 10] * 5), PHARMACY, OFFICE), RECOVERY, NURSES, (LAB.replace('&', '.'), flip(WAY_THROUGH), WAITING, None, None))
    s.put(18, 5, LOBBY)
    s.room(29, 24, 43, 28, EMERGENCY, (32, 23), (40, 23))
    s.put(17, 12, 'p').put(28, 21, 'x')
    base = level(s, MAIN, skin, 'mega0', relief=relief, soft='light_blue', live=M + 'polished_andesite', hall=M + 'polished_andesite')
    access(base, WINGS[1], BACK_HALL[0], -1)
    wings(base, M + 'polished_diorite', M + 'lime_concrete')
    thin(base)
    entry(base, (20, 21, 22, 23), 4)
    # canopy over the entrance, and the way down to the car park beside the desk
    for x in range(15, 31):
        for z in (0, 1, 2, 3):
            base.set(x, 0, z, T + 'concrete')
            base.set(x, 3, z, BLUE if z == 0 else slab(WHITE, 'top'))
    for x in (15, 19, 24, 30):
        base.fill(x, 1, 0, x, 2, 0, WHITE)
    for z in range(5, 11):
        for x in (25, 26, 27):
            base.fill(x, 1, z, x, 2, z, None)
    for z in range(7, 11):
        base.set(25, 1, z, A + 'metal_railing[east=true]')
    for x in (26, 27):
        base.set(x, 1, 6, A + 'metal_railing[south=true]')
    base.notice(27, 2, 5, 'south', 'CAR PARK', 'down the stairs', 'Storey -2')
    # yard: two ramps, the drive to the bay and the covered way to the kitchen
    entry(base, (12, 13), 29, 'south')
    entry(base, (34, 35, 36, 37), 29, 'south', kind=A + 'folding_metal_door')
    yard = base.rooms[0]
    for x in range(1, 45):
        for z in range(30, 46):
            drive = x >= 20
            base.set(x, 0, z, T + 'asphalt' if drive else M + 'smooth_stone')
            yard.add((x, z))
    for z in range(30, 34):
        for x in range(10, 16):
            base.set(x, 3, z, slab(WHITE, 'top'))
        if z in (30, 33):
            base.fill(10, 1, z, 10, 2, z, LIGHT), base.fill(15, 1, z, 15, 2, z, LIGHT)
    for x in range(28, 40):
        for z in range(30, 35):
            base.set(x, 3, z, BLUE if z == 34 or x in (28, 39) else slab(WHITE, 'top'))
        for z in range(30, 46):
            if x in (28, 39) and z % 2:
                base.set(x, 0, z, WHITE)
    for x in (28, 39):
        base.fill(x, 1, 34, x, 2, 34, WHITE)
    ambulance(base, 30, 34, 1), ambulance(base, 32, 40)
    for x0, words in ((21, ('CAR PARK', 'Visitors', 'Storey -2')), (40, ('AMBULANCES', 'only', 'Storey -1'))):
        for z in range(36, 44):
            base.set(x0 - 1, 1, z, A + 'metal_railing[east=true]')
            base.set(x0 + 4, 1, z, A + 'metal_railing[west=true]') if x0 + 4 < 45 else None
        for x in range(x0, x0 + 4):
            base.set(x, 1, 35, T + ('yellow_concrete' if x % 2 else 'gray_concrete'))
            base.set(x, 0, 44, M + 'white_concrete')
        base.fill(x0 - 1, 1, 44, x0 - 1, 2, 44, T + 'yellow_concrete')
        base.notice(x0 - 1, 2, 45, 'south', *words)
    for x, z in ((3, 31), (6, 32), (18, 31)):
        base.set(x, 0, z, M + 'grass_block'), base.set(x, 1, z, M + 'oak_leaves[persistent=true]')
    # kitchen and canteen
    house = Tower(W, 4, D)
    house.shell(0, 4, KITCHEN_HOUSE, lambda x, y, z, side, u: WHITE if y < 2 or u % 4 == 1 else GLASS if y == 2 else BLUE)
    house.plan(0, CANTEEN, 'mega kitchen', 4, at=(2, 35), soft='orange', wood='birch')
    thin(house, 1, 0)
    for c in [c for c in base.cells if (c[0], c[2]) in KITCHEN_HOUSE]:
        del base.cells[c]
    base.cells.update(house.cells)
    yard -= KITCHEN_HOUSE
    yard |= house.rooms[0]
    for i, x in enumerate((12, 13)):
        base.fill(x, 1, 34, x, 2, 34, None)
        base.door(x, 1, 34, 'north', C + 'framed_glass_door', hinge='right' if i else 'left', open_=i == 0)
        yard.add((x, 34))
    base.notice(11, 2, 33, 'north', 'CANTEEN', 'Soup until 14:00', 'No soup')
    for c, b in base.cells.items():
        if split(b)[0] == M + 'chest' and (c[0], c[2]) in KITCHEN_HOUSE:
            base.stocks[c] = 'cafe'
    return base


def storey(seed, front, left, right, rear, floor, stripe, chests=1, **pal):
    p = level(sheet(front, left, right, rear), MAIN, skin, seed, relief=relief, below=4, bed=M + 'white_concrete', **pal)
    for z0, x, out in ((z, x, out) for z in (FRONT_HALL[0], BACK_HALL[0]) for x, out in zip(WINGS, (1, -1))):
        access(p, x, z0, out)
    wings(p, floor, stripe)
    return thin(p, chests)


def top():
    roof = flat_roof(W, D, MAIN, (32, 14), h=12, parapet=WHITE, width=2, house=WHITE)
    roof.core(19, 13, 0, 4, False, 4, wall=WHITE, wc=False, lift=False, top=True)
    roof.fill(19, 4, 13, 27, 4, 20, slab(GRAY, 'top'))
    roof.rooms[0] -= rect(19, 13, 27, 20)
    # landing place on legs
    for x, z in ((6, 12), (14, 12), (6, 20), (14, 20)):
        roof.fill(x, 1, z, x, 2, z, LIGHT)
    for cx, cz in disc(10, 16, 6.4):
        r = ((cx - 10) ** 2 + (cz - 16) ** 2) ** .5
        roof.set(cx, 3, cz, WHITE if r > 5.2 or abs(cx - 10) == 2 and abs(cz - 16) <= 2 or cz == 16 and abs(cx - 10) < 2 else M + 'lime_concrete' if r > 4.4 else GRAY)
    for i in range(2):
        roof.set(10, 1 + i, 8 + i, T + 'concrete_stairs[facing=south,half=bottom]')
    roof.unit(38, 1, 8, 5, 3), roof.unit(38, 1, 22, 5, 3), roof.unit(20, 1, 25, 6, 2)
    roof.fill(16, 1, 4, 29, 1, 4, BLUE), roof.fill(17, 2, 4, 28, 10, 4, WHITE)
    write(roof, 21, 4, 4, 'H', M + 'lime_concrete')
    for x in (17, 28):
        roof.fill(x, 2, 5, x, 6, 5, M + 'iron_bars')
    return roof


def main():
    base = ground()
    desk = RECEPTION
    floors = [
        storey('mega1', (THEATRE, THEATRE, desk, THEATRE, SCRUB), RECOVERY, STERILE, (LAB.replace('&', '$'), OFFICE, WAITING, OFFICE, SCRUB), M + 'lime_terracotta', M + 'lime_concrete', 2, soft='green'),
        storey('mega2', (WARD, WARD_FULL, desk, WARD, EXAM), DAYROOM, NURSES, (WARD, WARD_FULL, WAITING, WC, WARD.replace('C', '$')), M + 'light_blue_terracotta', M + 'light_blue_concrete', soft='cyan'),
        storey('mega3', (CHILDREN, WARD, desk, CHILDREN, WARD_FULL), PLAYROOM, NURSES, (WARD, CHILDREN, WAITING, WC, CHILDREN.replace('R', '$')), M + 'yellow_terracotta', M + 'yellow_concrete', soft='orange'),
        storey('mega4', (WARD, EXAM, desk, WARD, OFFICE), INTENSIVE, STERILE, (WARD, LAB.replace('&', '.'), WAITING, WC, WARD), M + 'white_terracotta', M + 'cyan_concrete', soft='green'),
        storey('mega5', (WARD_FULL, WARD, desk, WARD_FULL, WARD), CAMP, NURSES, (WARD_FULL, OFFICE, WAITING, WC, WARD.replace('C', '&')), M + 'light_gray_terracotta', M + 'orange_concrete', soft='red')]
    # the kitchen house has its roof at the height of the first storey, which stands only once
    for x, z in KITCHEN_HOUSE:
        floors[0].set(x, 0, z, GRAY)
        if (x, z) in edge(KITCHEN_HOUSE):
            floors[0].set(x, 1, z, slab(WHITE))
    floors[0].unit(4, 1, 38, 4, 3)
    floors[0].fill(12, 1, 41, 12, 3, 41, B + 'large_pipes')
    build('mega_hospital', base, floors, top(), category='medical', role='mega_hospital', tiers=['mega'], styles=['*'], zones=['core', 'mid', 'edge'], since='1.4.0',
          weight=1, max=1, min_floors=5, max_floors=5, ruin=.4, min_development=0,
          variants=[{}, {**swap(cyan='green'), M + 'cyan_stained_glass': M + 'green_stained_glass'}, {**swap(cyan='blue'), M + 'cyan_stained_glass': M + 'blue_stained_glass'}],
          rubble=[T + 'concrete', M + 'gravel', M + 'white_concrete'])


if __name__ == '__main__':
    main()
    report()
