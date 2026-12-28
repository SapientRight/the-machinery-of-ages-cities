package dev.tmoa.cities.command;

import com.mojang.brigadier.Command;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import dev.tmoa.cities.core.Change;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.core.Problem;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.design.Buildings;
import dev.tmoa.cities.design.Changes;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.world.Planners;
import dev.tmoa.cities.world.States;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.function.Function;

/** Which building stands where: swap, add, remove, restore, changes; and what else is done with whole buildings. */
final class BuildingCommands {
    /** Most lines of a list in the chat. */
    private static final int LINES = 20;

    private BuildingCommands() {
    }

    static void add(LiteralArgumentBuilder<CommandSourceStack> root) {
        root.then(Commands.literal("swap").then(Arguments.building("building").then(Commands.literal("for")
                        .then(inCity(Arguments.building("old"), city -> c -> change(c, Change.Kind.INSTEAD_OF,
                                Arguments.text(c, "old"), city))))))
                .then(Commands.literal("add").then(Arguments.building("building").then(Commands.literal("like")
                        .then(inCity(Arguments.building("old"), city -> c -> change(c, Change.Kind.LIKE, Arguments.text(c, "old"),
                                city))))))
                .then(Commands.literal("remove").then(inCity(Arguments.building("building"),
                        city -> c -> change(c, Change.Kind.REMOVE, Arguments.text(c, "building"), city))))
                .then(Commands.literal("restore").then(inCity(Arguments.building("building"), city -> c -> restore(c, city))))
                .then(Commands.literal("alone").then(Arguments.building("building").then(Arguments.rarity("rarity")
                        .executes(Reply.design(c -> alone(c, null)))
                        .then(Arguments.country("country").executes(Reply.design(c -> alone(c, Arguments.text(c, "country"))))))))
                .then(Commands.literal("changes").executes(Reply.safe(BuildingCommands::changes)))
                .then(Commands.literal("problems").executes(Reply.safe(c -> problems(c, Planners.library(), "") > 0 ? 1
                        : Reply.say(c, "no_problems"))))
                .then(Commands.literal("reload").executes(Reply.safe(c -> Reply.refresh(c, library -> {
                    Reply.say(c, "reloaded", library.designs.size(), library.styles.size());
                    problems(c, library, "");
                }))))
                .then(Commands.literal("delete").then(Arguments.building("building")
                        .executes(Reply.design(c -> Reply.fail(c, "sure_delete", Arguments.text(c, "building"))))
                        .then(Commands.literal("confirm").executes(Reply.design(BuildingCommands::delete)))))
                .then(Commands.literal("building").then(Arguments.building("building").executes(Reply.safe(BuildingCommands::describe))
                        .then(Commands.literal("floors").then(Commands.argument("min", IntegerArgumentType.integer(1, Buildings.TALLEST))
                                .then(Commands.argument("max", IntegerArgumentType.integer(1, Buildings.TALLEST))
                                        .executes(Reply.design(BuildingCommands::floors)))))
                        .then(Commands.literal("shops").then(Commands.argument("count", IntegerArgumentType.integer(1))
                                .executes(Reply.design(BuildingCommands::shops))))
                        .then(Commands.literal("basements").then(Commands.argument("count", IntegerArgumentType.integer(0))
                                .executes(Reply.design(BuildingCommands::basements))))))
                .then(Commands.literal("show").then(Arguments.building("building").executes(Reply.design(c -> show(c, -1)))
                        .then(Commands.argument("floors", IntegerArgumentType.integer(0, Buildings.TALLEST))
                                .executes(Reply.design(c -> show(c, IntegerArgumentType.getInteger(c, "floors")))))));
    }

    /** A command for every city, or with "in" and a name for one. */
    private static <T extends ArgumentBuilder<CommandSourceStack,
            T>> T inCity(
            T node, Function<String, Command<CommandSourceStack>> command) {
        return node.executes(Reply.design(command.apply(Changes.ALL)))
                .then(Commands.literal("in").then(Arguments.city("city")
                        .executes(Reply.design(c -> command.apply(Arguments.text(c, "city")).run(c)))));
    }

