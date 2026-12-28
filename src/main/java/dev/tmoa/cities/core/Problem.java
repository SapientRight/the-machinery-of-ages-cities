package dev.tmoa.cities.core;

import java.util.List;

/** A data file that could not be used as it is. The file is skipped, the rest of the world goes on. */
public record Problem(String file, String key, List<Object> arguments) {
    static Problem of(String file, RuntimeException e) {
        return e instanceof DesignException d ? new Problem(file, d.key, d.arguments)
                : new Problem(file, "unreadable", List.of(e.toString()));
    }

    @Override
    public String toString() {
        return file + ": " + key + " " + arguments;
    }
}
