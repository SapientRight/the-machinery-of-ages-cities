package dev.tmoa.cities.mixin;

import com.mojang.datafixers.util.Pair;
import dev.tmoa.cities.world.StructureFilter;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Keeps other surface structures out of settlements and lets our villages replace the old ones. */
@Mixin(ChunkGenerator.class)
abstract class ChunkGeneratorMixin {
    @Inject(method = "tryGenerateStructure", at = @At("HEAD"), cancellable = true)
    private void tmoaCities$filter(StructureSet.StructureSelectionEntry entry, StructureManager manager, RegistryAccess access,
            RandomState random, StructureTemplateManager templates, long seed, ChunkAccess chunk, ChunkPos pos, SectionPos section,
                    CallbackInfoReturnable<Boolean> result) {
        if (StructureFilter.blocks((ChunkGenerator) (Object) this, entry.structure(), pos)) {
            result.setReturnValue(false);
        }
    }

    @Inject(method = "findNearestMapStructure", at = @At("HEAD"), cancellable = true)
    private void tmoaCities$locate(ServerLevel level, HolderSet<Structure> wanted, BlockPos from, int radius, boolean skipKnown,
            CallbackInfoReturnable<Pair<BlockPos, Holder<Structure>>> result) {
        Pair<BlockPos, Holder<Structure>> village = StructureFilter.locate((ChunkGenerator) (Object) this, wanted, from);
        if (village != null) {
            result.setReturnValue(village);
        }
    }

    @ModifyVariable(method = "findNearestMapStructure", at = @At("HEAD"), argsOnly = true)
    private HolderSet<Structure> tmoaCities$existing(HolderSet<Structure> wanted) {
        return StructureFilter.existing((ChunkGenerator) (Object) this, wanted);
    }
}
