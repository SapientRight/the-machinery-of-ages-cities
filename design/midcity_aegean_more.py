"""small_aegean, second half: a narrow house, a sea front cafe and a small hotel."""
from midcity_lib import *
from midcity_rooms import *

WHITE = 'minecraft:white_concrete'
INFO = dict(tiers=['small'], styles=['small_aegean'])


def narrow():
    """10 x 20, one flat per storey: a wood framed bay window on one floor, a balcony on the next."""
    W, D, f, b = 10, 20, 1, 18
    core = Core(7, 1)
    le = letters(WHITE, con('white'), 'stripped_oak_wood', w='light_gray_stained_glass_pane', Y=con('yellow'), y=con('yellow') + '_slab[type=top]')

    def floor(look, story, spawn=False):
        r, p = rng(f'aegean narrow {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, ('spruce_planks', 'birch_planks', 'oak_planks')[look], con('white'))
        core.arrive(p)
        core.up(p, 0, 4)
        v = V(p)
        if look == 1:
            v.face(['##%%%%%%##', '##%V_VV%##', '##%V_VV%##', '=========='], 3, f, le)
            v.door(4, f, 'i', 'spruce_door')
            v.face(['.yyyyyyyy.', '..........', '.wwwwwwww.', '.========.'], 3, 0, le)
        else:
            v.face(['#=______=#', '#=______=#', '#=______=#', '=========='], 3, f, le)
            v.face(['..%%%%%%..', '..%VVVV%..', '..%VVVV%..', '..%%%%%%a.'], 3, 0, le)
            # window seat
            for u in (3, 4, 5, 6):
                v.set(u, 1, f, 'spruce_slab[type=bottom]')
        apartment_narrow(p, 0, f, b, core, r, story, spawn=spawn)
        k = V(p, 'south')
        k.face(['##########', '#=gg=#=gg#', '#=gg=#=gg#', '=========='], 3, 1, le)
        k.face(['..........', '.....a....', '..bb...bb.', '..uu...uu.'], 3, 0, le)
        return p

    def base():
        r, p = rng('aegean narrow ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'polished_andesite', con('white'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, 0, 'smooth_stone')
        v = V(p)
        v.face(['====YYYYYY', '#%%_=_VVV#', '#%%_=_VVV#', '=========='], 3, f, le)
        v.door(3, f, 'i', IA + 'metal_door', open_=True)
        v.door(5, f, 'i', 'birch_door')
        v.face(['.uuuyyyyy.'], 3, 0, le)
        v.put(8, 1, 0, 'potted_azalea_bush')
        ground(p, f, b, core, r, 'salon', camp=False)
        k = V(p, 'south')
        k.face(['##########', '###_#=gg##', '###_#=gg##', '=========='], 3, 1, le)
        k.door(3, 1, 'i', IA + 'metal_door')
        put(p, 5, 1, 9, 'spawner')
        return p

    def roof():
        r, p = rng('aegean narrow roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, WHITE, con('white'))
        V(p).face(['.========.'], 0, 0, le)
        solar(p, 6, 4), tank(p, 6, 15), antenna(p, 8, 11), cooler(p, 1, 3)
        terrace(p, 1, 15, r)
        return p
    save('small_aegean_narrow', core=core, panel=con('white'), base=base(), floors= [floor(0, 'share'), floor(1, 'family', True), floor(2, 'packing')], roof=roof(), category='residential', zones=['core', 'mid', 'edge'],
         weight=12, min_floors=2, max_floors=5, **INFO,
         variants=[{WHITE: con('yellow'), con('yellow'): con('green'), con('yellow') + '_slab': con('green') + '_slab'}, {WHITE: 'minecraft:pink_terracotta'},
                   {WHITE: WHITE}, {WHITE: con('cyan')}],
         rubble=['minecraft:cobblestone', WHITE, 'minecraft:gravel', 'minecraft:stripped_oak_wood'])


def cafe():
    """14 x 20 sea front cafe: striped awning and tables outside, dining room upstairs, pergola on the roof."""
    W, D, f, b = 14, 20, 3, 18
    core = Core(8)
    le = letters(WHITE, con('white'), 'spruce_planks', w='light_blue_stained_glass_pane', q='stripped_spruce_log[axis=y]')

    def front(p):
        v = V(p)
        v.face(['#%%%%%%#%%%%%#', '#%VV_V%#VV_VV#', '#%VV_V%#VV_VV#', '=============='], 3, f, le)
        v.door(4, f, 'i', 'spruce_door', open_=True)
        v.door(10, f, 'i', 'spruce_door')
        for z in (1, 2):
            v.face(['uuuuuuuuuuuuuu'], 0, z, le)
            v.set(0, 1, z, le['w']), v.set(13, 1, z, le['w'])
        v.face(['wwwwwwwwwwwwww', '=============='], 1, 0, le)
        r = rng('cafe terrace')
        for u in (2, 7, 11):
            if table(v, u, 1, 'spruce', r):
                chair(v, u + 1, 1, 'l', 'spruce'), chair(v, u - 1, 1, 'r', 'spruce')
        k = V(p, 'south')
        k.face(['##############', '#=ggg=#=gggg=#', '#=====#=gggg=#', '=============='], 3, 1, le)
        k.face(['..............', '......a.......', '........bbbb..', '........uuuu..'], 3, 0, le)

    def dining_floor():
        r, p = rng('cafe upstairs'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'spruce_planks', con('white'))
        core.arrive(p), core.up(p, 0, 4), core.walls(p, 0, 4)
        front(p)
        v = V(p)
        v.door(5, 10, 'r', 'spruce_door', open_=True)
        v.fill(6, 1, 13, 12, 3, 13, con('white')), v.fill(7, 1, 14, 7, 3, 17, con('white')), v.fill(5, 1, 15, 5, 3, 17, con('white'))
        v.gap(6, 13), v.door(7, 15, 'r', 'spruce_door', open_=True), v.door(5, 16, 'l', 'birch_door')
        v.set(10, 2, 13, None), v.set(11, 2, 13, None)
        kit = V(p, 'north', (8, 14, 12, 17))
        tiles(kit, 'polished_diorite')
        worktop(kit, 0, 3, 5, 'o', r, 'light_gray', 'dark')
        kit.put(4, 1, 0, 'smooth_stone'), kit.put(3, 1, 0, 'smooth_stone'), kit.put(4, 1, 1, 'barrel[facing=up]')
        toilets(V(p, 'north', (1, 15, 4, 17)), r)
        room = V(p, 'north', (6, 4, 12, 12))
        for w in (1, 5):
            dining(room, 1, w, r, False, 'spruce'), dining(room, 4, w, r, True, 'spruce')
        for u in range(2, 6):
            room.put(u, 1, 8, 'potted_azalea_bush')
        lounge = V(p, 'north', (1, 4, 4, 6))
        sofa(lounge, 0, 0, 'r', 3, 'cyan')
        lounge.put(2, 1, 1, CNF + 'spruce_coffee_table'), lounge.put(2, 2, 1, RF + 'plate')
        v.sign(9, 2, 12, 'o', 'Kitchen closed', 'Help yourself', '- the crew')
        ceiling(room, 2, 3), ceiling(room, 5, 3), ceiling(lounge, 2, 1)
        put(p, 12, 1, 12, 'spawner')
        return p

    def flat():
        r, p = rng('cafe owner'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'birch_planks', con('white'))
        core.arrive(p), core.up(p, 0, 4)
        front(p)
        apartment(p, 0, f, b, core, r, 'family', plan=1)
        return p

    def base():
        r, p = rng('cafe ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'spruce_planks', con('white'))
        core.up(p, 0, 4)
        p.fill(0, 0, 0, W - 1, 0, f - 1, 'smooth_stone')
        v = V(p)
        v.face(['#%%%%%%%%%%%%#', '#=V%_=VV__VVV#', '#=V%_=VV__VVV#', '=============='], 3, f, le)
        v.door(4, f, 'i', 'spruce_door', open_=True)
        v.door(8, f, 'i', 'spruce_door', open_=True), v.door(9, f, 'i', 'spruce_door', hinge='right')
        for z in (0, 1, 2):
            for u in range(W):
                v.set(u, 3, z, con('blue' if u // 2 % 2 else 'white') + '_slab[type=top]')
        for u in (0, 13):
            v.fill(u, 1, 0, u, 2, 0, le['q']), v.set(u, 1, 1, RF + 'azalea_hedge')
        for u in (2, 6, 11):
            if table(v, u, 1, 'spruce', r):
                chair(v, u + 1, 1, 'l', 'spruce'), chair(v, u - 1, 1, 'r', 'spruce')
        ground(p, f, b, core, r, 'cafe', camp=False)
        k = V(p, 'south')
        k.face(['##############', '####_#=gg#gg##', '####_#=gg#gg##', '=============='], 3, 1, le)
        k.door(4, 1, 'i', IA + 'metal_door')
        return p

    def roof():
        r, p = rng('cafe roof'), Piece(W, 7, D)
        flat_roof(p, f, b, core, WHITE, con('white'), 'spruce_planks')
        v = V(p)
        for z in (0, 1, 2):
            v.face(['uuuuuuuuuuuuuu'], 0, z, le)
        # pergola with tables
        for u in (7, 12):
            for z in (5, 15):
                v.fill(u, 1, z, u, 2, z, 'stripped_spruce_log[axis=y]')
            v.fill(u, 3, 5, u, 3, 15, 'stripped_spruce_log[axis=z]')
        for z in range(5, 16, 2):
            v.fill(7, 4, z, 12, 4, z, 'spruce_slab[type=bottom]')
        for z in (7, 11):
            dining(v, 9, z, r, True, 'spruce')
        for u in range(1, 6):
            v.put(u, 1, 4, RF + 'azalea_hedge')
        cooler(p, 2, 16), v.put(12, 1, 17, 'barrel[facing=up]'), v.put(1, 1, 6, RF + 'red_grill[facing=south]')
        return p
    blue = lambda c: {con('blue') + '_slab': con(c) + '_slab'}
    save('small_aegean_cafe', base(), [flat(), dining_floor()], roof(), core, 'spruce_planks', category='retail', loot='cafe', zones=['core', 'mid', 'edge'], weight=8, max=3, min_floors=1, max_floors=2, **INFO,
         variants=[{WHITE: WHITE}, blue('red'), {WHITE: 'minecraft:white_terracotta', **blue('green')}],
         rubble=['minecraft:cobblestone', WHITE, 'minecraft:spruce_planks', 'minecraft:gravel'])


def hotel_room(story):
    def room(v, r):
        """Bathroom beside the entrance, bed at the window. The door is at u = 1 on the inner wall."""
        U, N, inner = v.U, v.N, con('white')
        v.fill(2, 1, N - 3, U - 1, 3, N - 3, inner), v.fill(2, 1, N - 3, 2, 3, N - 1, inner)
        v.door(2, N - 2, 'r', 'birch_door', open_=r.random() < .5)
        bath(v.sub(3, N - 2, U - 1, N - 1), r)
        c = r.choice(SOFT)
        if story == 'holdout':
            boarded(v, r, 0, U - 1)
            bed(v, 1, 1, 'l', c), boxes(v, U - 2, 0, r, 3)
            v.put(U - 1, 1, 2, 'campfire[lit=false]')
            v.sign(U - 3, 2, N - 4, 'o', 'Room is taken.', 'We are armed.')
        else:
            bed(v, U - 2, 1, 'r', c, 1)
            nightstand(v, U - 1, 0, 'l'), tv(v, 0, 1, 'r'), chair(v, 1, 0, 'i')
            carpet(v, U - 4, 1, U - 3, 2, c)
            if story == 'packing':
                v.put(U - 4, 1, 0, box(r)), v.put(2, 1, 0, f'{RF}brown_cooler[facing=@i]')
        wardrobe(v, 0, N - 2, 'r', open_=story == 'packing')
        ceiling(v, U // 2, 1)
    return room


def hotel():
    """22 x 20, rooms on both sides of a corridor, coloured blade sign, breakfast room downstairs."""
    W, D, f, b = 22, 20, 1, 18
    core = Core(7)
    le = letters(WHITE, con('white'), 'stripped_oak_wood', B=con('blue'), w='light_blue_stained_glass_pane')

    def linen(q, s):
        wardrobe(q, 0, 0, 'r'), wardrobe(q, 0, 1, 'r'), q.put(4, 1, 0, box(s)), q.put(3, 1, 0, 'barrel[facing=up]')
        if q.put(1, 1, 0, 'white_wool'):
            q.put(1, 2, 0, 'white_wool')

    def lounge(q, s):
        sofa(q, 0, 0, 'r', 3, 'blue'), q.put(2, 1, 1, CNF + 'oak_coffee_table'), q.put(2, 2, 1, RF + 'plate'), recliner(q, 4, 0, 'l', 'blue')

    def floor(look, spawn=False):
        r, p = rng(f'aegean hotel {look}'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'birch_planks', con('white'))
        core.arrive(p), core.up(p, 0, 4)
        v, k = V(p), V(p, 'south')
        v.face(['#%%%%#%%%%%%%#%%%%%%%#', '#%VV%#%VVVVV%#%VVVVV%#', '#%VV%#%VVVVV%#%VVVVV%#', '======================'], 3, f, le)
        v.face([('=uuuu=.......=uuuuuuuB', '=....=uuuuuuu=.......B')[look], '=....=.......=.......B', '=wwww=wwwwwww=wwwwwwwB', '=====================B'], 3, 0, le)
        k.face(['######################', '#=gg=##=gggg##=gggg=##', '#=gg=##=gggg##=gggg=##', '======================'], 3, 1, le)
        k.face(['..uu....uuuu...uuuu...', '......a......a......a.', '..bb....bbbb...bbbb...', '..uu....uuuu...uuuu...'], 3, 0, le)
        rooms = (([hotel_room('packing'), hotel_room('family')], [hotel_room('family'), hotel_room('holdout')]),
                 ([hotel_room('holdout'), hotel_room('packing')], [hotel_room('packing'), hotel_room('family')]))[look]
        # the corners beside the stairs belong to the first rooms: suite lounge in front, linen store behind
        corridor(p, 0, f, b, core, r, *rooms, 7, runner=None, annex=(lounge, linen), spawn=spawn)
        for u, n in ((9, 1), (17, 2)):
            v.sign(u, 2, 9, 'i', f'Room {n + 100 + look * 100}')
        hallway = V(p, 'north', (6, 9, 20, 10))
        if look:
            bed(hallway, 9, 1, 'r', 'light_gray'), hallway.put(12, 1, 1, 'white_candle[candles=2]')
        carpet(hallway, 0, 0, 14, 1, 'blue')
        return p

    def base():
        r, p = rng('aegean hotel ground'), Piece(W, 4, D)
        shell(p, 0, 4, f, b, WHITE, 'polished_diorite', con('white'))
        core.up(p, 0, 4)
        p.fill(3, 1, 8, 3, 3, 11, core.wall), p.fill(1, 1, 13, 5, 3, 13, core.wall)
        p.fill(0, 0, 0, W - 1, 0, 0, 'smooth_stone')
        v, k = V(p), V(p, 'south')
        v.face(['#%%%%%%%%%%%%%%%%%%%%#', '#VVVV=VVV__VVVV=VVVVV#', '#VVVV=VVV__VVVV=VVVVV#', '======================'], 3, f, le)
        v.door(9, f, 'i', 'birch_door', open_=True), v.door(10, f, 'i', 'birch_door', hinge='right')
        v.face(['BBBBBBBBBBBBBBBBBBBBBB', '=....................B', '=....................B'], 3, 0, le)
        k.face(['######################', '##==###=gg=gg###=gg=##', '##==###=gg=gg###=gg=##', '======================'], 3, 1, le)
        v.sign(5, 2, 0, 'o', 'Rooms available', 'Sea view'), v.put(7, 1, 0, 'potted_azalea_bush'), v.put(12, 1, 0, 'potted_azalea_bush')
        p.fill(6, 1, 11, 20, 3, 11, con('white')), p.fill(15, 1, 12, 15, 3, 17, con('white')), p.fill(5, 1, 12, 5, 3, 17, con('white'))
        v.door(8, 11, 'i', 'birch_door', open_=True), v.door(9, 11, 'i', 'birch_door', hinge='right'), v.door(15, 14, 'r', 'birch_door', open_=True)
        v.door(4, 13, 'i', 'birch_door')
        lobby = V(p, 'north', (1, 2, 20, 10))
        for u in range(14, 18):
            lobby.put(u, 1, 6, 'stripped_oak_wood')
        lobby.put(15, 2, 6, rf('computer', 'i', powered='false')), swivel(lobby, 15, 7, 'o', 'black')
        for u in range(13, 18):
            lobby.put(u, 2, 8, books('o'))
        lobby.sign(18, 2, 8, 'o', 'NO ROOMS LEFT', 'sorry')
        sofa(lobby, 14, 0, 'i', 3, 'blue'), sofa(lobby, 18, 1, 'l', 2, 'blue'), lobby.put(15, 1, 2, CNF + 'oak_coffee_table'), lobby.put(15, 2, 2, 'white_candle[candles=3]')
        carpet(lobby, 13, 1, 17, 4, 'light_blue', 'white')
        bed(lobby, 1, 0, 'l', 'light_gray'), bed(lobby, 1, 2, 'l', 'gray'), boxes(lobby, 3, 0, r, 2)
        lobby.put(12, 1, 0, 'potted_oak_sapling'), ceiling(lobby, 10, 3), ceiling(lobby, 16, 4)
        eat = V(p, 'south', (6, 12, 14, 17))
        dining(eat, 1, 1, r, True, 'oak'), dining(eat, 6, 1, r, True, 'oak'), dining(eat, 6, 4, r, False, 'oak'), ceiling(eat, 4, 2)
        kit = V(p, 'north', (16, 12, 20, 17))
        tiles(kit, 'polished_andesite'), worktop(kit, 0, 5, 5, 'o', r, 'light_gray', 'dark'), kit.put(4, 1, 0, 'barrel[facing=up]')
        worktop(kit.turned('east'), 1, 0, 2, 'i', r, 'light_gray', 'dark'), ceiling(kit, 2, 2)
        store = V(p, 'south', (1, 14, 4, 17))
        boxes(store, 0, 0, r, 4), store.put(3, 1, 0, 'white_wool'), store.put(2, 1, 0, 'white_wool')
        put(p, 19, 1, 9, 'spawner')
        return p

    def roof():
        r, p = rng('aegean hotel roof'), Piece(W, 9, D)
        flat_roof(p, f, b, core, WHITE, con('white'), 'spruce_planks')
        v = V(p)
        v.face(['=====================B'], 0, 0, le)
        v.fill(21, 1, 0, 21, 5, 0, con('blue'))
        for x in (8, 11, 14):
            solar(p, x, 15)
        tank(p, 18, 15), cooler(p, 7, 11), cooler(p, 10, 11, 'east'), antenna(p, 19, 11)
        terrace(p, 8, 4, r), terrace(p, 14, 4, r)
        for u in range(7, 20):
            v.put(u, 1, 2, RF + 'azalea_hedge')
        return p
    save('small_aegean_hotel', base(), [floor(0, True), floor(1)], roof(), core, 'stripped_oak_wood', category='residential', zones=['core'], weight=6, max=2, min_floors=3, max_floors=6, min_development=.35, **INFO,
         variants=[{WHITE: WHITE}, {WHITE: 'minecraft:white_terracotta', con('blue'): con('cyan')}], rubble=['minecraft:cobblestone', WHITE, con('white'), 'minecraft:gravel'])


for n, make in (('small_aegean_narrow', narrow), ('small_aegean_cafe', cafe), ('small_aegean_hotel', hotel)):
    if wanted(n):
        make()
