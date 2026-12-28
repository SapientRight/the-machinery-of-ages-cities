"""Mega city, dense quarters: bay-window flats, walk-ups with fire escapes, avenue flats, terraced hillside flats."""
from metropolis_lib import *
from units import SINCE, STOCK, board, fitted

INFO = dict(tiers=['mega'], styles=['mega_strait'], min_development=0, category='residential')
RUBBLE = [M + 'bricks', T + 'concrete', M + 'gravel', M + 'cobblestone']


# ---------------------------------------------------------------- narrow flats with bay windows, 10 x 18

BAY_SHOP = """
``````````
#__E__|E_#
#s...s+..#
#s.X..+.N#
#i.-..+..#
#i.-.i+**#
#i...i+**#
#i.s.i+**#
#..s..+**#
#i...i+**#
#i.&..+**#
#+++d+++++
#x...x+K.#
#%....:kC#
#x..+d+FT#
#g..+wt+.#
##=##=#dE#
``````````
"""
BAY_FAMILY = """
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
#R..d.d.R#
#n..++..n#
#Bb..+.bB#
#j.j.+.g&#
##=D##_=##
 ~~~~ eAe
"""
BAY_BALCONY = """
 ~~~~~~~~
#|=D||==|#
#TT.hSSa.#
#CC...cV.#
#++++:++++
#Kx.+.E**#
#O..d.+**#
#kKF+N+**#
#++++.+**#
#tw.d.+**#
#Uu.+l+**#
#++++.++++
#Q..d.d.n#
#gR.++.bB#
#Bb..+..R#
#n.$.+x.%#
##=_##=D##
 eAe  ~~~
"""
BAY_CAMP = """
 |=_||_=|
##mM..S.##
#mM.z.c.p#
#mM...VQQ#
#++++d++++
#Kl.+.E**#
#O..d.+**#
#kKF+.+**#
#++++g+**#
#twd..+**#
#Uu.+l+**#
#++++.++++
#HC.d.d.C#
#f..++..P#
#Bb..+..S#
#n&..+..p#
##=D##_=##
 ~~~~ eAe
"""


# Other shops for x 1 to 5, z 2 to 10. The way down to the cellar opens at x 4, z 4 to 7.
BAY_UNITS = {
    'cafe': 'CT.TC\n.....\nCT..i\n.....\nCT..p\nWW...\n-X-..\n.....\nkOF.&',
    'barber': 'SS..p\n.....\n86...\n....i\n86..i\n.....\n86...\n-X...\nih..&',
    'gym': '2...2\n.....\n4...4\n4...3\n....3\n33..4\n....4\n5.5..\n4.p.&',
    'clothing': '77.77\n.....\n7...7\n7...7\n7...7\n.....\nX-..7\n.....\nYi..&'}


