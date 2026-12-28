# The Machinery of Ages: Cities

![A mega city](release/gallery/00_mega_skyline.png)

**The people are gone. Their cities are not.**

> **Please note:** this mod has quite a few required dependencies. The buildings and their furniture are made from the blocks of other mods, so none of them can be left out. The CurseForge app installs them automatically. If you install by hand, check the "Required mods" list below, including Create, Architectury API and Framework.

Cities fills the Overworld with ruined, modern settlements: quiet hamlets, highway towns, dense cities and, very rarely, a mega city with towers up to about 200 blocks high. Roads and bridges join them. Between them there is still plenty of untouched nature.

Buildings are not empty shells. Homes have kitchens, bathrooms, bedrooms and children's rooms. Offices, schools, police stations and hospitals are divided into real rooms. Beds are unmade, suitcases are half packed, doors are barricaded. Then time did its work: broken glass, collapsed floors, rubble, vines, moss and trees.

> Version 1.4.0. **It has passed the checks without the game, but it has not been played yet.** Make a backup of your world.

![A street in a mega city](release/gallery/03_mega_street.png)

![A town in the desert](release/gallery/05_frontier_town.png)

![A village](release/gallery/07_desert_village.png)

## Features

- **Six settlement sizes:** village, town, small city, medium city, large city and mega city.
- **Twenty styles, chosen by climate:** Wild West towns in the desert, sawmill towns in the taiga, raised wooden houses in the swamp, and cities inspired by Izmir, Reykjavik, Portland, Barcelona, Rotterdam, Detroit, Tokyo, Chicago, Dubai, Istanbul and New York.
- **225 designs:** 197 buildings and 28 vehicles, street objects and park pieces such as buses, bus stops, kiosks and playgrounds.
- **Places far from everything:** cabins, watchtowers, a prepper's bunker, service areas and beaches. Very rarely a laboratory, a prison, a private hospital, a university or a whole airport.
- **Basements:** some buildings go on below the street, more of them in large cities. Malls have car parks, banks have a vault, and most schools have a shelter.
- **Cities that make sense:** schools, police, pharmacies, hospitals, gas stations, restaurants, cafes, hardware stores, furniture shops, banks and courthouses where they belong, towers only where a city was rich enough, taller and denser towards the centre.
- **Gentle hills and rivers:** streets rise and fall with the land, and the water of a city goes on as a river with natural banks.
- **Every ruin is different:** the same design can be almost intact, worn, broken open or collapsed.
- **Danger that grows with the city:** spawners that burn out, and zombies that close in while you are inside a settlement. More at night, more in bigger cities.
- **Scarce loot:** supplies and early parts in most places, no diamonds, no shortcuts.
- **Some villages still live:** a minority of villages keep their villagers. The rest are abandoned.
- **Replaces vanilla villages** by default. This can be switched off.
- **Your own buildings and cities:** build a house in the game, swap it for one of ours, and find it in the next city. No files to edit, no limit.
- **WorldEdit welcome:** import a `.schem` file, and the mod cuts it into storeys and turns its entrance to the street. WorldEdit is optional.

## Required mods

- NeoForge 21.1.248 or newer for Minecraft 1.21.1
- Create
- Create: TFMG Community Edition
- Create: Industrialized Architecture
- Create: New Furnitures
- Factory Blocks (needs Architectury API)
- MrCrayfish's Furniture Mod: Refurbished (needs Framework)

The buildings are made from the blocks of these mods, so none of them can be left out.

## Optional mods

If they are installed, a few of their items appear in the loot: Triage, Farmer's Delight, GregTech CEu Modern, Sophisticated Backpacks. WorldEdit can be used to make your own buildings.

## Your own buildings and cities

Type `/cities` for the screen, or use the commands (operators only):

1. `/cities new my_house 14 12 1` lays out an empty lot: ground floor, one middle floor and roof side by side.
2. Build inside the frames, then `/cities save`.
3. `/cities swap my_house for town_house_savanna` puts it in the place of that building.
4. `/cities go my_house` takes you to the nearest one on new land.

| Command | What it does |
|---|---|
| `/cities edit <building> [as <new name>]` | Changes a building of the mod, or a copy of it |
| `/cities try <building> [city]` | Shows it next to you, ruined and looted |
| `/cities add <mine> like <other> [in <city>]` | Both stand there from now on |
| `/cities remove <building> [in <city>]` | Keeps a building out |
| `/cities alone <building> <rarity> [country]` | Lets a building stand alone in the wild |
| `/cities import <file>` | Opens a `.schem` or `.nbt` file as a building site |
| `/cities restore <building> [in <city>]` | Takes changes back |
| `/cities city new <name> from <city>` | Your own city type, begun as a copy |
| `/cities city set <city> <setting> <value>` | Size, climate, streets, blocks, parks |
| `/cities problems` | What is wrong with a design, and what to do |
| `/cities here`, `locate <size>`, `tp <size>` | Finds settlements |
| `/cities help` | All commands |

Built something with WorldEdit? Save it with `//copy` and `//schem save my_tower`. Then `/cities import worldedit/my_tower.schem` opens it, cut into ground floor, floors and roof. Correct the cuts or the front with the buttons in the chat, then `/cities save`. Buildings can be at most 46 x 46 blocks. Old `.schematic` files must be saved again with a current WorldEdit.

Designs count for every world and lie in `config/tmoa_cities`. To share them, copy that folder or a zip of it. Schools, police and other services never disappear by a swap.

## Settings

In the Mods menu or the config file: distance between settlements, how often each size appears, city types you do not want, basements, lone places, large places, roads, hills, ruin, overgrowth, cars, zombies, spawners and loot. Texts are in English, Turkish and Russian.

