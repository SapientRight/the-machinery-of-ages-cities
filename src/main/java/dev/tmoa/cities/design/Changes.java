package dev.tmoa.cities.design;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import dev.tmoa.cities.core.Change;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import net.minecraft.resources.ResourceLocation;

import java.util.List;
import java.util.stream.Stream;

/** Writes and takes back the wishes of players about which building stands where. */
public final class Changes {
    /** The word for every city. */
    public static final String ALL = "all";

    private Changes() {
    }

    /** A wish that was written, and what its file held before. */
    public record Stored(String file, JsonObject before) {
        /** Puts back what was there. */
        public void undo() {
            if (before == null) {
                withdraw(file);
            } else {
                DesignFiles.writeJson("change", file, before);
            }
        }
    }

    /** Stores a wish. One city has one wish per building, so a new one replaces the old. */
    public static Stored add(Library library, Change.Kind kind, String target, String building, String city) {
        known(library, target);
        if (kind != Change.Kind.REMOVE) {
            known(library, building);
            if (building.equals(target)) {
                throw new DesignException("same_building", building);
            }
        }
        if (!city.equals(ALL) && !library.styles.containsKey(city)) {
            throw new DesignException("unknown_city", city);
        }
        JsonObject json = new JsonObject();
        json.addProperty("order", library.changes.stream().mapToInt(Change::order).max().orElse(0) + 1);
        json.addProperty(kind.key(), target);
        if (building != null) {
            json.addProperty("building", building);
        }
        JsonArray cities = new JsonArray();
        cities.add(city.equals(ALL) ? "*" : city);
        json.add("cities", cities);
        String name = ((kind == Change.Kind.LIKE ? building + "__like__" : "") + target + "__" + city).replace('/', '.');
        DesignFiles.writeJson("change", name, json);
        return new Stored(name, library.sources.get("change/" + name));
    }

    static Library.Building known(Library library, String building) {
        Library.Building b = library.designs.get(building);
        if (b == null) {
            throw new DesignException("unknown_building", building);
        }
        return b;
    }

    public static void withdraw(String file) {
        DesignFiles.retire(DesignFiles.json("change", file));
    }

    /**
     * Takes back what was changed about a building: swaps and removals of it, additions of it, and for a building
     * of the mod also its new shape. With a city only the wishes for that city go.
     */
    public static int restore(Library library, String building, String city) {
        int count = 0;
        String elsewhere = null;
        for (Change c : library.changes) {
            boolean about = c.target().equals(building) && c.kind() != Change.Kind.LIKE || building.equals(c.building());
            if (!about || !city.equals(ALL) && !c.cities().contains(city)) {
                continue;
            }
            if (DesignFiles.retire(DesignFiles.json("change", c.file()))) {
                count++;
            } else {
                elsewhere = library.origins.get("change/" + c.file());
            }
        }
        if (city.equals(ALL) && library.shipped.containsKey("building/" + building)) {
            count += retire(library, building) ? 1 : 0;
            count += DesignFiles.retire(DesignFiles.json("place", building)) ? 1 : 0;
        }
        if (count == 0) {
            throw elsewhere != null ? new DesignException("change_elsewhere", building, elsewhere)
                    : new DesignException("nothing_to_restore", building);
        }
        return count;
    }

    /** Moves the files of a building out of the player's collection. */
    static boolean retire(Library library, String building) {
        boolean any = false;
        for (ResourceLocation id : Blueprint.parts(library, building).values()) {
            any |= DesignFiles.retire(DesignFiles.part(id));
        }
        return any | DesignFiles.retire(DesignFiles.json("building", building));
    }

    /** Deletes a building the player made, together with every wish that names it. */
    public static void delete(Library library, String building) {
        known(library, building);
        if (library.shipped.containsKey("building/" + building)) {
            throw new DesignException("not_yours", building);
        }
        if (!retire(library, building)) {
            throw new DesignException("change_elsewhere", building, String.valueOf(library.origins.get("building/" + building)));
        }
        List<Change> about = library.changes.stream()
                .filter(c -> Stream.of(c.target(), String.valueOf(c.building())).anyMatch(building::equals))
                .toList();
        about.forEach(c -> withdraw(c.file()));
        DesignFiles.retire(DesignFiles.json("place", building));
    }
}
