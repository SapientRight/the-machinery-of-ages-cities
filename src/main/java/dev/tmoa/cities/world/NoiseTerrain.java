package dev.tmoa.cities.world;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Terrain;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.neoforged.neoforge.common.Tags;

import java.util.concurrent.atomic.LongAdder;

/** Reads the shape of the land straight from the noise, without generating chunks. */
public final class NoiseTerrain implements Terrain {
    public static final LongAdder SAMPLES = new LongAdder(), NANOS = new LongAdder();
    /** Sandy beaches, other mods' included, and what is none of them although it may be called a beach: snow and stone. */
    private static final TagKey<Biome> BEACH = tag("beach"), NO_BEACH = tag("no_beach");
    private final LevelHeightAccessor level;
    private final ChunkGenerator generator;
    private final RandomState random;
    /** Depth below the overall shape of the land; null for worlds that are not made of noise. */
    private final DensityFunction shape;
    private static final int LOOK = 64, BLOCKS = 128;
    /** Where the biome of the land is read. */
    private static final int ABOVE = 80;
    private final boolean fast;

    NoiseTerrain(ServerLevel level) {
        this(level, level.getChunkSource().getGenerator(), level.getChunkSource().randomState());
    }

    /** Public so that the land can be measured without a running game. */
    public NoiseTerrain(LevelHeightAccessor level, ChunkGenerator generator, RandomState random) {
        this.level = level;
        this.generator = generator;
        this.random = random;
        this.shape = generator instanceof NoiseBasedChunkGenerator ? random.router().depth() : null;
        this.fast = shape != null && straight();
    }

    @Override
    public int ground(int x, int z) {
        long start = System.nanoTime();
        int y = fast ? quick(x, z) : exact(x, z);
        SAMPLES.increment();
        NANOS.add(System.nanoTime() - start);
        return y;
    }

    /** The real height before caves, which costs the game a whole column of noise. */
    int exact(int x, int z) {
        return generator.getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, random) - 1;
    }

    /**
     * The height without small bumps. Depth is zero at the surface and falls by a fixed amount per block, so a single
     * look at it gives the height: far quicker than the exact way and close enough to plan with.
     */
    private int quick(int x, int z) {
        // The noise left out here raises real land by about two blocks.
        return Mth.clamp((int) Math.floor(LOOK + depth(x, LOOK, z) * BLOCKS) + 2, level.getMinBuildHeight(), level.getMaxBuildHeight() - 1);
    }

    private double depth(int x, int y, int z) {
        return shape.compute(new DensityFunction.SinglePointContext(x, y, z));
    }

    /** Another mod may bend the depth function; then only the exact way is right. */
    private boolean straight() {
        for (int i = 0; i < 4; i++) {
            if (Math.abs(depth(i * 777, 0, i * 555) - depth(i * 777, BLOCKS, i * 555) - 1) > 0.001) {
                CitiesMod.LOGGER.info("Unusual terrain: settlement planning uses the slower exact heights");
                return false;
            }
        }
        return true;
    }

    /** Compares both ways on a grid of points, for /cities stats. */
    public String check(int x, int z) {
        double sum = 0, off = 0;
        int worst = 0, count = 0;
        long quick = 0, exact = 0;
        for (int dx = -5; dx < 5; dx++) {
            for (int dz = -5; dz < 5; dz++, count++) {
                long a = System.nanoTime();
                int fast = ground(x + dx * 150, z + dz * 150);
                long b = System.nanoTime();
                int real = exact(x + dx * 150, z + dz * 150);
                exact += System.nanoTime() - b;
                quick += b - a;
                off += fast - real;
                sum += Math.abs(fast - real);
                worst = Math.max(worst, Math.abs(fast - real));
            }
        }
        return String.format(java.util.Locale.ROOT, "quick height %.3f ms, exact %.3f ms, average error %.1f, bias %.1f, worst %d",
                quick / 1e6 / count, exact / 1e6 / count, sum / count, off / count, worst);
    }

    @Override
    public String climate(int x, int z) {
        Holder<Biome> biome = biome(x, ABOVE, z);
        if (biome.is(BiomeTags.IS_OCEAN) || biome.is(BiomeTags.IS_RIVER) || biome.is(BiomeTags.IS_BEACH)) {
            return "ocean";
        }
        if (biome.is(Tags.Biomes.IS_MOUNTAIN_PEAK)) {
            return "mountain";
        }
        if (biome.is(BiomeTags.IS_BADLANDS)) {
            return "badlands";
        }
        if (biome.is(Tags.Biomes.IS_DESERT)) {
            return "desert";
        }
        if (biome.is(Tags.Biomes.IS_SNOWY) || biome.is(Tags.Biomes.IS_ICY)) {
            return "snow";
        }
        if (biome.is(BiomeTags.IS_TAIGA)) {
            return "taiga";
        }
        if (biome.is(BiomeTags.IS_SAVANNA)) {
            return "savanna";
        }
        if (biome.is(BiomeTags.IS_JUNGLE)) {
            return "jungle";
        }
        return biome.is(Tags.Biomes.IS_SWAMP) ? "swamp" : "temperate";
    }

    @Override
    public boolean wooded(int x, int z) {
        Holder<Biome> biome = biome(x, ABOVE, z);
        return biome.is(BiomeTags.IS_FOREST) || biome.is(BiomeTags.IS_TAIGA) || biome.is(BiomeTags.IS_JUNGLE);
    }

    @Override
    public String shore(int x, int z) {
        Holder<Biome> biome = biome(x, seaLevel(), z);
        return biome.is(BEACH) && !biome.is(NO_BEACH) ? "beach" : biome.is(BiomeTags.IS_OCEAN) ? "sea" : "";
    }

    private static TagKey<Biome> tag(String name) {
        return TagKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath(CitiesMod.ID, name));
    }

    private Holder<Biome> biome(int x, int y, int z) {
        return generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(y), QuartPos.fromBlock(z), random.sampler());
    }

    @Override
    public int seaLevel() {
        return generator.getSeaLevel();
    }
}
