package dev.tmoa.cities.design;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Slicer;
import dev.tmoa.cities.core.Template;
import net.minecraft.resources.ResourceLocation;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

/**
 * A building as it is laid out on a building site: its description and every part with the blocks to begin with.
 *
 * @param name  the building the site will be saved as
 * @param json  description to write with the first save, or null when the building keeps the one it has
 * @param sink  layers of the first part that lie under the street
 * @param parts from the ground floor to the roof, then the basement
 */
record Blueprint(String name, JsonObject json, int sink, List<Part> parts) {
    /** Most different storeys of a new building. More would not be seen, as the generator repeats them anyway. */
    static final int MOST_FLOORS = 8;
    /** Most ground floors to choose from. */
    static final int MOST_GROUNDS = 8;

    /** Most storeys below the street. */
    static final int MOST_BASEMENTS = 6;

    /** The storey under the ground floor; the one under that is "basement_2". */
    static final String BASEMENT = "basement";
    /** The second ground floor is "ground_2", the first one is "base". */
    static final String GROUND = "ground_";

    /** @param label name of the part in the files: base, ground_2, ..., floor_1, floor_2, ..., roof, basement, basement_2, ... */
    record Part(String label, ResourceLocation id, Template blocks) {
    }

    /** The building as it is, to be changed. */
    static Blueprint of(Library library, String building, Extra extra) {
        Library.Building b = Changes.known(library, building);
        JsonObject json = library.sources.get("building/" + building).deepCopy();
        boolean more = extend(b, json, building, extra);
        // A choice of the mod is written down with the first change, or the changed ground floor would count as the only one.
        // The same goes for the storeys of a deep basement.
        return of(library, building, building, more || (b.grounds.size() > 1 || b.basements.size() > 1) && library.shipped.get("building/" + building) != null
                && json.equals(library.shipped.get("building/" + building)) ? json : null);
    }

    /** Adds what is asked for to the description, and says whether anything was. */
    private static boolean extend(Library.Building b, JsonObject json, String name, Extra extra) {
        if (extra.basement()) {
            if (b.isProp() || b.sink > 0) {
                throw new DesignException("no_basement_here", b.name);
            }
            if (b.basements.size() >= MOST_BASEMENTS) {
                throw new DesignException("enough_basements", b.name, MOST_BASEMENTS);
            }
            addBasement(json, name);
        }
        if (extra.shop()) {
            if (b.isProp()) {
                throw new DesignException("no_shop_here", b.name);
            }
            if (b.grounds.size() >= MOST_GROUNDS) {
                throw new DesignException("enough_shops", b.name, MOST_GROUNDS);
            }
            addGround(json, name);
        }
        return extra.basement() || extra.shop();
    }

    /** One more ground floor. Whoever adds it wants to see it in cities of every age. */
    static void addGround(JsonObject json, String name) {
        JsonObject parts = json.getAsJsonObject("parts");
        JsonArray list = parts.has("ground_floors") ? parts.getAsJsonArray("ground_floors") : new JsonArray();
        list.add(CitiesMod.ID + ":" + name + "/" + GROUND + (list.size() + 2));
        parts.add("ground_floors", list);
        json.remove("ground_floors_since");
    }

    /** One more storey below, under those that are there. */
    static void addBasement(JsonObject json, String name) {
        List<String> ids = Library.Building.cellars(json.getAsJsonObject("parts"));
        ids.add(CitiesMod.ID + ":" + name + "/" + basement(ids.size() + 1));
        setBasements(json.getAsJsonObject("parts"), ids);
        json.addProperty("basement_chance", 1);
    }

    /** A single storey is written as a plain name, the way it was before there could be several. */
    static void setBasements(JsonObject parts, List<String> ids) {
        parts.remove(BASEMENT);
        if (ids.size() == 1) {
            parts.addProperty(BASEMENT, ids.get(0));
        } else if (!ids.isEmpty()) {
            JsonArray list = new JsonArray();
            ids.forEach(list::add);
            parts.add(BASEMENT, list);
        }
    }

    /** Name of a storey below by its number from 1 on, counted downwards. */
    static String basement(int number) {
        return number == 1 ? BASEMENT : BASEMENT + "_" + number;
    }

    static boolean isBasement(String label) {
        return label.equals(BASEMENT) || label.startsWith(BASEMENT + "_");
    }

    /** The number of a storey below. */
    static int depth(String label) {
        return label.equals(BASEMENT) ? 1 : Integer.parseInt(label.substring(BASEMENT.length() + 1));
    }

    /** A new building that starts as a copy of another one. */
    static Blueprint copy(Library library, String from, String name, Extra extra) {
        free(library, name);
        Changes.known(library, from);
        JsonObject json = library.sources.get("building/" + from).deepCopy();
        json.addProperty("weight", 0);
        // The copy is new, whatever the age of the original.
        List.of("since", "until", "ground_floors_since").forEach(json::remove);
        Library.Building b = library.designs.get(from);
        json.add("parts", describe(name, b.grounds.size(), b.floors.size(), b.roof != null, b.basements.size()));
        extend(b, json, name, extra);
        return of(library, from, name, json);
    }

