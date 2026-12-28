# Data files

The commands write these files for you. This page is for people who prefer an editor. For the game itself see
[PLAYER_GUIDE.md](PLAYER_GUIDE.md).

## Where they lie

| Place | Counts for |
|---|---|
| `config/tmoa_cities/my_designs/` | every world; written by the commands and stronger than all others there |
| `config/tmoa_cities/<any folder or zip>/` | every world; collections of other people |
| any data pack, or `kubejs/data/` | as usual for data packs |

A collection is an ordinary data pack. A `pack.mcmeta` is not needed. Below `data/tmoa_cities/`:

| File | Holds |
|---|---|
| `structure/<building>/base.nbt`, `floor_1.nbt` ..., `roof.nbt`, `basement.nbt`, `basement_2.nbt` ... | the blocks, as normal structure files |
| `cities/building/<building>.json` | which parts to stack and where the building may stand |
| `cities/place/<any name>.json` | what stands alone in the wild, and how often |
| `cities/change/<any name>.json` | a swap, an addition or a removal |
| `cities/style/<city>.json` | streets and blocks of one city type |
| `cities/tier/<size>.json` | extent, danger and loot of one settlement size |
| `cities/ageing/<any name>.json` | what blocks turn into with time |

A file with the name of a built-in one replaces it. `/cities reload` reads the design folder again, `/reload` all data
packs. `/cities problems` lists what cannot be used.

## Building

```json
{
  "parts": {
    "base": "tmoa_cities:my_house/base",
    "floors": ["tmoa_cities:my_house/floor_1"],
    "roof": "tmoa_cities:my_house/roof"
  },
  "tiers": ["town"], "styles": ["town_savanna"], "zones": ["*"],
  "weight": 10, "min_floors": 1, "max_floors": 3
}
```

| Field | Meaning |
|---|---|
| `parts` | `base`, `floors` (repeated in turn), `roof`. Same width and depth everywhere, all floors equally high. `basement`: one part or a list of up to six, the uppermost first, see below |
| `parts.ground_floors` | more ground floors of the size and height of `base`, for example with other shops. Every copy of the building has one of them or `base`, all equally often; name one twice to see it more often. At most 8 can be made in the game |
| `basement_chance` | 0 to 1: how many copies have their basement. Without it the settlement size decides |
| `category` | `residential`, `retail`, `office`, `medical`, `police`, `industrial`, `civic`; picks the loot |
| `since`, `until`, `ground_floors_since` | a version of this mod, such as `"1.4.0"`. Settlements begun with an older version do not get the building or the ground floors, those begun with `until` or later no longer get the building. For designs of the mod itself: whoever adds a building to a world that is being played wants it at once |
| `loot` | which chest loot it holds when that differs from `category`. Props need it: `car` or `street` have no loot of their own. Besides the categories there are `cafe`, `clothing`, `gym`, `vault`, `weapon_room`, `prepper`, `highway_shop`, `furniture`, `court`, `laboratory`, `prison`, `university`, `airport` and `hangar` |
| `tiers` | `village`, `town`, `small`, `medium`, `large`, `mega` |
| `styles` | names of city types, or `*` |
| `zones` | `core`, `mid`, `edge` |
| `weight` | how common. 0: only where a change puts it |
| `max` | most copies per settlement, 0 for no limit |
| `min_floors`, `max_floors` | how many middle floors; taller near the centre |
| `sink` | layers below street level that belong to the base. The layer at `y = sink` is the ground floor slab |
| `variants` | list of block swaps; every copy picks one. Give an entry per colour, slabs and stairs included |
| `role` | public service: `school`, `police`, `pharmacy`, `clinic`, `hospital`, `mega_hospital`, `fire_station`, `supermarket`, `mall`, `gas_station`, `restaurant`, `diner`, `hardware_store`, `bank`. Sizes list the services they always have |
| `min_development` | 0 to 1; only settlements at least this prosperous get the building |
| `rubble` | blocks found in its debris |
| `ruin` | 1 normal, 0 never collapses |

The largest part is 46 x 46 blocks and 200 high. The front is the north side, `z = 0`. The layer `y = 0` of the base
replaces the ground.

**Basements** hang under the ground floor. The uppermost layer of the part lies at the height of the lowest layer of the
base and holds only the opening for the way up; leave the rest of it to the base with structure voids. The layers below
need a floor, walls and a ceiling of their own, because there may be sand, a cave or water behind them. A chest down
there does not add loot: the generator takes about as much away from the storeys above. Collapsed buildings and buildings
too close to the bottom of the world have none. Only with `sink` 0.

