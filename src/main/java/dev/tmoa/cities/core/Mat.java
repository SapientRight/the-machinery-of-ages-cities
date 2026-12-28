package dev.tmoa.cities.core;

import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;

/** An interned block description such as {@code minecraft:oak_stairs[facing=east]}. Knows nothing about Minecraft. */
public final class Mat {
    private static final Map<String, Mat> ALL = new ConcurrentHashMap<>();
    private static final String[] SIDES = {"north", "east", "south", "west"};

    public final String id;
    public final String key;
    public final TreeMap<String, String> props;
    public final Kind kind;
    /** Furniture that can hold items. */
    public final boolean storage;
    /** What to use instead where nothing holds a block that falls; null for blocks that stay up. */
    public final String firm;
    /** The game's block state, filled in by the Minecraft side. */
    public volatile Object state;
    private final Mat[] turned = new Mat[4];

    public enum Kind {
        AIR, SOLID, GLASS, PARTIAL, FLOOR_BOUND, PLANT, LIQUID, CONTAINER, SPAWNER;
    }

    public static final Mat AIR = of("minecraft:air");
    public static final Mat WATER = of("minecraft:water");

    private Mat(String id, TreeMap<String, String> props) {
        this.id = id;
        this.props = props;
        this.key = key(id, props);
        this.kind = classify(id);
        this.firm = firm(id);
        this.storage = id.startsWith("refurbished_furniture:")
                && (id.endsWith("drawer") || id.endsWith("cabinet") || id.endsWith("fridge") || id.endsWith("_crate"));
    }

    private static String firm(String id) {
        return switch (id) {
            case "minecraft:gravel" -> "minecraft:andesite";
            case "minecraft:sand" -> "minecraft:sandstone";
            case "minecraft:red_sand" -> "minecraft:red_sandstone";
            default -> id.endsWith("_concrete_powder") ? id.substring(0, id.length() - 7) : null;
        };
    }

    public static Mat of(String text) {
        Mat known = ALL.get(text);
        if (known != null) {
            return known;
        }
        int bracket = text.indexOf('[');
        TreeMap<String, String> props = new TreeMap<>();
        String id = bracket < 0 ? text : text.substring(0, bracket);
        if (bracket >= 0) {
            for (String pair : text.substring(bracket + 1, text.length() - 1).split(",")) {
                int eq = pair.indexOf('=');
                if (eq > 0) {
                    props.put(pair.substring(0, eq).trim(), pair.substring(eq + 1).trim());
                }
            }
        }
        Mat mat = of(id.indexOf(':') < 0 ? "minecraft:" + id : id, props);
        ALL.putIfAbsent(text, mat);
        return mat;
    }

    public static Mat of(String id, TreeMap<String, String> props) {
        return ALL.computeIfAbsent(key(id, props), k -> new Mat(id, props));
    }

    private static String key(String id, TreeMap<String, String> props) {
        if (props.isEmpty()) {
            return id;
        }
        StringBuilder b = new StringBuilder(id).append('[');
        props.forEach((k, v) -> b.append(k).append('=').append(v).append(','));
        b.setCharAt(b.length() - 1, ']');
        return b.toString();
    }

    public Mat withId(String other) {
        return other.equals(id) ? this : of(other, props);
    }

    /** Turned clockwise, seen from above, by quarter turns. */
    public Mat turn(int quarters) {
        int q = quarters & 3;
        if (q == 0 || props.isEmpty()) {
            return this;
        }
        Mat known = turned[q];
        if (known == null) {
            TreeMap<String, String> next = new TreeMap<>(props);
            for (int s = 0; s < 4; s++) {
                String value = props.get(SIDES[s]);
                if (value != null) {
                    next.put(SIDES[(s + q) & 3], value);
                }
            }
            next.computeIfPresent("facing", (k, v) -> side(v, q));
            next.computeIfPresent("axis", (k, v) -> (q & 1) == 0 || v.equals("y") ? v : v.equals("x") ? "z" : "x");
            next.computeIfPresent("rotation", (k, v) -> String.valueOf((Integer.parseInt(v) + 4 * q) & 15));
            if (id.endsWith("rail")) {
                next.computeIfPresent("shape", (k, v) -> track(v, q));
            }
            known = of(id, next);
            turned[q] = known;
        }
        return known;
    }

