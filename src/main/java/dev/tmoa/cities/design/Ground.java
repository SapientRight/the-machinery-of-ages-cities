package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.neoforge.common.Tags;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;

/** Changes a piece of land and puts it back the way it was. */
final class Ground {
    /** Blocks are set as they are: neighbours do not react and nothing drops. */
    private static final int QUIET = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;

    /** Stone and minerals of the land that no common tag names, those of other mods included. */
    private static final TagKey<Block> NATURAL = TagKey.create(Registries.BLOCK, CitiesMod.id("natural_ground"));

    private Ground() {
    }

    static void put(ServerLevel level, BlockPos pos, BlockState state) {
        BlockState old = level.getBlockState(pos);
        if (old == state) {
            return;
        }
        if (old.hasBlockEntity()) {
            // Without this a chest would spill what is in it.
            level.removeBlockEntity(pos);
        }
        level.setBlock(pos, state, QUIET);
    }

    /** How many blocks in this space look as if somebody had put them there. */
    static int built(ServerLevel level, BoundingBox box) {
        int count = 0;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = box.minY(); y <= box.maxY(); y++) {
            for (int z = box.minZ(); z <= box.maxZ(); z++) {
                for (int x = box.minX(); x <= box.maxX(); x++) {
                    BlockState state = level.getBlockState(pos.set(x, y, z));
                    if (!state.isAir() && !natural(level, pos, state)) {
                        count++;
                    }
                }
            }
        }
        return count;
    }

    private static boolean natural(ServerLevel level, BlockPos pos, BlockState state) {
        if (state.hasBlockEntity()) {
            return false;
        }
        return state.getCollisionShape(level, pos).isEmpty() || state.is(BlockTags.OVERWORLD_CARVER_REPLACEABLES) || state.is(NATURAL)
                || state.is(BlockTags.LOGS)
                || state.is(BlockTags.LEAVES) || state.is(BlockTags.ICE) || state.is(BlockTags.SNOW) || state.is(Tags.Blocks.ORES)
                || state.is(Blocks.CACTUS) || state.is(Blocks.BAMBOO) || state.is(Blocks.CLAY) || state.is(Blocks.LILY_PAD)
                        || state.is(Blocks.MOSS_CARPET)
                || state.is(Blocks.PUMPKIN) || state.is(Blocks.MELON) || state.is(Blocks.RED_MUSHROOM_BLOCK)
                || state.is(Blocks.BROWN_MUSHROOM_BLOCK)
                || state.is(Blocks.MUSHROOM_STEM) || state.is(Blocks.BEDROCK) || state.is(Blocks.MAGMA_BLOCK) || state.is(Blocks.OBSIDIAN);
    }

    static void clear(ServerLevel level, BoundingBox box) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = box.maxY(); y >= box.minY(); y--) {
            for (int z = box.minZ(); z <= box.maxZ(); z++) {
                for (int x = box.minX(); x <= box.maxX(); x++) {
                    put(level, pos.set(x, y, z), Blocks.AIR.defaultBlockState());
                }
            }
        }
    }

    private static Path file(MinecraftServer server, String backup) {
        return server.getWorldPath(LevelResource.ROOT).resolve(CitiesMod.ID).resolve("sites").resolve(UUID.fromString(backup) + ".nbt");
    }

    /** Stores the land and returns the name of the backup. Nothing is changed when that fails. */
    static String keep(ServerLevel level, BoundingBox box) {
        int top = box.maxY();
        while (top > box.minY() && empty(level, box, top)) {
            top--;
        }
        StructureTemplate land = new StructureTemplate();
        land.fillFromWorld(level, new BlockPos(box.minX(), box.minY(), box.minZ()), box.getLength().offset(1, top - box.maxY() + 1, 1),
                false, null);
        String name = UUID.randomUUID().toString();
        Path file = file(level.getServer(), name);
        try {
            Files.createDirectories(file.getParent());
            NbtIo.writeCompressed(land.save(new CompoundTag()), file);
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot write {}", file, e);
            throw new DesignException("cannot_write", String.valueOf(e.getMessage()));
        }
        return name;
    }

    private static boolean empty(ServerLevel level, BoundingBox box, int y) {
        return BlockPos.betweenClosedStream(box.minX(), y, box.minZ(), box.maxX(), y, box.maxZ())
                .allMatch(pos -> level.getBlockState(pos).isAir());
    }

    static void restore(ServerLevel level, BoundingBox box, String backup) {
        Path file = file(level.getServer(), backup);
        StructureTemplate land = new StructureTemplate();
        try {
            land.load(level.registryAccess().lookupOrThrow(Registries.BLOCK), NbtIo.readCompressed(file, NbtAccounter.unlimitedHeap()));
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot read {}", file, e);
            throw new DesignException("backup_lost", String.valueOf(e.getMessage()));
        }
        clear(level, box);
        BlockPos corner = new BlockPos(box.minX(), box.minY(), box.minZ());
        StructurePlaceSettings exact = new StructurePlaceSettings().setKnownShape(true).setIgnoreEntities(true)
                .setLiquidSettings(LiquidSettings.IGNORE_WATERLOGGING);
        land.placeInWorld(level, corner, corner, exact, level.random, QUIET);
        try {
            Files.deleteIfExists(file);
        } catch (IOException e) {
            CitiesMod.LOGGER.warn("Cannot delete the used backup {}", file, e);
        }
    }
}