With several storeys, `"basement": ["tmoa_cities:my_house/basement", "tmoa_cities:my_house/basement_2"]`, each part hangs under the
one before it in the same way: its uppermost layer lies in the floor of the storey above and holds only the opening. They may differ
in height. A copy has all of them or none, so where the bottom of the world is too close there is no basement at all.

**One chest with other loot:** a chest or barrel whose name is `loot: gym` holds what a gym has, whatever the building is (`/cities loot gym` writes that name). The word
is any `loot` or `category`, the file `loot_table/chests/<word>/` `rural.json`, `city.json` and `metro.json`. The name itself does not
appear in the world.

**Props** are vehicles and street objects: `"tiers": ["prop"]`, one `base`, no floors. `category` is `car` (long side along
x, up to 6 x 3), `truck` (up to 12 x 4), `street` (up to 4 x 4) or `park` (up to 12 x 12). Their layer `y = 0` stands on
the ground.

## Change

```json
{ "building": "my_house", "instead_of": "town_house_savanna", "cities": ["town_savanna"], "order": 1 }
```

| Field | Meaning |
|---|---|
| `instead_of`, `like` or `remove` | the building that is replaced, taken as the model, or removed; exactly one of them |
| `building` | the one that is put in; not for `remove` |
| `cities` | city types it counts for; without it, all. A change also counts for copies of these cities |
| `order` | changes with a larger number work on the result of the smaller ones |

The new building takes over `tiers`, `styles`, `zones`, `weight`, `max`, `role`, `category`, `loot` and `min_development`
of its target; its own fields of that name do not matter there. Where it does not fit between the streets, or where a
public service would be lost, the old building stays and the problem is reported.

## Lone place

```json
{ "building": "my_house", "weight": 3, "climates": ["forest"] }
```

`/cities alone` writes such a file, named after the building. By hand a place can hold several buildings:

```json
{
  "size": [40, 36], "weight": 5, "climates": ["open", "savanna"],
  "pieces": [
    { "building": "lone_farmhouse", "x": 0, "z": 0 },
    { "building": "village_barn_plains", "x": 24, "z": 2, "turn": 1 }
  ]
}
```

| Field | Meaning |
|---|---|
| `building` | the only building; the plot is as large as it |
| `pieces`, `size` | several buildings and the plot, width and depth up to 98, with larger `squares` more. `x` and `z` are the north-west corner of a building in the plot, `turn` counts quarter turns. The whole plot is turned at random |
| `weight` | how often, 6 when left out. 12 is common, 3 rare, 1 very rare, 0 never. Together with the other places: one in about 1.5 square kilometres |
| `climates` | the words of `/cities alone`; without it any dry land but mountains. `road` puts the place beside a country road, `shore` on a natural sandy beach |
| `slope` | most difference in height on the plot, 6 blocks when left out |
| `squares` | how far apart: `small` (squares of 512 blocks), `large` (one place in each square of the setting `largePlaces`, 6144 blocks) or `airport` (`airports`, 16384). Plots may be up to 190 wide with `large` and 510 with `airport`, less with a wider `belt` |
| `belt` | how far the land around the plot is levelled, 14 blocks, or 32 with larger squares |
| `grade` | how steep that belt may become, 0.33 for one block in three; steeper sites are refused. 0 does not look |
| `water` | share of the plot that may be water, 0 to 0.3, for large plots: a brook or a pond is filled in. 0 when left out |
| `away` | least distance to a settlement, 110 blocks, or 160 with larger squares |
| `strips` | what lies on the ground around the buildings: roads, car parks, paths, fences and walls, see below |
| `threat`, `ruin`, `spawners`, `loot`, `empty_containers`, `basement_wear` | as in a size, below |

A strip is laid before the buildings and may lead out of the plot, like the road that ends in the grass:

```json
"strips": [
  { "x": 20, "z": -26, "size": [7, 46], "blocks": ["tfmg:asphalt", "minecraft:gray_concrete"], "wear": 0.02 },
  { "x": 0, "z": 0, "size": [60, 50], "ring": true, "y": 1, "high": 3, "blocks": "minecraft:stone_bricks", "wear": 0.05 }
]
```

