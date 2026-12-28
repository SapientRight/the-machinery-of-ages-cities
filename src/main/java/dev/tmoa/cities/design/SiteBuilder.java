package dev.tmoa.cities.design;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.world.States;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

import java.util.ArrayList;
import java.util.List;

/**
 * Lays out all parts of a building side by side on level ground. A yellow frame and posts show how much of each part
 * is saved, a green line where its front is. All of that stands outside the saved space, so nobody has to clear it away.
 */
final class SiteBuilder {
    /** Free space between two parts, and the longest row before a new one is begun. */
    private static final int GAP = 6, ROW = 130;
    /** Blocks between the player and the site. */
    private static final int AHEAD = 4;
    /** A site is not dug deeper into a hillside than this. */
    private static final int DEEPEST_CUT = 40;

    private SiteBuilder() {
    }

    /** Builds south of the position, so that every front faces whoever asked for it. */
    static Site build(ServerLevel level, BlockPos feet, Blueprint plan, boolean confirmed) {
        Sites sites = Sites.of(level.getServer());
        if (sites.named(plan.name(), false) != null) {
            throw new DesignException("site_exists", plan.name());
        }
        int wide = 0, deep = 0, high = 0;
        for (Blueprint.Part part : plan.parts()) {
            wide = Math.max(wide, part.blocks().w + GAP);
            deep = Math.max(deep, part.blocks().d + GAP);
            high = Math.max(high, part.blocks().h);
        }
        int columns = Math.min(plan.parts().size(), Math.max(1, ROW / wide)), rows = (plan.parts().size() + columns - 1) / columns;
        int floor = feet.getY() - 1, west = feet.getX() - columns * wide / 2, north = feet.getZ() + AHEAD;
        BoundingBox wanted = new BoundingBox(west, floor - plan.sink(), north, west + columns * wide - 1, floor + high + 1,
                north + rows * deep - 1);
        BoundingBox area = room(level, sites, wanted, confirmed);

        String backup = Ground.keep(level, area);
        Ground.clear(level, new BoundingBox(area.minX(), floor + 1, area.minZ(), area.maxX(), area.maxY(), area.maxZ()));
        BlockPos.betweenClosed(area.minX(), floor, area.minZ(), area.maxX(), floor, area.maxZ())
                .forEach(pos -> Ground.put(level, pos, Blocks.LIGHT_GRAY_CONCRETE.defaultBlockState()));
        List<Site.Plot> plots = new ArrayList<>();
        for (int i = 0; i < plan.parts().size(); i++) {
            Blueprint.Part part = plan.parts().get(i);
            Template blocks = part.blocks();
            int sink = i == 0 || part.label().startsWith(Blueprint.GROUND) ? plan.sink() : 0;
            // Seen from the north the first part is on the left, which is east.
            BlockPos corner = new BlockPos(west + (columns - 1 - i % columns) * wide + GAP / 2, floor,
                    north + i / columns * deep + GAP / 2);
            fill(level, corner.below(sink), blocks);
            frame(level, corner, blocks.w, blocks.d, blocks.h - sink);
            label(level, corner, blocks.w, plan.name(), part.label());
            Vec3i size = new Vec3i(blocks.w, blocks.h, blocks.d);
            plots.add(new Site.Plot(part.label(), part.id(), corner.below(sink), size, SiteSaver.stamp(level, corner.below(sink), size)));
        }
        Site site = new Site(plan.name(), false, level.dimension().location(), area, floor, plots,
                plan.json() == null ? "" : plan.json().toString(), backup);
        sites.add(site);
        return site;
    }

