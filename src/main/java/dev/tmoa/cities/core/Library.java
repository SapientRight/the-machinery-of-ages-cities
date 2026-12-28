package dev.tmoa.cities.core;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Function;
import java.util.function.Predicate;

import static dev.tmoa.cities.core.DesignException.check;
import static dev.tmoa.cities.core.Json.full;
import static dev.tmoa.cities.core.Json.integer;
import static dev.tmoa.cities.core.Json.ints;
import static dev.tmoa.cities.core.Json.mats;
import static dev.tmoa.cities.core.Json.number;
import static dev.tmoa.cities.core.Json.strings;
import static dev.tmoa.cities.core.Json.text;
import static dev.tmoa.cities.core.Json.version;

/** Everything that data packs decide: tiers, styles, buildings and block ageing. Replaced as a whole on reload. */
public final class Library {
    public final List<Tier> tiers = new ArrayList<>();
    public final TreeMap<String, Style> styles = new TreeMap<>();
    /** What the generator picks from. A building that also stands in for others is listed once more for each of them. */
    public final TreeMap<String, Building> buildings = new TreeMap<>();
    /** Every readable building by its own name, those without a place in any city included. */
    public final TreeMap<String, Building> designs = new TreeMap<>();
    /** Lone places by name. */
    public final TreeMap<String, Place> places = new TreeMap<>();
    /** What stands at a lone place instead of the building it names, or next to it; only what players changed. */
    final Map<String, List<Building>> standing = new HashMap<>();
    public final Map<String, Mat[]> ageing = new HashMap<>();
    /** Swaps, additions and removals in the order they were made. */
    public final List<Change> changes = new ArrayList<>();
    public final List<Problem> problems = new ArrayList<>();
    /** The files as they were read, by "kind/name", to make copies from. */
    public final Map<String, JsonObject> sources = new HashMap<>();
    /** The same files without those of the design folder, to know what a restored building goes back to. */
    public final Map<String, JsonObject> shipped = new HashMap<>();
    /** Which pack of the design folder a "kind/name" comes from. */
    public final Map<String, String> origins = new HashMap<>();

    /** A settlement size, from village to mega city. */
    public static final class Tier {
        public String name;
        public int rank, radius, weight, roadWidth, threat;
        public float abandoned, ruin, spawners, loot, emptyContainers, slope;
        /** Share of the buildings with a basement design that really have it. */
        public float basements;
        /** How worn basements are, compared with the storeys above: 1 for the same, 0 for like new. */
        public float basementWear;
        /** Services every settlement of this size has, for example a school. A role may be listed twice. */
        public final List<Service> services = new ArrayList<>();
        /** Lowest and highest development a settlement of this size can draw. */
        public float poorest, richest;

        static Tier read(String name, JsonObject j) {
            Tier t = new Tier();
            t.name = name;
            t.rank = j.get("rank").getAsInt();
            t.radius = j.get("radius").getAsInt();
            t.weight = j.get("weight").getAsInt();
            t.roadWidth = integer(j, "road_width", 7);
            t.threat = integer(j, "threat", 0);
            t.abandoned = number(j, "abandoned", 1);
            t.ruin = number(j, "ruin", 0.85F);
            t.spawners = number(j, "spawners", 0);
            t.loot = number(j, "loot", 0.3F);
            t.emptyContainers = number(j, "empty_containers", 0.25F);
            t.slope = number(j, "max_unevenness", 16);
            t.basements = number(j, "basements", 0.4F);
            t.basementWear = number(j, "basement_wear", 0.3F);
            check(t.basementWear >= 0 && t.basementWear <= 1, "bad_number", "basement_wear", 0, 1);
            t.poorest = number(j, "poorest", 0);
            t.richest = number(j, "richest", 1);
            int largest = Planner.CELL / 2 - Settlement.LOT_REACH - Settlement.BLEND;
            check(t.radius >= 16 && t.radius <= largest, "bad_number", "radius", 16, largest);
            check(t.weight >= 0, "bad_number", "weight", 0, 1000);
            check(t.roadWidth >= 3, "bad_number", "road_width", 3, 40);
            if (j.has("services")) {
                j.getAsJsonArray("services").forEach(e -> t.services.add(Service.read(e)));
            }
            return t;
        }

