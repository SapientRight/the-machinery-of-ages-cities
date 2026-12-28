"""Services shared by the large cities and the mega city: school, hospital, police, pharmacy, fire station, supermarket."""
from metropolis_sheet import *

INFO = dict(tiers=['large', 'mega'], styles=['*'], min_development=0)
GLASS, WHITE, GRAY, LIGHT = M + 'light_blue_stained_glass', T + 'white_concrete', T + 'gray_concrete', T + 'light_gray_concrete'

# ---------------------------------------------------------------- school

CLASS_NEAT = """
N..PC.PC.
H..PC.PC.
C........
...PC.PC.
p..PC.PC.
N.......f
"""
CLASS_CAMP = """
N..PC.xx.
H..PC..x.
C.......$
.mM..mM.j
.mM.z.mMl
N..gg...v
"""
CLASS_LAB = """
k..WTTW.h
K..WTTW.h
K........
K..WTTW.f
O..WTTW.f
p.......N
"""
CLASS_MUSIC = """
N..C.C.-.
H.....C-X
C..C.C...
........W
SS..QQ..x
p.......N
"""
LIBRARY = """
h..h.h.hh
h..h.h..S
...h.h.cS
h.......S
h..CTTC.L
h..CTTC.p
"""
LOBBY = """
p.......p
SS..,..hh
.........
..--X....
...C.....
N.......V
"""
HEAD = """
hHPh.p
h.C...
.....f
......
SS.c.f
N.....
"""
STORE = """
ii.ii%
......
x.&.ix
.....i
i.xx..
......
"""
TOILETS = """
.wqw.
.....
.....
d+d+d
.+.+.
t+t+t
"""
STAFF = """
.KkOF.
......
CTTC.S
CTTC.S
.....c
h.fpLN
"""
STAFF_LEFT = """
.KkOFx
......
CTTC.Q
.....Q
mM..z.
g.l.mM
"""


