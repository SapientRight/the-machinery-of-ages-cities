# Your own buildings and cities

You need no other program and no file. Everything is done in the game, by operators (in single player: a world with
cheats). Type `/cities` to open the screen; every button there has a command as well, shown below.

**Only new land changes.** Places that were generated before stay as they are. A city that was only partly generated
can show a seam between old and new buildings. This is about your own changes: when the mod itself is updated, places you had
already begun to discover go on with the buildings of the older version, and a world keeps the distance between its settlements.

Only about one mega city in three has a strait with its large bridge. `/cities tp mega waterside` takes you to one,
`/cities tp mega dry` to one without. Mega cities you had already begun to discover before version 1.3.0 keep their strait.

Beyond the edge of a city its strait or canal goes on as a river, which bends, narrows and ends. Around cities you had already
begun to discover the water still ends at the edge, so that no river is cut off by old land.

## Your first building in five steps

1. **Lay out a lot.** Stand on flat, free land and press *New building*, or type

   ```
   /cities new my_house 14 12 1
   ```

   That is a name, the width, the depth and the number of middle floors. A site appears south of you:

   ![An empty building site](pictures/site.jpg)

   From left to right: ground floor, floor 1, roof. The green line is the front, towards the street.

2. **Build** inside the yellow frames, between the glass posts. Everything between the posts is saved; frame, posts and
   labels are not. The floor of the ground floor lies level with the street, so doors stand one block above the platform.
   Build it whole and lived in: the generator adds ruin, plants and loot by itself.

   ![The same site with a simple house](pictures/built.jpg)
3. **Save:** `/cities save`. This saves the site nearest to you with all its parts.
4. **Give it a place:** choose the old building on the screen and press *Swap*, or type

   ```
   /cities swap my_house for town_house_savanna
   ```

   Yours takes over the city types, districts, frequency and loot of the old one, which no longer appears.
5. **Go and see it:** `/cities go my_house` takes you to the nearest one on new land.

![The house as it was found in a city](pictures/in_city.jpg)

Clear the site with `/cities site remove`. The land comes back as it was.

## The parts of a building

| Part | What happens with it |
|---|---|
| ground floor | stands once, at the bottom |
| floor 1, floor 2 ... | repeated in turn. How often is up to you: `/cities building my_house floors 2 8`. Buildings near the centre are taller |
| roof | stands once, on top |
| basement | lies below the ground floor, if you want one |

- All parts have the same width and depth, and all middle floors the same height. The site takes care of that.
- Choose the number of different middle floors when you lay out the lot. 0 is fine for a low building.
- A chest or barrel marks a place for loot. The generator decides which of them stay and what is in them. To choose the kind,
  see *Another shop on the ground floor*.
- Buildings up to about 14 x 20 blocks find a place in every sort of city. Larger ones need larger lots; the mod tells
  you when one does not fit.
- A structure void leaves the land at that spot alone.

## Another shop on the ground floor

A building can have several ground floors, for example a cafe, a barber and a gym below the same flats. Every copy in a city
gets one of them. Choose *Add a part* on the screen, or put the word `shop` at the end:

```
/cities edit my_house shop
```

1. The building is laid out with one more ground floor, a copy of the first one. Turn it into another shop. Stairs and the
   way down to a basement must stay where they are, because all the rest of the building is shared.
2. Look at a chest and type `/cities loot gym` to choose what it will hold. The Tab key shows all kinds, among them
   `cafe`, `clothing`, `gym`, `retail`, `medical` and `police`. Naming the chest `loot: gym` on an anvil does the same.
   A chest without such a name holds what the building holds.
3. `/cities save`.

`/cities new my_house 14 12 1 shop` begins with two ground floors at once, and `basement shop` with both. Up to eight are possible.
Several flats of the mod have such a choice as well; `/cities edit` lays all of them out. To have fewer again, choose
*Settings* on the screen or type `/cities building my_house shops 1`: the first ones stay, and the files of the others
go to the folder `deleted`.

## A basement

Choose *With a basement* in the form, or put the word `basement` at the end:

```
/cities new my_house 14 12 1 basement
/cities edit my_house basement
```

The second line gives a basement to a building that was made without one. The site then has one more part, laid out above the ground
like the others: a closed room with a ladder to begin with.

- Its top layer shows the floor of the storey above. Break a hole into it where your stairs or ladder come up. Only the
  hole, ladders, stairs and trapdoors of this layer are saved; the floor itself belongs to the ground floor.
- Leave two blocks free above the hole on the ground floor. When you save, the mod tells you if there is no way up or if
  something stands on it.
- Keep floor, walls and ceiling closed. In a city there may be sand, a cave or water behind them.
- Chests below do not make a building richer: about as many are taken away above.
- **More storeys below:** ask for a basement again, with *Add a part* or `/cities edit my_house basement`. Each time one more
  storey is laid out, which lies under the others; up to six are possible. Its top layer is the floor of the storey above it, so
  the way down is opened there, and two blocks above the hole stay free in that storey. Stairs or a ramp per storey are enough.
