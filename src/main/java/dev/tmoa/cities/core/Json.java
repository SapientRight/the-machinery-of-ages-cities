package dev.tmoa.cities.core;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Reads fields of the data files, with a value to fall back on where one is left out. */
public final class Json {
    private Json() {
    }

    static int integer(JsonObject j, String key, int fallback) {
        return j.has(key) ? j.get(key).getAsInt() : fallback;
    }

    static float number(JsonObject j, String key, float fallback) {
        return j.has(key) ? j.get(key).getAsFloat() : fallback;
    }

    static String text(JsonObject j, String key, String fallback) {
        return j.has(key) ? j.get(key).getAsString() : fallback;
    }

    /** A version of the mod such as "1.4.0" as a number that grows with it. */
    public static int version(String text) {
        int number = 0;
        String[] parts = text.split("[.+-]");
        for (int i = 0; i < 3; i++) {
            String part = i < parts.length ? parts[i] : i == 0 ? "" : "0";
            DesignException.check(part.matches("\\d{1,2}"), "bad_version", text);
            number = number * 100 + Integer.parseInt(part);
        }
        return number;
    }

    static int version(JsonObject j, String key, int fallback) {
        return j.has(key) ? version(j.get(key).getAsString()) : fallback;
    }

    static Set<String> strings(JsonObject j, String key) {
        Set<String> set = new HashSet<>();
        if (j.has(key)) {
            j.getAsJsonArray(key).forEach(e -> set.add(e.getAsString()));
        }
        return set;
    }

    static int[] ints(JsonArray a) {
        int[] out = new int[a.size()];
        for (int i = 0; i < out.length; i++) {
            out[i] = a.get(i).getAsInt();
        }
        return out;
    }

    /** One block or a list of blocks. */
    static Mat[] mats(JsonObject j, String key, String... fallback) {
        List<Mat> out = new ArrayList<>();
        if (j.has(key)) {
            JsonElement e = j.get(key);
            if (e.isJsonArray()) {
                e.getAsJsonArray().forEach(x -> out.add(Mat.of(x.getAsString())));
            } else {
                out.add(Mat.of(e.getAsString()));
            }
        } else {
            for (String s : fallback) {
                out.add(Mat.of(s));
            }
        }
        DesignException.check(!out.isEmpty(), "no_blocks", key);
        return out.toArray(new Mat[0]);
    }

    /** The id with its namespace, which may be left out for the blocks of the game itself. */
    static String full(String id) {
        return id.indexOf(':') < 0 ? "minecraft:" + id : id;
    }
}