        /** Whether every new settlement of this size has a building with this role. */
        public boolean needs(String role) {
            return services.stream().anyMatch(s -> s.role.equals(role) && s.existed(Settlement.NEW));
        }
    }

    /**
     * A public service. Settlements that players began to discover with an older version of the mod keep the list of that
     * version, or half of such a city would be another one.
     */
    public record Service(String role, int since, int until) {
        static Service read(JsonElement e) {
            if (e.isJsonPrimitive()) {
                return new Service(e.getAsString(), 0, Integer.MAX_VALUE);
            }
            JsonObject j = e.getAsJsonObject();
            return new Service(j.get("role").getAsString(), version(j, "since", 0), version(j, "until", Integer.MAX_VALUE));
        }

        boolean existed(int version) {
            return since <= version && version < until;
        }
    }

    /** The street pattern and palette of one city type. */
    public static final class Style {
        public String name;
        public Set<String> tiers, climates;
        public int weight, street, avenue, avenueEvery, sidewalk, chamfer, gap, setback;
        public int[] blocks;
        public float parks, parking, plazas, landmarks, empty, cars, trees, lamps;
        public int[][] cores;
        public int waterWidth, waterAfter;
        public boolean waterRepeats;
        /** Share of the settlements of this type that have their water. The others have ordinary blocks in its place. */
        public float waterChance;
        /** How far the water goes on into the land as a river, in blocks; 0 ends it at the edge of the city. */
        public int riverLength;
        public Mat[] road, walk, curb, yard, quay;
        public Mat line, lamp, lampPost;
        public String tree;
        /** The city type this one was copied from, or null. A copy has the buildings of its original. */
        public String copyOf;
        /** This name and those of all originals; a building made for one of them stands here too. */
        final Set<String> family = new LinkedHashSet<>();
        /** Sizes of the first original. */
        private Set<String> homeTiers;

        /** Also used to check settings before they are stored. */
        public static Style read(String name, JsonObject j) {
            Style s = new Style();
            s.name = name;
            s.copyOf = text(j, "copy_of", null);
            s.family.add(name);
            s.tiers = strings(j, "tiers");
            s.homeTiers = s.tiers;
            s.climates = strings(j, "climates");
            s.weight = integer(j, "weight", 10);
            s.street = integer(j, "street", 9);
            s.avenue = integer(j, "avenue", 13);
            s.avenueEvery = integer(j, "avenue_every", 3);
            s.sidewalk = integer(j, "sidewalk", 2);
            s.chamfer = integer(j, "chamfer", 0);
            s.gap = integer(j, "gap", 0);
            s.setback = integer(j, "setback", 0);
            s.blocks = j.has("blocks") ? ints(j.getAsJsonArray("blocks")) : new int[] {48};
            s.parks = number(j, "parks", 0.06F);
            s.parking = number(j, "parking", 0.05F);
            s.plazas = number(j, "plazas", 0.03F);
            s.landmarks = number(j, "landmarks", 0.15F);
            s.empty = number(j, "empty", 0);
            s.cars = number(j, "cars", 0.3F);
            s.trees = number(j, "trees", 0.3F);
            s.lamps = number(j, "lamps", 0.6F);
            s.waterWidth = integer(j, "water_width", 0);
            s.waterAfter = integer(j, "water_after", 1);
            s.waterRepeats = j.has("water_repeats") && j.get("water_repeats").getAsBoolean();
            s.waterChance = number(j, "water_chance", 1);
            s.riverLength = integer(j, "river_length", s.waterWidth == 0 ? 0 : Math.min(420, 40 + 4 * s.waterWidth));
            s.cores = new int[][] {{0, 0}};
            if (j.has("cores")) {
                JsonArray a = j.getAsJsonArray("cores");
                s.cores = new int[a.size()][];
                for (int i = 0; i < a.size(); i++) {
                    s.cores[i] = ints(a.get(i).getAsJsonArray());
                }
            }
            s.road = mats(j, "road", "minecraft:gray_concrete");
            s.walk = mats(j, "walk", "minecraft:smooth_stone");
            s.curb = mats(j, "curb", "minecraft:stone");
            s.yard = mats(j, "yard", "minecraft:grass_block");
            s.quay = mats(j, "quay", "minecraft:stone_bricks");
            s.line = Mat.of(text(j, "line", "minecraft:white_concrete"));
            s.lamp = Mat.of(text(j, "lamp", "minecraft:redstone_lamp"));
            s.lampPost = Mat.of(text(j, "lamp_post", "minecraft:iron_bars"));
            s.tree = text(j, "tree", "oak");
            s.check();
            return s;
        }