def school():
    w, d, mask, stair = 40, 28, rect(1, 2, 38, 19), (36, 13)
    orange, pier_n, pier_s = T + 'orange_concrete', (1, 11, 21, 28, 38), (1, 11, 21, 27, 34, 38)

    def skin(x, y, z, side, u):
        if y == 0:
            return WHITE
        if side in ('north', 'south'):
            if u in (pier_n if side == 'north' else pier_s):
                return orange
            if side == 'south' and 22 <= u <= 26:
                return WHITE if y < 3 else M + 'white_stained_glass'
            return WHITE if y == 1 else GRAY if (u - 1) % 10 == 5 else GLASS
        return GLASS if z in (10, 11) else M + 'bricks'

    def relief(x, y, z, side, u):
        if side == 'north':
            return orange if u in pier_n else slab(LIGHT, 'top') if y == 0 else slab(WHITE, 'top') if y == 3 else None
        if side == 'south':
            return slab(WHITE, 'top') if y == 0 else None
        return M + 'bricks' if side != 'corner' and u in (6, 15) else None

    def sheet(rooms, ground=False):
        s = Sheet(w, d).well(*stair)
        a, b, c, e, f, g, k = rooms
        s.room(2, 3, 10, 8, a, (3, 9))
        s.room(12, 3, 20, 8, b, (13, 9)) if not ground else s.room(12, 3, 20, 8, b).gap(13, 9, 19, 9)
        s.room(22, 3, 27, 8, c, (24, 9))
        s.room(29, 3, 37, 8, e, (30, 9))
        s.room(2, 13, 10, 18, f, (3, 12))
        s.room(12, 13, 20, 18, g, (13, 12))
        s.room(22, 13, 26, 18, TOILETS, (22, 12))
        s.room(28, 13, 33, 18, k, (28, 12))
        s.room(35, 13, 37, 18).gap(35, 12, 37, 12)
        s.put(6, 10, 'R').put(15, 11, 'g').put(20, 10, 'R').put(26, 11, 'p').put(33, 10, 'x')
        return s

    ground = sheet((flip(CLASS_NEAT), LOBBY, HEAD, LIBRARY, CLASS_LAB, CLASS_NEAT.replace('f', '&'), STAFF), True)
    base = level(ground, mask, skin, 'school0', relief=relief, soft='orange', hall=M + 'smooth_stone')
    entry(base, (15, 16, 17), 2)
    entry(base, (2, 3), 19, 'south')
    for x in range(13, 20):
        for z in (0, 1):
            base.set(x, 3, z, slab(orange, 'top'))
    for x in (13, 19):
        base.fill(x, 0, 0, x, 3, 0, orange)
    base.notice(27, 2, 20, 'south', 'SHELTER', 'under the hatch', 'Room for 60.', '112 came')
    # schoolyard: ball court, planted corner, bicycle stand, fence
    for x in range(1, 39):
        for z in range(20, 28):
            line = 12 <= x <= 28 and (z in (20, 27) or x in (12, 28, 20)) or (x in (15, 25) and 22 <= z <= 25)
            base.set(x, 0, z, WHITE if line else T + 'green_concrete' if 12 < x < 28 else M + 'smooth_stone')
            base.rooms[0].add((x, z))
    for x in (12, 28):
        base.fill(x, 1, 23, x, 2, 23, M + 'iron_bars')
        base.fill(x, 3, 22, x, 3, 24, WHITE)
        base.set(x + (1 if x == 12 else -1), 3, 23, A + 'metal_railing[north=true,south=true]')
    for x, z in ((4, 24), (8, 26), (32, 23), (36, 26)):
        base.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, M + 'grass_block')
        base.fill(x - 1, 2, z - 1, x + 1, 3, z + 1, M + 'oak_leaves[persistent=true]')
        base.fill(x, 1, z, x, 2, z, M + 'oak_log')
    for x in (31, 33, 35):
        base.set(x, 1, 20, A + 'metal_railing[east=true,west=true]')
    for x in range(1, 39):
        if x % 13 not in (5, 6):
            base.put(x, 1, 27, M + 'iron_bars')
    floors = [level(sheet((CLASS_CAMP, flip(CLASS_NEAT), STORE, flip(CLASS_MUSIC), CLASS_NEAT, CLASS_LAB, STAFF_LEFT)), mask, skin, 'school1', relief=relief, below=4, soft='blue'),
              level(sheet((flip(CLASS_NEAT), flip(CLASS_LAB), HEAD.replace('L', '$'), flip(CLASS_NEAT), CLASS_MUSIC, CLASS_NEAT.replace('f', '&'), STAFF)), mask, skin, 'school2', relief=relief, below=4, soft='green', wood='birch')]
    roof = flat_roof(w, d, mask, stair, h=8, width=2, parapet=WHITE, house=orange, door='west')
    for x in range(4, 26, 5):
        for z in (6, 10, 14):
            roof.fill(x, 1, z, x + 3, 1, z, slab(M + 'polished_blackstone'))
            roof.fill(x, 1, z + 1, x + 3, 1, z + 1, st(M + 'polished_blackstone', 'south'))
    roof.unit(28, 1, 6, 4, 2)
    write(roof, 26, 2, 2, 'SCHOOL', orange, -1)
    for x in (5, 15, 26):
        roof.fill(x, 1, 3, x, 4, 3, M + 'iron_bars')
    build('metro_school', base, floors, roof, category='civic', role='school', zones=['mid', 'edge', 'core'], weight=8, max=4, min_floors=1, max_floors=2,
          variants=[{}, {**swap(orange='cyan')}, {**swap(orange='red'), M + 'bricks': A + 'sandy_bricks'}], rubble=[T + 'concrete', M + 'bricks', M + 'gravel'], **INFO)


# ---------------------------------------------------------------- hospital

WARD = """
nBb.bBn
.......
V.....C
nBb.bBn
.......
"""
WARD_FULL = """
nBb.bBY
......g
mM...mM
xBb.l..
.......
"""
CHILDREN = """
nBb.bBn
j.....j
R.....V
nBb.bBn
.......
"""
EXAM = """
HPh.bBn
C.....Y
.......
f.C..wq
.......
"""
OFFICE = """
hHPh.SS
h.C...c
......p
f.....h
.......
"""
LAB = """
KkKKK.i
......i
KKK.H.i
....C.&
.......
"""
WC = """
t+t+t.w
.+.+..w
d+d+..q
.......
.......
"""
SURGERY = """
KKk.KK+fiiih
......+.....
..Bb..d.....
......+.....
L....L+ww.&.
f..x.f+.x...
"""
CARE = """
Hf.hGnBb.GnBb
C...G....G...
....GdGGGGdGG
.............
V..--X-..bB.n
SS.f.C...p.wq
"""
XRAY = """
PHp.+.......N
.C..G..QQ...f
....d..-bB-..
i.&.G........
i...+...w.q.x
ii.i+.L...xx.
"""
CANTEEN = """
KkOF..CTTC.TC
......CTTC.TC
.............
.CTTC..CTTC.p
.CTTC..CTTC.V
p......x.....
"""
OVERFLOW = """
mM.mM.+fi.ih
......+.....
mM.l..d.....
......+...C.
mM.z..+x.PHP
gg.vv.+%....
"""


