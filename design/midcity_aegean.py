"""small_aegean: white and pastel flats with deep balconies, a sea front cafe, a small hotel."""
from midcity_lib import *
from midcity_rooms import *

WHITE = 'minecraft:white_concrete'
INFO = dict(tiers=['small'], styles=['small_aegean'])


def flats():
    """16 x 22, continuous two-deep balconies, wood panels between tall windows, awnings, solar heaters."""
    W, D, f, b = 16, 22, 2, 20
    core = Core(8)
    le = letters(WHITE, con('white'), 'spruce_planks', A=con('orange') + '_slab[type=top]', B=con('orange'), w='light_gray_stained_glass_pane', P='smooth_stone')

    def balconies(p, y, look):
        v = V(p, y=y)
        v.face(['#%%%%%%#%%%%%%%#', '#%VV_V%#%VVV_V%#', '#%VV_V%#%VVV_V%#', '#==============#'], 3, f, le)
        v.door(4, f, 'i', 'spruce_door', open_=look == 1)
        v.door(12, f, 'i', 'spruce_door', open_=look == 0)
        v.face(['#......#.......#'] * 3 + ['uuuuuuuuuuuuuuuu'], 3, 1, le)
        rail = {0: '#wwwwww#bbbbbbb#', 1: '#wwwwww#bbbbbbb#', 2: '#bbbbbb#wwwwwww#'}[look]
        shade = {0: '........AAAAAAA.', 1: '.AAAAAA.........', 2: '................'}[look]
        v.face([shade, '................', rail, '================'], 3, 0, le)
        v.set(7, 3, 1, le['a']) if look != 2 else None
        if look == 0:
            v.put(9, 1, 1, RF + 'oak_table')
            chair(v, 10, 1, 'l', 'oak')
            v.put(1, 1, 1, 'potted_azalea_bush')
            for u, c in ((2, 'white'), (3, 'light_blue'), (6, 'red')):
                v.put(u, 2, 1, f'{c}_wall_banner[facing=@o]')
        elif look == 1:
            v.put(14, 1, 1, f'{CNF}deck_chair[color=blue,facing=@o]')
            v.put(9, 1, 1, f'{RF}red_grill[facing=@i]')
            v.put(1, 1, 1, RF + 'azalea_hedge')
            v.put(2, 1, 1, RF + 'azalea_hedge')
        else:
            boxes(v, 1, 1, rng('x'), 2)
            v.put(9, 1, 1, 'potted_cactus')
            for u in (13, 14):
                v.put(u, 2, 1, 'white_wall_banner[facing=@o]')
        k = V(p, 'south', y=y)
        k.face(['################', '#.gg.g.#.ggg.g.#'.replace('.', '#'), '#.gg.g.#.ggg.g.#'.replace('.', '#').replace('g.g', 'g.g'), '#==============#'], 3, 1, le)
        k.face(['..uu.u...uuu.u..', '.......a........', '..bb.b...bbb.b..', '..uuuu...uuuuu..'], 3, 0, le)

    def floor(look, story, second=None, spawn=False):
        r, p = rng(f'aegean flats {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'birch_planks' if look else 'oak_planks', con('white'))
        core.arrive(p)
        core.up(p, 0, 4)
        balconies(p, 0, look)
        apartment(p, 0, f, b, core, r, story, plan=look % 2, spawn=spawn, second=second)
        return p

    def base(kind=None):
        r, p = rng(f'aegean flats ground {kind}' if kind else 'aegean flats ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'smooth_stone', con('white'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, f - 1, 'smooth_stone')
        v = V(p)
        v.face(['#====#=========#', '#%%__#GGG__GGGG#', '#%%__#GGG__GGGG#', '================'], 3, f, le)
        v.door(4, f, 'i', IA + 'metal_door', open_=True)
        v.door(3, f, 'i', IA + 'metal_door', hinge='right')
        v.door(9, f, 'i', 'birch_door', open_=True)
        v.door(10, f, 'i', 'birch_door', hinge='right')
        v.face(['#....#BBBBBBBBB#', '#....#.........#', '#....#.........#'], 3, 1, le)
        v.face(['#....#AAAAAAAAA#', '|....|.........|', '|....|.........|'], 3, 0, le)
        for u in (7, 12, 14):
            v.put(u, 1, 1, box(r))
        v.sign(2, 2, 1, 'o', 'No. 14', 'Ring twice')
        k = V(p, 'south')
        k.face(['################', '######=#gg#gg#=#', '####__=#gg#gg#=#', '================'], 3, 1, le)
        ground(p, f, b, core, r, kind or 'grocery')
        k.door(core.cw, 1, 'i', IA + 'metal_door')
        k.set(3, 1, 1, WHITE), k.set(4, 2, 1, k.b(f'{IA}metal_door[facing=@i,half=upper,hinge=left,open=false]')), k.set(5, 1, 1, WHITE)
        k.face(['.......=========', '................', '..............a.'], 3, 0, le)
        put(p, W - 3, 1, 9, 'spawner')
        unit(p, core, f, 4, kind)
        return p

    def roof():
        r, p = rng('aegean roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, WHITE, con('white'))
        p.fill(0, 0, 0, W - 1, 0, f - 1, con('white') + '_slab[type=top]')
        solar(p, 7, 5), solar(p, 10, 5), solar(p, 7, 8)
        tank(p, 12, 16), tank(p, 9, 16)
        cooler(p, 1, 4), antenna(p, 13, 13)
        terrace(p, 1, 17, r)
        return p
    save('small_aegean_flats', base(), [floor(0, 'family', spawn=True), floor(1, 'packing'), floor(2, 'elder', 'holdout')], roof(), core, 'spruce_planks', **unit_floors(base), category='residential', zones=['core', 'mid'],
         weight=14, min_floors=2, max_floors=6, **INFO,
         variants=[{WHITE: WHITE}, {WHITE: 'minecraft:white_terracotta', con('orange'): con('red'), con('orange') + '_slab': con('red') + '_slab'},
                   {WHITE: con('light_blue'), con('orange'): con('blue'), con('orange') + '_slab': con('blue') + '_slab'}],
         rubble=['minecraft:cobblestone', WHITE, con('white'), 'minecraft:gravel'])


if wanted('small_aegean_flats'):
    flats()
