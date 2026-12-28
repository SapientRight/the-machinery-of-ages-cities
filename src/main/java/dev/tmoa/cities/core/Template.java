package dev.tmoa.cities.core;

import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** One building part, read from a normal structure file. A null cell means "leave the world alone" (structure void). */
public final class Template {
    public final int w, h, d;
    private final Mat[] cells;
    /** Extra block data by cell index, for example sign text. Opaque here, but for a String: that is what a container is stocked with. */
    public final Map<Integer, Object> data = new HashMap<>();

    public Template(int w, int h, int d) {
        this.w = w;
        this.h = h;
        this.d = d;
        this.cells = new Mat[w * h * d];
    }

    public int index(int x, int y, int z) {
        return (y * d + z) * w + x;
    }

    public void set(int x, int y, int z, Mat mat) {
        cells[index(x, y, z)] = mat;
    }

    public Mat get(int x, int y, int z) {
        return cells[index(x, y, z)];
    }

    /** What a container named "loot: gym" holds, or null for any other name. Names are written the way the game keeps them. */
    public static String kind(String name) {
        Matcher m = KIND.matcher(name);
        return m.find() ? m.group(1) : null;
    }

    private static final Pattern KIND = Pattern.compile("(?<![a-z_])loot: ?([a-z0-9_]{1,40})(?![A-Za-z0-9_ ])");

    private volatile int[] stock;

    /** Containers in this part, or its cupboards and fridges, which hold other things. */
    int stock(boolean cupboards) {
        if (stock == null) {
            int[] sum = new int[2];
            for (Mat m : cells) {
                if (m != null && (m.kind == Mat.Kind.CONTAINER || m.storage)) {
                    sum[m.kind == Mat.Kind.CONTAINER ? 0 : 1]++;
                }
            }
            stock = sum;
        }
        return stock[cupboards ? 1 : 0];
    }

    /** Containers with a name of their own, such as "loot: vault". */
    int named() {
        int sum = 0;
        for (var e : data.entrySet()) {
            Mat m = cells[e.getKey()];
            sum += e.getValue() instanceof String && m != null && m.kind == Mat.Kind.CONTAINER ? 1 : 0;
        }
        return sum;
    }

    /** Whether both hold the same blocks and the same texts. */
    public boolean same(Template other) {
        return w == other.w && h == other.h && d == other.d && Arrays.equals(cells, other.cells) && data.equals(other.data);
    }
}