def hospital():
    w, d, mask = 44, 30, rect(1, 2, 42, 27)
    blue = T + 'cyan_concrete'

    def skin(x, y, z, side, u):
        if y == 0:
            return WHITE
        if side in ('north', 'south'):
            if 18 <= u <= 24:
                return blue if u in (18, 24) else M + 'cyan_stained_glass'
            return WHITE if y == 1 or u % 8 == 1 else LIGHT if u % 8 == 5 else GLASS
        return GLASS if z in (9, 10, 19, 20) and y > 0 else WHITE if y == 1 or u % 5 == 0 else LIGHT if u % 5 in (1, 4) else GLASS

    def relief(x, y, z, side, u):
        if side in ('north', 'south') and 17 <= u <= 25:
            return blue if u in (17, 25) else None
        return slab(WHITE, 'top') if y == 0 else slab(LIGHT) if y == 2 and side in ('north', 'south') and u % 8 == 1 else None

    cols = ((2, 8), (10, 16), (18, 24), (26, 32), (34, 41))

    def sheet(front, left, right, rear, ground=False):
        s = Sheet(w, d).core(17, 11)
        for i, (a, b) in enumerate(cols):
            if front[i]:
                s.room(a, 3, b, 7, flip(front[i]) if front[i] is WC else front[i], (a + 3, 8))
            s.room(a, 22, b, 26, flip(rear[i]) if rear[i] is not WC else flip(WC), (a + 3, 21))
        s.room(2, 12, 13, 17, left, (14, 14)).room(29, 12, 41, 17, right, (28, 14))
        s.put(9, 9, 'g').put(33, 9, 'p').put(12, 20, 'x').put(31, 20, 'W').put(15, 17, 'p')
        return s

    ground = sheet((EXAM, None, None, None, OFFICE), SURGERY, XRAY, (LAB, OFFICE, WC, EXAM.replace('h', '%'), LAB.replace('&', '.')), True)
    ground.put(10, 3, """
p.SSSS...........SSSS.p
...c...............c...
.......................
..SS....---X---....h...
.........HCHC......h...
""")
    base = level(ground, mask, skin, 'hosp0', relief=relief, soft='light_blue', live=M + 'polished_andesite', hall=M + 'polished_andesite')
    thin(base)
    entry(base, (20, 21, 22, 23), 2)
    entry(base, (10, 11), 27, 'south')
    for x in range(12, 32):
        for z in (0, 1):
            base.set(x, 3, z, blue if z == 0 else slab(WHITE, 'top'))
    for x in (12, 18, 25, 31):
        base.fill(x, 0, 0, x, 2, 0, WHITE)
    for x in range(6, 16):
        for z in (28, 29):
            base.set(x, 0, z, T + 'asphalt')
            base.set(x, 3, z, slab(blue, 'top'))
            base.rooms[0].add((x, z))
    floors = [level(sheet((WARD, WARD_FULL, OFFICE, WARD, EXAM), SURGERY.replace('%', '.'), CARE, (WARD, WARD_FULL, WC, WARD, LAB.replace('&', '$'))), mask, skin, 'hosp1', relief=relief, below=4, bed=M + 'white_concrete', soft='cyan'),
              level(sheet((CHILDREN, WARD, OFFICE, CHILDREN, WARD_FULL), OVERFLOW, CANTEEN, (WARD, CHILDREN, WC, WARD_FULL, EXAM.replace('h', '&'))), mask, skin, 'hosp2', relief=relief, below=4, bed=M + 'white_concrete', soft='orange'),
              level(sheet((WARD_FULL, WARD, LAB, OFFICE, WARD), SURGERY, CARE, (OFFICE, WARD, WC, LAB.replace('&', '.'), WARD)), mask, skin, 'hosp3', relief=relief, below=4, bed=M + 'light_gray_wool', soft='green')]
    for f in floors:
        thin(f)
    roof = Tower(w, 12, d)
    roof.core(17, 11, 0, 4, False, 4, wall=WHITE, wc=False, lift=False, top=True)
    roof.fill(17, 4, 11, 25, 4, 18, slab(GRAY, 'top'))
    roof.roof_slab(0, mask, GRAY)
    keep = rect(17, 11, 25, 18)
    roof.rooms[0] -= keep
    for x, z in edge(mask):
        roof.set(x, 1, z, WHITE)
    # helipad on legs with stairs, big sign, machinery
    for x, z in ((30, 11), (38, 11), (30, 19), (38, 19)):
        roof.fill(x, 1, z, x, 2, z, LIGHT)
    for cx, cz in disc(34, 15, 6.4):
        r = ((cx - 34) ** 2 + (cz - 15) ** 2) ** .5
        roof.set(cx, 3, cz, WHITE if r > 5.2 or abs(cx - 34) == 2 and abs(cz - 15) <= 2 or cz == 15 and abs(cx - 34) < 2 else blue if r > 4.4 else GRAY)
    for i in range(2):
        roof.set(34, 1 + i, 7 + i, T + 'concrete_stairs[facing=south,half=bottom]')
    roof.unit(5, 1, 6, 5, 3)
    roof.unit(5, 1, 19, 5, 3)
    roof.unit(27, 1, 22, 4, 2)
    roof.fill(11, 1, 13, 14, 3, 16, LIGHT)
    roof.fill(14, 1, 2, 28, 1, 2, blue)
    roof.fill(15, 2, 2, 27, 10, 2, WHITE)
    write(roof, 22, 4, 2, 'H', T + 'blue_concrete')
    for x in (15, 27):
        roof.fill(x, 2, 3, x, 6, 3, M + 'iron_bars')
    build('metro_hospital', base, floors, roof, category='medical', role='hospital', zones=['core', 'mid', 'edge'], weight=8, max=2, min_floors=3, max_floors=7,
          variants=[{}, {**swap(cyan='green'), M + 'cyan_stained_glass': M + 'green_stained_glass'}, {**swap(cyan='blue', white='light_gray'), M + 'cyan_stained_glass': M + 'blue_stained_glass'}],
          rubble=[T + 'concrete', M + 'gravel', M + 'white_concrete'], **INFO)


