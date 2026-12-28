package dev.tmoa.cities.world;

import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Json;
import dev.tmoa.cities.core.OldLand;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.core.Settlement;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.fml.ModList;

import java.io.IOException;
import java.nio.file.Path;
import java.util.BitSet;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Function;

/**
 * What a world keeps from older versions of the mod: the distance between its settlements, and for every settlement that was
 * begun with an older version, which one that was. Looked up once after every update, before the first new chunk, and saved
 * with the world.
 */
final class KeptWorld extends SavedData {
    private static final Factory<KeptWorld> FACTORY = new Factory<>(KeptWorld::new, KeptWorld::load);
    private static final String FILE = "tmoa_cities_world", VERSION = "version", DISTANCE = "distance", BEGUN = "begun", LAND = "old_land";
    /** The last version that saved nothing about a world. */
    private static final int SILENT = 10200;
    /** The first version with lone places. One that reaches into older land would be cut off there. */
    private static final int LONELY = 10400;

    private int version, distance;
    private final Map<Long, Integer> begun = new TreeMap<>();
    private final Map<Long, BitSet> land = new TreeMap<>();

    /** @param planner a planner for what is known so far; only needed after an update */
    static KeptWorld of(ServerLevel level, Function<KeptWorld, Planner> planner) {
        KeptWorld known = level.getDataStorage().get(FACTORY, FILE);
        int now = Json.version(ModList.get().getModContainerById(CitiesMod.ID).orElseThrow().getModInfo().getVersion().toString());
        if (known != null && known.version >= now) {
            return known;
        }
        KeptWorld fresh = known == null ? new KeptWorld() : known;
        try {
            Path world = level.getServer().getWorldPath(LevelResource.ROOT);
            Path land = DimensionType.getStorageFolder(level.dimension(), world).resolve("region");
            boolean old = OldLand.any(land);
            if (known == null) {
                fresh.version = old ? SILENT : now;
                fresh.distance = CitiesConfig.distance(old);
            }
            if (old) {
                for (long city : OldLand.begun(planner.apply(fresh), land, fresh.version)) {
                    fresh.begun.putIfAbsent(city, fresh.version);
                }
                if (fresh.version < LONELY) {
                    fresh.land.putAll(OldLand.all(land));
                }
            }
        } catch (IOException | RuntimeException e) {
            CitiesMod.LOGGER.error("Cannot look at the old land of this world; settlements begun earlier may show a seam", e);
            fresh.distance = fresh.distance == 0 ? CitiesConfig.distance(true) : fresh.distance;
        }
        CitiesMod.LOGGER.info("Settlements of this world are {} blocks apart; {} begun with an older version stay as they are",
                fresh.distance, fresh.begun.size());
        fresh.version = now;
        level.getDataStorage().set(FILE, fresh);
        fresh.setDirty();
        // At once: after a crash the new land would otherwise be taken for old land.
        level.getDataStorage().save();
        return fresh;
    }

    /** Blocks from one cell of the settlement grid to the next. */
    int distance() {
        return distance;
    }

    /** The version a settlement was begun with. */
    int version(long spot) {
        return begun.getOrDefault(spot, Settlement.NEW);
    }

    /** Whether there was land here before lone places existed. */
    boolean seen(int minX, int minZ, int maxX, int maxZ) {
        return OldLand.touches(land, minX, minZ, maxX, maxZ);
    }

    private static KeptWorld load(CompoundTag tag, HolderLookup.Provider registries) {
        KeptWorld kept = new KeptWorld();
        kept.version = tag.getInt(VERSION);
        kept.distance = tag.getInt(DISTANCE);
        CompoundTag cities = tag.getCompound(BEGUN);
        for (String version : cities.getAllKeys()) {
            for (long city : cities.getLongArray(version)) {
                kept.begun.put(city, Integer.parseInt(version));
            }
        }
        CompoundTag land = tag.getCompound(LAND);
        for (String region : land.getAllKeys()) {
            kept.land.put(Long.parseLong(region), BitSet.valueOf(land.getLongArray(region)));
        }
        return kept;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt(VERSION, version);
        tag.putInt(DISTANCE, distance);
        CompoundTag cities = new CompoundTag();
        begun.values().stream().distinct().forEach(version -> cities.putLongArray(String.valueOf(version),
                begun.entrySet().stream().filter(e -> e.getValue().equals(version)).mapToLong(Map.Entry::getKey).toArray()));
        tag.put(BEGUN, cities);
        CompoundTag old = new CompoundTag();
        land.forEach((region, chunks) -> old.putLongArray(String.valueOf(region), chunks.toLongArray()));
        tag.put(LAND, old);
        return tag;
    }
}
