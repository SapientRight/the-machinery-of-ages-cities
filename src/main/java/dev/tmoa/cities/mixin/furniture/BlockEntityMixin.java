package dev.tmoa.cities.mixin.furniture;

import dev.tmoa.cities.client.Sleeper;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Room for the remembered answer. Threads that build chunk sections read it too. */
@Mixin(BlockEntity.class)
abstract class BlockEntityMixin implements Sleeper {
    @Unique
    private volatile boolean tmoaCities$asleep;

    @Override
    public boolean tmoaCities$isAsleep() {
        return tmoaCities$asleep;
    }

    @Override
    public void tmoaCities$setAsleep(boolean asleep) {
        tmoaCities$asleep = asleep;
    }

    /** The block has changed, for example because it has power now: look again at the next question. */
    @Inject(method = "setBlockState", at = @At("TAIL"))
    private void tmoaCities$forget(BlockState state, CallbackInfo info) {
        tmoaCities$asleep = false;
    }
}