# ---------------------------------------------------------------- police headquarters

CELLS = """
...........
.HP.....f.$
.C......f..
...........
IJIIIJIIIJI
...I...I...
Bb.I...I.mM
..tI..tI..t
l..I.v.I.z.
"""
INTERVIEW = """
......
R.R.RR
......
GGGdGG
......
.C....
.TT...
.C....
......
"""
DUTY = """
HP.PHf
C...C.
.....h
f...N.
......
"""
DESK = """
p......p
...C....
..-X--..
........
SS....SS
"""
CHIEF = """
hHPh.p
h.C..S
.....S
......
f....f
"""
BRIEF = """
N..PP..N
........
.CCC.CCC
........
........
"""
SQUAD = """
...........
PHP.PHP.ff.
C.C.C.C..h.
...........
PHP.PHP.SS.
C.C.C.C..c.
..........p
N.x.x.QQ.$.
f.f.xx.....
"""
ARMOURY = """
......
IIJIII
......
R.RR.i
R....i
R.x..i
R....i
R.&%..
iiiii.
"""
DISPATCH = """
...........
HHHH.HHHH..
CC.C.C.CC.f
..........f
.QQ.xx..QQ.
.mM....mM..
.mM.z..mM.l
.......... 
KkOF.CTTC.&
"""

TOILETS6 = """
t+t+t.
.+.+.w
d+d+.w
......
......
"""