- **Fewer storeys:** *Settings* or `/cities building my_house basements 1` keeps only so many, counted from the street. 0 takes the
  basement away. The parts that go are kept in the folder `deleted`.
- A basement of an imported WorldEdit file always becomes one part, however deep it is.
- An iron door needs a button on both sides, or somebody gets locked in.
- Ordinary chests below are taken from the storeys above, so a basement adds no loot. A chest you gave a kind with `/cities loot` always
  stands below, whatever is above it.
- Your building always has its basement, unless it has collapsed. Of the mod's own buildings only some do, more of them
  in large cities.

## The screen

![The screen: city types on the left, their buildings on the right](pictures/screen.jpg)

Choose a city type on the left, or all of them, and a building on the right. The buttons then work on these two; hold the
mouse over one to read what it does. What you made yourself is green and at the top. The answer appears at the bottom,
with *[Undo]* where that is possible.

The grey words say what a building is, its width x depth, and how many middle floors it can have. Point at a row or
choose it to read the same in a sentence. Sizes and kinds are shown in your language; commands and the settings of a
city take the English words of the table under *Your own city*.

## Buildings from WorldEdit

WorldEdit is not needed, but it works together with the mod in two ways.

**A finished building.** Select it and save it with WorldEdit, then import it:

```
//copy
//schem save my_tower
/cities import worldedit/my_tower.schem as my_tower
/cities save my_tower
```

The import opens a building site, just like `/cities new`, so you can look at the building and correct it before you save.
The mod finds out by itself where storeys begin and which side has the entrance, and tells you what it did:

> Cut into: ground floor 1-5, floor 1 6-10, roof 26-28 (of 28 layers, the lowest is 1). Front: east side.

If that is wrong, press *[Turn]*, *[Cut elsewhere]* or *[One piece]* below the message, or type it. Doing it again replaces
the site as long as you have not built on it.

| Word at the end | Meaning |
|---|---|
| `front east` | this side of the file is the entrance and is turned towards the street |
| `cut 6,11,16` | storeys begin at these layers, counted from the lowest, 1. The last one is the roof. Middle floors need one height |
| `cut whole` | no storeys, everything stays one part |
| `ground 6` | the floor of the ground floor is layer 6. Rooms below it become the basement, soil is left out |

- **Files that work:** `.schem` (Sponge format, versions 2 and 3, what WorldEdit has saved for years) and `.nbt` (structure
  blocks, schematics of Create). An old `.schematic` has to be loaded and saved again with a current WorldEdit.
- **Where they are looked for:** `config/tmoa_cities/import`, WorldEdit's own folder `config/worldedit/schematics` (shown as
  `worldedit/...`) and Create's folder `schematics` (shown as `create/...`), with their subfolders.
- **Size:** at most 46 x 46 blocks. Empty space around the building does not count. Terrain does, so copy the building only.
- Entities, what is in chests, command blocks, structure blocks and portals are not taken over. Signs keep their words, but
  nothing happens when they are clicked. Chests become places for loot, as always.
- Blocks of mods you do not have are named. You can go on without them; there will be holes.

**On a building site.** `//set`, `//replace`, `//paste` and the rest can be used inside the frames like building by hand,
and `/cities save` saves what is there. `//undo` works too. Two things to know: paste between the posts, because what
stands outside is not saved, and do not use `//undo` after `/cities site remove`, or WorldEdit puts its old blocks into the
land that has just come back.

## Changing what is there

| You want | Command |
|---|---|
| Change a building of the mod | `/cities edit <building>`, build, `/cities save` |
| Give it another shop, a basement or one more storey below | `/cities edit <building> shop`, `/cities edit <building> basement` |
| Begin with a copy of it | `/cities edit <building> as <new name>` |
| Yours instead of another one | `/cities swap <mine> for <old>` |
| Yours next to another one | `/cities add <mine> like <old>` |
| Never see a building again | `/cities remove <building>` |
| Any of this in one city type only | add `in <city>` at the end |
| Take it back | `/cities restore <building>` |
| See all changes | `/cities changes` |

Cities always keep their public services. When a removal would leave a city without, say, a school, the mod keeps the
building and tells you. A swap is always possible, because the new building takes over the work of the old one.

## A building that stands alone

Cabins, trailers, farms, watchtowers and a bunker or two stand in the wild between the settlements. Yours can do the same:

```
/cities alone my_house rare forest
```

or choose it on the screen and press *Stand alone*.

- **How often:** `common`, `normal`, `rare`, `very_rare`, or `never` to take it away again. This works for the lone buildings of
  the mod as well.
- **Where:** `any`, or one or more of `forest`, `open`, `temperate`, `taiga`, `snow`, `savanna`, `jungle`, `swamp`, `desert`,
  `badlands`, `mountain` with commas. `forest,taiga` means the woods of the taiga.
- **Beside a road:** `/cities alone my_house normal road` puts it at a country road, like the service area of the mod. Its front
  (the street side) looks at the road, and asphalt leads from the plot to it: one way in the middle, or two near the corners when
  the building is 24 blocks wide or more. `road,desert` means roads in the desert.
