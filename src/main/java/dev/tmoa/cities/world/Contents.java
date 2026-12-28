package dev.tmoa.cities.world;

import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Painter;
import dev.tmoa.cities.core.Rand;
import dev.tmoa.cities.core.Settlement;
import dev.tmoa.cities.threat.StreetThreat;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.storage.loot.LootTable;

/** Decides what is left in cupboards, where infected nest and which villages still have people. */
public final class Contents {
    private Contents() {
    }

    public static void fill(WorldGenLevel level, Painter painter) {
        Settlement s = painter.settlement;
        if (s == null) {
            return;
        }
        painter.extras.forEach(extra -> write(level, painter, extra));
        for (Painter.Mark mark : painter.marks) {
            Mat mat = painter.get(mark.x(), mark.y(), mark.z());
            if (mat == null || !inner(painter, mark.x(), mark.z())) {
                continue;
            }
            BlockPos pos = new BlockPos(mark.x(), mark.y(), mark.z());
            float luck = Rand.unit(mark.luck());
            if (mat.kind == Mat.Kind.SPAWNER) {
                if (s.abandoned && luck < s.tier.spawners * CitiesConfig.SPAWNER_FACTOR.get()) {
                    nest(level, pos, s.tier);
                } else {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
                }
            } else if (mat.kind == Mat.Kind.CONTAINER) {
                double keep = s.tier.loot * CitiesConfig.LOOT_FACTOR.get();
                if (luck < keep) {
                    loot(level, pos, "chests/" + mark.category() + "/" + grade(s.tier), mark.luck());
                } else if (luck > keep + s.tier.emptyContainers) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
                }
            } else if (s.abandoned && luck < 0.4F * s.tier.loot * CitiesConfig.LOOT_FACTOR.get()) {
                // Kitchen drawers, fridges and cabinets.
                boolean kitchen = mat.id.contains("kitchen") || mat.id.contains("fridge") || mat.id.contains("freezer");
                loot(level, pos, kitchen ? "storage/kitchen" : "storage/home", mark.luck());
            }
        }
        if (!s.abandoned) {
            for (int[] bed : painter.beds) {
                if (inner(painter, bed[0], bed[2]) && Rand.at(s.seed ^ 0xBED, bed[0], bed[1], bed[2]) < 0.75F) {
                    settle(level, new BlockPos(bed[0], bed[1], bed[2]));
                }
            }
        }
    }

    /** Gives a sign its text or a banner its pattern, unless the block fell victim to time. */
    private static void write(WorldGenLevel level, Painter painter, Painter.Extra extra) {
        if (inner(painter, extra.x(), extra.z()) && painter.get(extra.x(), extra.y(), extra.z()) == extra.mat()) {
            BlockEntity entity = level.getBlockEntity(new BlockPos(extra.x(), extra.y(), extra.z()));
            if (entity != null) {
                entity.loadCustomOnly((CompoundTag) extra.data(), level.registryAccess());
            }
        }
    }

    private static boolean inner(Painter p, int x, int z) {
        return x > p.x0 && z > p.z0 && x < p.x0 + Painter.S - 1 && z < p.z0 + Painter.S - 1;
    }

    /** Loot improves in three steps: rural, city, metro. */
    private static String grade(Library.Tier tier) {
        return tier.rank <= 1 ? "rural" : tier.rank <= 3 ? "city" : "metro";
    }

    private static void loot(WorldGenLevel level, BlockPos pos, String table, long seed) {
        if (level.getBlockEntity(pos) instanceof RandomizableContainerBlockEntity container) {
            ResourceKey<LootTable> key = ResourceKey.create(Registries.LOOT_TABLE, CitiesMod.id(table));
            container.setLootTable(key, seed);
        }
    }

    private static void nest(WorldGenLevel level, BlockPos pos, Library.Tier tier) {
        BlockEntity entity = level.getBlockEntity(pos);
        if (!(entity instanceof SpawnerBlockEntity)) {
            return;
        }
        CompoundTag tag = new CompoundTag(), data = new CompoundTag(), mob = new CompoundTag(), rules = new CompoundTag();
        mob.putString("id", "minecraft:zombie");
        rules.put("block_light_limit", range(7));
        rules.put("sky_light_limit", range(15));
        data.put("entity", mob);
        data.put("custom_spawn_rules", rules);
        tag.put("SpawnData", data);
        tag.putShort("Delay", (short) 40);
        tag.putShort("MinSpawnDelay", (short) 300);
        tag.putShort("MaxSpawnDelay", (short) 800);
        tag.putShort("SpawnCount", (short) (tier.rank >= 4 ? 3 : 2));
        tag.putShort("MaxNearbyEntities", (short) (tier.rank >= 4 ? 6 : 4));
        tag.putShort("RequiredPlayerRange", (short) 16);
        tag.putShort("SpawnRange", (short) 4);
        entity.loadCustomOnly(tag, level.registryAccess());
        entity.getPersistentData().putInt(StreetThreat.CHARGES, 0);
    }

    private static CompoundTag range(int max) {
        CompoundTag tag = new CompoundTag();
        tag.putInt("min_inclusive", 0);
        tag.putInt("max_inclusive", max);
        return tag;
    }

    private static void settle(WorldGenLevel level, BlockPos bed) {
        Villager villager = EntityType.VILLAGER.create(level.getLevel());
        if (villager != null) {
            villager.moveTo(bed.getX() + 0.5, bed.getY() + 0.6, bed.getZ() + 0.5, 0, 0);
            villager.setPersistenceRequired();
            villager.finalizeSpawn(level, level.getCurrentDifficultyAt(bed), MobSpawnType.STRUCTURE, null);
            level.addFreshEntityWithPassengers(villager);
        }
    }
}