def police():
    w, d, mask, stair = 24, 22, rect(0, 1, 23, 20), (21, 11)
    blue, dark = T + 'blue_concrete', M + 'polished_deepslate'

    def skin(ground):
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return LIGHT if y == 0 else M + 'gray_stained_glass' if z in (8, 9) and y > 1 else dark if z % 6 == 1 else GRAY
            if y == 0:
                return LIGHT
            if ground:
                return M + 'gray_stained_glass' if side == 'north' and 8 <= u <= 15 or y == 3 and u % 3 else dark
            return dark if u % 4 == 3 else blue if y == 1 else M + 'gray_stained_glass'
        return fn

    def relief(x, y, z, side, u):
        if side in ('north', 'south'):
            return LIGHT if u % 8 == 7 or u == 0 else slab(LIGHT, 'top') if y == 0 else None
        return LIGHT if side == 'corner' and z in (0, 21) else None

    def sheet(front, rear, ground=False):
        s = Sheet(w, d).well(*stair)
        s.room(1, 2, 6, 6, front[0], (4, 7)).room(17, 2, 22, 6, front[2], (19, 7))
        s.room(8, 2, 15, 6, front[1], (12, 7))
        if ground:
            s.gap(9, 7, 14, 7)
        s.room(1, 11, 11, 19, rear[0], (9, 10)).room(13, 11, 18, 19, rear[1], (13, 10)).room(20, 11, 22, 16).gap(20, 10, 22, 10)
        s.room(20, 18, 22, 19, 'iii\n...', (19, 19))
        s.put(7, 9, 'p').put(16, 8, 'f').put(1, 8, 'x')
        return s

    base = level(sheet((DUTY, DESK, DUTY.replace('f', 'x')), (CELLS, INTERVIEW), True), mask, skin(True), 'pol0', relief=relief, soft='blue', wall=M + 'light_gray_concrete')
    entry(base, (11, 12), 1)
    entry(base, (13, 14), 20, 'south', kind=M + 'iron_door', open_=1)
    base.fill(8, 3, 0, 15, 3, 0, blue)
    for x in (8, 15):
        base.fill(x, 0, 0, x, 2, 0, LIGHT)
    floors = [level(sheet((CHIEF, BRIEF, TOILETS6), (SQUAD, ARMOURY)), mask, skin(False), 'pol1', relief=relief, below=4, soft='blue', wall=M + 'light_gray_concrete', wood='spruce'),
              level(sheet((DUTY, CHIEF, TOILETS6), (DISPATCH, INTERVIEW)), mask, skin(False), 'pol2', relief=relief, below=4, soft='gray', wall=M + 'light_gray_concrete')]
    roof = flat_roof(w, d, mask, stair, h=14, width=2, parapet=dark, house=GRAY, door='west')
    roof.unit(3, 1, 13, 4, 2)
    roof.unit(9, 1, 13, 4, 2)
    for x in (4, 5):
        roof.fill(x, 1, 6, x, 12, 6, M + 'iron_bars')
    for x, z in ((4, 5), (5, 7)):
        roof.fill(x, 1, z, x, 9, z, M + 'iron_bars')
    roof.set(4, 13, 6, T + 'red_concrete')
    roof.dish(8, 1, 6)
    roof.dish(10, 1, 7)
    roof.fill(0, 1, 1, 23, 1, 1, blue)
    roof.fill(1, 2, 1, 23, 2, 1, slab(GRAY))
    write(roof, 22, 3, 1, 'POLICE', WHITE, -1)
    build('metro_police', base, floors, roof, category='police', role='police', zones=['core', 'mid', 'edge'], weight=8, max=3, min_floors=1, max_floors=4,
          variants=[{}, {M + 'polished_deepslate': T + 'white_concrete'}, {M + 'polished_deepslate': M + 'bricks'}], rubble=[M + 'polished_deepslate', T + 'concrete', M + 'gravel'], **INFO)


# ---------------------------------------------------------------- pharmacy, 10 x 18, practice and flat above

