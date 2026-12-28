package dev.tmoa.cities.world;

import com.mojang.datafixers.util.Pair;
import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.core.Settlement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.structure.Structure;

/** Decides which other structures may start in the overworld. */
public final class StructureFilter {
    /** Villages of the game and of other mods; settlements take their place. */
    public static final TagKey<Structure> REPLACED = TagKey.create(Registries.STRUCTURE, CitiesMod.id("replaced"));

    private StructureFilter() {
    }

    public static boolean blocks(ChunkGenerator generator, Holder<Structure> structure, ChunkPos pos) {
        Planner planner = Planners.of(generator);
        if (planner == null) {
            return false;
        }
        if (structure.is(REPLACED)) {
            return CitiesConfig.REPLACE_VILLAGES.get();
        }
        if (structure.value().step() != GenerationStep.Decoration.SURFACE_STRUCTURES) {
            return false;
        }
        Settlement s = planner.settlement(planner.cell(pos.getMiddleBlockX()), planner.cell(pos.getMiddleBlockZ()));
        int minX = pos.getMinBlockX() - 48, minZ = pos.getMinBlockZ() - 48, maxX = pos.getMaxBlockX() + 48, maxZ = pos.getMaxBlockZ() + 48;
        return s != null && s.touches(minX, minZ, maxX, maxZ) || planner.hasRiver(minX, minZ, maxX, maxZ)
                || planner.lone(minX, minZ, maxX, maxZ) != null;
    }

    private static boolean replaces(ChunkGenerator generator) {
        return Planners.of(generator) != null && CitiesConfig.REPLACE_VILLAGES.get();
    }

    /** The nearest village of ours when only replaced villages are asked for; searching for those would take minutes and find nothing. */
    public static Pair<BlockPos, Holder<Structure>> locate(ChunkGenerator generator, HolderSet<Structure> wanted, BlockPos from) {
        if (wanted.size() == 0 || !replaces(generator) || !wanted.stream().allMatch(h -> h.is(REPLACED))) {
            return null;
        }
        Settlement s = Planners.of(generator).nearest(from.getX(), from.getZ(), "village", null, 24);
        return s == null ? null : Pair.of(new BlockPos(s.x, s.y, s.z), wanted.get(0));
    }

    /** What is left to search for once the replaced villages are taken out; a search for villages alone is answered by locate. */
    public static HolderSet<Structure> existing(ChunkGenerator generator, HolderSet<Structure> wanted) {
        if (!replaces(generator)) {
            return wanted;
        }
        var rest = wanted.stream().filter(h -> !h.is(REPLACED)).toList();
        return rest.isEmpty() || rest.size() == wanted.size() ? wanted : HolderSet.direct(rest);
    }
}
