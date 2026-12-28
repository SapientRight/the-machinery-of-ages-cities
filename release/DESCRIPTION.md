# The Machinery of Ages: Cities

**The people are gone. Their cities are not.**

> **Please note:** this mod has quite a few required dependencies. The buildings and their furniture are made from the blocks of other mods, so none of them can be left out. The CurseForge app installs them automatically. If you install by hand, check the "Required mods" list below, including Create, Architectury API and Framework.

Cities fills the Overworld with ruined, modern settlements: quiet hamlets, highway towns, dense cities and, very rarely, a mega city with towers up to about 200 blocks high. Roads and bridges join them. Between them there is still plenty of untouched nature.

Buildings are not empty shells. Homes have kitchens, bathrooms, bedrooms and children's rooms. Offices, schools, police stations and hospitals are divided into real rooms. Beds are unmade, suitcases are half packed, doors are barricaded. Then time did its work: broken glass, collapsed floors, rubble, vines, moss and trees.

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
