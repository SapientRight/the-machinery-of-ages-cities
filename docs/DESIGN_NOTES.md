# Design notes

For people who change the mod itself. Players find what they need in [PLAYER_GUIDE.md](PLAYER_GUIDE.md); the files are
described in [FORMAT.md](FORMAT.md).

## How a city comes about

1. `Planner` divides the world into cells and draws at most one settlement for each: place, size, city type, state.
2. `Settlement` and `Layout` plan streets, lots, services and buildings from the seed alone. Every chunk can ask for the
   same plan, in any order.
3. The painters draw one chunk of it: `GroundPainter`, `WaterPainter`, `RoadPainter`, then the buildings (`Placed`, with
   `Collapse` for the damage) and `GrowthPainter` for what time adds.
4. `world/SettlementFeature` turns the result into blocks, and `world/Contents` fills containers and spawners.

Whatever takes a random number in steps 1 to 3 is part of the look of a seed. Settings multiply results by 1 by default
and never skip a random number, so the default world stays the same.

## How changes by players work

- A swap is a file of its own (`cities/change`). The designs themselves are never touched, so taking a swap back is
  removing one file.
- `Changer` applies the changes in their order. A building that stands in for another one is listed a second time with
  the places of the old one.
- `Lots` decides whether a footprint has a real chance between the streets. It is stricter than "fits somewhere",
  because a building that hardly ever finds its lot would look like a failed swap. `tests/Rules.java` compares it with
  planned cities.
- A command stores its wish, reads everything again in the background and looks for problems. When the wish had no effect
  it is withdrawn and the player is told why.
- A building site keeps a copy of the land below it in the folder of the world until it is cleared.

## Quality bar (set by the pack owner, not negotiable)

A first, plain sample was rejected. Every building must look like a real, present-day place and prove that people lived there.

- **Real floor plans.** A home has separate rooms with inner walls and doors: entrance hall, living room, kitchen with
  worktop, sink, stove and fridge, bathroom with toilet, basin and shower or bath, one or more bedrooms, often a child's
  room, a balcony. Offices, shops, wards and hotels are divided the same way: reception, corridor, rooms, toilets, storage.
- **Traces of life.** Every room tells something: unmade bed, table still laid, toys, bookshelves with gaps, potted plants,
  clothes line, desk with papers, half packed luggage, furniture pushed against a door, a mattress camp in a corridor,
  candles, a barricaded window, a notice on a wall, a family's things left behind. Vary them between floor parts.
- **Contemporary outside.** Balconies with railings, large windows, recesses and projections, bands of different
  materials, frames around openings, sun shades, canopies, air conditioners, pipes, roof terraces, entrance details.
  At least three facade materials and at least two depths of relief. No plain box with holes.
- **Few bedrooms.** `kit.py` keeps about half of the sleeping places of a home (one per office, shop or school) and turns the rest
  into studies, reading corners and sitting rooms. Hotels, wards, cells, dormitories and villages are left alone.
- **Crates are half a block high.** Nothing may stand on a `create_new_furnitures` crate; `kit.py` removes what does.
- A floor part that is one big room with a few objects is not finished.

## Furniture

