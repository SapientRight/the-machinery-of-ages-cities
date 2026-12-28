package dev.tmoa.cities.design;

import com.google.gson.JsonParser;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.world.Templates;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Turns the blocks of a building site into the files of a design. */
final class SiteSaver {
    private SiteSaver() {
    }

    /** Writes the parts that were changed, all of them the first time, and returns how many. */
    static int save(ServerLevel level, Site site) {
        boolean first = !site.description().isEmpty();
        Map<Site.Plot, CompoundTag> changed = new LinkedHashMap<>();
        List<Site.Plot> fresh = new ArrayList<>();
        for (int i = 0; i < site.plots().size(); i++) {
            Site.Plot plot = site.plots().get(i);
            CompoundTag blocks = scan(level, plot.from(), plot.size());
            int stamp = stamp(blocks);
            if (first || stamp != plot.stamp()) {
                boolean below = Blueprint.isBasement(plot.label());
                // Ground floors to choose from keep one height, whatever stands in them.
                boolean top = !below && !choice(site) && (i == site.plots().size() - 1
                        || Blueprint.isBasement(site.plots().get(i + 1).label()));
                // What lies on a basement is the ground floor, or the storey before it in the row.
                Site.Plot over = site.plots().get(plot.label().equals(Blueprint.BASEMENT) || !below ? 0 : i - 1);
                CompoundTag part = trimmed(level, plot, blocks, top);
                changed.put(plot, below ? onlyOpenings(level, part, plot.from(), plot.size(), over.from()) : part);
            }
            fresh.add(plot.stamped(stamp));
        }
        if (changed.isEmpty()) {
            throw new DesignException("nothing_changed", site.name());
        }
        // Everything is checked before the first file is touched.
        changed.forEach((plot, blocks) -> DesignFiles.writePart(plot.id(), blocks));
        if (first) {
            DesignFiles.writeJson("building", site.name(), JsonParser.parseString(site.description()).getAsJsonObject());
        }
        Sites.of(level.getServer()).replace(site, site.saved(fresh));
        return changed.size();
    }

    /** Whether the uppermost parts of the building are several ground floors, of which each copy gets one. */
    private static boolean choice(Site site) {
        List<String> labels = site.plots().stream().map(Site.Plot::label).toList();
        return labels.contains(Blueprint.GROUND + 2) && !labels.contains("floor_1") && !labels.contains("roof");
    }

    /** Names of the parts that differ from the files. */
    static boolean unsaved(ServerLevel level, Site site) {
        return site.plots().stream().anyMatch(plot -> stamp(level, plot.from(), plot.size()) != plot.stamp());
    }

    static int stamp(ServerLevel level, BlockPos from, Vec3i size) {
        return stamp(scan(level, from, size));
    }

    /** A clipboard of Create sets "written" by itself soon after it was placed; that is no work of the player. */
    private static int stamp(CompoundTag blocks) {
        CompoundTag tag = blocks.copy();
        for (Tag state : tag.getList("palette", Tag.TAG_COMPOUND)) {
            ((CompoundTag) state).getCompound("Properties").remove("written");
        }
        return tag.hashCode();
    }

    /** The blocks as a structure file. Contents of chests and machines stay out: the generator decides about those. */
    static CompoundTag scan(ServerLevel level, BlockPos from, Vec3i size) {
        StructureTemplate template = new StructureTemplate();
        template.fillFromWorld(level, from, size, false, Blocks.STRUCTURE_VOID);
        CompoundTag tag = template.save(new CompoundTag());
        ListTag palette = tag.getList("palette", Tag.TAG_COMPOUND);
        for (Tag entry : tag.getList("blocks", Tag.TAG_COMPOUND)) {
            CompoundTag block = (CompoundTag) entry;
            if (block.contains("nbt") && !Templates.keepsData(palette.getCompound(block.getInt("state")).getString("Name"))) {
                // The name of a chest may say what it is stocked with.
                String name = block.getCompound("nbt").getString("CustomName");
                block.remove("nbt");
                if (Template.kind(name) != null) {
                    CompoundTag named = new CompoundTag();
                    named.putString("CustomName", name);
                    block.put("nbt", named);
                }
            }
        }
        return tag;
    }

    /**
     * The uppermost layer of a basement is the floor of the storey above, which belongs to that storey. Only the way
     * through is kept: air, ladders, stairs and trapdoors.
     *
     * @param base where the lowest layer of the storey above begins, or null when it is not at hand
     */
    static CompoundTag onlyOpenings(ServerLevel level, CompoundTag blocks, BlockPos from, Vec3i size, BlockPos base) {
        blocks.getList("blocks", Tag.TAG_COMPOUND).removeIf(entry -> {
            ListTag at = ((CompoundTag) entry).getList("pos", Tag.TAG_INT);
            if (at.getInt(1) != size.getY() - 1) {
                return false;
            }
            BlockPos pos = from.offset(at.getInt(0), at.getInt(1), at.getInt(2));
            BlockState here = level.getBlockState(pos);
            return here.isCollisionShapeFullBlock(level, pos)
                    || base != null && here.is(level.getBlockState(base.offset(at.getInt(0), 0, at.getInt(2))).getBlock());
        });
        return blocks;
    }

    /** Leaves out the empty air over the uppermost part, which would count as height of the building. */
    private static CompoundTag trimmed(ServerLevel level, Site.Plot plot, CompoundTag blocks, boolean top) {
        int highest = -1;
        for (BlockPos pos : BlockPos.betweenClosed(plot.from(), plot.from()
                .offset(plot.size().getX() - 1, plot.size().getY() - 1, plot.size().getZ() - 1))) {
            if (!level.getBlockState(pos).isAir() && !level.getBlockState(pos).is(Blocks.STRUCTURE_VOID)) {
                highest = Math.max(highest, pos.getY() - plot.from().getY());
            }
        }
        if (highest < 0) {
            throw new DesignException("empty_part", SiteBuilder.name(plot.label()));
        }
        return !top || highest == plot.size().getY() - 1 ? blocks
                : scan(level, plot.from(), new Vec3i(plot.size().getX(), highest + 1, plot.size().getZ()));
    }
}
