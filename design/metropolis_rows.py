"""Row buildings and department stores whose floor plans are shared between styles while every style brings its own facade."""
from metropolis_sheet import *
from metropolis_shared import CAFE, SHOPS, shop

# ---------------------------------------------------------------- plans, 10 x 18, stairs at (8, 5)

BAR = """

##########
#CTC.CTC.#
#........#
#CTC.CTCp#
#......**#
#W--X.+**#
#....C+**#
#K....+**#
#kKOF.+**#
#.....+**#
#++d+++++#
#i...d..t#
#i.&.++++#
#i......x#
#i.xx..gg#
##########
"""
KARAOKE = """

##########
#SSS+SSSS#
#.c.+..c.#
#V..d...V#
#......**#
#+++d++**#
#SS..V+**#
#S.c..+**#
#....L+**#
#+d++++**#
#...++++##
#.X-.CTC.#
#....CTC.#
#++d+...S#
#wt.+.$.S#
##########
"""
AGENCY = """

##########
#PH.PH.fh#
#C..C...h#
#......SS#
#......**#
#.CTC.+**#
#.CTC.+**#
#.....+**#
#N.p.i+**#
#i.x.$+**#
#+d++++++#
#....+tw.#
#K.C.d...#
#k.T.++++#
#O.C.x.g.#
##########
"""
NETCAFE = """

##########
#hhhhh.hh#
#........#
#HC.CH.hh#
#......**#
#HC.CH+**#
#++.+++**#
#HC.CH+**#
#++.+++**#
#HC.mM+**#
#++d+++++#
#X-.p.wwq#
#i.......#
#i..z+d+d#
#&%.Q+t+t#
##########
"""
EATERY = """

##########
#CTC..+..#
#.....+..#
#W.W..+..#
#----.+**#
#O.K..+**#
#k....+**#
#F.i..+**#
#i.&..+**#
#i....+**#
#+++d++++#
#.x..+..x#
#.xx.d..i#
#....++++#
#t.w.x.xi#
##########
"""
BOUTIQUE = """

##########
#s.s.L+..#
#.....+.p#
#v.v..+..#
#.....+**#
#s.s.a+**#
#..X-.+**#
#..C..+**#
#v.v.R+**#
#.....+**#
#+++d++++#
#.i..+wt.#
#....d...#
#i.&.++++#
#ii..x.gg#
##########
"""
HOME_ONE = """

##########
#SSS.pa.h#
#V..c...h#
#++++.++++
#KC.:.E**#
#OT.+.+**#
#kKF+.+**#
#++++.+**#
#tw.d.+**#
#Uu.+.+**#
#++++.++++
#R..d.d.R#
#n..++..n#
#Bb..+.bB#
#$.j.+gg.#
##########
"""
HOME_TWO = """

##########
#PHP.hSSL#
#.C.....V#
#+++d++++#
#KkO..E**#
#F....+**#
#.CTTC+**#
#++++.+**#
#wt.d.+**#
#Uu.+.+**#
#++++.++++
#R..d.d.R#
#HC.++..n#
#P..l+.bB#
#x.&.+.jj#
##########
"""

# ---------------------------------------------------------------- plans, 12 x 20, stairs at (10, 7)

ARCADE = """

############
#s.s.s.s.X.#
#........-.#
#s.s.s.s...#
#..........#
#HC.HC.HC..#
#........**#
#HC.HC..+**#
#.......+**#
#HC.xx.N+**#
#...x..p+**#
#W.W.W..+**#
#+++d++++++#
#i...+w.t.t#
#i.&.d.....#
#i...++++++#
#ii.xx....g#
############
"""
CLINIC = """

############
#SS.p.C.C.h#
#..........#
#.-X--.....#
#.HC.f.....#
#+++++d+++.#
#bBn....+**#
#.....w.+**#
#f.HC...+**#
#++++d+++**#
#KKK...i+**#
#K...c.i+**#
#+++++d++++#
#t.w+.....%#
#...d..mM..#
#++++.QQ.l.#
#g.xx.....$#
############
"""
STUDIO = """

############
#PH.PH.PHf.#
#C..C..C...#
#..........#
#hh.CTTC.SS#
#N..CTTC..c#
#........**#
#PH.PH..+**#
#C..C...+**#
#......x+**#
#PH.mM.x+**#
#C..z...+**#
#+++++d++++#
#KkOF.....C#
#........TT#
#+d+++d++.C#
#t.w+t.w+$i#
############
"""