`refurbished_furniture` (MrCrayfish's Furniture Mod: Refurbished) may be used. `facing` names the side of the BACK:
sofa, chair, toilet, stove, cupboard, television and desk all look away from it. The preview draws real models. Per wood (`oak_`...) or colour (`white_`...): `*_toilet`, `*_basin`, `*_bath` (`type=bottom`, and
`type=head` one block further towards `facing`), `*_kitchen_drawer`, `*_kitchen_cabinetry`, `*_kitchen_sink`, `*_kitchen_storage_cabinet`,
`*_storage_cabinet`, `*_drawer`, `*_chair[tucked]`, `*_desk[left,right]`, `*_table` (connects by north/east/south/west), `*_cutting_board`,
`*_crate`, `*_mail_box`, `*_hedge`, `*_lattice_fence`, `*_storage_jar`; per colour `*_sofa[shape=default|left|middle|right|corner_left|corner_right]`,
`*_stool`, `*_lamp[powered=false]`, `*_grill`, `*_cooler`, `*_trampoline`; single: `light_`/`dark_` + `freezer` (below) and `fridge` (on top of it),
`stove`, `range_hood`, `microwave`, `toaster`, `ceiling_light[face=ceiling]`; `television`, `computer` (on a desk), `door_mat`, `plate`,
`frying_pan` (on a stove), `post_box`, `recycle_bin`, `doorbell`. Not allowed: `*_electricity_generator`, `workbench`.
Drawers, cabinets, fridges and freezers are real storage; some of them will hold a little loot, so furnish kitchens normally.

## Rules for parts

- Front facade at `z = 0`, facing north. The layer `y = 0` of the base replaces the ground (floor slab); doors start at `y = 1`.
- Rooms at least 3 blocks high inside. Every room reachable on foot. Stairwells line up on every level and reach the roof.
- Containers (`chest`, `barrel`) and `spawner` blocks are placeholders: the generator decides which stay, by settlement
  size, and fills them from the loot tables. 1 or 2 containers per part, at most 1 spawner per part and in about half of the parts.
- Every floor needs furniture that tells what the place was. Two to four different floor parts per tall building.
- Largest part: 46 x 46. Row buildings: depth up to 22, width 7 to 24. Bigger footprints become landmarks on a block of their own.
- Only blocks of mods in the pack: vanilla, `tfmg` (concrete, rebar concrete, asphalt, slabs, stairs), `i_architecture`,
  `factory_blocks`, `create_new_furnitures`, `create`. No machines, no ores, no storage blocks of metals, no beacons,
  no other valuable blocks: players may dismantle everything.
- No light sources that still work. Use `redstone_lamp` and unlit candles for lamps.
- No gravel, sand or concrete powder without support.
- English names only. No historical buildings, religious buildings, real brands or real logos.

## Ground

Every block of a settlement is flat at its own height, a few blocks above or below the settlement's height; the streets between
take up the difference in half steps (`Layout.levels` and `Layout.rise`). Buildings therefore always stand on level ground and doors meet
the pavement. Canals, straits and the ends of the main avenues stay at the settlement's height. Parks and empty land have small mounds.

## Water

`Settlement.water` decides once whether a city has the canals or the strait of its style (`water_chance`), from a number of
its own. Ask that field and never `waterWidth`. A dry city is not a wet one with the water filled in: its streets are drawn
without the wide gap, so it gets ordinary blocks, services and basements everywhere.

### Rivers outside of the city

`core/River` continues every canal and strait at both ends, `core/RiverPainter` digs it. The rules:

- One height for all of the water, that of the city, so nothing ever flows. The three blocks beside the water are solid all
  the way down, whatever lies behind them.
- The way is the best of 16 random ones over the rough land. It ends before land more than 5 blocks below or 20 above the
  water, before the sea (unless that has the same height) and before other settlements. Where no way is possible, a round
  bay remains. A city with another water city next to it stays within its own cell; otherwise a river ends within half of
  the neighbouring cell. So two rivers never meet.
- `Road.clear` lifts a country road to 3 blocks above the water, with ramps. The route of a road never changes.
- Towards the edge the quay crumbles into a bank, and bridges with only one end in the city are left out.
- No surface structure starts on a river (`world/StructureFilter`).

`tests/rivers.py` checks every block and draws cities from above.

## Worlds from older versions

The plan of a city comes from its seed and the list of buildings, so one more building in the list changes the whole city.
Where some of its land exists already it would be cut in two. Therefore every settlement has a `version`: the one of the mod
it was begun with, or `Settlement.NEW`.

- The first time a world is opened with a newer version, `core/OldLand` reads from the region files which settlements have
  land. `world/KeptWorld` saves them with the version that made it, for good. It also saves the distance between the settlements.
- What is new gets `since` in its data: buildings, entries of `services`, and `ground_floors_since`. What goes gets `until` and
  stays in the files. A changed base, floor or roof needs neither, as long as size and heights stay: it only looks different.
  Changed `weight`, `max`, `zones`, `tiers` or `min_floors` do change the plan: retire the building and add a new one.
- **Never change the footprint, the storey heights or the parts of a building that was published.** Players may have changed one
  of its parts, which then no longer fits to the others. `tests/shapes-1.3.0.txt` holds them all, `tests/rules.py` compares.
- When `parts.ground_floors` is new, a ground floor that a player has changed stays the only one (`Library.Building.keepGround`).
- `tests/old_designs` holds files made in the game with 1.3.0. They must load, and their swaps must work.
- Rules in the code ask `settlement.version`. Before 1.3.0 every city had its water, ending at the edge of the city.
- `tests/same_world.py` with `world-1.1.1.txt` plans everything as if it had been begun with 1.2.0 and must stay equal.
  `tests/old_looks` holds the old parts of buildings whose blocks were changed on purpose; add yours when you change one.

## Public services

`Layout.services` gives every service of the size a block, two small ones share one. A town has only about four blocks, so in
settlements from 1.4.0 on `makeRoom` first turns a park, car park or empty block into building land where they would not do.
`tests/rules.py` counts the diners of 200 towns of every style. A new service for a small size needs the same look.
The main hospital of a mega city is a service of its own, `mega_hospital`, and took the place of one of two `hospital`: entries of
`services` with `since` and `until` do that. metro_hospital goes on beside it, so what players made of that one still counts.

## Staff doors

`mega_hospital.access` draws the only kind of locked looking door: an iron door, a stone button on a wall block beside it on both
sides, another floor behind it. Never a key, a card or a code, and always another way round. The check of `metropolis_lib` lets
people through an iron door only when it finds two buttons at it.

## Shops on the ground floor

`design/units.py` holds cafe, barber, gym and clothes shop, `grounds` of `kit.building` the ground floors to choose from. All of
them share stairs, walls and basement with the first one, so the way down must stay free in each. `part.stock` names what the
containers of a part hold when that is not the loot of the building.

## Basements

`design/basements.py` holds one plan per building (`PLAN`), `design/basement_rooms.py` the rooms. The script reads the
finished ground floor, continues its stairwell downwards, or digs a ladder, a cellar door in the yard or a car ramp,
divides the rest into rooms and walks through all of them before it writes `basement.nbt`. It runs **last**: another design
script that writes a building again drops its basement, and a changed ground floor may no longer fit the stairs.
The mall counts on its basement: the car ramp begins in the building (`SURE`).

- `design/deep.py` holds the ones planned by hand: the shelters of the schools and the car parks of several storeys. A plan returns
  a list of `Level`, the upper one first. `lost` in basements.py walks from the street through all of them.
- Vaults and weapon rooms (`STRONG`) are closed by an iron door with a button on both sides. A building whose plan names one is laid
  out again until it has it. The check treats such a door as passable, so always make it with `basement_rooms.shut`.
- Six layers: floor, three for the rooms, ceiling, and the slab of the ground floor, of which it holds only the opening.
- It never leaves the footprint of its building, so it cannot meet a street, a neighbour or a canal. Shell on all sides,
  because there may be sand, a cave or water behind it.
- None in collapsed buildings, in props, or where fewer than 6 layers would remain above the bottom of the world.
- What is stored below is taken from above (`core/Basement`), chests for chests and cupboards for cupboards. At most half
  of the building's containers go down, so a basement never makes a building richer. Containers with a kind of their own (vault,
  weapon room, bunker, or `/cities loot` in a basement of a player) are left out of this: they always stand in their room, in
  settlements begun with 1.4.0 or later. The loot share of the size then empties or removes them like all others.