    /**
     * Stores the wish, tries it, and takes it back when nothing would come of it. Only the generator's own rules
     * can tell whether a building fits, so they are asked instead of being repeated here.
     */
    private static int change(CommandContext<CommandSourceStack> c, Change.Kind kind, String target, String city) {
        String building = kind == Change.Kind.REMOVE ? null : Arguments.text(c, "building");
        Changes.Stored stored = Changes.add(Planners.library(), kind, target, building, city);
        return Reply.refresh(c, library -> {
            boolean failed = library.changes.stream().noneMatch(x -> x.file().equals(stored.file()))
                    || library.problems.stream().anyMatch(p -> p.file().equals("change/" + stored.file()) && !p.key().endsWith("_in"));
            if (problems(c, library, "change/" + stored.file()) == 0 || !failed) {
                String where = city.equals(Changes.ALL) ? "" : "_in";
                Reply.say(c, "done." + kind.key() + where, kind == Change.Kind.REMOVE ? target : building, target, city);
                Reply.say(c, Texts.of("only_new_land").append(" ")
                        .append(Reply.button("button.undo", undo(target, building, kind, city), true)));
            }
            if (failed) {
                stored.undo();
                Reply.refresh(c, again -> {
                });
            }
        });
    }

    private static String undo(String target, String building, Change.Kind kind, String city) {
        String name = StringArgumentType.escapeIfRequired(kind == Change.Kind.LIKE ? building : target);
        return "/cities restore " + name + (city.equals(Changes.ALL) ? "" : " in " + StringArgumentType.escapeIfRequired(city));
    }

    /** Gives a building a place far from every settlement, or takes it away. */
    private static int alone(CommandContext<CommandSourceStack> c, String country) {
        String building = Arguments.text(c, "building"), word = Arguments.text(c, "rarity").toUpperCase(Locale.ROOT);
        Place.Rarity rarity = Arrays.stream(Place.Rarity.values()).filter(r -> r.name().equals(word)).findFirst().orElse(null);
        if (rarity == null) {
            return Reply.fail(c, "unknown_rarity", Arguments.text(c, "rarity"));
        }
        Buildings.alone(Planners.library(), building, rarity, country);
        return Reply.refresh(c, library -> {
            if (problems(c, library, "place/" + building) == 0) {
                Reply.say(c, rarity == Place.Rarity.NEVER ? "alone_never" : "alone_set", building, Texts.rarity(rarity));
                if (rarity != Place.Rarity.NEVER) {
                    Reply.say(c, Texts.of("only_new_land").append(" ").append(Reply.button("button.go",
                            "/cities go " + StringArgumentType.escapeIfRequired(building), true)));
                }
            }
        });
    }

    private static int restore(CommandContext<CommandSourceStack> c, String city) {
        String building = Arguments.text(c, "building");
        int count = Changes.restore(Planners.library(), building, city);
        return Reply.refresh(c, library -> Reply.say(c, "restored", building, count));
    }

    private static int changes(CommandContext<CommandSourceStack> c) {
        List<Change> all = Planners.library().changes;
        if (all.isEmpty()) {
            return Reply.say(c, "no_changes");
        }
        for (Change change : all.subList(Math.max(0, all.size() - LINES), all.size())) {
            String city = change.cities().contains("*") ? Changes.ALL : change.cities().iterator().next();
            Component cities = city.equals(Changes.ALL) ? Texts.of("all_cities") : Component.literal(String.join(", ", change.cities()));
            Reply.say(c, Texts.of("change." + change.kind().key(), String.valueOf(change.building()), change.target(), cities).append(" ")
                    .append(Reply.button("button.undo", undo(change.target(), change.building(), change.kind(), city), true)));
        }
        return all.size();
    }

    /** Lists what is wrong with the files whose name begins like this, and returns how much that is. */
    static int problems(CommandContext<CommandSourceStack> c, Library library, String about) {
        List<Problem> found = library.problems.stream().filter(p -> about.isEmpty() || p.file().equals(about)).toList();
        found.stream().limit(LINES).forEach(p -> c.getSource().sendFailure(Texts.of(p)));
        return found.size();
    }

    private static List<String> cities(Library library, String building) {
        return library.styles.values().stream().filter(s -> library.buildings.values().stream()
                .anyMatch(b -> b.name.equals(building) && b.goes(s) && (b.isProp() || b.standsIn(s)))).map(s -> s.name).toList();
    }

