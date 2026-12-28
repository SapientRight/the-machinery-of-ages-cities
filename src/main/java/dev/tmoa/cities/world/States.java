package dev.tmoa.cities.world;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Mat;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Translates between the core's block names and real block states. */
public final class States {
    private static final Map<BlockState, Mat> MATS = new ConcurrentHashMap<>();
    private static final Map<BlockState, Boolean> DATA = new ConcurrentHashMap<>();

    private States() {
    }

    public static BlockState of(Mat mat) {
        Object known = mat.state;
        if (known == null) {
            mat.state = known = resolve(mat);
        }
        return (BlockState) known;
    }

    private static BlockState resolve(Mat mat) {
        ResourceLocation id = ResourceLocation.tryParse(mat.id);
        if (id == null || !BuiltInRegistries.BLOCK.containsKey(id)) {
            CitiesMod.LOGGER.warn("Unknown block {} in city data", mat.id);
            return mat.isSolid() ? Blocks.LIGHT_GRAY_CONCRETE.defaultBlockState() : Blocks.AIR.defaultBlockState();
        }
        try {
            return BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), mat.key, false).blockState();
        } catch (CommandSyntaxException e) {
            CitiesMod.LOGGER.warn("Bad block state {} in city data: {}", mat.key, e.getMessage());
            return BuiltInRegistries.BLOCK.get(id).defaultBlockState();
        }
    }

    /** Some blocks only carry data in one of their states; asking for the rest makes the game log a warning for each. */
    static boolean hasData(BlockState state) {
        return state.getBlock() instanceof EntityBlock block
                && DATA.computeIfAbsent(state, s -> block.newBlockEntity(BlockPos.ZERO, s) != null);
    }

    public static Mat mat(BlockState state) {
        return MATS.computeIfAbsent(state, s -> {
            Mat mat = Mat.of(BlockStateParser.serialize(s));
            mat.state = s;
            return mat;
        });
    }
}