- Whether a building has one comes from the seed of that building alone, not from the running random numbers. Without
  basements the world is therefore the same block by block.
- Several small rooms and a passage, nothing that works: no light, no ticking blocks, few block entities. At most one
  spawner, in few of the designs, and only half of those are used.

`tests/basements.py` compares whole settlements with and without them and checks all of this.

## Lone places

`core/Wilds` divides the land into squares of 512 blocks. Each draws at most one place from the seed (`Place`, a file of `cities/place`) and
tries six spots for it; the first with the right country, level enough and away from settlements, roads and rivers gets it (`Lone`).

- A chunk far from all six spots costs one look into a map. The search runs once per square, when a chunk comes near a spot.
- A place never leaves its square, so no two can meet and no chunk asks more than one square. Hence the widest plot, 98 blocks.
- Every kind draws a number of its own and the smallest wins: a new kind only takes some squares, all others keep what they have.
- `Lone.ground` is a settlement without streets, so painter, loot, zombies and basements work as in a city.
- Land that existed before 1.4.0 gets none: `world/KeptWorld` remembers its chunks.
- `design/lone.py` draws the buildings (weight 0) and writes the place files. They bring their own yard.

Places with `road` in their climates belong to a road instead of a square (`Wilds.beside`, `Planner.stop`). The road draws one from its own
seed and tries twelve points of its middle half: straight and level enough along the plot, no other road near. The plot lies along
the axes, so buildings need no other turn; `Lone.driveways` bridges what the road bends. Lone places in the wild give way to them.

Places with `shore` stand on natural sandy beaches only (decision of the user, 2026-12-28). They have squares of 512 blocks of their own
with 64 spots (`Wilds.ashore`): from each spot on land four directions are searched for the water's edge. Water must still be there 56
blocks out and that point must be an ocean biome, so no stream, pond or river. The front row stands at the edge. `Terrain.shore` reads
the biome at sea level straight from the biome source, as the game will place it: front corners, middle of the front and middle of the plot must be in the tag
`tmoa_cities:beach` and not in `tmoa_cities:no_beach`. The country is the first one behind the beach. Only what is wet becomes sand;
every other column keeps its own surface, so no other land turns into a beach.