PHARM_GROUND = """
``````````
#__E__|E_#
#s...i+..#
#s.s.i+.N#
#..s..+..#
#s.s.i+**#
#s...i+**#
#.....+**#
#-X--.+**#
#fC.i.+**#
#i.&..+**#
#+++d+++++
#i.i.i+q.#
#i.i%....#
#i....+wt#
#i.xx.++++
##=##=#dE#
``````````
"""
PHARM_PRACTICE = """
 |=_||_=|
##W.WW.p##
#-X-....S#
#HC.....S#
#++d+++.++
#f....+**#
#HP..n+**#
#.C..B+**#
#w...b+**#
#++d++E**#
#i...x+**#
#i.&..++++
#+++d++t.#
#HC...+w.#
#P..R.d..#
#f..h.+.q#
##=##_#==#
 eAe  eAe
"""
PHARM_HOME = """
 |=_||_=|
##pSSS.a##
#h..c...L#
#h....V..#
#++++d++++
#KC.+.E**#
#OT.d.+**#
#kKF+.+**#
#++++.+**#
#tw.d.+**#
#Uu.+.+**#
#++++.++++
#R..d.d.j#
#n..++..n#
#Bb..+.bB#
#g..$+.R.#
##=D##_=##
 ~~~~ eAe
"""


def pharmacy():
    """Shop with dispensary; a doctor's practice and flats above. Stairs along the east wall."""
    w, d = 10, 18
    green = T + 'green_concrete'
    pal = dict(facade=WHITE, accent=T + 'green_concrete', band=LIGHT, sill=T + 'green_concrete', balcony=LIGHT, rail='glass', soft='green', soft2='white',
               frame=(5, 12), infill=(9, LIGHT), stripe=(0, 13, 15, green))
    ground = Tower(w, 4, d)
    ground.plan(0, PHARM_GROUND, 'pha0', **{**pal, 'facade': GRAY, 'work': M + 'smooth_quartz', 'wood': 'birch'})
    ground.well(8, 5)
    ground.fill(1, 3, 0, 6, 3, 0, green)
    ground.fill(7, 3, 0, 8, 3, 0, slab(LIGHT, 'top'))

    def storey(text, seed, **more):
        p = Tower(w, 4, d)
        p.plan(0, text, seed, **{**pal, **more})
        p.well(8, 5, below=4)
        return p

    floors = [storey(PHARM_PRACTICE, 'pha1', wood='birch'), storey(PHARM_HOME, 'pha2')]
    roof = flat_roof(w, d, rect(0, 1, 9, 16), (8, 5), h=9, parapet=WHITE, house=LIGHT)
    for x, y in ((3, 5), (4, 5), (5, 5), (4, 6), (4, 4)):
        roof.set(x, y, 1, T + 'lime_concrete')
    for x, y in ((3, 4), (5, 4), (3, 6), (5, 6), (2, 5), (6, 5), (4, 7), (4, 3), (2, 4), (2, 6), (6, 4), (6, 6), (3, 3), (5, 3), (3, 7), (5, 7)):
        roof.set(x, y, 1, WHITE)
    roof.fill(4, 1, 1, 4, 2, 1, LIGHT)
    roof.unit(2, 1, 11, 3, 2)
    build('metro_pharmacy', ground, floors, roof, category='medical', role='pharmacy', zones=['core', 'mid', 'edge'], weight=10, max=5, min_floors=1, max_floors=4,
          variants=[{}, swap(white='yellow'), swap(white='light_blue')], rubble=[T + 'concrete', M + 'gravel', M + 'bricks'], **INFO)


# ---------------------------------------------------------------- fire station

WATCH = """
HHP.f.
CC..f.
....N.
SS....
......
"""
GEAR = """
R.R.R.
......
R.R.Ri
.....i
i.x.&i
"""
DORM = """
nBb..bBn.R
..........
nBb..bBn.R
g........j
nBb..bB..R
..........
mM..x.l$..
"""
MESS = """
KkOKF..N
........
.CTTTTC.
.CTTTTC.
........
SS.c.V.p
"""
SHOWERS = """
o+o+w.
.+.+w.
......
d+d+.q
t+t+..
"""


def fire_engine(p, x, z):
    """Pumper seen from the front, 3 wide, 8 long."""
    red = T + 'red_concrete'
    for a in (x, x + 2):
        for b in (z + 1, z + 5, z + 6):
            p.set(a, 1, b, M + 'black_concrete')
    p.fill(x + 1, 1, z, x + 1, 1, z + 7, GRAY)
    for b in (0, 2, 3, 4, 7):
        for a in (x, x + 2):
            p.set(a, 1, z + b, red)
    p.fill(x, 2, z, x + 2, 2, z + 7, red)
    p.fill(x, 2, z + 3, x + 2, 2, z + 6, WHITE)
    p.fill(x, 3, z, x + 2, 3, z + 2, M + 'light_gray_stained_glass')
    p.fill(x, 3, z + 3, x + 2, 3, z + 7, red)
    p.fill(x + 1, 4, z + 2, x + 1, 4, z + 7, M + 'iron_bars')