- **At the sea:** `/cities alone my_bar common shore` puts it on a natural sandy beach with its front towards the water, never on
  another shore or at a river. Leave the ground around it free and the sand of the beach shows there. Beaches are narrow: a building up to
  18 blocks deep finds many more of them than a deeper one. The beaches of the mod are `beach_bar`, `beach_lifeguard` and `beach_huts`.
- **Laboratory, prison, private hospital and university** are large places of several buildings, far from every city and road. There is
  one of them in about 6 by 6 kilometres (setting `largePlaces`). `/cities tp prison` finds the nearest. Your buildings can take the
  place of theirs: `/cities swap my_ward for prison_block`. A large place of your own with roads and walls is a file; see
  *Lone place* in [FORMAT.md](FORMAT.md).
- **The airport** is the rarest: one in about 16 by 16 kilometres (setting `airports`), with a runway, a terminal, a tower and hangars.
  `/cities tp airport` finds it. Swap its buildings like all others. The airport as a whole, or one of your own, is a file:
  `cities/place/airport.json` in the mod shows how.
- It counts for land nobody has seen yet. `/cities tp my_house` brings you to the nearest one; `/cities locate` and `/cities tp`
  also know the names of the places, for example `lone_prepper` or `highway_service_area`.
- `/cities swap`, `add` and `remove` work with the lone buildings of the mod too: `/cities swap my_house for lone_cabin`.
- A building can stand in cities and alone at the same time.
- Away from roads no street leads there. A yard, a fence or a path belongs into the building itself; empty cells of the ground floor layer keep the
  grass of the land.

## See it at once

`/cities try my_house` puts it up next to you the way time will leave it: ruined, overgrown and looted. Every call gives
another look.

![A trial](pictures/try.jpg)

When a building site is in the way, it stands behind that. `/cities try my_house large_neon` shows it in the look of one city type. `/cities site remove` clears it away.

## Your own city

```
/cities city new my_town from town_savanna
/cities city set my_town climate any
/cities swap my_house for town_shop_savanna in my_town
/cities city go my_town
```

A new city begins as a copy with all buildings of the original. What you change in it does not touch the original.
There is no limit to the number of cities.

| Setting | Value |
|---|---|
| `size` | `village`, `town`, `small`, `medium`, `large`, `mega`, or several with commas |
| `climate` | `temperate`, `taiga`, `snow`, `savanna`, `desert`, `badlands`, `jungle`, `swamp`, or `any` |
| `frequency` | compared with the other city types of that size and climate; 10 is usual |
| `street_width`, `avenue_width`, `pavement_width` | blocks |
| `road`, `pavement`, `curb`, `yard` | one or more full blocks with commas, for example `minecraft:bricks,minecraft:granite` |
| `parks`, `parking`, `squares`, `empty_lots` | share of the blocks between the streets, in percent |
| `cars`, `trees`, `lamps` | how many, in percent |

## After an update of the mod

Your buildings, swaps and cities go on as they are; nothing has to be converted. A building of the mod whose ground floor you
have changed keeps yours as the only one, even if the mod has added other shops to it.

## Sharing

Everything you make lies in the folder `config/tmoa_cities/my_designs` of the game or server. It counts for every world.

- **Give it away:** copy or zip that folder.
- **Use what somebody else made:** put their folder or zip into `config/tmoa_cities`, next to `my_designs`. It must hold a
  folder `data` directly. Then type `/cities reload`, or open the world again.
- **Bring in a single file** (`.schem` or `.nbt`): put it into `config/tmoa_cities/import` and type `/cities import`. See
  *Buildings from WorldEdit*.

On a server only the server needs the designs.

## When something is wrong

`/cities problems` lists every design that cannot be used, why, and what to do. Such a design is left out; the world and
all other buildings go on.

| Message | What to do |
|---|---|
| ... sticks out of the plot | The place file has several buildings. See *Lone place* in [FORMAT.md](FORMAT.md) |
| the block ... is missing | Install the mod it names, or replace the block |
| ... is too large for the lots of ... | Make it smaller, or swap it for a larger building |
| All parts need the same width and depth | The parts were not made on one site. Use `/cities edit` and `/cities save` |
| All ground floors of a building need the same height | Lay them out together with `/cities edit` and save |
| No loot is called ... | Look at that chest and use `/cities loot` with one of the words shown |
| The building is ... wide and ... deep | Too much was selected, often the ground around it. Copy the building only |
| this holds no folder "data" | Open the folder or zip: there is probably one folder too many around it |

## Settings

*Mods > The Machinery of Ages: Cities > Config*, or the file `config/tmoa_cities-common.toml`: distance between
settlements (also a separate one for new worlds), distance from the start, how often each size appears, city types that never appear, roads, hills, ruin,
overgrowth, cars, street objects, basements, lone places, the squares of large places and airports, zombies, spawners and loot. With `allowDesigning` off, a server allows only the
commands that look and travel.

## All commands

`/cities help` lists them in the game. Permission level 2 is needed.