        private void check() {
            DesignException.check(blocks.length > 0 && Arrays.stream(blocks).allMatch(b -> b >= 8), "bad_number", "blocks", 8, 200);
            DesignException.check(street >= 3, "bad_number", "street", 3, 40);
            DesignException.check(avenue >= 3 && avenueEvery >= 1, "bad_number", "avenue", 3, 40);
            DesignException.check(sidewalk >= 0 && sidewalk * 2 < street, "sidewalk_too_wide", sidewalk, street);
            DesignException.check(weight >= 0 && gap >= 0 && setback >= 0, "bad_number", "weight, gap, setback", 0, 1000);
            DesignException.check(waterWidth >= 0 && waterAfter >= 0, "bad_number", "water_width, water_after", 0, 1000);
            DesignException.check(riverLength >= 0 && riverLength <= River.LONGEST, "bad_number", "river_length", 0, River.LONGEST);
            DesignException.check(waterChance >= 0 && waterChance <= 1, "bad_number", "water_chance", 0, 1);
            DesignException.check(Arrays.stream(cores).allMatch(c -> c.length == 2), "bad_cores");
        }

        public int largestBlock() {
            return Arrays.stream(blocks).max().orElse(0);
        }
    }

    /** A replaceable building: a base, repeated floors and a roof, plus where it may stand. */
    /** Buildings asked for again and again by every settlement of the same kind, in the order of the library. */
    private final Map<String, List<Building>> pools = new java.util.concurrent.ConcurrentHashMap<>();

    /** What the key stands for must not change, so it names everything the test looks at. */
    List<Building> pool(String key, Predicate<Building> test) {
        List<Building> known = pools.get(key);
        return known != null ? known : pools.computeIfAbsent(key, k -> buildings.values().stream().filter(test).toList());
    }

    public static final class Building {
        public String name, category, role;
        /** Which chest loot it holds; the category when not given. */
        public String loot;
        public Set<String> tiers, styles, zones;
        public int weight, minFloors, maxFloors, sink, max;
        public int w, d, floorHeight, baseHeight, roofHeight;
        public Template base, roof;
        /** What the ground floor may be, {@link #base} first. The others hold another shop, for example. */
        public final List<Template> grounds = new ArrayList<>();
        /** Settlements begun with a version from {@code since} on and before {@code until} have this building. */
        private int since, until;
        /** Settlements begun before this version only have the first ground floor. */
        private int groundsSince;
        /**
         * Storeys under the ground floor, the upper one first. The uppermost layer of each lies at the height of the lowest
         * layer of the storey above it and only holds what differs from that: the opening over the stairs.
         */
        public final List<Template> basements = new ArrayList<>();
        /** All of them in one piece, or null when there are none. */
        public Template basement;
        /** How often a copy of this building has its basement; below 0 the settlement size decides. */
        public float basementChance;
        public final List<Template> floors = new ArrayList<>();
        public final List<Map<String, String>> variants = new ArrayList<>();
        public Mat[] rubble;
        /** Only settlements at least this prosperous have one. */
        public float development;
        /** Ruin limit, 1 for normal buildings, 0 for things that must stay whole. */
        public float ruin;
        /** For which building it stands in, or null when it stands for itself. */
        public String standsFor;
        /** The city types it goes to; swaps and removals narrow this down. */
        Predicate<Style> where = style -> allows(styles, "*") || style.family.stream().anyMatch(styles::contains);