    private static Blueprint of(Library library, String from, String name, JsonObject json) {
        Library.Building b = Changes.known(library, from);
        List<Part> parts = new ArrayList<>();
        (json == null ? parts(library, from) : ids(json)).forEach((label, id) -> parts.add(new Part(label, id, switch (label) {
            case "base" -> b.base;
            case "roof" -> b.roof;
            default -> isBasement(label) ? below(b, depth(label)) : label.startsWith(GROUND) ? ground(b, Integer.parseInt(label.substring(GROUND.length())))
                    : b.floors.get(Integer.parseInt(label.substring(6)) - 1);
        })));
        return new Blueprint(name, json, b.sink, parts);
    }

    /** A storey below by its number from 1 on; a new one begins with a ladder up. */
    private static Template below(Library.Building b, int number) {
        List<Template> above = number == 1 ? b.grounds : List.of(b.basements.get(number - 2));
        return number <= b.basements.size() ? withFloor(b.basements.get(number - 1), above.get(0))
                : cellar(number == 1 ? above : List.of(dugIn(above.get(0))));
    }

    /** Where a basement leaves the world alone there is soil, so no ladder can come up there. */
    private static Template dugIn(Template basement) {
        Template t = new Template(basement.w, basement.h, basement.d);
        for (int i = 0; i < t.w * t.h * t.d; i++) {
            int x = i % t.w, y = i / (t.w * t.d), z = i / t.w % t.d;
            Mat m = basement.get(x, y, z);
            t.set(x, y, z, m == null ? Mat.of("minecraft:dirt") : m);
        }
        return t;
    }

    /** A ground floor by its number from 1 on; a new one begins as a copy of the first. */
    private static Template ground(Library.Building b, int number) {
        return number <= b.grounds.size() ? b.grounds.get(number - 1) : b.base;
    }

    /** An empty lot: every part is a slab with air above it. */
    static Blueprint empty(Library library, String name, int width, int depth, int floors, int height, Extra extra) {
        free(library, name);
        JsonObject json = description(name, floors, true, extra.basement());
        if (extra.shop()) {
            addGround(json, name);
        }
        List<Part> parts = new ArrayList<>();
        ids(json).forEach((label, id) -> {
            if (label.equals(BASEMENT)) {
                parts.add(new Part(label, id, cellar(List.of(parts.get(0).blocks))));
                return;
            }
            Template t = new Template(width, height, depth);
            for (int cell = 0; cell < width * height * depth; cell++) {
                t.set(cell % width, cell / (width * depth), cell / width % depth,
                        cell < width * depth ? Mat.of("minecraft:smooth_stone") : Mat.AIR);
            }
            parts.add(new Part(label, id, t));
        });
        return new Blueprint(name, json, 0, parts);
    }

    /** Layers of a new basement: floor, three for the rooms, ceiling, and the floor of the storey above. */
    private static final int CELLAR = 6;

    /** One closed room to begin with, with a ladder and a trapdoor that lead up into the building. */
    private static Template cellar(List<Template> grounds) {
        Template base = grounds.get(0);
        Template t = new Template(base.w, CELLAR, base.d);
        Mat wall = Mat.of("minecraft:stone_bricks");
        for (int z = 0; z < t.d; z++) {
            for (int x = 0; x < t.w; x++) {
                boolean edge = x == 0 || z == 0 || x == t.w - 1 || z == t.d - 1;
                for (int y = 0; y < CELLAR - 1; y++) {
                    t.set(x, y, z, edge || y == 0 || y == CELLAR - 2 ? wall : Mat.AIR);
                }
            }
        }
        int[] way = hatch(grounds);
        for (int y = 1; y < CELLAR - 1; y++) {
            t.set(way[0], y, way[1] - 1, wall);
            t.set(way[0], y, way[1], Mat.of("minecraft:ladder[facing=south,waterlogged=false]"));
        }
        t.set(way[0], CELLAR - 1, way[1],
                Mat.of("minecraft:spruce_trapdoor[facing=south,half=top,open=true,powered=false,waterlogged=false]"));
        return withFloor(t, base);
    }

    /** A place for the hatch that is free in every ground floor: under a ceiling, and with as few free neighbours as possible. */
    private static int[] hatch(List<Template> grounds) {
        Template base = grounds.get(0);
        int[] best = {1, 1};
        int least = 9;
        for (int z = 1; z < base.d - 1; z++) {
            for (int x = 1; x < base.w - 1; x++) {
                boolean covered = false;
                for (int y = 3; y < base.h; y++) {
                    covered |= !empty(base.get(x, y, z));
                }
                int beside = 0;
                for (int[] step : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    beside += open(base, x + step[0], z + step[1]) ? 1 : 0;
                }
                int wx = x, wz = z;
                if (covered && beside > 0 && beside < least && grounds.stream().allMatch(t -> open(t, wx, wz))) {
                    best = new int[] {x, z};
                    least = beside;
                }
            }
        }
        return best;
    }