    /** Rails name their two ends in a fixed order: north_south, but south_east. */
    private static String track(String shape, int q) {
        if (shape.startsWith("ascending_")) {
            return "ascending_" + side(shape.substring(10), q);
        }
        int cut = shape.indexOf('_');
        String a = side(shape.substring(0, cut), q), b = side(shape.substring(cut + 1), q);
        if (shape.equals("north_south") || shape.equals("east_west")) {
            return a.equals("north") || b.equals("north") ? "north_south" : "east_west";
        }
        return a.equals("north") || a.equals("south") ? a + "_" + b : b + "_" + a;
    }

    private static String side(String facing, int q) {
        for (int s = 0; s < 4; s++) {
            if (SIDES[s].equals(facing)) {
                return SIDES[(s + q) & 3];
            }
        }
        return facing;
    }

    public boolean isAir() {
        return kind == Kind.AIR;
    }

    public boolean isSolid() {
        return kind == Kind.SOLID;
    }

    private static Kind classify(String id) {
        String n = id.substring(id.indexOf(':') + 1);
        if (n.equals("air") || n.equals("cave_air")) {
            return Kind.AIR;
        }
        if (n.equals("water") || n.equals("lava")) {
            return Kind.LIQUID;
        }
        if (n.equals("chest") || n.equals("barrel") || n.equals("trapped_chest") || n.endsWith("shulker_box")) {
            return Kind.CONTAINER;
        }
        if (n.equals("spawner")) {
            return Kind.SPAWNER;
        }
        if (n.contains("glass") || n.endsWith("_window")) {
            return Kind.GLASS;
        }
        if (n.endsWith("_leaves") || n.equals("vine") || n.contains("azalea") || n.equals("cobweb")) {
            return Kind.PLANT;
        }
        for (String s : new String[] {"_carpet", "_bed", "_door", "_table", "chair", "sofa", "stool", "pouf", "recliner", "lamp_foot",
                "lamp_shaft", "lamp_arm", "torch", "lantern", "flower", "_sapling", "candle", "pressure_plate", "button", "rail", "_sign",
                "grass", "fern", "bush", "potted", "flower_pot", "cauldron", "brewing_stand", "campfire", "anvil", "skull", "head", "snow",
                "sugar_cane", "wheat", "cactus", "dandelion", "poppy", "daisy", "carrots", "potatoes", "beetroots", "cash_register",
                "bench",
                "lectern", "stonecutter", "bell", "banner", "tulip", "cornflower", "bamboo", "lever", "redstone_wire", "tripwire_hook"}) {
            if (n.endsWith(s) && !n.endsWith("grass_block") && !n.equals("snow_block") && !n.equals("crafting_table")
                    && !n.endsWith("bush_block")) {
                return Kind.FLOOR_BOUND;
            }
        }
        for (String s : new String[] {"_slab", "_stairs", "_fence", "_fence_gate", "_pane", "_bars", "_wall", "_trapdoor", "chain",
                "ladder", "_railing", "catwalk", "scaffold", "rod", "_pole", "_post", "_window", "_truss", "_strut",
                "_frame", "_pipe", "vent",
                "hopper",
                "pointed_dripstone", "composter", "grindstone", "bamboo_block_", "conduit", "end_rod", "iron_bars", "_vent"}) {
            if (n.endsWith(s) || n.contains("catwalk")) {
                return Kind.PARTIAL;
            }
        }
        return Kind.SOLID;
    }

    @Override
    public String toString() {
        return key;
    }
}
