package dev.tmoa.cities.mixin.furniture;

import com.mrcrayfish.furniture.refurbished.blockentity.ElectricityModuleBlockEntity;
import com.mrcrayfish.furniture.refurbished.blockentity.ElectricityModuleContainerBlockEntity;
import com.mrcrayfish.furniture.refurbished.blockentity.ElectricityModuleLootBlockEntity;
import com.mrcrayfish.furniture.refurbished.blockentity.ElectricityModuleProcessingLootBlockEntity;
import com.mrcrayfish.furniture.refurbished.electricity.ElectricityTicker;
import com.mrcrayfish.furniture.refurbished.electricity.IModuleNode;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Wakes a sleeping appliance as soon as a generator reaches it. */
@Mixin(value = {ElectricityModuleBlockEntity.class, ElectricityModuleContainerBlockEntity.class, ElectricityModuleLootBlockEntity.class,
        ElectricityModuleProcessingLootBlockEntity.class}, remap = false)
abstract class PoweredBlockMixin {
    @Inject(method = "setNodeReceivingPower", at = @At("TAIL"))
    private void tmoaCities$wake(boolean power, CallbackInfo info) {
        IModuleNode node = (IModuleNode) this;
        if (power && !node.isNodePowered() && node.getNodeLevel() != null) {
            ElectricityTicker.get(node.getNodeLevel()).addElectricityNode(node);
        }
    }
}