def fire_station():
    w, d, mask, stair = 20, 22, rect(0, 1, 19, 20), (17, 8)
    red, brick = T + 'red_concrete', M + 'bricks'

    def skin(ground):
        def fn(x, y, z, side, u):
            if side in ('west', 'east'):
                return LIGHT if y == 0 else brick if z % 7 or ground else WHITE if y != 2 else M + 'gray_stained_glass'
            if ground:
                if side == 'north' and u < 13:
                    return red if u in (0, 6, 12) or y == 5 else None
                return LIGHT if y == 0 else M + 'gray_stained_glass' if y in (2, 3) and u % 3 else brick
            return LIGHT if y == 0 else red if u % 6 == 0 else brick if y == 1 else M + 'gray_stained_glass'
        return fn

    def relief(x, y, z, side, u):
        if side in ('north', 'south'):
            return WHITE if y == 0 else red if u % 6 == 0 and u < 13 else None
        return None

    s = Sheet(w, d).well(*stair, rows=7)
    s.room(1, 2, 11, 13, '', (12, 7)).room(13, 2, 18, 6, WATCH, (14, 7)).room(1, 15, 11, 19, """
KKK.i.x.i.x
...........
..-..-....i
.x.......xi
i.&.i.x.ii.
""", (6, 14)).room(13, 16, 18, 19, 'R.R.RR\n......\nR....i\ni.x.ii', (14, 15))
    for x in (1, 5, 11):
        s.put(x, 12, 'i')
    s.gap(12, 11, 12, 11, 'd')
    base = level(s, mask, skin(True), 'fire0', h=5, soft='red', hall=T + 'light_gray_concrete')
    for x in range(1, 12):
        if x != 6:
            for z in (0, 1):
                base.set(x, 0, z, T + 'concrete')
                base.rooms[0].add((x, z))
            base.set(x, 4, 1, A + 'metal_vent')
            if x > 6:
                base.fill(x, 3, 1, x, 4, 1, A + 'metal_vent')
    for z in range(2, 13):
        for x in (1, 5, 7, 11):
            base.set(x, 0, z, T + 'yellow_concrete' if z % 2 else GRAY)
    base.set(6, 0, 1, red)
    base.set(6, 0, 0, T + 'concrete')
    fire_engine(base, 2, 3)
    base.fill(8, 1, 11, 10, 1, 11, F + 'wooden_crate[facing=north]')
    entry(base, (15,), 1)
    entry(base, (14,), 20, 'south')
    base.fill(13, 4, 0, 18, 4, 0, slab(red, 'top'))

    def upper(a, seed):
        s = Sheet(w, d).well(*stair, rows=6)
        s.room(1, 2, 10, 8, a, (10, 9)).room(1, 10, 8, 15, MESS, (9, 11)).room(1, 17, 6, 19, 'HPC..f\n......\nf.h.xi', (7, 18)).room(13, 2, 18, 6, SHOWERS)
        s.room(12, 16, 18, 19, 'SS.h.hh\n...c...\nV.....p\n%.xx..i', (11, 17))
        s.room(16, 8, 18, 14).gap(17, 7, 17, 7, 'd').gap(15, 8, 15, 9)
        return level(s, mask, skin(False), seed, relief=relief, below=5, soft='red', wood='spruce')

    floors = [upper(DORM, 'fire1')]
    roof = flat_roof(w, d, mask, stair, h=16, width=2, below=4, parapet=red, house=brick, door='west')
    # hose tower
    roof.ring(1, 0, 13, 5, 12, 18, brick)
    roof.fill(1, 13, 13, 5, 13, 18, red)
    for y in (3, 6, 9):
        roof.fill(3, y, 13, 3, y + 1, 13, M + 'gray_stained_glass_pane')
        roof.fill(5, y, 15, 5, y + 1, 16, M + 'gray_stained_glass_pane')
    roof.rooms[0] -= rect(1, 13, 5, 18)
    roof.unit(8, 1, 15, 3, 2)
    write(roof, 17, 2, 1, 'FIRE', WHITE, -1)
    roof.fill(1, 1, 1, 18, 1, 1, red)
    build('metro_fire_station', base, floors, roof, category='civic', role='fire_station', zones=['core', 'mid', 'edge'], weight=8, max=2, min_floors=1, max_floors=1,
          variants=[{}, {M + 'bricks': T + 'light_gray_concrete'}, {M + 'bricks': A + 'sandy_bricks'}], rubble=[M + 'bricks', T + 'concrete', M + 'gravel'], **INFO)


