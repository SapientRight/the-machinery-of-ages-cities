package dev.tmoa.cities.command;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Planner;
import dev.tmoa.cities.core.Settlement;
import dev.tmoa.cities.design.Finder;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.world.NoiseTerrain;
import dev.tmoa.cities.world.Planners;
import dev.tmoa.cities.world.SettlementFeature;
import net.minecraft.Util;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.status.ChunkStatus;

import java.util.Comparator;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Supplier;

/** Looking around: here, locate, tp, stats, and the way to a certain building or city. */
final class TravelCommands {
    /** Keeps the arrival area loaded until the traveller is there. */
    private static final TicketType<ChunkPos> ARRIVAL = TicketType.create("tmoa_cities_arrival",
            Comparator.comparingLong(ChunkPos::toLong), 1200);
    private static final AtomicBoolean SEARCHING = new AtomicBoolean();

    private TravelCommands() {
    }

    static void add(LiteralArgumentBuilder<CommandSourceStack> root) {
        root.then(Commands.literal("here").executes(Reply.safe(TravelCommands::here)))
                .then(Commands.literal("stats").executes(Reply.safe(TravelCommands::stats))
                        .then(Commands.literal("beach").executes(Reply.safe(c -> sites(c, "beach"))))
                        .then(Commands.literal("large").executes(Reply.safe(c -> sites(c, "large"))))
                        .then(Commands.literal("airport").executes(Reply.safe(c -> sites(c, "airport")))))
                .then(size("locate", false))
                .then(size("tp", true))
                .then(Commands.literal("find").then(Arguments.building("building").executes(Reply.safe(c -> building(c, false)))))
                .then(Commands.literal("go").then(Arguments.building("building").executes(Reply.safe(c -> building(c, true)))));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> size(String name, boolean go) {
        return Commands.literal(name).then(Arguments.size("size")
                .executes(Reply.safe(c -> size(c, null, go)))
                .then(Arguments.style("style").executes(Reply.safe(c -> size(c, Arguments.text(c, "style"), go)))));
    }

    private static Component describe(Settlement s) {
        if (s.alone()) {
            return Texts.of("lone_place", s.tier.name, s.x, s.y, s.z);
        }
        return Texts.of("settlement", Texts.size(s.tier.name), s.style.name, s.x, s.y, s.z,
                Texts.of(s.abandoned ? "abandoned" : "inhabited"), Math.round(s.development * 100));
    }

    private static int here(CommandContext<CommandSourceStack> c) {
        Planner planner = Planners.of(c.getSource().getLevel());
        BlockPos pos = BlockPos.containing(c.getSource().getPosition());
        Settlement s = planner == null ? null : planner.around(pos.getX(), pos.getZ());
        return s == null ? Reply.fail(c, "nothing_here") : Reply.say(c, describe(s));
    }

    private static int size(CommandContext<CommandSourceStack> c, String style, boolean go) throws CommandSyntaxException {
        String size = Arguments.text(c, "size");
        Planner planner = Planners.of(c.getSource().getLevel());
        BlockPos from = BlockPos.containing(c.getSource().getPosition());
        if (planner != null && planner.library.places.containsKey(size)) {
            return search(c, go, () -> Finder.Find.lone(planner.wilds.nearest(from.getX(), from.getZ(), p -> p.name.equals(size),
                    lone -> true, Finder.REACH)), "none_found");
        }
        if (planner == null || planner.library.tier(size) == null) {
            return Reply.fail(c, "unknown_size");
        }
        return search(c, go, () -> {
            Settlement s = planner.nearest(from.getX(), from.getZ(), size, style, Finder.RINGS);
            return s == null ? null : Finder.Find.centre(s);
        }, "none_found");
    }

    private static int building(CommandContext<CommandSourceStack> c, boolean go) throws CommandSyntaxException {
        String building = Arguments.text(c, "building");
        ServerLevel level = c.getSource().getLevel();
        Planner planner = Planners.of(level);
        if (planner == null) {
            return Reply.fail(c, "no_settlements");
        }
        if (planner.library.buildings.values().stream().noneMatch(b -> b.name.equals(building) && !b.isProp())
                && planner.library.placesOf(building).isEmpty()) {
            return Reply.fail(c, planner.library.designs.containsKey(building) ? "stands_nowhere" : "unknown_building", building);
        }
        BlockPos from = BlockPos.containing(c.getSource().getPosition());
        return search(c, go, () -> Finder.building(level, planner, from, building), "none_new");
    }

    /** The nearest place where a city type will be found on new land. */
    static int city(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        String city = Arguments.text(c, "city");
        ServerLevel level = c.getSource().getLevel();
        Planner planner = Planners.of(level);
        if (planner == null) {
            return Reply.fail(c, "no_settlements");
        }
        if (!planner.library.styles.containsKey(city)) {
            return Reply.fail(c, "unknown_city", city);
        }
        BlockPos from = BlockPos.containing(c.getSource().getPosition());
        return search(c, true, () -> Finder.city(level, planner, from, city), "none_new");
    }

    /** Searches in the background: a mega city may be many cells away and the game must not stand still for it. */
    private static int search(CommandContext<CommandSourceStack> c, boolean go, Supplier<Finder.Find> work,
            String nothing) throws CommandSyntaxException {
        UUID traveller = go ? c.getSource().getPlayerOrException().getUUID() : null;
        ServerLevel level = c.getSource().getLevel();
        if (!SEARCHING.compareAndSet(false, true)) {
            return Reply.fail(c, "still_searching");
        }
        CompletableFuture.supplyAsync(work, Util.backgroundExecutor())
                .whenComplete((found, error) -> SEARCHING.set(false))
                .whenCompleteAsync((found, error) -> {
                    if (error != null) {
                        CitiesMod.LOGGER.error("Search failed: {}", c.getInput(), error);
                        Reply.fail(c, "search_failed");
                    } else if (found == null) {
                        Reply.fail(c, nothing, Finder.RINGS);
                    } else {
                        Reply.say(c, describe(found.settlement()));
                        if (traveller != null) {
                            travel(level, traveller, found.at(), found.yaw());
                        } else if (!found.at().equals(new BlockPos(found.settlement().x, found.at().getY(), found.settlement().z))) {
                            Reply.say(c, "found_at", found.at().getX(), found.at().getY(), found.at().getZ());
                        }
                    }
                }, c.getSource().getServer());
        return 1;
    }

    /** Lets the place generate first and moves the player when there is ground to stand on. */
    private static void travel(ServerLevel level, UUID traveller, BlockPos to, float yaw) {
        ChunkPos chunk = new ChunkPos(to);
        level.getChunkSource().addRegionTicket(ARRIVAL, chunk, 3, chunk);
        // Asked from another thread the chunk source answers later instead of holding up the server.
        CompletableFuture.supplyAsync(() -> level.getChunkSource().getChunkFuture(chunk.x, chunk.z, ChunkStatus.FULL, true),
                Util.backgroundExecutor())
                .thenCompose(future -> future)
                .whenCompleteAsync((ready, error) -> {
                    ServerPlayer player = level.getServer().getPlayerList().getPlayer(traveller);
                    if (player == null) {
                        return;
                    }
                    BlockPos.MutableBlockPos feet = to.mutable();
                    while (feet.getY() < to.getY() + 40 && !(open(level, feet) && open(level, feet.above()))) {
                        feet.move(0, 1, 0);
                    }
                    player.teleportTo(level, to.getX() + 0.5, feet.getY(), to.getZ() + 0.5, yaw, 0);
                }, level.getServer());
    }

    static boolean open(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    /** Counts for a minute how many squares find a site for a large place or a beach. Only for measuring, so it stays in English. */
    private static int sites(CommandContext<CommandSourceStack> c, String size) {
        Planner planner = Planners.of(c.getSource().getLevel());
        if (planner == null) {
            return Reply.fail(c, "nothing_here");
        }
        BlockPos pos = BlockPos.containing(c.getSource().getPosition());
        CompletableFuture.supplyAsync(() -> planner.wilds.count(size, pos.getX(), pos.getZ(), 60), Util.backgroundExecutor())
                .whenCompleteAsync((text, error) -> {
                    CitiesMod.LOGGER.info(error == null ? text : "Count failed", error);
                    Reply.say(c, Component.literal(error == null ? text : "Count failed: " + error));
                }, c.getSource().getServer());
        return Reply.say(c, Component.literal("Counting for a minute ..."));
    }

    /** Only for measuring, so it stays in English. */
    private static int stats(CommandContext<CommandSourceStack> c) {
        long chunks = Math.max(1, SettlementFeature.CHUNKS.sum()), drawn = Math.max(1, SettlementFeature.DRAWN.sum());
        long samples = Math.max(1, NoiseTerrain.SAMPLES.sum());
        String text = String.format(Locale.ROOT,
                "chunks %d, average %.2f ms; with settlement or road %d, average %.2f ms; height samples %d, average %.3f ms",
                chunks, SettlementFeature.NANOS.sum() / 1e6 / chunks, SettlementFeature.DRAWN.sum(),
                        SettlementFeature.DRAWN_NANOS.sum() / 1e6 / drawn,
                samples, NoiseTerrain.NANOS.sum() / 1e6 / samples);
        Planner planner = Planners.of(c.getSource().getLevel());
        if (planner != null && planner.terrain instanceof NoiseTerrain terrain) {
            BlockPos pos = BlockPos.containing(c.getSource().getPosition());
            text += "\n" + terrain.check(pos.getX(), pos.getZ());
        }
        CitiesMod.LOGGER.info(text);
        return Reply.say(c, Component.literal(text));
    }
}
