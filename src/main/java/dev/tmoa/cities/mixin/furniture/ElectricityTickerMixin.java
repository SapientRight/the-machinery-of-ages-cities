package dev.tmoa.cities.mixin.furniture;

import com.mrcrayfish.furniture.refurbished.electricity.ElectricityTicker;
import com.mrcrayfish.furniture.refurbished.electricity.IElectricityNode;
import com.mrcrayfish.furniture.refurbished.electricity.IModuleNode;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Lamps and appliances without a cable are not ticked: a ruined city has thousands of them and none has power. */
@Mixin(value = ElectricityTicker.class, remap = false)
abstract class ElectricityTickerMixin {
    @Inject(method = "addElectricityNode", at = @At("HEAD"), cancellable = true)
    private void tmoaCities$sleep(IElectricityNode node, CallbackInfo info) {
        if (node instanceof IModuleNode && node.getNodeConnections().isEmpty() && !node.isNodePowered() && !node.isNodeReceivingPower()) {
            info.cancel();
        }
    }
}
