package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Template;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;

import java.util.List;
import java.util.stream.Stream;

/** What a single chest holds, when that is not what the building around it holds. Its name says so. */
public final class Stock {
    private static final String TABLES = "chests/", SAMPLE = "/city";
    private static final int REACH = 6;

    private Stock() {
    }

    /** Every word that may stand behind "loot:", those of other data packs included. */
    public static List<String> kinds(MinecraftServer server) {
        return server.reloadableRegistries().getKeys(Registries.LOOT_TABLE).stream()
                .filter(id -> id.getNamespace().equals(CitiesMod.ID)).map(id -> id.getPath())
                .filter(p -> p.startsWith(TABLES) && p.endsWith(SAMPLE))
                .map(p -> p.substring(TABLES.length(), p.length() - SAMPLE.length())).sorted().toList();
    }

    private static void check(MinecraftServer server, String kind) {
        List<String> known = kinds(server);
        if (!known.contains(kind)) {
            throw new DesignException("unknown_loot", kind, String.join(", ", known));
        }
    }

    /** Names the chest or barrel the player looks at. */
    public static void name(ServerPlayer player, String kind) {
        check(player.server, kind);
        HitResult seen = player.pick(REACH, 1, false);
        BlockEntity chest = seen instanceof BlockHitResult hit && seen.getType() == HitResult.Type.BLOCK
                ? player.level().getBlockEntity(hit.getBlockPos()) : null;
        if (chest == null || Mat.of(BuiltInRegistries.BLOCK.getKey(chest.getBlockState().getBlock()).toString()).kind != Mat.Kind.CONTAINER) {
            throw new DesignException("no_chest");
        }
        CompoundTag data = chest.saveCustomOnly(player.registryAccess());
        data.putString("CustomName", "\"loot: " + kind + "\"");
        chest.loadCustomOnly(data, player.registryAccess());
        chest.setChanged();
    }

    /** Fails when a chest of this building asks for something that does not exist, as it would stay empty. */
    public static void check(MinecraftServer server, Library.Building b) {
        Stream.of(b.grounds, b.floors, b.roof == null ? List.<Template>of() : List.of(b.roof),
                b.basements).flatMap(List::stream)
                .flatMap(t -> t.data.values().stream()).filter(k -> k instanceof String).map(Object::toString).distinct()
                .forEach(kind -> check(server, kind));
    }
}