        static Building read(String name, JsonObject j, Function<String, Template> load) {
            Building b = new Building();
            b.name = name;
            b.category = text(j, "category", "residential");
            b.loot = text(j, "loot", b.category);
            b.tiers = strings(j, "tiers");
            b.styles = strings(j, "styles");
            b.zones = strings(j, "zones");
            b.weight = integer(j, "weight", 10);
            b.max = integer(j, "max", 0);
            b.sink = integer(j, "sink", 0);
            b.ruin = number(j, "ruin", 1);
            b.role = text(j, "role", "");
            b.development = number(j, "min_development", 0);
            check(j.has("parts"), "no_parts");
            JsonObject parts = j.getAsJsonObject("parts");
            b.base = load.apply(parts.get("base").getAsString());
            b.grounds.add(b.base);
            if (parts.has("ground_floors")) {
                parts.getAsJsonArray("ground_floors").forEach(e -> b.grounds.add(load.apply(e.getAsString())));
            }
            b.since = version(j, "since", 0);
            b.until = version(j, "until", Integer.MAX_VALUE);
            b.groundsSince = version(j, "ground_floors_since", 0);
            if (parts.has("floors")) {
                parts.getAsJsonArray("floors").forEach(e -> b.floors.add(load.apply(e.getAsString())));
            }
            b.roof = parts.has("roof") ? load.apply(parts.get("roof").getAsString()) : null;
            cellars(parts).forEach(id -> b.basements.add(load.apply(id)));
            b.basementChance = number(j, "basement_chance", -1);
            b.measure();
            b.minFloors = b.floors.isEmpty() ? 0 : integer(j, "min_floors", 1);
            b.maxFloors = b.floors.isEmpty() ? 0 : integer(j, "max_floors", b.minFloors);
            if (j.has("variants")) {
                j.getAsJsonArray("variants").forEach(e -> {
                    Map<String, String> map = new HashMap<>();
                    e.getAsJsonObject().entrySet().forEach(x -> map.put(full(x.getKey()), full(x.getValue().getAsString())));
                    b.variants.add(map);
                });
            }
            b.rubble = mats(j, "rubble", "minecraft:cobblestone", "minecraft:gravel", "minecraft:andesite",
                    "minecraft:light_gray_concrete");
            return b;
        }

        /** The files of the storeys below: one name, or a list of them with the upper one first. */
        public static List<String> cellars(JsonObject parts) {
            List<String> ids = new ArrayList<>();
            if (parts.has("basement") && parts.get("basement").isJsonArray()) {
                parts.getAsJsonArray("basement").forEach(e -> ids.add(e.getAsString()));
            } else if (parts.has("basement")) {
                ids.add(parts.get("basement").getAsString());
            }
            return ids;
        }

        /**
         * Whoever changed the ground floor before there were others to choose from wants to see that one everywhere. Since then
         * the description is saved with it. The same goes for a basement that has more storeys since.
         *
         * @param json a description of the mod itself
         * @param made whether a player made this structure file
         */
        public static JsonObject keepGround(JsonObject json, Predicate<String> made) {
            JsonObject parts = json.has("parts") ? json.getAsJsonObject("parts") : new JsonObject();
            List<String> below = cellars(parts);
            boolean ground = parts.has("ground_floors") && made.test(parts.get("base").getAsString());
            boolean cellar = below.size() > 1 && made.test(below.get(0)) && below.stream().skip(1).noneMatch(made);
            if (!ground && !cellar) {
                return json;
            }
            JsonObject own = json.deepCopy();
            if (ground) {
                own.getAsJsonObject("parts").remove("ground_floors");
            }
            if (cellar) {
                own.getAsJsonObject("parts").addProperty("basement", below.get(0));
            }
            return own;
        }

        private void measure() {
            w = base.w;
            d = base.d;
            baseHeight = base.h;
            roofHeight = roof == null ? 0 : roof.h;
            floorHeight = floors.isEmpty() ? 0 : floors.get(0).h;
            for (int i = 1; i < grounds.size(); i++) {
                Template t = grounds.get(i);
                check(t.w == w && t.d == d, "other_footprint", "ground_" + (i + 1), t.w, t.d, w, d);
                check(t.h == baseHeight, "ground_heights", "ground_" + (i + 1), t.h, baseHeight);
            }
            for (int i = 0; i < floors.size(); i++) {
                Template t = floors.get(i);
                check(t.w == w && t.d == d, "other_footprint", "floor_" + (i + 1), t.w, t.d, w, d);
                check(t.h == floorHeight, "floor_heights", "floor_" + (i + 1), t.h, floorHeight);
            }
            check(roof == null || roof.w == w && roof.d == d, "other_footprint", "roof", roof == null ? 0 : roof.w,
                    roof == null ? 0 : roof.d, w, d);
            for (int i = 0; i < basements.size(); i++) {
                Template t = basements.get(i);
                check(t.w == w && t.d == d, "other_footprint", i == 0 ? "basement" : "basement_" + (i + 1), t.w, t.d, w, d);
            }
            basement = Basement.stacked(basements);
        }

