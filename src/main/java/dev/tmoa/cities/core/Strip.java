package dev.tmoa.cities.core;

import com.google.gson.JsonObject;

import static dev.tmoa.cities.core.Json.integer;

/**
 * One rectangle of blocks on the plot of a lone place: a runway, a car park, a line of paint, a fence. Counted from the north-west
 * corner of the plot before it is turned. A strip on the ground may leave the plot; there it follows the land and fades away.
 *
 * @param y     layer of the lowest blocks, 0 for the ground itself
 * @param high  how many layers
 * @param on    along the longer side: so many blocks are laid ...
 * @param off   ... and so many left out
 * @param ring  whether only the edge of the rectangle is laid
 * @param wear  share of the blocks that are missing
 */
record Strip(int x, int z, int w, int d, int y, int high, Mat[] blocks, int on, int off, boolean ring, float wear) {
    static Strip read(JsonObject j) {
        int[] size = Json.ints(j.getAsJsonArray("size"));
        DesignException.check(size.length == 2 && Math.min(size[0], size[1]) > 0, "bad_number", "size", 1, 512);
        int[] every = j.has("every") ? Json.ints(j.getAsJsonArray("every")) : new int[] {1, 0};
        DesignException.check(every.length == 2 && every[0] > 0 && every[1] >= 0, "bad_number", "every", 1, 512);
        int y = integer(j, "y", 0), high = integer(j, "high", 1);
        DesignException.check(y >= 0 && high >= 1 && y + high <= 32, "bad_number", "high", 1, 32);
        return new Strip(integer(j, "x", 0), integer(j, "z", 0), size[0], size[1], y, high, Json.mats(j, "blocks", "minecraft:gravel"),
                every[0], every[1], j.has("ring") && j.get("ring").getAsBoolean(), Json.number(j, "wear", 0));
    }

    /** Whether it covers this block of the plot. */
    boolean covers(int u, int v) {
        int a = u - x, b = v - z;
        return a >= 0 && b >= 0 && a < w && b < d && (off == 0 || (w >= d ? a : b) % (on + off) < on)
                && (!ring || a == 0 || b == 0 || a == w - 1 || b == d - 1);
    }
}
