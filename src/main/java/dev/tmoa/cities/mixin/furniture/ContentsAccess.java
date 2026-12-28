package dev.tmoa.cities.mixin.furniture;

import com.mrcrayfish.furniture.refurbished.blockentity.BasicContainerCounter;
import com.mrcrayfish.furniture.refurbished.blockentity.BasicLootBlockEntity;
import net.minecraft.core.NonNullList;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Looks into a container as it is. Its own getItem would roll the loot of a stove that nobody has opened yet. */
@Mixin(value = BasicLootBlockEntity.class, remap = false)
public interface ContentsAccess {
    @Accessor("items")
    NonNullList<ItemStack> tmoaCities$items();

    @Accessor("tracker")
    BasicContainerCounter tmoaCities$viewers();
}