Large places and airports have grids of squares of their own (`Place.Squares`, `Wilds.Grid`), settings `largePlaces` and `airports`. None
of their squares stays empty on purpose: every kind is tried at 96 spots, an airport at 512, until one fits, so a site is worth its distance.
Real plains are full of brooks and hollows: with the first limits, chosen on made-up land, one airport square in a hundred found a site. `water`
lets a share of a plot be filled in, and the airport takes slopes of 1 in 2.5 around it. Smaller places
ask the larger grids and give way. Around the plot the land is levelled over `belt` blocks; a site is refused where that belt would be
steeper than `grade`. Their buildings may be broken but never collapse as a whole. `Lone.strips` lays roads, car parks and walls from the place file before the buildings are drawn.
`design/landmarks.py` draws the laboratory, prison, private hospital and university. Their buildings repeat floor plans on purpose: cells,
lecture rooms and wards. The laboratory always has its basement (`containment` in `design/deep.py`).

`design/airport.py` draws the airport. The terminal is two buildings side by side, since a part is at most 48 blocks wide; openings in the
wall between them make it one hall. The wreck on the runway is the airliner with a gap, burns and one wing less. Fire station, gate house and cars are
buildings that exist anyway. `tests/real_land.py` counts on the land of Minecraft, without the game, how many squares
find a site; `/cities stats airport`, `large` and `beach` do the same in the game, for a minute each and with its terrain mods.

`tests/lone.py` checks all of this. `City view out.png lone:<place> any <seed>` draws one where it stands.

## Drawing cost

A mega city holds about 80,000 block entities within a render distance of 10, most of them Refurbished furniture. `client/SleepingFurniture`
leaves idle ones out of the chunk sections (no cable or power, no water, empty plate) and rebuilds a section when one wakes up.
Only renderers that draw nothing for an idle block are handled; check a new one before adding it.

A sleeping block carries a mark (`Sleeper`, a field in the block entity), so asking again costs one look: Entity Culling asks for all
of them four times a second. A new block state takes the mark away. Everything else is seen by the round that visits all sleepers
about once a second. A marked block must always be in the list of that round, or it would stay invisible.

## Server cost of furniture

- `ElectricityTickerMixin` does not tick lamps and appliances without a cable; `PoweredBlockMixin` wakes them.
- `CookingSpaceMixin`: the three places in an oven set their time to 0 in every tick in which nothing bakes and call `setChanged` each
  time. That looks at the neighbour blocks and waits for their chunk if it is still loading, which stalled the server for 0.6 s
  on arrival in a mega city. An empty stove without cable, power, supply and viewers no longer reports a 0 that was a 0
  before. After any use one more report goes through, so nothing stays unsaved. All other stoves run the original code.
- The check reads the item list directly. `getItem` would roll the loot of a stove nobody has opened.
- In Refurbished 1.0.22 no other furniture reports without a change: grill, microwave, toaster, freezer, recycle bin, generator,
  cutting board and workbench compare first. Look again when the version changes.

`tests/furniture.py` puts these mixins into the real classes and compares; `tests/probe/stove.txt` cooks in the game.

## Styles

| Style | Tier | Climate | Character |
|---|---|---|---|
| `hamlet_plains`, `hamlet_desert`, `hamlet_cold`, `hamlet_warm`, `hamlet_wet` | village | temperate, desert and badlands, taiga and snow, savanna, jungle and swamp | rural houses, farms, workshops |
| `town_frontier` | town | desert, badlands | Wild West main street beside a modern highway |
| `town_heartland` | town | temperate | brick main street, diner, gas station |
| `town_timber` | town | taiga, snow | sawmill town, steep roofs, log and stone |
| `town_savanna` | town | savanna | low adobe and corrugated metal, water towers |
| `town_bayou` | town | jungle, swamp | raised wooden houses, tin roofs |
| `small_aegean` | small | temperate, savanna | Izmir: white and pastel mid-rise flats, balconies, seafront feel |
| `small_nordic` | small | taiga, snow | Reykjavik: colourful corrugated houses |
| `small_rosewood` | small | temperate, taiga | Portland: brick warehouses, food carts, trees |
| `medium_eixample` | medium | temperate, savanna, desert | Barcelona: chamfered blocks, balconies, courtyards |
| `medium_harbour` | medium | temperate, swamp, jungle | Rotterdam: canals, bold modern shapes, containers |
| `medium_motor` | medium | temperate, taiga, snow | Detroit: brick towers, factories, empty lots |
| `large_neon` | large | temperate, jungle, swamp | Tokyo: narrow, dense, signs, stacked shops |
| `large_lakeshore` | large | temperate, taiga, snow | Chicago: dark steel and glass towers |
| `large_dune` | large | desert, badlands, savanna | Dubai: pale glass towers, malls, wide roads |
| `mega_strait` | mega | any | Istanbul and New York: strait and suspension bridge in one of three, avenues, supertall towers, dense flats, modern only |

## Preview

```
python -B tmoa-mods/cities/design/<script>.py
python -B tmoa-mods/cities/design/show.py tmoa-mods/cities/preview/<name>.png <building> <building>
```
