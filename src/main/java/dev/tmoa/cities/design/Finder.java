package dev.tmoa.cities.design;

import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Lone;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.core.Placed;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.core.Settlement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;

import java.util.List;
import java.util.Set;

/** Looks for the nearest place where something new will really be found, which is only land that nobody has seen yet. */
public final class Finder {
    /** How many cells around the player are searched. */
    public static final int RINGS = 24;
    /** The same for lone places, in blocks. */
    public static final int REACH = 24 * Planner.CELL;
    /** Distance to a building, far enough to see it and still on its street. */
    private static final int STEPS = 5;
    /** States of a chunk before anything was built in it. */
    private static final Set<String> UNTOUCHED = Set.of("empty", "structure_starts", "structure_references", "biomes", "noise",
            "surface", "carvers");

    private Finder() {
    }

    /**
     * @param at  a spot in front of the building, or the centre when a whole city was wanted
     * @param yaw where to look from there
     */
    public record Find(Settlement settlement, BlockPos at, float yaw) {
        public static Find centre(Settlement s) {
            return new Find(s, new BlockPos(s.x, s.surface(s.x, s.z) + 1, s.z), 0);
        }

        /** Steps back from the front door, on whichever side that is. */
        private static Find front(Settlement s, Placed p) {
            int x = p.x + p.w / 2, z = p.z + p.d / 2, y = p.y + p.building.sink + 1;
            return switch (p.rot & 3) {
                case 0 -> new Find(s, new BlockPos(x, y, p.z - STEPS), 0);
                case 1 -> new Find(s, new BlockPos(p.x + p.w - 1 + STEPS, y, z), 90);
                case 2 -> new Find(s, new BlockPos(x, y, p.z + p.d - 1 + STEPS), 180);
                default -> new Find(s, new BlockPos(p.x - STEPS, y, z), -90);
            };
        }

        /** In front of the first building of a lone place. */
        public static Find lone(Lone lone) {
            return lone == null ? null : front(lone.ground, lone.buildings.get(0));
        }
    }

    /** Null when there is none within reach. Slow, so not for the server thread. */
    public static Find building(ServerLevel level, Planner planner, BlockPos from, String building) {
        List<Library.Building> places = planner.library.buildings.values().stream().filter(b -> b.name.equals(building) && !b.isProp())
                .toList();
        Placed[] found = new Placed[1];
        Settlement s = planner.nearest(from.getX(), from.getZ(), RINGS,
                tier -> tier != null && planner.library.styles.values().stream()
                        .anyMatch(style -> style.tiers.contains(tier.name) && stands(places, tier, style)),
                place -> stands(places, place.tier, place.style) && (found[0] = in(level, place, building, found[0])) != null
                        && inside(place, found[0]));
        Lone lone = lone(level, planner, from, building);
        if (s == null || lone != null && from.distSqr(new BlockPos(lone.ground.x, from.getY(), lone.ground.z))
                < from.distSqr(new BlockPos(s.x, from.getY(), s.z))) {
            return lone == null ? null
                    : Find.front(lone.ground, lone.buildings.stream().filter(p -> p.building.name.equals(building)).findFirst().orElseThrow());
        }
        return Find.front(s, found[0]);
    }

    private static Lone lone(ServerLevel level, Planner planner, BlockPos from, String building) {
        List<Place> places = planner.library.placesOf(building);
        return places.isEmpty() ? null : planner.wilds.nearest(from.getX(), from.getZ(), places::contains,
                lone -> lone.buildings.stream().anyMatch(p -> p.building.name.equals(building)
                        && untouched(level, p.x, p.z, p.x + p.w - 1, p.z + p.d - 1)), REACH);
    }

    public static Find city(ServerLevel level, Planner planner, BlockPos from, String city) {
        Set<String> sizes = planner.library.styles.get(city).tiers;
        int lowest = sizes.stream().map(planner.library::tier).filter(t -> t != null).mapToInt(t -> t.rank).min().orElse(0);
        // A city that finds no room comes out one size smaller, so larger wishes count too.
        Settlement s = planner.nearest(from.getX(), from.getZ(), RINGS, tier -> tier != null && tier.rank >= lowest,
                place -> place.style.name.equals(city) && untouched(level, place.x - 24, place.z - 24, place.x + 24, place.z + 24));
        return s == null ? null : Find.centre(s);
    }

    private static boolean stands(List<Library.Building> places, Library.Tier tier, Library.Style style) {
        return places.stream().anyMatch(b -> b.inTier(tier.name, style) && b.goes(style));
    }

    private static boolean inside(Settlement s, Placed p) {
        return s.touches(p.x, p.z, p.x, p.z);
    }

    /** One such building on untouched land in this settlement, otherwise what was found before. */
    private static Placed in(ServerLevel level, Settlement place, String building, Placed before) {
        for (Placed p : place.layout().buildings) {
            if (p.building.name.equals(building) && untouched(level, p.x, p.z, p.x + p.w - 1, p.z + p.d - 1)) {
                return p;
            }
        }
        return before;
    }

    static boolean untouched(ServerLevel level, int minX, int minZ, int maxX, int maxZ) {
        for (int cx = SectionPos.blockToSectionCoord(minX); cx <= SectionPos.blockToSectionCoord(maxX); cx++) {
            for (int cz = SectionPos.blockToSectionCoord(minZ); cz <= SectionPos.blockToSectionCoord(maxZ); cz++) {
                if (level.getChunkSource().hasChunk(cx, cz) || !level.getChunkSource().chunkMap.read(new ChunkPos(cx, cz)).join()
                        .map(tag -> UNTOUCHED.contains(tag.getString("Status").replace("minecraft:", ""))).orElse(true)) {
                    return false;
                }
            }
        }
        return true;
    }
}
