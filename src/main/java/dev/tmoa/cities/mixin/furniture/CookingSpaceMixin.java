package dev.tmoa.cities.mixin.furniture;

import com.mrcrayfish.furniture.refurbished.blockentity.StoveBlockEntity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Each of the three places in an oven sets its time to 0 in every tick in which nothing bakes, and reports that as a change. A
 * change makes the server look at the neighbours and wait for their chunk when it is still loading: a city stalls on arrival.
 * An empty stove without cable, power and viewers no longer reports a 0 that was a 0 before. All other stoves work as written.
 */
@Mixin(targets = "com.mrcrayfish.furniture.refurbished.blockentity.StoveBlockEntity$CookingSpace", remap = false)
abstract class CookingSpaceMixin {
    @Shadow
    @Final
    StoveBlockEntity this$0;

    @Shadow
    private int bakingTime;

    /** Whether the state is saved: true after loading, false while in use, and true again after one more report. */
    @Unique
    private boolean tmoaCities$settled = true;

    @Inject(method = "setProcessingTime", at = @At("HEAD"), cancellable = true)
    private void tmoaCities$rest(int time, CallbackInfo info) {
        if (time != 0 || bakingTime != 0 || !tmoaCities$idle(this$0)) {
            tmoaCities$settled = false;
        } else if (tmoaCities$settled) {
            info.cancel();
        } else {
            tmoaCities$settled = true;
        }
    }

    @Unique
    private static boolean tmoaCities$idle(StoveBlockEntity stove) {
        if (!(stove instanceof ContentsAccess contents) || stove.getProcessingTime() != 0 || stove.isNodePowered()
                || stove.isNodeReceivingPower() || !stove.getNodeConnections().isEmpty()
                || contents.tmoaCities$viewers().getOpenerCount() != 0) {
            return false;
        }
        for (ItemStack stack : contents.tmoaCities$items()) {
            if (!stack.isEmpty()) {
                return false;
            }
        }
        return true;
    }
}