        /** Layers under the street, those of the basement included. */
        public int depth() {
            return sink + (basement == null ? 0 : basement.h - 1);
        }

        /** Whether the rooms below have room above the end of the world when the building stands at this height. */
        public boolean fitsBelow(int street, int minY) {
            return basement != null && Basement.fits(street - sink, basement.h, minY);
        }

        /** What keeps people out of the basement, or null when there is a way down to every storey. */
        public DesignException basementFault() {
            for (Template ground : basement == null ? List.<Template>of() : grounds) {
                String fault = wayFault(basements.get(0), ground, true);
                if (fault != null) {
                    String key = "basement_" + fault;
                    return new DesignException(key);
                }
            }
            for (int i = 1; i < basements.size(); i++) {
                String fault = wayFault(basements.get(i), basements.get(i - 1), false);
                if (fault != null) {
                    String key = "deeper_" + fault;
                    return new DesignException(key, i + 1, i);
                }
            }
            return null;
        }

        /** @param street whether nothing in the upper part is the open air; under the street it is soil */
        private String wayFault(Template below, Template ground, boolean street) {
            boolean open = false;
            for (int z = 0; z < d; z++) {
                for (int x = 0; x < w; x++) {
                    Mat m = below.get(x, below.h - 1, z);
                    if (m == null || !m.isAir() && !m.id.endsWith("_trapdoor") && !m.id.endsWith("ladder")) {
                        continue;
                    }
                    open = true;
                    boolean soil = !street && (ground.get(x, 1, z) == null || ground.h > 2 && ground.get(x, 2, z) == null);
                    if (!soil && free(ground.get(x, 1, z)) && (ground.h < 3 || free(ground.get(x, 2, z)))) {
                        return null;
                    }
                }
            }
            return open ? "blocked" : "closed";
        }

        private static boolean free(Mat m) {
            return m == null || m.isAir() || m.kind == Mat.Kind.FLOOR_BOUND || m.kind == Mat.Kind.PLANT || m.id.endsWith("_door");
        }

        /** This design at the place of another building: same cities, districts, frequency, service and loot, own shape. */
        Building inPlaceOf(Building old, Predicate<Style> where) {
            Building b = new Building();
            b.name = name;
            b.standsFor = old.name;
            b.category = old.category;
            b.role = old.role;
            b.loot = old.loot;
            b.tiers = old.tiers;
            b.styles = old.styles;
            b.zones = old.zones;
            b.weight = old.weight;
            b.max = old.max;
            b.development = old.development;
            b.where = where;
            b.w = w;
            b.d = d;
            b.sink = sink;
            b.ruin = ruin;
            b.base = base;
            b.grounds.addAll(grounds);
            b.since = old.since;
            b.until = old.until;
            b.groundsSince = groundsSince;
            b.roof = roof;
            b.basements.addAll(basements);
            b.basement = basement;
            b.basementChance = basementChance;
            b.floors.addAll(floors);
            b.floorHeight = floorHeight;
            b.baseHeight = baseHeight;
            b.roofHeight = roofHeight;
            b.minFloors = minFloors;
            b.maxFloors = maxFloors;
            b.variants.addAll(variants);
            b.rubble = rubble;
            return b;
        }

        /** Whether a settlement begun with this version may have it. */
        public boolean existed(int version) {
            return since <= version && version < until;
        }

        /** The ground floor of the copy with this seed. */
        public Template ground(int version, long seed) {
            return version < groundsSince || grounds.size() == 1 ? base : grounds.get(Rand.below(Rand.mix(seed ^ 0x6A0D), grounds.size()));
        }

        public boolean isProp() {
            return tiers.contains("prop");
        }

        public boolean fits(String tier, Style style, String zone) {
            return inTier(tier, style) && goes(style) && allows(zones, zone);
        }

        public boolean goes(Style style) {
            return where.test(style);
        }

