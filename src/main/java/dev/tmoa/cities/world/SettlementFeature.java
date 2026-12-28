package dev.tmoa.cities.world;

import com.mojang.serialization.Codec;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Painter;
import dev.tmoa.cities.core.Planner;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.LongAdder;

/** Writes the settlement and road parts of one chunk. Runs after the ores, so no ore ends up in a wall. */
public final class SettlementFeature extends Feature<NoneFeatureConfiguration> {
    /** For /cities stats: how many chunks were looked at and drawn, and the time that took. */
    public static final LongAdder CHUNKS = new LongAdder(), DRAWN = new LongAdder(), NANOS = new LongAdder(), DRAWN_NANOS = new LongAdder();
    private static final ThreadLocal<Painter> PAINTER = new ThreadLocal<>();

    private static final AtomicBoolean FAILED = new AtomicBoolean();

    public SettlementFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    /** A faulty design from a data pack must not make a world impossible to open, so its chunk just stays as it is. */
    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        try {
            return draw(context);
        } catch (RuntimeException e) {
            if (FAILED.compareAndSet(false, true)) {
                CitiesMod.LOGGER.error("Cannot draw a settlement at {}; later failures are only counted as warnings", context.origin(), e);
            } else {
                CitiesMod.LOGGER.warn("Cannot draw a settlement at {}: {}", context.origin(), e.toString());
            }
            return false;
        }
    }

    private boolean draw(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        Planner planner = Planners.of(level.getLevel());
        if (planner == null) {
            return false;
        }
        long start = System.nanoTime();
        Painter painter = PAINTER.get();
        if (painter == null || painter.minY != level.getMinBuildHeight() || painter.height != level.getHeight()) {
            painter = new Painter(level.getMinBuildHeight(), level.getHeight());
            PAINTER.set(painter);
        }
        int cx = context.origin().getX() >> 4, cz = context.origin().getZ() >> 4;
        painter.reset(cx, cz);
        boolean drawn = false;
        if (painter.wanted(planner)) {
            survey(level, painter);
            drawn = painter.paint(planner);
            if (drawn) {
                write(level, painter);
                Contents.fill(level, painter);
            }
        }
        long time = System.nanoTime() - start;
        CHUNKS.increment();
        NANOS.add(time);
        if (drawn) {
            DRAWN.increment();
            DRAWN_NANOS.add(time);
        }
        return drawn;
    }

    /** Takes down what the painter has to know about the land as it is now. */
    private static void survey(WorldGenLevel level, Painter painter) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int iz = 0; iz < Painter.S; iz++) {
            for (int ix = 0; ix < Painter.S; ix++) {
                int c = iz * Painter.S + ix, x = painter.x0 + ix, z = painter.z0 + iz;
                int ground = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1;
                painter.ground[c] = ground;
                painter.top[c] = Math.max(ground, level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1);
                BlockState surface = level.getBlockState(pos.set(x, ground, z));
                boolean wet = !level.getFluidState(pos.set(x, ground + 1, z)).isEmpty();
                painter.skin[c] = wet || !surface.isCollisionShapeFullBlock(level, pos.set(x, ground, z)) ? null : States.mat(surface);
            }
        }
    }

    /** Copies the painted blocks into the chunk, straight past everything that only matters for a chunk players can see. */
    private static void write(WorldGenLevel level, Painter painter) {
        ChunkAccess chunk = level.getChunk(painter.x0 + 1 >> 4, painter.z0 + 1 >> 4);
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = painter.low; y <= painter.high; y++) {
            for (int z = painter.z0 + 1; z < painter.z0 + Painter.S - 1; z++) {
                for (int x = painter.x0 + 1; x < painter.x0 + Painter.S - 1; x++) {
                    Mat mat = painter.get(x, y, z);
                    if (mat == null) {
                        continue;
                    }
                    BlockState state = States.of(mat), old = chunk.getBlockState(pos.set(x, y, z));
                    if (state == old || state.isAir() && old.isAir()) {
                        continue;
                    }
                    if (old.hasBlockEntity()) {
                        chunk.removeBlockEntity(pos);
                    }
                    if (States.hasData(state) || PoiTypes.hasPoi(state)) {
                        level.setBlock(pos.immutable(), state, Block.UPDATE_CLIENTS);
                    } else {
                        chunk.setBlockState(pos, state, false);
                    }
                }
            }
        }
    }
}
