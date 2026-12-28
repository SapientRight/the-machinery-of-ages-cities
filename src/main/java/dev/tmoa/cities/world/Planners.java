package dev.tmoa.cities.world;

import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Placed;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.network.Overview;
import net.minecraft.Util;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.AddReloadListenerEvent;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

import java.util.concurrent.CompletableFuture;

/** Holds the planner of the running world. Only the overworld has settlements. */
@EventBusSubscriber(modid = CitiesMod.ID)
public final class Planners {
    private static volatile Library library = new Library();
    private static volatile ServerLevel level;
    private static volatile ChunkGenerator generator;
    private static volatile Planner planner;
    /** One after the other, so that the newest files always have the last word. */
    private static CompletableFuture<?> refreshing = CompletableFuture.completedFuture(null);

    private Planners() {
    }

    @SubscribeEvent
    static void onReload(AddReloadListenerEvent event) {
        event.addListener(new LibraryLoader());
    }

    /** Runs while the level is being created, before its first chunk. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    static void onLoad(LevelEvent.Load event) {
        if (event.getLevel() instanceof ServerLevel server && server.dimension() == Level.OVERWORLD) {
            level = server;
            generator = server.getChunkSource().getGenerator();
            rebuild();
        }
    }

    @SubscribeEvent
    static void onStop(ServerStoppedEvent event) {
        level = null;
        generator = null;
        planner = null;
    }

    static void use(Library fresh) {
        library = fresh;
        Placed.ageing = fresh.ageing;
        rebuild();
    }

    private static void rebuild() {
        ServerLevel server = level;
        planner = server == null || library.tiers.isEmpty() ? null : plan(server, KeptWorld.of(server, kept -> plan(server, kept)));
    }

    private static Planner plan(ServerLevel server, KeptWorld kept) {
        return new Planner(server.getSeed(), library, new NoiseTerrain(server), CitiesConfig.options().spaced(kept.distance()),
                kept::version, kept::seen);
    }

    /** Called from the thread that watches the file, so the work is handed to the server. */
    public static void settingsChanged() {
        ServerLevel server = level;
        if (server != null) {
            server.getServer().execute(Planners::rebuild);
        }
    }

    /**
     * Reads buildings and cities again, without the recipes, tags and scripts a full /reload would repeat.
     * The answer comes on the server thread, once new chunks use the result.
     */
    public static CompletableFuture<Library> refresh(MinecraftServer server) {
        CompletableFuture<Library> next = refreshing.handle((done, error) -> null)
                .thenApplyAsync(nothing -> LibraryLoader.read(server.getResourceManager()), Util.backgroundExecutor())
                .thenApplyAsync(fresh -> {
                    use(fresh);
                    Overview.update(server);
                    return fresh;
                }, server);
        refreshing = next;
        return next;
    }

    public static Library library() {
        return library;
    }

    /** The planner when this is the overworld and settlements are on, otherwise null. */
    public static Planner of(ServerLevel server) {
        return server == level && CitiesConfig.ENABLED.get() ? planner : null;
    }

    static Planner of(ChunkGenerator asked) {
        return asked == generator && CitiesConfig.ENABLED.get() ? planner : null;
    }
}