    /** Says where a building will be found, or how it gets a place. */
    static void standing(CommandContext<CommandSourceStack> c, Library library, String building) {
        List<String> cities = cities(library, building);
        List<Place> places = library.placesOf(building);
        if (!places.isEmpty()) {
            Reply.say(c, "stands_alone", building, Texts.rarity(Place.Rarity.of(places.get(0).weight)));
        } else if (cities.isEmpty()) {
            Reply.say(c, Texts.of("no_place_yet", building).append(" ").append(Reply.button("button.swap",
                    "/cities swap " + StringArgumentType.escapeIfRequired(building) + " for ", false)).append(" ")
                    .append(Reply.button("button.alone", "/cities alone " + StringArgumentType.escapeIfRequired(building) + " ", false)));
        }
        if (!cities.isEmpty()) {
            Reply.say(c, cities.size() == library.styles.size() ? Texts.of("stands_everywhere", building)
                    : Texts.of("stands_in", building, String.join(", ", cities)));
            Reply.say(c, "only_new_land");
        }
    }

    private static int describe(CommandContext<CommandSourceStack> c) {
        Library library = Planners.library();
        Library.Building b = library.designs.get(Arguments.text(c, "building"));
        if (b == null) {
            return Reply.fail(c, "unknown_building", Arguments.text(c, "building"));
        }
        MutableComponent text = Texts.building(b.name, b.w, b.d, b.minFloors, b.maxFloors, b.role.isEmpty() ? b.category : b.role,
                b.basements.size(), b.grounds.size());
        Reply.say(c, text);
        standing(c, library, b.name);
        return 1;
    }

    private static int floors(CommandContext<CommandSourceStack> c) {
        String building = Arguments.text(c, "building");
        int min = IntegerArgumentType.getInteger(c, "min"), max = IntegerArgumentType.getInteger(c, "max");
        Buildings.floors(Planners.library(), building, min, max);
        return Reply.refresh(c, library -> Reply.say(c, "floors_set", building, min, max));
    }

    private static int shops(CommandContext<CommandSourceStack> c) {
        String building = Arguments.text(c, "building");
        int count = IntegerArgumentType.getInteger(c, "count");
        Buildings.shops(Planners.library(), building, count);
        return Reply.refresh(c, library -> Reply.say(c, "shops_set", building, count));
    }

    private static int basements(CommandContext<CommandSourceStack> c) {
        String building = Arguments.text(c, "building");
        int count = IntegerArgumentType.getInteger(c, "count");
        Buildings.basements(Planners.library(), building, count);
        return Reply.refresh(c, library -> Reply.say(c, "basements_set", building, count));
    }

    private static int delete(CommandContext<CommandSourceStack> c) {
        String building = Arguments.text(c, "building");
        Changes.delete(Planners.library(), building);
        return Reply.refresh(c, library -> Reply.say(c, "deleted", building));
    }

    /** Places a building undamaged and in one piece, ten blocks south of the caller. */
    private static int show(CommandContext<CommandSourceStack> c, int floors) {
        Library.Building b = Planners.library().designs.get(Arguments.text(c, "building"));
        if (b == null) {
            return Reply.fail(c, "unknown_building", Arguments.text(c, "building"));
        }
        ServerLevel level = c.getSource().getLevel();
        BlockPos at = BlockPos.containing(c.getSource().getPosition()).offset(0, -1 - b.sink, 10);
        int count = b.floors.isEmpty() ? 0 : floors < 0 ? b.minFloors : Math.max(1, floors), y = 0;
        for (int part = 0; part < count + 2; part++) {
            Template t = part == 0 ? b.base : part <= count ? b.floors.get((part - 1) % b.floors.size()) : b.roof;
            if (t != null) {
                place(level, at.above(y), t);
                y += t.h;
            }
        }
        return Reply.say(c, "shown", b.name, at.getX(), at.getY(), at.getZ());
    }

    private static void place(ServerLevel level, BlockPos at, Template t) {
        for (int y = 0; y < t.h; y++) {
            for (int z = 0; z < t.d; z++) {
                for (int x = 0; x < t.w; x++) {
                    Mat m = t.get(x, y, z);
                    level.setBlock(at.offset(x, y, z), m == null ? Blocks.STRUCTURE_VOID.defaultBlockState() : States.of(m),
                            Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                }
            }
        }
    }
}
