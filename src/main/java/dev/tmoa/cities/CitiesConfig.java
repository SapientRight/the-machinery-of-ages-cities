package dev.tmoa.cities;

import dev.tmoa.cities.core.Options;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.world.Planners;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.ModConfigSpec.BooleanValue;
import net.neoforged.neoforge.common.ModConfigSpec.ConfigValue;
import net.neoforged.neoforge.common.ModConfigSpec.DoubleValue;
import net.neoforged.neoforge.common.ModConfigSpec.IntValue;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;

/**
 * Switches for the whole system. Sizes, styles, buildings and loot are data files instead. The defaults give the world
 * of the data files; names of older versions must not change, or players lose their settings.
 */
public final class CitiesConfig {
    public static final ModConfigSpec SPEC;
    public static final BooleanValue ENABLED, REPLACE_VILLAGES, ALLOW_DESIGNING, STREET_THREAT;
    public static final DoubleValue THREAT_FACTOR, DAY_FACTOR, SPAWNER_FACTOR, LOOT_FACTOR;
    public static final IntValue SPAWNER_CHARGES;

    private static final IntValue SPACING, NEW_SPACING, SPAWN_DISTANCE, LARGE_PLACES, AIRPORTS;
    private static final BooleanValue ROADS, BASEMENTS;
    private static final DoubleValue HILLS, RUIN, OVERGROWTH, CARS, CLUTTER, BASEMENT_SHARE, ALONE;
    private static final ConfigValue<List<? extends String>> DISABLED;
    private static final Map<String, DoubleValue> SHARES = new HashMap<>();

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        ENABLED = b.comment("Generate settlements and roads in new chunks.").define("enabled", true);
        REPLACE_VILLAGES = b.comment("Structures tagged tmoa_cities:replaced, by default every village, no longer generate.")
                .define("replaceVillages", true);
        ALLOW_DESIGNING = b.comment("Operators may change buildings and cities with /cities. "
                + "Off: only the commands that look and travel are left.")
                .define("allowDesigning", true);

        b.comment("Where settlements appear. Changes only count for land that is generated afterwards.").push("settlements");
        SPACING = b.comment("Average distance between two settlements in blocks. "
                + "Smaller than 1024 is not possible, the largest city needs that much room.")
                .defineInRange("distance", 1024, 1024, 8192);
        NEW_SPACING = b.comment("The same for worlds that are created from now on; 0 takes the value above.",
                "Every world remembers the distance it was begun with, because another one moves every settlement.")
                .defineInRange("distanceInNewWorlds", 0, 0, 8192);
        SPAWN_DISTANCE = b.comment("No settlement closer than this many blocks to the centre of the world (x 0, z 0), "
                + "near which new players start.")
                .defineInRange("distanceFromSpawn", 0, 0, 20000);
        ROADS = b.comment("Country roads and bridges between the settlements.").define("roads", true);
        ALONE = b.comment("How many lone houses, towers and other places stand between the settlements, compared with normal. 0 for none.")
                .defineInRange("lonePlaces", 1.0, 0, 5);
        LARGE_PLACES = b.comment("The land is divided into squares with this side in blocks, and each holds one laboratory, prison, private "
                + "hospital or university, where a site fits. 0 for none.", "Another value moves all of them, so choose it before the world is used.")
                .defineInRange("largePlaces", 6144, 0, 65536);
        AIRPORTS = b.comment("The same for airports, the rarest of all places.").defineInRange("airports", 16384, 0, 65536);
        DISABLED = b.comment("City types that never appear, for example \"large_neon\". Names as in /cities city list.")
                .defineListAllowEmpty("disabledCities", List.of(), () -> "", name -> name instanceof String);
        b.comment("How often each size appears, compared with normal. 0 switches a size off.").push("share");
        for (String size : List.of("village", "town", "small", "medium", "large", "mega")) {
            SHARES.put(size, b.comment("Multiplies the number of settlements of the size " + size + ".").defineInRange(size, 1.0, 0, 10));
        }
        b.pop(2);

        b.comment("How settlements look. Changes only count for land that is generated afterwards.").push("look");
        HILLS = b.comment("How strongly streets and parks rise and fall. 0 makes every settlement flat.").defineInRange("hills", 1.0, 0, 2);
        RUIN = b.comment("How many buildings are damaged. 0 leaves every building standing.").defineInRange("ruin", 1.0, 0, 2);
        OVERGROWTH = b.comment("How much moss, ivy and grass has come back.").defineInRange("overgrowth", 1.0, 0, 1.5);
        CARS = b.comment("How many vehicles stand on streets, parking lots and country roads.").defineInRange("cars", 1.0, 0, 2);
        CLUTTER = b.comment("How many lamps, trees, benches and kiosks line the streets.").defineInRange("streetClutter", 1.0, 0, 1.5);
        BASEMENTS = b.comment("Some buildings have rooms below the ground floor: cellars, stores, archives, parking levels.")
                .define("basements", true);
        BASEMENT_SHARE = b.comment("How many buildings have their basement, compared with normal.")
                .defineInRange("basementShare", 1.0, 0, 3);
        b.pop();

        b.comment("Zombies and spawners inside settlements.").push("danger");
        STREET_THREAT = b.comment("Infected keep appearing out of sight while a player is inside a settlement.")
                .define("streetThreat", true);
        THREAT_FACTOR = b.comment("Multiplies the number of infected each settlement size allows around a player.")
                .defineInRange("threatFactor", 1.0, 0, 5);
        DAY_FACTOR = b.comment("Share of that number during the day.").defineInRange("dayFactor", 0.6, 0, 1);
        SPAWNER_FACTOR = b.comment("Multiplies the share of spawners that are kept.").defineInRange("spawnerFactor", 1.0, 0, 5);
        SPAWNER_CHARGES = b.comment("A spawner in a settlement burns out after this many infected. 0 means never.")
                .defineInRange("spawnerCharges", 24, 0, 10000);
        b.pop();

        b.comment("What is left in chests and cupboards.").push("loot");
        LOOT_FACTOR = b.comment("Multiplies the share of containers that still hold something.").defineInRange("lootFactor", 1.0, 0, 5);
        b.pop();
        SPEC = b.build();
    }

    private CitiesConfig() {
    }

    /** Distance for a world that is opened for the first time with 1.4.0 or later. @param land whether it already has some land */
    public static int distance(boolean land) {
        return Math.max(Planner.CELL, land || NEW_SPACING.get() == 0 ? SPACING.get() : NEW_SPACING.get());
    }

    /** The settings the planner works with; the distance is that of a world begun before 1.4.0. */
    public static Options options() {
        Map<String, Float> shares = new HashMap<>();
        SHARES.forEach((size, share) -> shares.put(size, factor(share)));
        return new Options(SPACING.get(), SPAWN_DISTANCE.get(), ROADS.get(), factor(HILLS), factor(RUIN), factor(OVERGROWTH), factor(CARS),
                factor(CLUTTER), BASEMENTS.get() ? factor(BASEMENT_SHARE) : 0, factor(ALONE), LARGE_PLACES.get(), AIRPORTS.get(),
                Map.copyOf(shares), new HashSet<>(DISABLED.get()));
    }

    private static float factor(DoubleValue value) {
        return value.get().floatValue();
    }

    /** Settings changed while a world is open count from the next new chunk on. */
    static void onChange(ModConfigEvent.Reloading event) {
        if (event.getConfig().getSpec() == SPEC) {
            Planners.settingsChanged();
        }
    }
}