    private static boolean empty(Mat m) {
        return m == null || m.isAir();
    }

    private static boolean open(Template base, int x, int z) {
        return !empty(base.get(x, 0, z)) && base.h > 2 && empty(base.get(x, 1, z)) && empty(base.get(x, 2, z));
    }

    /** The basement with the floor of the storey above on it, so that everybody sees where the way up may come out. */
    private static Template withFloor(Template basement, Template base) {
        Template t = new Template(basement.w, basement.h, basement.d);
        for (int y = 0; y < t.h; y++) {
            for (int z = 0; z < t.d; z++) {
                for (int x = 0; x < t.w; x++) {
                    Mat own = basement.get(x, y, z);
                    t.set(x, y, z, own == null && y == t.h - 1 ? base.get(x, 0, z) : own);
                }
            }
        }
        t.data.putAll(basement.data);
        return t;
    }

    /** A building from a file, taken apart. It keeps the number of storeys it had. */
    static Blueprint cut(String name, Slicer.Result result) {
        Map<String, Template> cut = new LinkedHashMap<>();
        result.pieces().forEach(p -> cut.put(p.label(), p.blocks()));
        JsonObject json = description(name, (int) cut.keySet().stream().filter(l -> l.startsWith("floor_")).count(),
                cut.containsKey("roof"), cut.containsKey(BASEMENT));
        if (result.storeys() > 0) {
            json.addProperty("min_floors", result.storeys());
            json.addProperty("max_floors", result.storeys());
        }
        List<Part> parts = new ArrayList<>();
        ids(json).forEach((label, id) -> parts.add(new Part(label, id,
                label.equals(BASEMENT) ? withFloor(cut.get(label), cut.get("base")) : cut.get(label))));
        return new Blueprint(name, json, 0, parts);
    }

    static void free(Library library, String name) {
        if (library.sources.containsKey("building/" + name)) {
            throw new DesignException("name_in_use", name);
        }
    }

    /** A building that stands nowhere until a player gives it a place. */
    static JsonObject description(String name, int floors, boolean roof, boolean basement) {
        JsonObject json = new JsonObject();
        json.add("parts", describe(name, 1, floors, roof, 0));
        json.addProperty("category", "residential");
        for (String key : new String[] {"tiers", "styles", "zones"}) {
            JsonArray all = new JsonArray();
            all.add("*");
            json.add(key, all);
        }
        json.addProperty("weight", 0);
        if (floors > 0) {
            json.addProperty("min_floors", floors);
            json.addProperty("max_floors", floors);
        }
        if (basement) {
            addBasement(json, name);
        }
        return json;
    }

    private static JsonObject describe(String name, int grounds, int floors, boolean roof, int basements) {
        String stem = CitiesMod.ID + ":" + name + "/";
        JsonObject parts = new JsonObject();
        parts.addProperty("base", stem + "base");
        if (grounds > 1) {
            JsonArray list = new JsonArray();
            for (int i = 2; i <= grounds; i++) {
                list.add(stem + GROUND + i);
            }
            parts.add("ground_floors", list);
        }
        if (floors > 0) {
            JsonArray list = new JsonArray();
            for (int i = 1; i <= floors; i++) {
                list.add(stem + "floor_" + i);
            }
            parts.add("floors", list);
        }
        if (roof) {
            parts.addProperty("roof", stem + "roof");
        }
        setBasements(parts, IntStream.rangeClosed(1, basements).mapToObj(i -> stem + basement(i)).toList());
        return parts;
    }

    /** Structure files of a building by the names of its parts, from the ground floor to the roof, then downwards. */
    static Map<String, ResourceLocation> parts(Library library, String building) {
        JsonObject json = library.sources.get("building/" + building);
        return json == null || !json.has("parts") ? Map.of() : ids(json);
    }

    private static Map<String, ResourceLocation> ids(JsonObject json) {
        JsonObject parts = json.getAsJsonObject("parts");
        Map<String, ResourceLocation> ids = new LinkedHashMap<>();
        ids.put("base", ResourceLocation.parse(parts.get("base").getAsString()));
        if (parts.has("ground_floors")) {
            for (JsonElement e : parts.getAsJsonArray("ground_floors")) {
                ids.put(GROUND + (ids.size() + 1), ResourceLocation.parse(e.getAsString()));
            }
        }
        int grounds = ids.size();
        if (parts.has("floors")) {
            for (JsonElement e : parts.getAsJsonArray("floors")) {
                ids.put("floor_" + (ids.size() - grounds + 1), ResourceLocation.parse(e.getAsString()));
            }
        }
        if (parts.has("roof")) {
            ids.put("roof", ResourceLocation.parse(parts.get("roof").getAsString()));
        }
        int number = 1;
        for (String id : Library.Building.cellars(parts)) {
            ids.put(basement(number++), ResourceLocation.parse(id));
        }
        return ids;
    }
}