| Field | Meaning |
|---|---|
| `x`, `z`, `size` | corner in the plot, width and depth |
| `blocks` | one block or several, mixed at random |
| `y`, `high` | first layer above the ground and number of layers; 0 and 1 when left out, which replaces the grass |
| `every` | `[4, 5]`: four blocks, then five left out, along the longer side |
| `ring` | only the outline, for walls and fences. They connect by themselves |
| `wear` | share of blocks that are missing, 0 to 1 |

The buildings may have weight 0, so that they stand nowhere else. Swaps, additions and removals that count for all cities also count
here; only a swap for a larger building leaves a place with several buildings as it is, when the old one stands in cities as well. A place keeps its distance (`away`) from every settlement and lies on no road. Small places give way to large ones.

With `road` the north side of the plot looks at a country road, 9 blocks from its edge. Driveways 5 blocks wide arrive in the middle
of that side, or, on a plot 24 or more wide, at `x` = 4 and at the width less 5. A road has one such place at most, in its middle half,
and needs a length of 480 blocks. With weight 6 about one road in four gets one, where the land allows it.

With `shore` the place stands on a natural sandy beach only, never at another shore, a river or the water of a city. The north side of
the plot looks at the sea and stands at the edge of the water. Its two front corners, the middle of the front and the middle of the plot
lie in a biome of the tag `tmoa_cities:beach` and not of `tmoa_cities:no_beach`; the rear may reach beyond the beach, where the land keeps
its own ground. The other words then say what country lies behind the beach. Such a place may stand 24 blocks from a settlement. Draw it
without a jetty: the plot is level and ends before the water. Beaches are narrow, so keep it shallow, 18 blocks or less.

`tmoa_cities:beach` holds `minecraft:beach` and the common tag `c:is_beach`, so most sandy beaches of other mods count by themselves. To
add one, or to leave one out, write `data/tmoa_cities/tags/worldgen/biome/beach.json` or `no_beach.json` in a data pack:
`{ "values": ["some_mod:golden_beach"] }`. Snowy beaches and stony shores are left out this way. The settings `lonePlaces` and the
`weight` say how often beaches are used; they have squares of their own and take nothing from the other places.

## City type

| Field | Meaning |
|---|---|
| `copy_of` | the city type whose buildings it shares |
| `tiers`, `climates` | where it can appear |
| `weight` | how common among the city types of the same size and climate |
| `blocks` | possible sizes of the lots between the streets; decides how large buildings can be |
| `street`, `avenue`, `avenue_every`, `sidewalk` | widths, and which street is an avenue |
| `chamfer`, `gap`, `setback` | cut corners, space between neighbours, space to the pavement |
| `parks`, `parking`, `plazas`, `empty` | shares of the lots, 0 to 1 |
| `landmarks` | chance that a lot holds one large building |
| `cars`, `trees`, `lamps` | how many, 0 to 1 |
| `road`, `walk`, `curb`, `yard`, `quay` | lists of blocks, mixed at random |
| `line`, `lamp`, `lamp_post`, `tree` | one block each; `tree` is a kind of wood |
| `cores` | centres as pairs of blocks from the middle, for cities with several |
| `water_width`, `water_after`, `water_repeats` | canals and straits: how wide, after how many blocks, and whether again and again |
| `water_chance` | share of the cities of this type that have this water, 0 to 1; 1 when left out. The others have ordinary blocks and streets there, and no bridge |
| `river_length` | how far this water goes on into the land as a river that narrows and ends, in blocks, 0 to 480. 0 ends it at the edge of the city. When left out: four times `water_width` and 40 more, at most 420 |

## Size

`rank`, `radius`, `weight`, `road_width`, `threat`, `abandoned`, `ruin`, `spawners`, `loot`, `empty_containers`, `basements`,
`max_unevenness`, `poorest`, `richest`, `services`. Copy a built-in file to see them in use. The radius has a limit, because
two settlements must never touch. An entry of `services` is a role, or
`{ "role": "diner", "since": "1.4.0" }` when only settlements begun with that version or later have it.

`basement_wear` says how worn basements are compared with the storeys above, 0 to 1: at 0.3, which counts when it is left out,
three of ten blocks that would have become mossy, cracked or rusty above do so below. Holes never reach a basement.

## Older designs

Designs saved with version 1.1 lie in `kubejs/data/tmoa_cities/` or in the data pack `city_edits` of a world. They keep
working there. Move the folder `data` into a folder of its own below `config/tmoa_cities` to use them in every world.
