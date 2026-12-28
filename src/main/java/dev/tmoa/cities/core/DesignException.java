package dev.tmoa.cities.core;

import java.util.List;

/**
 * Something is wrong with a design or a request, and a person can put it right. The key names a sentence of the
 * language files (<code>message.tmoa_cities.KEY</code>), the arguments fill its gaps.
 */
public final class DesignException extends IllegalArgumentException {
    public final String key;
    public final List<Object> arguments;

    public DesignException(String key, Object... arguments) {
        super(key + (arguments.length == 0 ? "" : " " + List.of(arguments)));
        this.key = key;
        this.arguments = List.of(arguments);
    }

    static void check(boolean fine, String key, Object... arguments) {
        if (!fine) {
            throw new DesignException(key, arguments);
        }
    }
}
