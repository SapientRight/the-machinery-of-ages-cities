package dev.tmoa.cities.design;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

import java.util.ArrayList;
import java.util.List;

/**
 * A place in the world where a design is laid out or tried. Remembered with the world, so that saving and clearing
 * need no coordinates.
 *
 * @param name        the building it belongs to
 * @param trial       true for a finished look at a building, which cannot be saved
 * @param dimension   the world it lies in
 * @param area        everything the site changed
 * @param ground      height of the ground everything stands on
 * @param plots       the parts, where the blocks of each begin and how large they are
 * @param description what to write as the building's description with the first save; empty when it has one
 * @param backup      name of the file that holds the land as it was before
 */
record Site(String name, boolean trial, ResourceLocation dimension, BoundingBox area, int ground, List<Plot> plots, String description,
        String backup) {
    /** @param stamp fingerprint of the blocks when they were last laid out or saved, to see what a player changed */
    record Plot(String label, ResourceLocation id, BlockPos from, Vec3i size, int stamp) {
        Plot stamped(int fresh) {
            return new Plot(label, id, from, size, fresh);
        }

        BoundingBox box() {
            return BoundingBox.fromCorners(from, from.offset(size.getX() - 1, size.getY() - 1, size.getZ() - 1));
        }
    }

    /** After saving: the description is written and the plots are as the files have them. */
    Site saved(List<Plot> fresh) {
        return new Site(name, trial, dimension, area, ground, fresh, "", backup);
    }

    BlockPos corner() {
        return new BlockPos(area.minX(), area.minY(), area.minZ());
    }

    CompoundTag write() {
        CompoundTag tag = new CompoundTag();
        tag.putString("name", name);
        tag.putBoolean("trial", trial);
        tag.putString("dimension", dimension.toString());
        tag.putIntArray("area", new int[] {area.minX(), area.minY(), area.minZ(), area.maxX(), area.maxY(), area.maxZ()});
        tag.putInt("ground", ground);
        tag.putString("description", description);
        tag.putString("backup", backup);
        ListTag list = new ListTag();
        for (Plot p : plots) {
            CompoundTag plot = new CompoundTag();
            plot.putString("label", p.label);
            plot.putString("id", p.id.toString());
            plot.put("from", NbtUtils.writeBlockPos(p.from));
            plot.putIntArray("size", new int[] {p.size.getX(), p.size.getY(), p.size.getZ()});
            plot.putInt("stamp", p.stamp);
            list.add(plot);
        }
        tag.put("plots", list);
        return tag;
    }

    static Site read(CompoundTag tag) {
        int[] a = tag.getIntArray("area");
        List<Plot> plots = new ArrayList<>();
        for (Tag entry : tag.getList("plots", Tag.TAG_COMPOUND)) {
            CompoundTag p = (CompoundTag) entry;
            int[] size = p.getIntArray("size");
            plots.add(new Plot(p.getString("label"), ResourceLocation.parse(p.getString("id")),
                    NbtUtils.readBlockPos(p, "from").orElseThrow(), new Vec3i(size[0], size[1], size[2]), p.getInt("stamp")));
        }
        // Sites of version 1.2.0 do not say how high they stand.
        int ground = tag.contains("ground") ? tag.getInt("ground") : plots.isEmpty() ? a[1] + 1 : plots.get(plots.size() - 1).from().getY();
        return new Site(tag.getString("name"), tag.getBoolean("trial"), ResourceLocation.parse(tag.getString("dimension")),
                new BoundingBox(a[0], a[1], a[2], a[3], a[4], a[5]), ground, plots, tag.getString("description"), tag.getString("backup"));
    }
}
