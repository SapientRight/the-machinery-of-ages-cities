package dev.tmoa.cities.client;

import com.mrcrayfish.furniture.refurbished.blockentity.PlateBlockEntity;
import com.mrcrayfish.furniture.refurbished.blockentity.fluid.FluidContainer;
import com.mrcrayfish.furniture.refurbished.blockentity.fluid.IFluidContainerBlock;
import com.mrcrayfish.furniture.refurbished.client.LinkHandler;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.BasinBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.BathBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.ComputerBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.ElectricBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.KitchenSinkBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.PlateBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.TelevisionBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.client.renderer.blockentity.ToiletBlockEntityRenderer;
import com.mrcrayfish.furniture.refurbished.electricity.IModuleNode;
import dev.tmoa.cities.CitiesMod;
import java.util.Iterator;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Lamps and appliances without power, dry sinks and empty plates draw nothing beyond their block model, yet each one is handled in
 * every frame. A mega city has tens of thousands of them. They are left out of their chunk section until they have something to show.
 */
@EventBusSubscriber(modid = CitiesMod.ID, value = Dist.CLIENT)
public final class SleepingFurniture {
    /** How far a wrench in the hand wakes appliances, and how many sleepers are looked at in one tick. */
    private static final int WRENCH_RANGE = 32, PER_TICK = 2500;
    /** All that sleep. Whoever has the mark of a Sleeper is in here, or nothing would ever wake it; so both change together, locked. */
    private static final Set<BlockEntity> SLEEPING = ConcurrentHashMap.newKeySet();
    private static Iterator<BlockEntity> round = SLEEPING.iterator();

    private SleepingFurniture() {
    }

    /** Called from the threads that build chunk sections as well as while drawing, and only for those that are not marked. */
    public static boolean sleeps(BlockEntity entity, Object renderer) {
        if (entity.getLevel() == null || entity.getLevel() != Minecraft.getInstance().level || !handled(renderer) || !idle(entity)) {
            return false;
        }
        synchronized (SLEEPING) {
            SLEEPING.add(entity);
            mark(entity, true);
        }
        return true;
    }

    private static void mark(BlockEntity entity, boolean asleep) {
        if (entity instanceof Sleeper sleeper) {
            sleeper.tmoaCities$setAsleep(asleep);
        }
    }

    private static void wake(BlockEntity entity) {
        synchronized (SLEEPING) {
            SLEEPING.remove(entity);
            mark(entity, false);
        }
    }

    public static int count() {
        return SLEEPING.size();
    }

    /** Only renderers known to draw nothing for an idle block. A ceiling fan, for example, always has to draw its blades. */
    private static boolean handled(Object renderer) {
        if (renderer == null) {
            return false;
        }
        Class<?> type = renderer.getClass();
        return type == ElectricBlockEntityRenderer.class || type == ComputerBlockEntityRenderer.class
                || type == TelevisionBlockEntityRenderer.class
                || type == ToiletBlockEntityRenderer.class || type == BathBlockEntityRenderer.class
                || type == BasinBlockEntityRenderer.class
                || type == KitchenSinkBlockEntityRenderer.class || type == PlateBlockEntityRenderer.class;
    }

    private static boolean idle(BlockEntity entity) {
        if (entity instanceof IModuleNode node) {
            return node.getNodeConnections().isEmpty() && !node.isNodePowered() && !wrenchNear(entity.getBlockPos());
        }
        if (entity instanceof IFluidContainerBlock tank) {
            FluidContainer fluid = tank.getFluidContainer();
            return fluid == null || fluid.isEmpty();
        }
        return entity instanceof PlateBlockEntity plate && plate.getItem(0).isEmpty();
    }

    private static boolean wrenchNear(BlockPos pos) {
        LocalPlayer player = Minecraft.getInstance().player;
        return player != null && pos.closerToCenterThan(player.position(), WRENCH_RANGE) && LinkHandler.isHoldingWrench();
    }

    /** Goes round the sleepers, about once a second in a mega city, and has the section of a woken one built again. */
    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft game = Minecraft.getInstance();
        if (game.level == null) {
            SLEEPING.forEach(SleepingFurniture::wake);
            round = SLEEPING.iterator();
            return;
        }
        if (!round.hasNext()) {
            round = SLEEPING.iterator();
        }
        for (int i = 0; i < PER_TICK && round.hasNext(); i++) {
            BlockEntity entity = round.next();
            if (entity.isRemoved() || entity.getLevel() != game.level) {
                wake(entity);
            } else if (!idle(entity)) {
                wake(entity);
                SectionPos section = SectionPos.of(entity.getBlockPos());
                game.levelRenderer.setSectionDirty(section.x(), section.y(), section.z());
            }
        }
    }
}
