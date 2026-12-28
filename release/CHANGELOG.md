# 1.4.0

Places far from everything:

- Lone places between the settlements: cabins, trailers, watchtowers, farms, sheds and the home of a prepper with a bunker of two storeys
- Service areas beside country roads, with fuel, a shop and a diner
- Natural sandy beaches with a bar, changing huts and boats for hire, or a lifeguard tower
- Rare large places with walls, roads and car parks of their own: a laboratory with something below it, a prison, a private hospital and a university. About one of them in 6 by 6 kilometres
- The rarest of all: an airport with a runway, a terminal, a tower, hangars, aeroplanes to walk into, and one that did not make it

In the settlements:

- A large hospital with an emergency hall and three storeys below in every mega city
- Banks with a vault, police stations with a weapon room, malls and car parks with several storeys below
- Shelters for the pupils below most schools, with rows of beds on the floor
- Shops on the ground floor of flats: cafes, barbers, gyms, clothes shops
- New: two-storey cafe, pizzeria, noodle house, grills in small towns, furniture shop, and a courthouse in mega cities
- Every town has a diner

For your own buildings:

- `/cities alone my_house rare forest` lets a building stand alone in the wild, beside a road (`road`) or on a sandy beach (`shore`)
- `/cities edit my_house shop` adds more ground floors to choose from; up to six storeys below the ground
- `/cities loot <kind>` decides what a chest will hold, with 14 new kinds
- Places with several buildings, roads and fences can be made with a small file, see FORMAT.md
- Signs in the buildings of the mod show their text again

Worlds and settings:

- Settlements you have already begun to discover keep their plan, and land you have seen gets nothing new
- New settings: distance between settlements for new worlds only, how many lone places, the squares of large places and airports. 0 switches them off
- `/cities locate` and `/cities tp` know the names of the lone places, such as `prison` or `airport`

# 1.3.0

- Basements: cellars, laundries, stores, archives, cells, laboratories, plant rooms, parking levels and a few shelters below 117 of the 160 buildings. How many have one grows with the city
- They hold no extra loot: what lies below was carried down from the storeys above
- Basements have weathered the years better than the storeys above: less rubble, and fewer worn blocks
- Schools with a basement have a shelter in it: heavy door, bunk beds, water and tins, a first aid corner
- Far fewer cupboards, fridges and stoves stand open
- Your own buildings can have a basement too: `/cities new my_house 14 12 1 basement`, or the field in the form
- Buildings from WorldEdit: `/cities import` reads `.schem` files (Sponge versions 2 and 3) and structure files of Create and structure blocks. It opens them as a building site, finds the storeys, the basement and the entrance, and lets you correct all of it
- WorldEdit can be used on a building site; it stays optional
- `/cities import` now opens a building site instead of making a building at once
- Less work for the server: empty stoves without power no longer report a change in every tick, which could stall the game on arrival in a city
- Smoother picture in large cities together with Entity Culling: idle furniture is no longer checked again on every question
- Only about one mega city in three has the strait with the large suspension bridge; the others are built up throughout. Mega cities you have already begun to discover keep theirs
- Straits and canals no longer stop at the edge of a city: they go on as a river that bends, narrows and ends, with natural banks. Country roads cross it on bridges. Cities you have already begun to discover stay as they are
- `/cities locate` and `/cities tp` know the words `waterside` and `dry`
- New settings: basements on or off, and how many
- Cities are planned about a third faster
- Existing land does not change. With basements off, new land looks exactly like in 1.2.0, except for the mega cities without a strait and the new rivers

# 1.2.0

Your own buildings and cities, without touching a file:

- `/cities` opens a screen with all city types and buildings. Every button is a command as well
- `/cities new` lays out an empty lot with ground floor, floors and roof side by side; `/cities save` saves all of it at once
- `/cities edit` does the same with any building of the mod, or with a copy of it
- `/cities swap` puts your building in the place of another one, in every city or in one; `add`, `remove` and `restore` do the rest
- `/cities city new` makes your own city type as a copy of another one, as many as you like
- `/cities try` shows a building ruined and looted next to you, `/cities go` takes you to the nearest one on new land
- Designs lie in `config/tmoa_cities` and count for every world. Share them by copying a folder or a zip
- Structure files can be imported
- Mistakes are explained in plain words. A design that cannot be used is left out and never stops a world
- New settings: distance between settlements and from the start, how often each size appears, city types that never appear, roads, hills, ruin, overgrowth, cars, street objects, and whether operators may change buildings
- A settings screen in the Mods menu
- English, Turkish and Russian
- `/cities save` with four values still works, but now writes to `config/tmoa_cities/my_designs`. Designs saved with older versions keep working where they are
- Worlds look the same as before as long as you change nothing

# 1.1.1

- The crosses on the roofs of the small clinic and the medium hospital are now green, and the round red sign on narrow Tokyo style houses is orange

# 1.1.0

- Settlements are no longer perfectly flat: streets rise and fall gently, parks and empty land have small mounds
- New buildings: a large gas station with a car wash, a restaurant, a hardware store and a bank, in every city from small to mega
- Every town now has a gas station
- Fewer bedrooms: many became studies, reading corners and sitting rooms
- Crates no longer float on top of each other
- Big cities run more smoothly: furniture with nothing to show (no power, no water, empty plates) no longer costs drawing time
- Far fewer identical factory halls in large and mega cities
- Settlements that were only partly generated with an older version can show a step or a cut building at the border between old and new chunks

# 1.0.1

- Crates in vans, trucks, kiosks, checkpoints and parks were always empty; they now hold loot that fits the place
- `/cities locate` and `/cities tp` no longer pause the game: the search and the first chunks are worked out in the background
- `/cities tp` puts you on free ground instead of inside a wreck or rubble
- A faulty style, size or building from a data pack is reported in the log and skipped instead of crashing the world
- Settlements you have left no longer stay in memory for good
- A spawner that burns out is removed after its own tick, not during it
- Roads and shores follow the sea level of the world instead of a fixed height

# 1.0.0

First release for Minecraft 1.21.1 and NeoForge.

- Six settlement sizes, from hamlets to mega cities, joined by roads and bridges
- Twenty styles chosen by climate
- 184 designs: 156 buildings with furnished rooms and 28 street props
- Ruin, rubble and overgrowth that differ for every copy
- Spawners and street danger that grow with the size of the settlement
- 23 loot tables with optional support for Triage, Farmer's Delight, GregTech CEu Modern and Sophisticated Backpacks
- Vanilla villages are replaced by default (can be switched off)
- Commands to find settlements and to replace any building
