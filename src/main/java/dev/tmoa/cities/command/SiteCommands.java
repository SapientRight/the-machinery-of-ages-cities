package dev.tmoa.cities.command;

import com.mojang.brigadier.Command;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.Suggestions;
import com.mojang.brigadier.suggestion.SuggestionsBuilder;
import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.design.Buildings;
import dev.tmoa.cities.design.DesignSites;
import dev.tmoa.cities.design.Extra;
import dev.tmoa.cities.design.Imports;
import dev.tmoa.cities.design.Stock;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.network.Overview;
import dev.tmoa.cities.world.Planners;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.coordinates.BlockPosArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.function.Function;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Building sites: new, edit, save, site and try. */
final class SiteCommands {
    private static final int USUAL_HEIGHT = 5;

    private SiteCommands() {
    }

    static void add(LiteralArgumentBuilder<CommandSourceStack> root) {
        root.then(Commands.literal("new").then(Arguments.free("name").then(number("width", 3, 46).then(number("depth", 3, 46)
                        .then(extended(number("floors", 0, 8), (c, extra, sure) -> create(c, USUAL_HEIGHT, extra, sure))
                                .then(extended(number("height", 3, 40),
                                        (c, extra, sure) -> create(c, IntegerArgumentType.getInteger(c, "height"), extra, sure))))))))
                .then(Commands.literal("edit")
                        .then(extended(Arguments.building("building"), (c, extra, sure) -> edit(c, null, extra, sure))
                                .then(Commands.literal("as").then(extended(Arguments.free("new"),
                                        (c, extra, sure) -> edit(c, Arguments.text(c, "new"), extra, sure))))))
                .then(Commands.literal("loot").then(Arguments.free("kind")
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(Stock.kinds(c.getSource().getServer()), b))
                        .executes(Reply.design(SiteCommands::stock))))
                .then(Commands.literal("import").executes(Reply.safe(SiteCommands::waiting))
                        .then(Commands.argument("file", StringArgumentType.greedyString()).suggests(SiteCommands::words)
                                .executes(Reply.design(SiteCommands::bring))))
                .then(Commands.literal("save").executes(Reply.design(c -> save(c, null)))
                        .then(Arguments.building("building").suggests((c, b) -> SharedSuggestionProvider.suggest(sites(c, false), b))
                                .executes(Reply.design(c -> save(c, Arguments.text(c, "building"))))
                                .then(Arguments.free("part").suggests((c,
                                        b) -> SharedSuggestionProvider.suggest(List.of("base", "ground_2", "floor_1", "floor_2", "floor_3",
                                                "roof", "basement", "basement_2"), b))
                                        .then(Commands.argument("from", BlockPosArgument.blockPos())
                                                .then(Commands.argument("to", BlockPosArgument.blockPos())
                                                        .executes(Reply.design(SiteCommands::savePart)))))))
                .then(Commands.literal("site")
                        .then(Commands.literal("list").executes(Reply.safe(SiteCommands::list)))
                        .then(Commands.literal("go").executes(Reply.safe(c -> go(c, null)))
                                .then(site().executes(Reply.safe(c -> go(c, Arguments.text(c, "site"))))))
                        .then(confirmed(Commands.literal("remove"), sure -> c -> remove(c, null, sure))
                                .then(confirmed(site(), sure -> c -> remove(c, Arguments.text(c, "site"), sure)))))
                .then(Commands.literal("try").then(confirmed(Arguments.building("building"), sure -> c -> tryOut(c, null, sure))
                        .then(confirmed(Arguments.city("city"), sure -> c -> tryOut(c, Arguments.text(c, "city"), sure)))));
    }

    /** Adds the command itself and the same with "confirm" behind it. */
    private static <T extends ArgumentBuilder<CommandSourceStack,
            T>> T confirmed(
            T node, Function<Boolean, Command<CommandSourceStack>> command) {
        return node.executes(Reply.design(command.apply(false)))
                .then(Commands.literal("confirm").executes(Reply.design(command.apply(true))));
    }

    private interface Extended {
        int run(CommandContext<CommandSourceStack> c, Extra extra, boolean sure);
    }

    /** Adds the command itself and the same with "basement", "shop" or both behind it, each also with "confirm". */
    private static <T extends ArgumentBuilder<CommandSourceStack, T>> T extended(T node, Extended command) {
        return confirmed(node, sure -> c -> command.run(c, new Extra(false, false), sure))
                .then(confirmed(Commands.literal("basement"), sure -> c -> command.run(c, new Extra(true, false), sure))
                        .then(confirmed(Commands.literal("shop"), sure -> c -> command.run(c, new Extra(true, true), sure))))
                .then(confirmed(Commands.literal("shop"), sure -> c -> command.run(c, new Extra(false, true), sure)));
    }

    private static RequiredArgumentBuilder<CommandSourceStack, Integer> number(String name, int min, int max) {
        return Commands.argument(name, IntegerArgumentType.integer(min, max));
    }

    private static RequiredArgumentBuilder<CommandSourceStack, String> site() {
        return Arguments.free("site").suggests((c, b) -> SharedSuggestionProvider.suggest(sites(c, true), b));
    }

    private static List<String> sites(CommandContext<CommandSourceStack> c, boolean trials) {
        return DesignSites.all(c.getSource().getServer()).stream().filter(s -> trials || !s.trial()).map(DesignSites.Info::name)
                .distinct().toList();
    }

    private static BlockPos feet(CommandContext<CommandSourceStack> c) {
        return BlockPos.containing(c.getSource().getPosition());
    }

    private static int create(CommandContext<CommandSourceStack> c, int height, Extra extra, boolean sure) {
        DesignSites.Info site = DesignSites.create(c.getSource().getLevel(), feet(c), Planners.library(), Arguments.text(c, "name"),
                IntegerArgumentType.getInteger(c, "width"), IntegerArgumentType.getInteger(c, "depth"),
                        IntegerArgumentType.getInteger(c, "floors"), height, extra, sure);
        return laidOut(c, site, extra);
    }

    private static int edit(CommandContext<CommandSourceStack> c, String as, Extra extra, boolean sure) {
        return laidOut(c, DesignSites.edit(c.getSource().getLevel(), feet(c), Planners.library(), Arguments.text(c, "building"), as,
                extra, sure), extra);
    }

    private static int laidOut(CommandContext<CommandSourceStack> c, DesignSites.Info site, Extra extra) {
        laidOut(c, site);
        return !extra.shop() ? 1
                : Reply.say(c, Texts.of("shop_ready").append(" ").append(Reply.button("button.loot", "/cities loot ", false)));
    }

    private static int stock(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        String kind = Arguments.text(c, "kind");
        Stock.name(c.getSource().getPlayerOrException(), kind);
        return Reply.say(c, "loot_set", kind);
    }

    private static int laidOut(CommandContext<CommandSourceStack> c, DesignSites.Info site) {
        face(c);
        Overview.update(c.getSource().getServer());
        Reply.say(c, "site_ready", site.name(), site.parts());
        return Reply.say(c, Reply.button("button.save", "/cities save " + site.name(), true)
                .append(" ").append(Reply.button("button.clear", "/cities site remove " + site.name(), true)));
    }

    private static int waiting(CommandContext<CommandSourceStack> c) {
        List<String> files = Imports.waiting();
        String shown = String.join(", ", files.subList(0, Math.min(40, files.size()))) + (files.size() > 40 ? ", ..." : "");
        return files.isEmpty() ? Reply.fail(c, "import_empty") : Reply.say(c, "import_list", shown);
    }

    /** The file, which needs quotes only for spaces in its name, and everything behind it. */
    private static final Pattern FILE = Pattern.compile("(?:\"([^\"]*)\"|(\\S+))(?:\\s+(.*))?");

    private static String quoted(String file) {
        return file.indexOf(' ') < 0 ? file : '"' + file + '"';
    }

    /** Suggests the files, then the word that comes next, and the sides behind "front". */
    private static CompletableFuture<Suggestions> words(CommandContext<CommandSourceStack> c, SuggestionsBuilder b) {
        String typed = b.getRemaining();
        if (typed.startsWith("\"") ? typed.indexOf('"', 1) < 0 : typed.indexOf(' ') < 0) {
            return SharedSuggestionProvider.suggest(Imports.waiting().stream().map(SiteCommands::quoted), b);
        }
        int last = typed.lastIndexOf(' ') + 1;
        SuggestionsBuilder here = b.createOffset(b.getStart() + last);
        return SharedSuggestionProvider.suggest(typed.substring(0, last).endsWith("front ") ? Imports.SIDES : Imports.WORDS, here);
    }

    /** Opens a file as a building site and says how it was cut, with the most likely corrections as buttons. */
    private static int bring(CommandContext<CommandSourceStack> c) {
        Matcher typed = FILE.matcher(Arguments.text(c, "file").trim());
        if (!typed.matches()) {
            return Reply.fail(c, "no_import", Arguments.text(c, "file"));
        }
        String file = typed.group(1) != null ? typed.group(1) : typed.group(2), how = typed.group(3) == null ? "" : typed.group(3);
        DesignSites.Brought brought = DesignSites.bring(c.getSource().getLevel(), feet(c), Planners.library(), file, how);
        laidOut(c, brought.site());
        Reply.say(c, "import_cut", brought.pieces(), brought.layers(), Texts.of("side." + Imports.SIDES.get(brought.front())));
        if (brought.storeys() > 1) {
            Reply.say(c, "import_floors", brought.storeys());
        }
        if (brought.dropped() > 0) {
            Reply.say(c, "import_dropped", brought.dropped());
        }
        String again = "/cities import " + quoted(file) + " as " + brought.site().name()
                + (how.contains("without_missing") ? " without_missing" : "");
        String front = " front " + Imports.SIDES.get(brought.front()), next = " front " + Imports.SIDES.get(brought.front() % 4 + 1);
        return Reply.say(c, Reply.button("button.turn", again + next, true).append(" ")
                .append(Reply.button("button.cut", again + front + " cut ", false)).append(" ")
                .append(Reply.button("button.whole", again + front + " cut whole", true)));
    }

    /** A trial further away than this stands behind a building site, so the player is brought to it. */
    private static final int FAR = 12;

    /** Sites and trials lie south of the player, so that is where the player should look. */
    private static void face(CommandContext<CommandSourceStack> c) {
        ServerPlayer player = c.getSource().getPlayer();
        if (player != null) {
            player.connection.teleport(player.getX(), player.getY(), player.getZ(), 0, 10);
        }
    }

    private static int save(CommandContext<CommandSourceStack> c, String name) {
        DesignSites.Saved saved = DesignSites.save(c.getSource().getLevel(), feet(c), name);
        return Reply.refresh(c, library -> {
            Reply.say(c, "saved", saved.building(), saved.parts());
            Library.Building made = library.designs.get(saved.building());
            DesignException fault = made == null ? null : made.basementFault();
            if (fault != null) {
                Reply.say(c, Texts.of(fault));
            }
            if (made != null) {
                try {
                    Stock.check(c.getSource().getServer(), made);
                } catch (DesignException e) {
                    Reply.say(c, Texts.of(e));
                }
            }
            if (BuildingCommands.problems(c, library, "building/" + saved.building()) == 0) {
                BuildingCommands.standing(c, library, saved.building());
            }
        });
    }

    private static int savePart(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        BlockPos a = BlockPosArgument.getLoadedBlockPos(c, "from"), b = BlockPosArgument.getLoadedBlockPos(c, "to");
        BlockPos low = BlockPos.min(a, b), high = BlockPos.max(a, b);
        String name = Arguments.text(c, "building");
        Buildings.savePart(c.getSource().getLevel(), Planners.library(), name, Arguments.text(c, "part"), low, new Vec3i(1, 1, 1)
                .offset(high.subtract(low)));
        return Reply.refresh(c, library -> {
            Reply.say(c, "saved", name, 1);
            BuildingCommands.problems(c, library, "building/" + name);
        });
    }

    private static int list(CommandContext<CommandSourceStack> c) {
        List<DesignSites.Info> all = DesignSites.all(c.getSource().getServer());
        if (all.isEmpty()) {
            return Reply.fail(c, "no_site");
        }
        all.forEach(s -> Reply.say(c, s.trial() ? "trial_at" : "site_at", s.name(), s.stand().getX(), s.stand().getY(), s.stand().getZ()));
        return all.size();
    }

    private static int go(CommandContext<CommandSourceStack> c, String name) throws CommandSyntaxException {
        ServerPlayer player = c.getSource().getPlayerOrException();
        DesignSites.Info site = DesignSites.where(c.getSource().getLevel(), feet(c), name);
        stand(player, DesignSites.level(c.getSource().getServer(), site.dimension()), site);
        return 1;
    }

    private static void stand(ServerPlayer player, ServerLevel level, DesignSites.Info site) {
        BlockPos to = DesignSites.footing(level, site);
        player.teleportTo(level, to.getX() + 0.5, to.getY(), to.getZ() + 0.5, 0, 10);
    }

    private static int remove(CommandContext<CommandSourceStack> c, String name, boolean sure) {
        DesignSites.Info site = DesignSites.remove(c.getSource().getLevel(), feet(c), name, sure);
        Overview.update(c.getSource().getServer());
        return Reply.say(c, "site_removed", site.name());
    }

    private static int tryOut(CommandContext<CommandSourceStack> c, String city, boolean sure) {
        String building = Arguments.text(c, "building");
        String look = DesignSites.cityFor(Planners.library(), building, city);
        DesignSites.Info trial = DesignSites.tryOut(c.getSource().getLevel(), feet(c), Planners.library(), CitiesConfig.options(),
                building, look, sure);
        ServerPlayer player = c.getSource().getPlayer();
        if (player != null && trial.stand().getZ() - player.getZ() > FAR) {
            stand(player, c.getSource().getLevel(), trial);
        } else {
            face(c);
        }
        Overview.update(c.getSource().getServer());
        Reply.say(c, "tried", building, look);
        return Reply.say(c, Reply.button("button.again", "/" + c.getInput().replaceFirst("^/", ""), true)
                .append(" ").append(Reply.button("button.clear", "/cities site remove " + building, true)));
    }
}