def bay_flats():
    pal = dict(facade=T + 'yellow_concrete', accent=T + 'white_concrete', band=T + 'white_concrete', sill=T + 'yellow_concrete', balcony=T + 'light_gray_concrete',
               rail='metal', wall=M + 'white_terracotta', frame=(5, 11), infill=(9, M + 'bricks'), stripe=(0, 12, 15, T + 'red_concrete'))
    w, d = 10, 18
    def shop(kind=None):
        ground = Tower(w, 4, d)
        ground.plan(0, fitted(BAY_SHOP, 1, 2, BAY_UNITS[kind]) if kind else BAY_SHOP, f'bay {kind}' if kind else 'bay0',
                    **{**pal, 'facade': T + 'gray_concrete', 'hall': M + 'polished_andesite'})
        ground.well(8, 5)
        ground.fill(1, 3, 0, 5, 3, 0, T + 'red_concrete')
        ground.fill(7, 3, 0, 8, 3, 0, slab(T + 'white_concrete', 'top'))
        if kind:
            board(ground, kind, 1, 5, 3, 0)
            ground.stock = STOCK[kind]
        return ground

    def storey(text, seed, **more):
        p = Tower(w, 4, d)
        p.plan(0, text, seed, **{**pal, **more})
        p.well(8, 5, below=4)
        for x in (0, 9):
            p.put(x, 0, 0, slab(T + 'white_concrete', 'top'))
        return p

    roof = flat_roof(w, d, rect(0, 1, 9, 16), (8, 5), parapet=T + 'white_concrete', house=T + 'yellow_concrete')
    for x in range(10):
        roof.put(x, 0, 0, slab(T + 'white_concrete', 'top'))
        roof.put(x, 0, 17, slab(T + 'white_concrete', 'top'))
    roof.fill(1, 1, 12, 3, 2, 14, T + 'blue_concrete')
    for x, z in ((1, 3), (3, 4), (8, 13)):
        roof.dish(x, 1, z)
    roof.antenna(5, 1, 14, 4)
    for x, c in ((2, 'white'), (3, 'red'), (4, 'light_blue')):
        roof.put(x, 1, 9, f'{M}{c}_banner[rotation=0]')
    build('mega_bay_flats', shop(), [storey(BAY_FAMILY, 'bay1'), storey(BAY_BALCONY, 'bay2', soft='brown', wood='birch', live=M + 'spruce_planks'),
                                     storey(BAY_CAMP, 'bay3', soft='red', wood='dark_oak')], roof,
          zones=['mid', 'edge'], weight=22, min_floors=5, max_floors=10,
          variants=[{**swap(yellow=c), **swap(red=k)} for c, k in (('yellow', 'red'), ('light_blue', 'blue'), ('pink', 'green'), ('white', 'red'), ('orange', 'cyan'), ('lime', 'brown'))],
          rubble=RUBBLE, grounds=[shop(k) for k in BAY_UNITS], ground_floors_since=SINCE, **INFO)


# ---------------------------------------------------------------- walk-up with fire escape, 12 x 20

WALK_SHOP = """
````````````
#__E___#|E|#
#CT.CT.+.N.#
#C..C..+...#
#......+..g#
#CT.---+...#
#C..-X-++.++
#.......+**#
#CT.CT.C+**#
#C..C.TT+**#
#p......+**#
#+++d++++**#
#i.K..&.+**#
#i.O..++++++
#x.k.%+x...#
#x.K..d....#
#+++d++.v.x#
#t.w.x+..zg#
#==#=###E_##
````````````
"""
WALK_ONE = """
  ~~~~~~
#=_D_=#=__=#
#SS..h+nBBR#
#.c...+.bb.#
#V....d...j#
#+:+++++++++
#kOKF...++++
#.......E**#
#TT.++d++**#
#CC.+w.t+**#
#x..+.uU+**#
#++++++++**#
#Uu+kOF.E**#
#t.d....++++
#+++:++d++++
#SS..+...BR#
#c..T+...b.#
#V&.C+x...g#
#=_=##=__=##
   A    A
"""
WALK_TWO = """
  ~~~~~~
#=_D_=#=__=#
#hPHPh+R..Y#
#.C.C.+.bBY#
#p.S..d...n#
#+:+++++++++
#F.kO...++++
#KT.....E**#
#KC.++d++**#
#QQ.+w.t+**#
#g..+.uU+**#
#++++++++**#
#Uu+kOF.E**#
#t.d....++++
#+++:++d++++
#mM..+...BB#
#mMz.+...bb#
#%l$.+R...j#
#=_=##=__=##
   A    A
"""


# Other shops from x 1, z 2 on; the plan itself is a cafe. The way down opens at x 3, z 5 to 8.
WALK_UNITS = {
    'barber': 'SS..p.\n......\n86..68\n......\n86..68\n.......\n86..-X-\nih...&.',
    'gym': '2....2\n......\n4....4\n4...33\n......\n33..5.4\n....5..\n4....&p',
    'clothing': '77..77\n......\n7....7\n7....7\n7.....\n7....77\n....X--\nY.i..&.'}


