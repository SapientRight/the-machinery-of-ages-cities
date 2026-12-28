import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import dev.tmoa.cities.core.*;
import dev.tmoa.cities.world.NoiseTerrain;
import net.minecraft.SharedConstants;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.Bootstrap;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import net.minecraft.world.level.biome.MultiNoiseBiomeSourceParameterLists;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.neoforged.fml.loading.LoadingModList;

import java.io.InputStreamReader;
import java.lang.reflect.Method;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.*;

/** Counts sites on the land of the game itself, without terrain mods and without starting the game. RealLand &lt;data folder&gt; [seconds] [seeds] */
public final class RealLand {
    private static final Map<String, Set<String>> TAGS = new HashMap<>();

    /** The biomes of a tag, read from the jars like the game does. */
    private static Set<String> tag(String id) throws Exception {
        Set<String> known = TAGS.get(id);
        if (known != null) {
            return known;
        }
        Set<String> all = new TreeSet<>();
        TAGS.put(id, all);
        ResourceLocation at = ResourceLocation.parse(id);
        Enumeration<URL> files = RealLand.class.getClassLoader().getResources("data/" + at.getNamespace() + "/tags/worldgen/biome/" + at.getPath() + ".json");
        while (files.hasMoreElements()) {
            try (InputStreamReader in = new InputStreamReader(files.nextElement().openStream(), StandardCharsets.UTF_8)) {
                for (JsonElement e : JsonParser.parseReader(in).getAsJsonObject().getAsJsonArray("values")) {
                    String value = e.isJsonObject() ? e.getAsJsonObject().get("id").getAsString() : e.getAsString();
                    if (value.startsWith("#")) {
                        all.addAll(tag(value.substring(1)));
                    } else {
                        all.add(value);
                    }
                }
            }
        }
        return all;
    }

    public static void main(String[] args) throws Exception {
        SharedConstants.tryDetectVersion();
        // The game asks the mod loader for its mods; here there are none.
        LoadingModList.of(List.of(), List.of(), List.of(), List.of(), Map.of());
        Bootstrap.bootStrap();
        HolderLookup.Provider game = VanillaRegistries.createLookup();
        List<String> wanted = List.of("tmoa_cities:beach", "tmoa_cities:no_beach", "minecraft:is_ocean", "minecraft:is_river", "minecraft:is_beach", "minecraft:is_badlands",
                "minecraft:is_taiga", "minecraft:is_savanna", "minecraft:is_jungle", "minecraft:is_forest", "c:is_mountain/peak", "c:is_desert", "c:is_snowy", "c:is_icy", "c:is_swamp");
        for (String id : wanted) {
            if (tag(id).isEmpty()) {
                System.out.println("PROBLEM empty tag " + id);
            }
        }
        System.out.println("beach: " + tag("tmoa_cities:beach") + ", not: " + tag("tmoa_cities:no_beach"));
        Method bind = Holder.Reference.class.getDeclaredMethod("bindTags", Collection.class);
        bind.setAccessible(true);
        for (Holder.Reference<Biome> biome : game.lookupOrThrow(Registries.BIOME).listElements().toList()) {
            List<TagKey<Biome>> own = new ArrayList<>();
            for (String id : wanted) {
                if (tag(id).contains(biome.key().location().toString())) {
                    own.add(TagKey.create(Registries.BIOME, ResourceLocation.parse(id)));
                }
            }
            bind.invoke(biome, own);
        }
        Library library = Data.library(Path.of(args[0]));
        int seconds = args.length > 1 ? Integer.parseInt(args[1]) : 20, seeds = args.length > 2 ? Integer.parseInt(args[2]) : 2;
        var settings = game.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(NoiseGeneratorSettings.OVERWORLD);
        var source = MultiNoiseBiomeSource.createFromPreset(game.lookupOrThrow(Registries.MULTI_NOISE_BIOME_SOURCE_PARAMETER_LIST)
                .getOrThrow(MultiNoiseBiomeSourceParameterLists.OVERWORLD));
        Options o = Options.DEFAULT;
        limits(new NoiseTerrain(LevelHeightAccessor.create(-64, 384), new NoiseBasedChunkGenerator(source, settings), RandomState.create(settings.value(), game.lookupOrThrow(Registries.NOISE), 1)));
        for (int distance : new int[] {1024, 1536}) {
            Options options = new Options(distance, o.spawnDistance(), o.roads(), o.hills(), o.ruin(), o.overgrowth(), o.cars(), o.clutter(), o.basements(),
                    o.alone(), o.largePlaces(), o.airports(), o.shares(), o.disabled());
            for (long seed = 1; seed <= seeds; seed++) {
                RandomState random = RandomState.create(settings.value(), game.lookupOrThrow(Registries.NOISE), seed);
                NoiseTerrain land = new NoiseTerrain(LevelHeightAccessor.create(-64, 384), new NoiseBasedChunkGenerator(source, settings), random);
                Planner planner = new Planner(seed, library, land, options, spot -> Settlement.NEW, (a, b, c, d) -> false);
                for (String size : List.of("beach", "small", "large", "airport")) {
                    System.out.println("seed " + seed + ", settlements " + distance + " apart: " + planner.wilds.count(size, 0, 0, seconds));
                }
            }
        }
    }

    /** How even the land is, whatever the settlements take, and how many small squares touch a beach at all: the most that limits can bring. */
    private static void limits(NoiseTerrain land) {
        Random random = new Random(7);
        for (int[] size : new int[][] {{448, 224}, {448, 144}, {320, 160}, {160, 120}}) {
            int dry = 0;
            int[] slopes = {8, 14, 20, 26, 34, 44}, fit = new int[slopes.length];
            for (int i = 0; i < 20000; i++) {
                int x = random.nextInt(400000) - 200000, z = random.nextInt(400000) - 200000, low = 999, high = -999;
                for (int a = 0; a <= 8; a++) {
                    for (int b = 0; b <= 4; b++) {
                        int y = land.ground(x + size[0] * a / 8, z + size[1] * b / 4);
                        low = Math.min(low, y);
                        high = Math.max(high, y);
                    }
                }
                if (low < land.seaLevel()) {
                    continue;
                }
                dry++;
                for (int k = 0; k < slopes.length; k++) {
                    fit[k] += high - low <= slopes[k] ? 1 : 0;
                }
            }
            System.out.println(size[0] + "x" + size[1] + ": of 20000 plots " + dry + " dry, even within " + Arrays.toString(slopes) + ": " + Arrays.toString(fit));
        }
        int squares = 0;
        for (int i = 0; i < 2000; i++) {
            int x = random.nextInt(400000) - 200000, z = random.nextInt(400000) - 200000;
            boolean any = false;
            for (int k = 0; k < 1024 && !any; k++) {
                any = land.shore(x + k % 32 * 16, z + k / 32 * 16).equals("beach");
            }
            squares += any ? 1 : 0;
        }
        System.out.println(squares + " of 2000 squares of 512 blocks touch a sandy beach");
    }
}
