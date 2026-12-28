package dev.tmoa.cities.design;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import dev.tmoa.cities.core.Change;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.EmptyBlockGetter;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Own city types: copies of an existing one, of which a few simple things can be changed. */
public final class CityEditor {
    /** Kinds of land a city can lie in. */
    public static final List<String> CLIMATES = List.of("temperate", "taiga", "snow", "savanna", "desert", "badlands", "jungle", "swamp");

    /** Turns what a player typed into what the file holds, or says what would be right. */
    private interface Reader {
        JsonElement read(Library library, String value);
    }

    private record Setting(String field, Reader reader) {
    }

    private static final Map<String, Setting> SETTINGS = new LinkedHashMap<>();

    static {
        SETTINGS.put("size", new Setting("tiers",
                (library, value) -> names(value, library.tiers.stream().map(t -> t.name).toList(), "size")));
        SETTINGS.put("climate", new Setting("climates", (library, value) -> value.equals("any")
                ? names(String.join(",", CLIMATES), CLIMATES, "climate")
                : names(value, CLIMATES, "climate")));
        SETTINGS.put("frequency", new Setting("weight", whole("frequency", 0, 1000)));
        SETTINGS.put("street_width", new Setting("street", whole("street_width", 5, 21)));
        SETTINGS.put("avenue_width", new Setting("avenue", whole("avenue_width", 5, 31)));
        SETTINGS.put("pavement_width", new Setting("sidewalk", whole("pavement_width", 0, 5)));
        SETTINGS.put("road", new Setting("road", (library, value) -> blocks(value)));
        SETTINGS.put("pavement", new Setting("walk", (library, value) -> blocks(value)));
        SETTINGS.put("curb", new Setting("curb", (library, value) -> blocks(value)));
        SETTINGS.put("yard", new Setting("yard", (library, value) -> blocks(value)));
        SETTINGS.put("parks", new Setting("parks", percent("parks", 60)));
        SETTINGS.put("parking", new Setting("parking", percent("parking", 40)));
        SETTINGS.put("squares", new Setting("plazas", percent("squares", 40)));
        SETTINGS.put("empty_lots", new Setting("empty", percent("empty_lots", 80)));
        SETTINGS.put("cars", new Setting("cars", percent("cars", 100)));
        SETTINGS.put("trees", new Setting("trees", percent("trees", 100)));
        SETTINGS.put("lamps", new Setting("lamps", percent("lamps", 100)));
    }

    private CityEditor() {
    }

    public static Set<String> settings() {
        return SETTINGS.keySet();
    }

    private static Reader whole(String name, int min, int max) {
        return (library, value) -> new JsonPrimitive(number(name, value, min, max));
    }

    private static Reader percent(String name, int max) {
        return (library, value) -> new JsonPrimitive(number(name, value.replace("%", "").trim(), 0, max) / 100F);
    }

    private static int number(String name, String value, int min, int max) {
        try {
            int n = Integer.parseInt(value.trim());
            if (n >= min && n <= max) {
                return n;
            }
        } catch (NumberFormatException e) {
            // The answer below fits both cases.
        }
        throw new DesignException("bad_number", name, min, max);
    }

    private static JsonArray names(String value, List<String> known, String what) {
        JsonArray list = new JsonArray();
        for (String name : value.split("[,\\s]+")) {
            if (!known.contains(name)) {
                throw new DesignException("bad_choice", what, name, String.join(", ", known));
            }
            list.add(name);
        }
        return list;
    }

    private static JsonArray blocks(String value) {
        JsonArray list = new JsonArray();
        for (String name : value.split("[,\\s]+")) {
            ResourceLocation id = ResourceLocation.tryParse(name);
            if (id == null || !BuiltInRegistries.BLOCK.containsKey(id)) {
                throw new DesignException("no_such_block", name);
            }
            if (!BuiltInRegistries.BLOCK.get(id).defaultBlockState().isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO)) {
                throw new DesignException("not_solid", name);
            }
            list.add(id.toString());
        }
        return list;
    }

    private static Library.Style known(Library library, String city) {
        Library.Style style = library.styles.get(city);
        if (style == null) {
            throw new DesignException("unknown_city", city);
        }
        return style;
    }

    /** Whether the city is in the player's own collection and may be changed. */
    public static boolean own(Library library, String city) {
        return DesignFolder.OWN.equals(library.origins.get("style/" + city));
    }

    public static String create(Library library, String typed, String from) {
        String name = DesignFiles.newName(typed);
        if (library.sources.containsKey("style/" + name)) {
            throw new DesignException("name_in_use", name);
        }
        known(library, from);
        JsonObject json = library.sources.get("style/" + from).deepCopy();
        json.addProperty("copy_of", from);
        DesignFiles.writeJson("style", name, json);
        return name;
    }

    public static void set(Library library, String city, String setting, String value) {
        known(library, city);
        if (!own(library, city)) {
            throw new DesignException("not_your_city", city);
        }
        Setting known = SETTINGS.get(setting);
        if (known == null) {
            throw new DesignException("bad_choice", "setting", setting, String.join(", ", SETTINGS.keySet()));
        }
        JsonObject json = library.sources.get("style/" + city).deepCopy();
        json.add(known.field, known.reader.read(library, value));
        // Finds what is wrong only together, such as pavements wider than the street.
        Library.Style.read(city, json);
        DesignFiles.writeJson("style", city, json);
    }

    public static void delete(Library library, String city) {
        known(library, city);
        if (!own(library, city)) {
            throw new DesignException("not_your_city", city);
        }
        List<String> copies = library.styles.values().stream().filter(s -> city.equals(s.copyOf)).map(s -> s.name).toList();
        if (!copies.isEmpty()) {
            throw new DesignException("has_copies", city, String.join(", ", copies));
        }
        DesignFiles.retire(DesignFiles.json("style", city));
        library.changes.stream().filter(c -> c.cities().equals(Set.of(city))).map(Change::file).forEach(Changes::withdraw);
    }

    /** The settings of a city the way they are typed. */
    public static Map<String, String> describe(Library library, String city) {
        known(library, city);
        JsonObject json = library.sources.get("style/" + city);
        Map<String, String> out = new LinkedHashMap<>();
        SETTINGS.forEach((name, setting) -> {
            if (json.has(setting.field)) {
                out.put(name, typed(name, json.get(setting.field)));
            }
        });
        return out;
    }

    private static String typed(String name, JsonElement value) {
        if (value.isJsonArray()) {
            List<String> all = value.getAsJsonArray().asList().stream().map(JsonElement::getAsString).toList();
            return name.equals("climate") && (all.contains("*") || all.containsAll(CLIMATES)) ? "any" : String.join(",", all);
        }
        boolean share = Arrays.asList("parks", "parking", "squares", "empty_lots", "cars", "trees", "lamps").contains(name);
        return share ? Math.round(value.getAsFloat() * 100) + "%" : value.getAsString();
    }
}
