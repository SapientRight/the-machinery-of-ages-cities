package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** All building sites of a world, saved with it. */
final class Sites extends SavedData {
    private static final Factory<Sites> FACTORY = new Factory<>(Sites::new, Sites::load);
    final List<Site> all = new ArrayList<>();

    static Sites of(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(FACTORY, "tmoa_cities_sites");
    }

    private static Sites load(CompoundTag tag, HolderLookup.Provider registries) {
        Sites sites = new Sites();
        for (Tag entry : tag.getList("sites", Tag.TAG_COMPOUND)) {
            try {
                sites.all.add(Site.read((CompoundTag) entry));
            } catch (RuntimeException e) {
                CitiesMod.LOGGER.error("Forgot a building site that cannot be read: {}", entry, e);
            }
        }
        return sites;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag list = new ListTag();
        all.forEach(s -> list.add(s.write()));
        tag.put("sites", list);
        return tag;
    }

    void add(Site site) {
        all.add(site);
        setDirty();
    }

    void replace(Site old, Site fresh) {
        all.set(all.indexOf(old), fresh);
        setDirty();
    }

    void remove(Site site) {
        all.remove(site);
        setDirty();
    }

    Site at(ServerLevel level, BlockPos pos) {
        return all.stream().filter(s -> s.dimension().equals(level.dimension().location()) && s.area().isInside(pos)).findFirst()
                .orElse(null);
    }

    /** The first site that shares ground with a space, or null. */
    Site across(ServerLevel level, BoundingBox space) {
        return all.stream().filter(s -> s.dimension().equals(level.dimension().location())
                && s.area().intersects(space.minX(), space.minZ(), space.maxX(), space.maxZ())).findFirst().orElse(null);
    }

    Site named(String name, boolean trial) {
        return all.stream().filter(s -> s.name().equals(name) && s.trial() == trial).findFirst().orElse(null);
    }

    /** The trial of a building, which is no loss, before its site; null when there is neither. */
    Site trialOrSite(String name, boolean trials) {
        return all.stream().filter(s -> s.name().equals(name) && (trials || !s.trial()))
                .max(Comparator.comparing(Site::trial)).orElse(null);
    }

    /** The site a player means without naming it: the one around them, otherwise the nearest in this world. */
    Site near(ServerLevel level, BlockPos pos, boolean trials) {
        return all.stream().filter(s -> (trials || !s.trial()) && s.dimension().equals(level.dimension().location()))
                .min(Comparator.comparingDouble(s -> distance(s, pos))).orElseThrow(() -> new DesignException("no_site"));
    }

    private static double distance(Site s, BlockPos pos) {
        int dx = Math.max(0, Math.max(s.area().minX() - pos.getX(), pos.getX() - s.area().maxX()));
        int dz = Math.max(0, Math.max(s.area().minZ() - pos.getZ(), pos.getZ() - s.area().maxZ()));
        return Math.hypot(dx, dz);
    }
}