## Good to know

- Settlements appear **only in newly generated chunks**. Existing land is not changed.
- Make a backup before adding the mod to a world you care about.
- Big cities are heavy to draw. Lower the render distance if your frame rate drops there.

## AI assistance

This mod was made with the help of AI. The code, the building designs, the loot tables and these texts were created with AI assistants (mainly Claude by Anthropic), directed and reviewed by the author. The screenshots are real pictures from the game, not generated images.

## Install

1. Install NeoForge for Minecraft 1.21.1.
2. Put the jar and all required mods into the folder `mods`.
3. On a server, install the mod on both sides.

The changes of every version are in [release/CHANGELOG.md](release/CHANGELOG.md).

## For developers

The project has no Gradle files. The build scripts use Python 3, JDK 21 and a NeoForge installed by the CurseForge app, and download nothing. They expect this repository in a folder `tmoa-mods/cities`, and the commands below are run from the folder above `tmoa-mods`. The paths to Java and to the game are at the top of the scripts. Tests that start the game need further folders of my own workspace.

### Folders

| Folder | Holds |
|---|---|
| `src/main/java` | the mod |
| `src/main/resources` | the buildings, city types, sizes, loot and texts |
| `docs` | [how to make own buildings and cities](docs/PLAYER_GUIDE.md), [the data files](docs/FORMAT.md), [how the generator works](docs/DESIGN_NOTES.md) |
| `design` | Python scripts that draw the buildings of the mod and write their structure files |
| `tools` | Java programs that draw pictures of buildings and cities without the game; `python -B tmoa-mods/cities/tools/maket/maket.py` makes a 3D page of all of them, never to be published because it holds textures of the game and other mods |
| `tests` | checks, see below |
| `preview` | pictures drawn by the tools |
| `release` | texts and pictures for the CurseForge page |
| `build` | made by `build.py`, may be deleted |

### Packages

All below `dev.tmoa.cities`:

| Package | Job |
|---|---|
| `core` | plans settlements and paints them. Knows nothing of the game, so tools and tests can run it alone |
| `world` | connects `core` to world generation: chunks, blocks, loot, structure files |
| `design` | what players change: building sites, the design folder, swaps, own cities |
| `command` | `/cities` |
| `network`, `client` | the screen. It only sends ordinary commands, so the server checks everything in one place |
| `threat` | zombies in the streets |
| `mixin` | the few places where the game offers no other way in |

### Build and test

Run from the folder that holds `tmoa-mods`. Needed: Java 21, Python 3 and an installed NeoForge 21.1 with the required mods.

```
python -B tmoa-mods/cities/build.py                      builds the jar
python -B tmoa-mods/cities/tests/check_texts.py          every text exists in every language
python -B tmoa-mods/cities/tests/rules.py                swaps, own cities and settings, without the game
python -B tmoa-mods/cities/tests/same_world.py check tmoa-mods/cities/tests/world-1.1.1.txt
                                                         cities begun with version 1.1.1 to 1.2.0 stay as they are
                                                         (without basements, which came with 1.3.0, and without
                                                         looking whether a cupboard, fridge or stove stands open)
python -B tmoa-mods/cities/tests/same_world.py check tmoa-mods/cities/tests/world-1.4.0.txt
                                                         the same for cities begun with 1.4.0, for the versions after it
python -B tmoa-mods/cities/tests/basements.py 6          basements meet nothing, and nothing above changes but the way down
python -B tmoa-mods/cities/tests/schematics.py [mods]    reads good, broken and hostile .schem and .nbt files; with a
                                                         folder of mods also the ones inside their jars
python -B tmoa-mods/cities/tests/water.py 40             which cities have a strait, and that begun cities are found
python -B tmoa-mods/cities/tests/rivers.py 10            rivers beyond the city: no water in the air, no road in the water
python -B tmoa-mods/cities/tests/lone.py                 lone places: how many, where, and what players can change
python -B tmoa-mods/cities/tests/real_land.py 15 2       how many beaches, small and large places and airports the real land of Minecraft
                                                         has room for (without terrain mods, no game is started)
python -B tmoa-mods/cities/tests/furniture.py            puts our changes into the furniture of Refurbished and compares
python -B tmoa-mods/cities/tests/play.py prepare         prepares a test copy of the game
python -B tmoa-mods/cities/tests/play.py run first       plays the whole player guide in it (opens a game window);
                                                         then "run second", "run basement", "run worldedit", "run stove", "run water", "run shops", "run deep", "run lone", "run sites" (counts sites for beaches, large places and airports with the terrain mods that are installed), "run old" (files of 1.3.0); add "pack" to use the pack copy
```

`design/basements.py` digs the basements of the mod's own buildings. It reads the finished ground floors and writes into
their descriptions, so it runs last: whoever runs another design script again has to run it afterwards.

Buildings made with WorldEdit are read by `design/Schematic` (the file) and cut by `core/Slicer` (the storeys). The mod
does not use WorldEdit itself: it is optional, and nothing here calls it.

### Rules that keep worlds alive

- The order of random numbers in `core` decides what a seed looks like. After any change there run `same_world.py`.
- The mod id, command names, config keys, data formats and saved data stay compatible.
- A broken design is reported and left out. It must never stop a world from loading.

## More

Part of the modpack The Machinery of Ages. The other two mods: [Outbreak](https://github.com/SapientRight/the-machinery-of-ages-outbreak), [Vulnus](https://github.com/SapientRight/the-machinery-of-ages-vulnus).

## License

All rights reserved, see [LICENSE](LICENSE). Found a bug? Open an issue with your version, the other mods and the log.