# ---------------------------------------------------------------- supermarket

AISLES = """
......................
p.-X.-X.-X.-X..xx..QQ.
..-C.-C.-C.-C.........
......................
s.s..ii.ii.ii.ii.ii..i
s.s..ii.ii.ii.ii.ii..i
.....ii.ii.ii.ii.ii..i
s.s..ii.ii.ii.i&.ii..i
s.s..ii.ii.i..ii.ii...
.....................F
..-X-.......FFF.FFF..F
"""


def supermarket():
    w, d, mask, stair = 24, 22, rect(0, 1, 23, 20), (21, 11)
    green = T + 'green_concrete'

    def skin(x, y, z, side, u):
        if side in ('west', 'east'):
            return LIGHT if y in (0, 5) or z % 6 == 1 else T + 'concrete'
        if side == 'south':
            return LIGHT if y in (0, 5) or u % 6 == 1 else M + 'light_gray_stained_glass' if y == 4 else T + 'concrete'
        return GRAY if y == 0 or u in (0, 23) else green if y == 5 else M + 'light_gray_stained_glass' if u % 4 != 3 else GRAY

    def relief(x, y, z, side, u):
        if side == 'north':
            return green if y == 5 else slab(WHITE, 'bottom') if y == 4 else GRAY if u in (0, 23, 8, 15) and y else None
        return LIGHT if side == 'south' and u % 6 == 1 else None

    s = Sheet(w, d).well(*stair, rows=8)
    s.put(1, 2, AISLES)
    s.room(1, 14, 8, 19, 'KKK.K.iF\n.......i\n.i.ii...\n.i.i%.x.\n........\nii.xx.ii', (6, 13)).room(10, 14, 13, 19, 'HC.f\nP...\nh..S\nf..S\n....\nwt.q', (12, 13))
    s.room(15, 14, 18, 19, 'R.Rx\n....\nTC.x\n....\ni..i\ni.&i', (16, 13))
    s.room(20, 11, 22, 18).gap(20, 10, 22, 10)
    s.put(20, 10, ':::').put(20, 19, '...')
    base = level(s, mask, skin, 'super0', h=6, relief=relief, soft='green', live=M + 'polished_diorite', hall=M + 'polished_diorite', wet=M + 'polished_diorite', kitchen='white')
    thin(base)
    entry(base, (11, 12), 1)
    entry(base, (17,), 20, 'south', kind=M + 'iron_door', open_=1)
    roof = flat_roof(w, d, mask, stair, h=9, width=2, below=6, parapet=WHITE, house=GRAY, door='west')
    roof.fill(1, 1, 1, 22, 1, 1, green)
    write(roof, 20, 2, 1, 'FOOD', green, -1)
    for x in (4, 9, 14):
        roof.fill(x, 0, 6, x + 2, 0, 8, M + 'light_gray_stained_glass')
        roof.ring(x - 1, 1, 5, x + 3, 1, 9, slab(LIGHT))
    roof.rooms[0] -= rect(3, 5, 17, 9)
    for x in (3, 9, 14):
        roof.unit(x, 1, 13, 4, 3)
    build('metro_supermarket', base, [], roof, category='retail', role='supermarket', zones=['core', 'mid', 'edge'], weight=9, max=3, min_floors=0, max_floors=0,
          variants=[{}, swap(green='orange'), swap(green='blue'), swap(green='red')], rubble=[T + 'concrete', M + 'gravel', M + 'light_gray_concrete'], **INFO)


def main():
    school()
    hospital()
    police()
    pharmacy()
    fire_station()
    supermarket()


if __name__ == '__main__':
    main()
    report()