    /** Checks that the space may be used, and returns it with everything on top that has to go. */
    static BoundingBox room(ServerLevel level, Sites sites, BoundingBox wanted, boolean confirmed) {
        if (wanted.minY() <= level.getMinBuildHeight() || wanted.maxY() >= level.getMaxBuildHeight() - 1) {
            throw new DesignException("no_height", level.getMinBuildHeight(), level.getMaxBuildHeight());
        }
        Site other = sites.across(level, wanted);
        if (other != null) {
            throw new DesignException("site_in_the_way", other.name());
        }
        // Loads the land first; asking for heights in land that is not loaded gives nonsense.
        for (int cx = wanted.minX() >> 4; cx <= wanted.maxX() >> 4; cx++) {
            for (int cz = wanted.minZ() >> 4; cz <= wanted.maxZ() >> 4; cz++) {
                level.getChunk(cx, cz);
            }
        }
        int top = wanted.maxY();
        for (int x = wanted.minX(); x <= wanted.maxX(); x++) {
            for (int z = wanted.minZ(); z <= wanted.maxZ(); z++) {
                top = Math.max(top, level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1);
            }
        }
        if (top > wanted.maxY() + DEEPEST_CUT) {
            throw new DesignException("too_steep");
        }
        BoundingBox area = new BoundingBox(wanted.minX(), wanted.minY(), wanted.minZ(), wanted.maxX(), top, wanted.maxZ());
        int built = confirmed ? 0 : Ground.built(level, area);
        if (built > 0) {
            throw new DesignException("not_empty", built);
        }
        return area;
    }

    /** Where a part leaves the land alone it gets structure voids, which are not saved. */
    private static void fill(ServerLevel level, BlockPos corner, Template blocks) {
        for (int y = 0; y < blocks.h; y++) {
            for (int z = 0; z < blocks.d; z++) {
                for (int x = 0; x < blocks.w; x++) {
                    Mat mat = blocks.get(x, y, z);
                    BlockPos pos = corner.offset(x, y, z);
                    Ground.put(level, pos, mat == null ? Blocks.STRUCTURE_VOID.defaultBlockState() : States.of(mat));
                    Object extra = mat == null ? null : blocks.data.get(blocks.index(x, y, z));
                    if (extra instanceof String kind) {
                        CompoundTag named = new CompoundTag();
                        named.putString("CustomName", "\"loot: " + kind + "\"");
                        extra = named;
                    }
                    if (extra instanceof CompoundTag data) {
                        BlockEntity entity = level.getBlockEntity(pos);
                        if (entity != null) {
                            entity.loadCustomOnly(data, level.registryAccess());
                            entity.setChanged();
                        }
                    }
                }
            }
        }
    }

    private static void frame(ServerLevel level, BlockPos corner, int w, int d, int h) {
        BlockState edge = Blocks.YELLOW_CONCRETE.defaultBlockState(), front = Blocks.LIME_CONCRETE.defaultBlockState();
        for (int x = -1; x <= w; x++) {
            Ground.put(level, corner.offset(x, 0, -1), front);
            Ground.put(level, corner.offset(x, 0, d), edge);
        }
        for (int z = 0; z < d; z++) {
            Ground.put(level, corner.offset(-1, 0, z), edge);
            Ground.put(level, corner.offset(w, 0, z), edge);
        }
        for (int y = 1; y < h; y++) {
            for (int x : new int[] {-1, w}) {
                Ground.put(level, corner.offset(x, y, -1), Blocks.LIME_STAINED_GLASS.defaultBlockState());
                Ground.put(level, corner.offset(x, y, d), Blocks.YELLOW_STAINED_GLASS.defaultBlockState());
            }
        }
    }

    private static void label(ServerLevel level, BlockPos corner, int w, String building, String part) {
        MutableComponent text = Component.literal(building + ": ").append(name(part)).append("\n").append(Texts.of("label.front"));
        Labels.put(level, corner.getX() + w / 2.0, corner.getY() + 3.2, corner.getZ() - 1.5, 1.6F, text);
    }

    /** "base", "floor_2", "roof" and "basement_2" the way people say it. */
    static MutableComponent name(String part) {
        return part.startsWith("ground_") ? Texts.of("label.ground", part.substring(7))
                : part.startsWith("basement_") ? Texts.of("label.deeper", part.substring(9))
                : part.startsWith("floor_") ? Texts.of("label.floor", part.substring(6)) : Texts.of("label." + part);
    }
}