def walkup():
    pal = dict(facade=M + 'bricks', accent=T + 'black_concrete', band=T + 'light_gray_concrete', sill=M + 'bricks', balcony=A + 'metal_catwalk', rail='metal',
               soft='green', soft2='brown', wood='spruce', wood2='dark_oak', frame=(6, 13), infill=(11, T + 'light_gray_concrete'), stripe=(0, 7, 12, T + 'green_concrete'))
    w, d = 12, 20

    def escape(p, base=False):
        for y in range(1 if base else 0, 4):
            p.set(7, y, 0, M + 'ladder[facing=north]')
            if base:
                p.set(7, y, 1, M + 'bricks')

    def shop(kind=None):
        ground = Tower(w, 4, d)
        ground.plan(0, fitted(WALK_SHOP, 1, 2, WALK_UNITS[kind]) if kind else WALK_SHOP, f'walk {kind}' if kind else 'walk0',
                    **{**pal, 'facade': T + 'black_concrete', 'balcony': M + 'smooth_stone'})
        ground.well(10, 7)
        escape(ground, True)
        ground.fill(1, 3, 0, 6, 3, 0, T + 'green_concrete')
        ground.fill(8, 3, 0, 10, 3, 0, slab(T + 'green_concrete', 'top'))
        if kind:
            board(ground, kind, 1, 6, 3, 0)
            ground.stock = STOCK[kind]
        return ground

    def storey(text, seed, **more):
        p = Tower(w, 4, d)
        p.plan(0, text, seed, **{**pal, **more})
        p.well(10, 7, below=4)
        escape(p)
        p.cells.pop((7, 1, 0), None)
        p.set(7, 1, 0, M + 'ladder[facing=north]')
        p.fill(6, 0, 1, 7, 3, 1, M + 'bricks')
        for x in (8, 9, 10):
            p.put(x, 0, 0, slab(T + 'light_gray_concrete', 'top'))
        return p

    roof = flat_roof(w, d, rect(0, 1, 11, 18), (10, 7), h=8, parapet=M + 'bricks', house=M + 'bricks', cap=T + 'light_gray_concrete')
    for x in range(w):
        roof.put(x, 1, 0, slab(T + 'light_gray_concrete')) if x != 7 else None
        roof.put(x, 0, 0, st(T + 'light_gray_concrete', 'south', 'top')) if x != 7 else None
    roof.set(7, 0, 0, M + 'ladder[facing=north]')
    roof.set(7, 1, 1, slab(T + 'light_gray_concrete'))
    roof.tank(2, 1, 12)
    roof.unit(2, 1, 4)
    roof.put(5, 1, 7, F + 'deck_chair[facing=north,color=yellow]')
    roof.put(4, 1, 7, F + 'deck_chair[facing=north,color=blue]')
    build('mega_walkup', shop(), [storey(WALK_ONE, 'walk1'), storey(WALK_TWO, 'walk2', live=M + 'oak_planks', soft='blue')], roof,
          zones=['mid', 'edge'], weight=18, min_floors=4, max_floors=8,
          variants=[{}, {M + 'bricks': A + 'ash_bricks', **swap(green='red')}, {M + 'bricks': A + 'sandy_bricks', **swap(green='blue')},
                    {M + 'bricks': A + 'muddy_bricks', **swap(green='orange')}], rubble=[M + 'bricks', M + 'cobblestone', M + 'gravel'],
          grounds=[shop(k) for k in WALK_UNITS], ground_floors_since=SINCE, **INFO)


# ---------------------------------------------------------------- avenue flats, two homes per floor, 18 x 20

AVENUE_GROUND = """
``````````````````
#__E___|E|___E___#
#CT.CT.+.+s.X...s#
#C..C..+.+s.-...s#
#......+.+..-...i#
#--X-..+N+i.....i#
#Kk.-..+.+i..s..i#
#O..-..+..+..s...#
#F..C..+**+i.....#
#iTC...+**+i....i#
#+++d+++**++d+++++
#x.x.&+@**@x..x.x#
#x....d@**@.....x#
#g..x.+@**@x..%.x#
#+d++++++++++d++++
#t.+..x.v..+..KkF#
#w.+...zg..+....C#
#..+.......+..CTT#
##=#==#E_##==#=_##
``````````````````
"""
AVENUE_ONE = """
 ~~~~~     ~~~~~
#=_D_===#===_D_==#
#SS.p.h.+CTTC...h#
#..c....+CTTC...p#
#V......+....c..V#
#..R....+...SSS..#
#++++d+++++d++++++
#kKO...E..E...OkK#
#F.....+**+.....F#
#TC....+**+....CT#
#++d+..+**+..+d++#
#t..+..+**+..+..t#
#w.q+..+**+..+q.w#
#Uu.+..++++..+.uU#
#+++++.+...+.++++#
#R..d..d...+.d..R#
#n..+p.+.n.+.+..n#
#Bb.+..+bB.+.+.bB#
#..j+&v+..R+x+...#
#==##__##==##_#===
"""
AVENUE_TWO = """
 ~~~~~     ~~~~~
#=_D_===#===_D_==#
#hS...PH+mM..mM..#
#hS.c.CC+mM.z.mM.#
#.......+......xx#
#V.pL...+QQ..l..g#
#++++d+++++d++++++
#kKO...E..E...OkK#
#F..N..+**+.....F#
#TC....+**+..g.CT#
#++d+..+**+..+d++#
#t..+..+**+..+..t#
#w.q+..+**+..+q.w#
#Uu.+..++++..+.uU#
#+++++.+...+.++++#
#R..d..d...+.d..h#
#bB.+l.+C..+.+..P#
#n..+..+PH.+.+CHP#
#j.g+$v+..%+x+...#
#==##__##==##_#===
"""