        /** A copied city of another size keeps the buildings of its original, although they were made for the old size. */
        public boolean inTier(String tier, Style style) {
            return allows(tiers, tier) || style.copyOf != null && !style.homeTiers.contains(tier) && style.homeTiers.stream()
                    .anyMatch(t -> allows(tiers, t));
        }

        /** Whether it is an ordinary or public building that this city type can have in any of its sizes. */
        public boolean standsIn(Style style) {
            return !isProp() && existed(Settlement.NEW) && goes(style) && style.tiers.stream().anyMatch(t -> inTier(t, style));
        }
    }

    /** Files arrive as "kind/name" to JSON; {@code load} turns a part name into a template. */
    public static Library read(Map<String, JsonObject> files, Function<String, Template> load) {
        Library lib = new Library();
        lib.sources.putAll(files);
        new TreeMap<>(files).forEach((path, json) -> {
            try {
                lib.add(path.substring(0, path.indexOf('/')), path.substring(path.indexOf('/') + 1), json, load);
            } catch (RuntimeException e) {
                lib.problems.add(Problem.of(path, e));
            }
        });
        lib.tiers.sort((a, b) -> a.rank - b.rank);
        lib.relate();
        lib.checkPlaces();
        lib.changes.sort(null);
        new Changer(lib).apply();
        return lib;
    }

    private void add(String kind, String name, JsonObject json, Function<String, Template> load) {
        switch (kind) {
            case "tier" -> tiers.add(Tier.read(name, json));
            case "style" -> styles.put(name, Style.read(name, json));
            case "building" -> {
                // Weight 0 without parts is the short way to retire a building.
                if (json.has("parts") || integer(json, "weight", 10) > 0) {
                    Building b = Building.read(name, json, load);
                    designs.put(name, b);
                    if (b.weight > 0 || b.isProp()) {
                        buildings.put(name, b);
                    }
                }
            }
            case "place" -> places.put(name, Place.read(name, json));
            case "change" -> changes.add(Change.read(name, json));
            case "ageing" -> json.entrySet().forEach(e -> ageing.put(full(e.getKey()), mats(json, e.getKey())));
            default -> throw new DesignException("unknown_kind", kind);
        }
    }

    /** Tells every copied city type about its originals. */
    private void relate() {
        for (Style s : styles.values()) {
            for (Style from = s; from != null && from.copyOf != null;) {
                Style original = styles.get(from.copyOf);
                if (original == null) {
                    problems.add(new Problem("style/" + s.name, "no_original", List.of(from.copyOf)));
                } else if (!s.family.add(original.name)) {
                    original = null;
                } else {
                    s.homeTiers = original.tiers;
                }
                from = original;
            }
        }
    }

    /** A place without its building, or with one that sticks out of the plot, is left out. */
    private void checkPlaces() {
        places.values().removeIf(place -> {
            try {
                for (Place.Piece p : place.pieces) {
                    Building b = designs.get(p.building());
                    DesignException.check(b != null, "unknown_building", p.building());
                    int w = (p.rot() & 1) == 0 ? b.w : b.d, d = (p.rot() & 1) == 0 ? b.d : b.w;
                    DesignException.check(place.single() || p.x() >= 0 && p.z() >= 0 && p.x() + w <= place.w && p.z() + d <= place.d,
                            "outside_plot", p.building(), place.w, place.d);
                }
                return false;
            } catch (DesignException e) {
                problems.add(Problem.of("place/" + place.name, e));
                return true;
            }
        });
    }

    /** The buildings of which one stands where a lone place names this one. */
    public List<Building> standing(String building) {
        return standing.getOrDefault(building, List.of(designs.get(building)));
    }

    /** The lone places where this building may stand, by its own name or in place of another. */
    public List<Place> placesOf(String building) {
        return places.values().stream().filter(p -> p.weight > 0 && p.pieces.stream().anyMatch(piece -> standing(piece.building()).stream()
                .anyMatch(b -> b.name.equals(building)))).toList();
    }

    public Tier tier(String name) {
        return tiers.stream().filter(t -> t.name.equals(name)).findFirst().orElse(null);
    }

    static boolean allows(Set<String> set, String value) {
        return set.isEmpty() || set.contains("*") || set.contains(value);
    }
}
