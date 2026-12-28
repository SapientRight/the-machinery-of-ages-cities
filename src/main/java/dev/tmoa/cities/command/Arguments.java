package dev.tmoa.cities.command;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.design.CityEditor;
import dev.tmoa.cities.world.Planners;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;

import java.util.function.Function;
import java.util.stream.Stream;

/** Names in commands, with suggestions. Names with a slash, which come from other data packs, are put in quotes. */
final class Arguments {
    private Arguments() {
    }

    private static RequiredArgumentBuilder<CommandSourceStack, String> named(String name, Function<Library, Stream<String>> known) {
        SuggestionProvider<CommandSourceStack> suggest = (c, b) -> SharedSuggestionProvider.suggest(
                known.apply(Planners.library()).map(StringArgumentType::escapeIfRequired), b);
        return Commands.argument(name, StringArgumentType.string()).suggests(suggest);
    }

    static RequiredArgumentBuilder<CommandSourceStack, String> building(String name) {
        return named(name, library -> library.designs.keySet().stream());
    }

    static RequiredArgumentBuilder<CommandSourceStack, String> city(String name) {
        return named(name, library -> library.styles.keySet().stream());
    }

    static RequiredArgumentBuilder<CommandSourceStack, String> ownCity(String name) {
        return named(name, library -> library.styles.keySet().stream().filter(s -> CityEditor.own(library, s)));
    }

    /** The sizes of settlements and the lone places. */
    static RequiredArgumentBuilder<CommandSourceStack, String> size(String name) {
        return named(name, library -> Stream.concat(library.tiers.stream().map(t -> t.name), library.places.keySet().stream()));
    }

    static RequiredArgumentBuilder<CommandSourceStack, String> rarity(String name) {
        return named(name, library -> Place.Rarity.KEYS.stream());
    }

    /** One kind of country; several are written with commas between them, in quotes. */
    static RequiredArgumentBuilder<CommandSourceStack, String> country(String name) {
        return named(name, library -> Stream.concat(Stream.of("any"), Place.COUNTRY.stream()));
    }

    /** Every city type, and words for places where people still live, with a canal or strait and without. */
    static RequiredArgumentBuilder<CommandSourceStack, String> style(String name) {
        return named(name, library -> Stream.concat(Stream.of("inhabited", "waterside", "dry"), library.styles.keySet().stream()));
    }

    static RequiredArgumentBuilder<CommandSourceStack, String> free(String name) {
        return Commands.argument(name, StringArgumentType.string());
    }

    static String text(CommandContext<CommandSourceStack> c, String name) {
        return StringArgumentType.getString(c, name);
    }
}
