package dev.tmoa.cities.core;

import java.util.HashMap;
import java.util.Map;

/** What nature looks like in one kind of country. */
final class Climate {
    private static final Map<String, Climate> ALL = new HashMap<>();
    static final String BEACH = "beach";
    private static final String LEAF = "[distance=7,persistent=true,waterlogged=false]";

    final float growth;
    /** Sand and dust instead of plants. */
    final boolean barren;
    final Mat surface, under, rock, roofSoil, carpet, leaves, log;
    final Mat[] soils, plants;

    private Climate(float growth, boolean barren, String surface, String under, String rock, String roofSoil, String carpet, String tree,
            String[] soils, String[] plants) {
        this.growth = growth;
        this.barren = barren;
        this.surface = Mat.of(surface);
        this.under = Mat.of(under);
        this.rock = Mat.of(rock);
        this.roofSoil = Mat.of(roofSoil);
        this.carpet = carpet == null ? null : Mat.of(carpet);
        this.leaves = barren ? null : Mat.of(tree + "_leaves" + LEAF);
        this.log = Mat.of(tree + "_log[axis=y]");
        this.soils = mats(soils);
        this.plants = mats(plants);
    }

    private static Mat[] mats(String[] names) {
        Mat[] out = new Mat[names.length];
        for (int i = 0; i < out.length; i++) {
            out[i] = Mat.of(names[i]);
        }
        return out;
    }

    static {
        String[] green = {"moss_block", "coarse_dirt", "gravel", "moss_block", "rooted_dirt"};
        String[] meadow = {"short_grass", "short_grass", "short_grass", "short_grass", "tall_grass", "fern", "dandelion", "oxeye_daisy",
                "cornflower", "azalea"};
        ALL.put("temperate", new Climate(0.62F, false, "grass_block[snowy=false]", "dirt", "stone", "moss_block", "moss_carpet",
                "oak", green, meadow));
        ALL.put("swamp", new Climate(0.78F, false, "grass_block[snowy=false]", "dirt", "stone", "moss_block", "moss_carpet", "oak",
                new String[] {"moss_block", "mud", "rooted_dirt"},
                new String[] {"short_grass", "short_grass", "tall_grass", "fern", "blue_orchid", "azalea"}));
        ALL.put("jungle", new Climate(0.92F, false, "grass_block[snowy=false]", "dirt", "stone", "moss_block", "moss_carpet", "jungle",
                new String[] {"moss_block", "rooted_dirt", "podzol[snowy=false]"},
                new String[] {"short_grass", "fern", "fern", "tall_grass", "large_fern", "flowering_azalea"}));
        ALL.put("taiga", new Climate(0.55F, false, "grass_block[snowy=false]", "dirt", "stone", "moss_block", "moss_carpet", "spruce",
                new String[] {"podzol[snowy=false]", "coarse_dirt", "moss_block"},
                new String[] {"fern", "fern", "short_grass", "large_fern", "sweet_berry_bush[age=1]"}));
        ALL.put("snow", new Climate(0.34F, false, "grass_block[snowy=false]", "dirt", "stone", "snow_block", "snow[layers=2]", "spruce",
                new String[] {"snow_block", "coarse_dirt"}, new String[] {"fern", "short_grass"}));
        ALL.put("savanna", new Climate(0.38F, false, "grass_block[snowy=false]", "dirt", "stone", "coarse_dirt", null, "acacia",
                new String[] {"coarse_dirt", "coarse_dirt", "gravel"},
                new String[] {"short_grass", "short_grass", "tall_grass", "dead_bush"}));
        ALL.put("desert", new Climate(0.5F, true, "sand", "sandstone", "sandstone", "sand", null, "acacia",
                new String[] {"sand", "coarse_dirt", "gravel"}, new String[] {"dead_bush"}));
        // Only for places at the sea: a beach keeps its sand whatever grows behind it.
        ALL.put(BEACH, new Climate(0.3F, true, "sand", "sand", "sandstone", "sand", null, "oak",
                new String[] {"sand", "gravel"}, new String[] {"dead_bush"}));
        ALL.put("badlands", new Climate(0.5F, true, "red_sand", "red_sandstone", "terracotta", "red_sand", null, "acacia",
                new String[] {"red_sand", "coarse_dirt"}, new String[] {"dead_bush"}));
    }

    static Climate of(String name) {
        return ALL.getOrDefault(name, ALL.get("temperate"));
    }
}
