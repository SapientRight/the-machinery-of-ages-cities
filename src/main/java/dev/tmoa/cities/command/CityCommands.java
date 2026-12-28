package dev.tmoa.cities.command;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.design.CityEditor;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.world.Planners;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

import java.util.Map;
import java.util.stream.Collectors;

/** City types: /cities city list, show, new, set, go and delete. */
final class CityCommands {
    private CityCommands() {
    }

    static void add(LiteralArgumentBuilder<CommandSourceStack> root) {
        root.then(Commands.literal("city")
                .then(Commands.literal("list").executes(Reply.safe(CityCommands::list)))
                .then(Commands.literal("show").then(Arguments.city("city").executes(Reply.safe(CityCommands::show))))
                .then(Commands.literal("go").then(Arguments.city("city").executes(Reply.safe(TravelCommands::city))))
                .then(Commands.literal("new").then(Arguments.free("name").then(Commands.literal("from")
                        .then(Arguments.city("city").executes(Reply.design(CityCommands::create))))))
                .then(Commands.literal("set").then(Arguments.ownCity("city")
                        .then(Arguments.free("setting").suggests((c, b) -> SharedSuggestionProvider.suggest(CityEditor.settings(), b))
                                .then(Commands.argument("value", StringArgumentType.greedyString())
                                        .executes(Reply.design(CityCommands::set))))))
                .then(Commands.literal("delete").then(Arguments.ownCity("city")
                        .executes(Reply.design(c -> Reply.fail(c, "sure_delete_city", Arguments.text(c, "city"))))
                        .then(Commands.literal("confirm").executes(Reply.design(CityCommands::delete))))));
    }

    private static int list(CommandContext<CommandSourceStack> c) {
        Library library = Planners.library();
        MutableComponent text = Texts.of("city_list");
        for (Library.Style s : library.styles.values()) {
            text.append("\n").append(Component.literal(s.name + " (")).append(sizes(library, s)).append(")");
            if (s.copyOf != null) {
                text.append(" ").append(Texts.of("copy_of", s.copyOf));
            }
        }
        return Reply.say(c, text);
    }

    private static Component sizes(Library library, Library.Style city) {
        return Texts.sizes(library.tiers.stream().map(t -> t.name).filter(city.tiers::contains).toList());
    }

    private static int show(CommandContext<CommandSourceStack> c) {
        Library library = Planners.library();
        String city = Arguments.text(c, "city");
        // Settings are listed the way they are typed; only the first line is in the player's language.
        Map<String, String> settings = CityEditor.describe(library, city);
        MutableComponent text = Component.literal(city + " (").append(sizes(library, library.styles.get(city))).append(")");
        settings.forEach((name, value) -> text.append("\n" + name + ": " + value));
        String buildings = library.buildings.values().stream().filter(b -> b.standsIn(library.styles.get(city))).map(b -> b.name)
                .distinct().sorted()
                .collect(Collectors.joining(", "));
        return Reply.say(c, text.append("\n").append(Texts.of("buildings_of", buildings)));
    }

    private static int create(CommandContext<CommandSourceStack> c) {
        String from = Arguments.text(c, "city"), name = CityEditor.create(Planners.library(), Arguments.text(c, "name"), from);
        return Reply.refresh(c, library -> {
            Reply.say(c, "city_made", name, from);
            Reply.say(c, "only_new_land");
        });
    }

    private static int set(CommandContext<CommandSourceStack> c) {
        String city = Arguments.text(c, "city"), setting = Arguments.text(c, "setting"), value = Arguments.text(c, "value");
        CityEditor.set(Planners.library(), city, setting, value);
        return Reply.refresh(c, library -> Reply.say(c, "city_set", city, setting, CityEditor.describe(library, city).get(setting)));
    }

    private static int delete(CommandContext<CommandSourceStack> c) {
        String city = Arguments.text(c, "city");
        CityEditor.delete(Planners.library(), city);
        return Reply.refresh(c, library -> Reply.say(c, "city_deleted", city));
    }
}
