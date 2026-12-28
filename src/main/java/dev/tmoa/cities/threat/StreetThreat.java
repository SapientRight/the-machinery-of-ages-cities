package dev.tmoa.cities.threat;

import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.core.Settlement;
import dev.tmoa.cities.world.Planners;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.TickTask;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Keeps streets and buildings dangerous: the bigger the settlement, the more infected close in, always out of sight. */
@EventBusSubscriber(modid = CitiesMod.ID)
public final class StreetThreat {
    /** Shared with the Outbreak mod; without that mod the tag is empty and zombies are counted instead. */
    private static final TagKey<EntityType<?>> CARRIERS =
            TagKey.create(Registries.ENTITY_TYPE, ResourceLocation.fromNamespaceAndPath("tmoa_outbreak", "carriers"));
    private static final int PERIOD = 60, RADIUS = 56;
    /** How often a spawner was used; every spawner placed with a building has this number. */
    public static final String CHARGES = "tmoa_cities_spawned";

    private StreetThreat() {
    }

    @SubscribeEvent
    static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || (player.tickCount + player.getId()) % PERIOD != 0
                || !CitiesConfig.STREET_THREAT.get()
                || player.isCreative() || player.isSpectator()) {
            return;
        }
        ServerLevel level = player.serverLevel();
        Planner planner = Planners.of(level);
        if (planner == null || level.getDifficulty() == Difficulty.PEACEFUL
                || !level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) {
            return;
        }
        Settlement s = planner.around(player.getBlockX(), player.getBlockZ());
        if (s == null || !s.abandoned || player.getY() < s.y - 12 || s.weight(player.getBlockX(), player.getBlockZ()) < 0.5F) {
            return;
        }
        int limit = limit(level, s), near = near(level, player.position());
        RandomSource random = level.random;
        int group = Math.min(limit - near, 1 + random.nextInt(1 + s.tier.rank));
        for (int tries = 0; tries < 12 && group > 0; tries++) {
            BlockPos pos = spot(level, player, random);
            if (pos != null && EntityType.ZOMBIE.spawn(level, pos, MobSpawnType.EVENT) != null) {
                group--;
            }
        }
    }

    private static int limit(ServerLevel level, Settlement s) {
        return (int) (s.tier.threat * CitiesConfig.THREAT_FACTOR.get() * (level.isDay() ? CitiesConfig.DAY_FACTOR.get() : 1));
    }

    private static int near(ServerLevel level, Vec3 at) {
        return level.getEntitiesOfClass(Mob.class, new AABB(at, at).inflate(RADIUS),
                mob -> mob.getType() == EntityType.ZOMBIE || mob.getType().is(CARRIERS)).size();
    }

    /** A dark place to stand, 20 to 44 blocks away and hidden from the player. Indoors counts as well as the street. */
    private static BlockPos spot(ServerLevel level, ServerPlayer player, RandomSource random) {
        float angle = random.nextFloat() * Mth.TWO_PI, distance = 20 + random.nextFloat() * 24;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(player.getX() + Mth.cos(angle) * distance,
                player.getY() + random.nextInt(13) - 3, player.getZ() + Mth.sin(angle) * distance);
        if (!level.isPositionEntityTicking(pos)) {
            return null;
        }
        for (int down = 0; down < 12; down++) {
            if (level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP)
                    && level.noCollision(EntityType.ZOMBIE.getSpawnAABB(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5))
                    && level.getFluidState(pos).isEmpty()) {
                if (level.getBrightness(LightLayer.BLOCK, pos) > 0) {
                    return null;
                }
                HitResult sight = level.clip(new ClipContext(player.getEyePosition(), Vec3.atCenterOf(pos.above()),
                        ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, player));
                return sight.getType() == HitResult.Type.MISS ? null : pos.immutable();
            }
            pos.move(0, -1, 0);
        }
        return null;
    }

    /** Spawners respect the same limit and burn out, so a building can be cleared for good. */
    @SubscribeEvent
    static void onSpawn(FinalizeSpawnEvent event) {
        if (event.getSpawnType() != MobSpawnType.SPAWNER || event.getSpawner() == null
                || !(event.getEntity().level() instanceof ServerLevel level)) {
            return;
        }
        BlockEntity spawner = event.getSpawner().left().orElse(null);
        Planner planner = Planners.of(level);
        if (spawner == null || planner == null) {
            return;
        }
        BlockPos pos = spawner.getBlockPos();
        Settlement s = planner.around(pos.getX(), pos.getZ());
        // Further down, only the spawners of deep basements are ours; the others belong to caves.
        if (s == null || pos.getY() < s.y - 12 && !spawner.getPersistentData().contains(CHARGES)) {
            return;
        }
        if (near(level, Vec3.atCenterOf(pos)) > limit(level, s) + 8) {
            event.setSpawnCancelled(true);
            return;
        }
        int charges = CitiesConfig.SPAWNER_CHARGES.get(), used = spawner.getPersistentData().getInt(CHARGES) + 1;
        spawner.getPersistentData().putInt(CHARGES, used);
        spawner.setChanged();
        if (charges > 0 && used >= charges) {
            // Not now: the spawner is still in the middle of its own tick.
            level.getServer().tell(new TickTask(level.getServer().getTickCount() + 1, () -> {
                if (level.isLoaded(pos) && level.getBlockEntity(pos) == spawner) {
                    level.removeBlock(pos, false);
                }
            }));
        }
    }
}
