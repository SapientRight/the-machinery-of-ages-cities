package dev.tmoa.cities.mixin.furniture;

import dev.tmoa.cities.client.Sleeper;
import dev.tmoa.cities.client.SleepingFurniture;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderDispatcher;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Furniture with nothing to show counts as a plain block. */
@Mixin(BlockEntityRenderDispatcher.class)
abstract class BlockEntityRenderDispatcherMixin {
    /** Entity Culling asks this for every block entity around the player four times a second. */
    @Inject(method = "getRenderer", at = @At("HEAD"), cancellable = true)
    private void tmoaCities$stillAsleep(BlockEntity entity, CallbackInfoReturnable<BlockEntityRenderer<?>> result) {
        if (entity instanceof Sleeper sleeper && sleeper.tmoaCities$isAsleep()) {
            result.setReturnValue(null);
        }
    }

    @Inject(method = "getRenderer", at = @At("RETURN"), cancellable = true)
    private void tmoaCities$sleep(BlockEntity entity, CallbackInfoReturnable<BlockEntityRenderer<?>> result) {
        if (SleepingFurniture.sleeps(entity, result.getReturnValue())) {
            result.setReturnValue(null);
        }
    }
}