def avenue_flats():
    pal = dict(facade=T + 'white_concrete', accent=T + 'gray_concrete', band=T + 'gray_concrete', sill=M + 'dark_oak_planks', balcony=T + 'gray_concrete',
               rail='glass', soft='cyan', soft2='orange', wall=M + 'white_concrete', live=M + 'oak_planks',
               frame=(7, 13), infill=(17, T + 'light_gray_concrete'), stripe=(0, 14, 18, T + 'orange_concrete'))
    w, d = 18, 20
    ground = Tower(w, 4, d)
    ground.plan(0, AVENUE_GROUND, 'av0', **{**pal, 'facade': T + 'gray_concrete', 'balcony': M + 'smooth_stone'})
    ground.well(9, 7)
    ground.fill(1, 3, 0, 6, 3, 0, T + 'cyan_concrete')
    ground.fill(10, 3, 0, 16, 3, 0, T + 'orange_concrete')
    ground.fill(7, 3, 0, 9, 3, 0, T + 'gray_concrete')

    def storey(text, seed, **more):
        p = Tower(w, 4, d)
        p.plan(0, text, seed, **{**pal, **more})
        p.well(9, 7, below=4)
        for x in (6, 7, 8, 9, 10):
            p.put(x, 0, 0, slab(T + 'gray_concrete', 'top'))
        for x in (6, 10):
            p.fill(x, 1, 0, x, 3, 0, T + 'gray_concrete_wall')
        p.put(8, 1, 0, slab(M + 'smooth_quartz', 'top'))
        for x in (0, 17):
            p.fill(x, 0, 0, x, 3, 0, T + 'gray_concrete')
        return p

    roof = flat_roof(w, d, rect(0, 0, 17, 19), (9, 7), parapet=T + 'white_concrete', house=M + 'dark_oak_planks', h=6)
    roof.unit(2, 1, 12)
    roof.unit(12, 1, 4, 3, 2)
    for x, z in ((2, 3), (4, 3), (15, 14), (13, 16)):
        roof.dish(x, 1, z)
    for x in range(12, 17):
        for z in range(9, 12):
            if x in (12, 16) and z in (9, 11):
                roof.fill(x, 1, z, x, 2, z, M + 'dark_oak_fence')
            roof.set(x, 3, z, slab(M + 'dark_oak')) if (x + z) % 2 == 0 or x in (12, 16) else None
    roof.put(14, 1, 10, F + 'oak_table[legs=wood]')
    roof.put(13, 1, 10, F + 'chair[facing=east,color=orange]')
    build('mega_avenue_flats', ground, [storey(AVENUE_ONE, 'av1'), storey(AVENUE_TWO, 'av2', soft='red', live=M + 'birch_planks')], roof,
          zones=['mid', 'core'], weight=16, min_floors=8, max_floors=17,
          variants=[{}, swap(white='orange', cyan='green'), swap(white='light_blue', orange='red'), {M + 'dark_oak_planks': T + 'cyan_concrete', **swap(orange='yellow')},
                    swap(white='pink', cyan='purple')], rubble=RUBBLE, **INFO)


# ---------------------------------------------------------------- hillside terraces, 14 x 16

