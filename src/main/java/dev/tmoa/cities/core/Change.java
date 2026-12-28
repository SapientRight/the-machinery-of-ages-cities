package dev.tmoa.cities.core;

import com.google.gson.JsonObject;

import java.util.Set;

/**
 * One wish of a player about which building stands where. Kept apart from the buildings themselves, so that every
 * wish can be taken back without touching a design.
 *
 * @param file     name of its file
 * @param order    wishes work on the result of the earlier ones
 * @param kind     what happens to the target
 * @param target   the building that is replaced, removed or taken as the model
 * @param building the building that is put in; null for a removal
 * @param cities   city types it is about, "*" for all
 */
public record Change(String file, int order, Kind kind, String target, String building, Set<String> cities) implements Comparable<Change> {
    /** The names are also the keys of the target in the file. */
    public enum Kind {
        /** The target goes, the building takes over its places. */
        INSTEAD_OF,
        /** The building gets the same places next to the target. */
        LIKE,
        /** The target goes. */
        REMOVE;

        public String key() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    static Change read(String file, JsonObject j) {
        for (Kind kind : Kind.values()) {
            if (j.has(kind.key())) {
                String building = Json.text(j, "building", null);
                DesignException.check(kind == Kind.REMOVE || building != null, "change_without_building");
                Set<String> cities = Json.strings(j, "cities");
                return new Change(file, Json.integer(j, "order", 0), kind, j.get(kind.key()).getAsString(), building, cities.isEmpty()
                        ? Set.of("*") : Set.copyOf(cities));
            }
        }
        throw new DesignException("change_without_target");
    }

    /** A copied city follows its original, so a change there counts for the copy as well. */
    public boolean covers(Library.Style style) {
        return cities.contains("*") || style.family.stream().anyMatch(cities::contains);
    }

    @Override
    public int compareTo(Change other) {
        return order != other.order ? Integer.compare(order, other.order) : file.compareTo(other.file);
    }
}
