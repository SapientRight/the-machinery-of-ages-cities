package dev.tmoa.cities.core;

import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

import static dev.tmoa.cities.core.Json.integer;

/**
 * A kind of lone place: one building, or several at fixed places, far from every settlement. Read from cities/place.
 * Loot, spawners, damage and infected have the names they have in a settlement size.
 */
public final class Place {
    /** How often a building stands alone, in words for the commands and the screen. */
    public enum Rarity {
        COMMON(12), NORMAL(6), RARE(3), VERY_RARE(1), NEVER(0);

        public final int weight;

        Rarity(int weight) {
            this.weight = weight;
        }

        public String key() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }

        /** All words, the most frequent first. */
        public static final List<String> KEYS = java.util.stream.Stream.of(values()).map(Rarity::key).toList();

        /** The word closest below a number from a file. */
        public static Rarity of(int weight) {
            for (Rarity r : values()) {
                if (weight >= r.weight) {
                    return r;
                }
            }
            return NEVER;
        }
    }

    /** One building, by its north-west corner inside the plot. */
    record Piece(String building, int x, int z, int rot) {
    }

    /** Which squares hold it: those of the small places, or larger ones, so that it is rare and far from the next. */
    enum Squares {
        SMALL, LARGE, AIRPORT;

        static final List<String> KEYS = java.util.stream.Stream.of(values()).map(s -> s.name().toLowerCase(java.util.Locale.ROOT)).toList();
    }

    /** Kinds of country a place may ask for; "forest" and "open" say whether trees grow there, "road" puts it beside a
     * country road, "shore" at the sea. */
    public static final List<String> COUNTRY = List.of("forest", "open", "temperate", "taiga", "snow", "savanna", "jungle", "swamp",
            "desert", "badlands", "mountain", "road", "shore");
    private static final String ROAD = "road", SHORE = "shore";
    /** Lone places have no streets, but buildings ask for the city type they stand in. */
    public static final Library.Style STYLE = Library.Style.read("alone", new JsonObject());

    public final String name;
    public final int weight;
    public final Set<String> climates;
    /** Most difference in height over the plot, and how far the plot runs out into the natural land. */
    final int slope, belt;
    /** How steep that belt may be at most, in blocks up for one block forward; 0 when it does not matter. */
    final float grade;
    /** The share of the plot that may be water, which is filled in: a brook or a pond on wide land. */
    final float wet;
    final Squares squares;
    /** Least distance to the last house of a settlement. */
    final int away;
    /** What is laid on the ground before the buildings are drawn, in this order. */
    final List<Strip> strips = new ArrayList<>();
    /** The plot; 0 when it is as large as its only building. */
    final int w, d;
    final List<Piece> pieces = new ArrayList<>();
    public final Library.Tier tier;

    private Place(String name, JsonObject j) {
        this.name = name;
        weight = integer(j, "weight", Rarity.NORMAL.weight);
        DesignException.check(weight >= 0, "bad_number", "weight", 0, 1000);
        climates = Json.strings(j, "climates");
        climates.stream().filter(c -> !c.equals("*") && !COUNTRY.contains(c)).findFirst().ifPresent(c -> {
            throw new DesignException("unknown_country", c, String.join(", ", COUNTRY));
        });
        String squares = Json.text(j, "squares", "small");
        DesignException.check(Squares.KEYS.contains(squares), "unknown_squares", squares, String.join(", ", Squares.KEYS));
        this.squares = Squares.values()[Squares.KEYS.indexOf(squares)];
        slope = integer(j, "slope", 6);
        belt = integer(j, "belt", this.squares == Squares.SMALL ? 14 : 32);
        DesignException.check(belt >= 4 && belt <= 64, "bad_number", "belt", 4, 64);
        grade = Json.number(j, "grade", this.squares == Squares.SMALL ? 0 : 1 / 3F);
        wet = Json.number(j, "water", 0);
        DesignException.check(wet >= 0 && wet <= 0.3F, "bad_number", "water", 0, 0.3F);
        away = integer(j, "away", this.squares == Squares.SMALL ? 110 : 160);
        if (j.has("strips")) {
            j.getAsJsonArray("strips").forEach(e -> strips.add(Strip.read(e.getAsJsonObject())));
        }
        if (j.has("pieces")) {
            int[] size = Json.ints(j.getAsJsonArray("size"));
            w = size[0];
            d = size[1];
            int widest = Wilds.widest(this);
            DesignException.check(Math.min(w, d) > 0 && Math.max(w, d) <= widest, "bad_number", "size", 1, widest);
            j.getAsJsonArray("pieces").forEach(e -> {
                JsonObject p = e.getAsJsonObject();
                pieces.add(new Piece(p.get("building").getAsString(), integer(p, "x", 0), integer(p, "z", 0), integer(p, "turn", 0)));
            });
        } else {
            w = d = 0;
            pieces.add(new Piece(j.get("building").getAsString(), 0, 0, 0));
        }
        tier = tier(j);
    }

    static Place read(String name, JsonObject j) {
        return new Place(name, j);
    }

    /** Whether it stands beside a country road, with its front and a driveway towards it. */
    boolean roadside() {
        return climates.contains(ROAD);
    }

    /** Whether it stands on a beach, with its front towards the sea. */
    boolean seaside() {
        return !roadside() && climates.contains(SHORE);
    }

    /** Whether it is a single building, as made with a command. */
    boolean single() {
        return w == 0;
    }

    public boolean has(String building) {
        return pieces.stream().anyMatch(p -> p.building.equals(building));
    }

    /** What a settlement size says about its buildings, with values for a place nobody looks after. */
    private Library.Tier tier(JsonObject j) {
        JsonObject all = new JsonObject();
        all.addProperty("rank", 1);
        all.addProperty("weight", 0);
        all.addProperty("threat", 4);
        all.addProperty("ruin", 0.5);
        all.addProperty("spawners", 0.6);
        all.addProperty("loot", 0.5);
        all.addProperty("empty_containers", 0.3);
        j.entrySet().forEach(e -> all.add(e.getKey(), e.getValue()));
        all.addProperty("radius", 16);
        all.addProperty("abandoned", 1);
        return Library.Tier.read(name, all);
    }

    /** Whether this is its kind of country. Without a wish it takes any dry land but mountain tops. */
    boolean likes(Terrain land, int x, int z, String climate) {
        if (climate.equals("ocean")) {
            return false;
        }
        List<String> climates = this.climates.stream().filter(c -> !c.equals(ROAD) && !c.equals(SHORE)).toList();
        if (climates.isEmpty() || climates.contains("*")) {
            return !climate.equals("mountain");
        }
        // "forest" and "taiga" together mean the woods of the taiga.
        boolean anyTrees = !climates.contains("forest") && !climates.contains("open");
        boolean anyClimate = climates.stream().allMatch(c -> c.equals("forest") || c.equals("open"));
        return (anyClimate ? !climate.equals("mountain") : climates.contains(climate))
                && (anyTrees || climates.contains(land.wooded(x, z) ? "forest" : "open"));
    }
}