HILL_GROUND = """
``````````````
#__E__#===#_E#
#CT..C+PHP.+.#
#C..TT+.C..+.#
#..--X+...f+N#
#K..--++d+++.#
#kKO........E#
#F....+++d+**#
#+d++.+i..+**#
#t..+.+x..+**#
#w.q+.+++++**#
#++++.d..i+**#
#x..d.+.&i+**#
#x..+.+x.i++++
#g%.+.++d+xgg#
##=##E#=====##
"""
HILL_ONE = """
 ~~~~~~~~~~~~
#__D_#===#_D_#
#SS.hCTT.+R..#
#.c..CTT.+.bB#
#V.......d..n#
#+++..++++++++
#kK..x++++++++
#O........E**#
#F.T+.+d+++**#
#x.C+.+.tw+**#
#++++.+.uU+**#
#R..d.+++++**#
#bB.+.d.HC+**#
#...+++..f++++
#.j&++SS...xg#
#_=_##===#==##
"""
HILL_TWO = """
 ~~~~~~~~~~~~
#__D_#===#_D_#
#SS...hpL+h..#
#...c....+.bB#
#V..a....d.jj#
#+++..++++++++
#kK..T++++++++
#O...C....E**#
#F..+.+d+++**#
#l..+.+.tw+**#
#++++.+.uU+**#
#h..d.+++++**#
#HC.+.dmM.+**#
#P..+++.z.++++
#p.f++%mM..$g#
#_=_##===#==##
"""
HILL_TERRACE = """
 ~~~~~~~~~~~~
~~~~~~~~~~~~~~
~~~~~~~~~~~~~~
#_D__#===#_D_#
#V.......d..R#
#SSa.....+.bB#
#kKO..TC++++++
#F........E**#
#K..+.+d+++**#
#...+.+.tw+**#
#++++.+.uU+**#
#R..d.+++++**#
#bB.+.d.PC+**#
#...+++..h++++
#.g.++p.....h#
#_=_##===#==##
"""


def hillside():
    pal = dict(facade=T + 'white_concrete', accent=M + 'stone_bricks', band=T + 'light_gray_concrete', sill=T + 'light_gray_concrete', balcony=M + 'spruce_planks',
               rail='glass', soft='light_gray', soft2='orange', wood='birch', frame=(4, 10), infill=(13, M + 'stone_bricks'))
    w, d = 14, 16

    def storey(text, seed, below=4, **more):
        p = Tower(w, 4, d)
        p.plan(0, text, seed, **{**pal, **more})
        p.well(12, 7, below=below)
        if below:
            for x in (0, 13):
                p.fill(x, 0, 0, x, 3, 0, T + 'white_concrete') if text != HILL_TERRACE else None
        return p

    ground = storey(HILL_GROUND, 'hill0', None, facade=M + 'stone_bricks', balcony=M + 'smooth_stone')
    ground.fill(1, 3, 0, 12, 3, 0, slab(T + 'light_gray_concrete', 'top'))
    terrace = storey(HILL_TERRACE, 'hill3')
    for x, z in ((3, 1), (4, 1), (9, 1)):
        terrace.put(x, 1, z, F + 'deck_chair[facing=north,color=orange]')
    for x in (6, 7, 12):
        terrace.put(x, 1, 2, M + 'potted_azalea_bush')
    top = flat_roof(w, d, rect(0, 3, 13, 15), (12, 7), parapet=T + 'light_gray_concrete', house=M + 'stone_bricks', h=6)
    for x in (2, 5, 8):
        for z in (6, 9):
            top.fill(x, 1, z, x + 1, 1, z, slab(M + 'blue_stained_glass'.replace('blue_stained_glass', 'polished_blackstone')))
            top.fill(x, 1, z + 1, x + 1, 1, z + 1, st(M + 'polished_blackstone', 'south'))
    top.dish(3, 1, 13)
    build('mega_hillside_flats', ground, [storey(HILL_ONE, 'hill1'), storey(HILL_TWO, 'hill2', soft='green', live=M + 'oak_planks')], stack(terrace, top),
          zones=['edge'], weight=12, min_floors=1, max_floors=4, variants=[{}, swap(white='orange'), swap(white='yellow'), swap(white='pink'), swap(white='light_blue')], rubble=RUBBLE, **INFO)


def main():
    bay_flats()
    walkup()
    avenue_flats()
    hillside()


if __name__ == '__main__':
    main()
    report()