def storey(text, w, d, mask, skin, seed, well, h=4, relief=None, below=None, up=True, width=1, **pal):
    """One storey of a row building. Outer walls and doors of the text are ignored, the skin makes them."""
    p = Tower(w, h, d)
    p.shell(0, h, mask, skin)
    p.plan(0, text, seed, h, clip=mask - edge(mask), **pal)
    p.well(*well, 'south', h=h, below=below, up=up, width=width)
    if relief:
        trim(p, 0, h, mask, relief, corners=True)
    return p


def balcony(p, x0, x1, z, doors=(), floor=T + 'light_gray_concrete', rail='glass', side='north', kind=A + 'folding_metal_door'):
    """Balcony one deep in front of the wall behind it. rail: glass, metal, or a block."""
    wall = z + 1 if side == 'north' else z - 1
    for x in range(x0, x1 + 1):
        p.set(x, 0, z, floor)
        p.set(x, 1, z, f'{C}framed_glass_trapdoor[facing={OPP[side]},half=bottom,open=true]' if rail == 'glass' else f'{A}metal_railing[{side}=true]' if rail == 'metal' else rail)
        p.rooms[0].add((x, z))
    for x in doors:
        p.fill(x, 1, wall, x, 2, wall, None)
        p.door(x, 1, wall, OPP[side], kind, open_=x % 2 == 0)
        p.rooms[0].add((x, wall))


def sidewall(z, y, d, wall, frame, bath=(), stripe=None, field=None):
    """Party wall that is not blank: bare concrete frame, small bathroom windows, a painted strip."""
    if y == 0 or z in frame or z in (1, d - 2):
        return T + 'concrete'
    if z in bath and y == 2:
        return M + 'white_stained_glass_pane'
    return field if stripe and stripe[0] <= z <= stripe[1] else wall


# ---------------------------------------------------------------- department store, 30 x 26, storeys 5 high

def department(name, skin, relief, crown, zones, variants, floors=(2, 5), palettes=({}, {}, {}, {}), ground=None, **info):
    w, d, mask, stair, h = 30, 26, rect(1, 2, 28, 23), (15, 9), 5

    def sheet(a, b, c, e, rear):
        s = Sheet(w, d).well(*stair, rows=h + 2)
        s.put(2, 3, shop(a, 7)).put(18, 3, turn(shop(b, 7))).put(2, 11, shop(c, 7)).put(18, 11, turn(shop(e, 7)))
        s.room(2, 19, 9, 22, rear, (9, 18)).room(11, 19, 18, 22, 't+t+.w.w\n.+.+....\nd+d+....\n........', (17, 18)).room(20, 19, 27, 22, '..i.ii.x\n........\ni.i.x..i\nii.i&.ii', (20, 18))
        return s

    def make(seed, shops, rear, below, sk, pal):
        s = sheet(*shops, rear)
        return thin(level(s, mask, sk, seed, h=h, relief=relief, below=below, live=M + 'polished_andesite', hall=M + 'polished_andesite', bed=M + 'spruce_planks', **pal))

    base = make(name + '0', ('clothes', 'books', 'electronics', 'home'), 'HP.f.R..\nC.......\n....SS..\nf.......', None, ground or skin, palettes[0])
    entry(base, (13, 14, 15, 16), 2)
    entry(base, (17,), 23, 'south', kind=M + 'iron_door', open_=1)
    base.rooms[0].add((17, 24))
    parts = [make(name + '1', ('home', 'clothes', 'toys', 'gym'), 'mM.mM.g.\n........\n..z.....\nmM..l.Q.', h, skin, palettes[1]),
             make(name + '2', ('electronics', 'toys', 'books', 'clothes'), 'KkOF.TC.\n.....TC.\n........\nSS.V..p.', h, skin, palettes[2])]
    roof = flat_roof(w, d, mask, stair, h=16, width=2, below=h, parapet=T + 'light_gray_concrete', house=T + 'light_gray_concrete', door='west')
    crown(roof)
    build(name, base, parts, roof, category='retail', zones=zones, min_floors=floors[0], max_floors=floors[1], variants=variants, **info)