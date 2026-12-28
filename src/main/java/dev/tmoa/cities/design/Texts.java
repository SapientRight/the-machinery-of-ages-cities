package dev.tmoa.cities.design;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.core.Problem;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

import java.util.Collection;
import java.util.List;

/** Every sentence of the mod comes from the language files; the server sends the key, the client reads it in its language. */
public final class Texts {
    private Texts() {
    }

    public static MutableComponent of(String key, Object... arguments) {
        return Component.translatable("message.tmoa_cities." + key, arguments);
    }

    public static MutableComponent of(DesignException e) {
        return with(e.key, e.arguments);
    }

    public static MutableComponent of(Problem problem) {
        return of("problem", problem.file(), with(problem.key(), problem.arguments()));
    }

    /** The name of a settlement size. Sizes of other people's data that have no name show their id. */
    public static MutableComponent size(String id) {
        return Component.translatableWithFallback("size.tmoa_cities." + id, id);
    }

    /** The names of several sizes. */
    public static MutableComponent sizes(Collection<String> ids) {
        MutableComponent text = Component.empty();
        for (String id : ids) {
            text.append(text.getSiblings().isEmpty() ? "" : ", ").append(size(id));
        }
        return text;
    }

    /** The name of what a building is: its public service, or else its category. */
    public static MutableComponent kind(String id) {
        return Component.translatableWithFallback("kind.tmoa_cities." + id, id);
    }

    public static MutableComponent rarity(Place.Rarity rarity) {
        return of("rarity." + rarity.key());
    }

    /** One line about a building, for the chat and the screen. */
    public static MutableComponent building(String name, int width, int depth, int minFloors, int maxFloors, String kind,
            int basements, int shops) {
        MutableComponent text = of("building", name, width, depth, minFloors, maxFloors, kind(kind));
        if (basements > 0) {
            text.append(", ").append(basements == 1 ? of("with_basement") : of("with_basements", basements));
        }
        return shops > 1 ? text.append(", ").append(of("with_shops", shops)) : text;
    }

    /** Only words and numbers may travel to a client. */
    private static MutableComponent with(String key, List<Object> arguments) {
        return of(key, arguments.stream().map(a -> a instanceof Number || a instanceof Component ? a : String.valueOf(a)).toArray());
    }
}
