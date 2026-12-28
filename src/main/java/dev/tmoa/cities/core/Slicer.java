package dev.tmoa.cities.core;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntPredicate;

/**
 * Takes a whole building apart into ground floor, middle floors, roof and basement, and guesses where to cut and which
 * side is the front. Layers are counted from 1, the lowest one, in everything a player reads or types.
 */
public final class Slicer {
    /** Lowest storey that is taken for one, floor included. */
    private static final int STOREY = 3;
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};

    private Slicer() {
    }

    /** @param label base, floor_1 ..., roof or basement; @param from, to the layers it was cut from */
    public record Piece(String label, int from, int to, Template blocks) {
    }

    /** @param storeys how many middle floors the whole building had; the pieces hold each different one once */
    public record Result(List<Piece> pieces, int storeys) {
    }

    private static boolean empty(Mat m) {
        return m == null || m.isAir();
    }

    // ------------------------------------------------------ front

    /** The building turned so that this side (0 north, 1 east, 2 south, 3 west) becomes the front in the north. */
    public static Template facing(Template t, int front) {
        int q = 4 - front & 3;
        if (q == 0) {
            return t;
        }
        Template to = (q & 1) == 0 ? new Template(t.w, t.h, t.d) : new Template(t.d, t.h, t.w);
        for (int y = 0; y < t.h; y++) {
            for (int z = 0; z < t.d; z++) {
                for (int x = 0; x < t.w; x++) {
                    int nx = q == 1 ? t.d - 1 - z : q == 2 ? t.w - 1 - x : z, nz = q == 1 ? x : q == 2 ? t.d - 1 - z : t.w - 1 - x;
                    Mat m = t.get(x, y, z);
                    to.set(nx, y, nz, m == null ? null : m.turn(q));
                    Object data = t.data.get(t.index(x, y, z));
                    if (data != null) {
                        to.data.put(to.index(nx, y, nz), data);
                    }
                }
            }
        }
        return to;
    }

    /** The side most doors of the ground floor open to, or north where there is none. */
    public static int front(Template t, int ground) {
        float[] score = new float[4];
        for (int y = ground - 1; y < Math.min(t.h, ground + 3); y++) {
            for (int z = 0; z < t.d; z++) {
                for (int x = 0; x < t.w; x++) {
                    Mat m = t.get(x, y, z);
                    if (m == null || !m.id.endsWith("_door") || "upper".equals(m.props.get("half"))) {
                        continue;
                    }
                    for (int side = 0; side < 4; side++) {
                        // A door faces the way its builder looked, which is mostly into the house.
                        String facing = m.props.getOrDefault("facing", "");
                        boolean along = facing.equals(NAMES[side]) || facing.equals(NAMES[side + 2 & 3]);
                        int steps = along ? wayOut(t, x, y, z, SIDES[side]) : -1;
                        if (steps >= 0) {
                            score[side] += (facing.equals(NAMES[side + 2 & 3]) ? 3 : 2) - Math.min(steps, 40) / 41F;
                        }
                    }
                }
            }
        }
        int best = 0;
        for (int side = 1; side < 4; side++) {
            best = score[side] > score[best] ? side : best;
        }
        return best;
    }

    private static int wayOut(Template t, int x, int y, int z, int[] step) {
        int steps = 0;
        for (int a = x + step[0], b = z + step[1]; a >= 0 && b >= 0 && a < t.w && b < t.d; a += step[0], b += step[1], steps++) {
            Mat m = t.get(a, y, b);
            if (m != null && (m.isSolid() || m.kind == Mat.Kind.GLASS)) {
                return -1;
            }
        }
        return steps;
    }

    // ------------------------------------------------------ heights

    private static boolean soil(Mat m) {
        return switch (m.id) {
            case "minecraft:dirt", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:rooted_dirt", "minecraft:podzol",
                    "minecraft:sand", "minecraft:red_sand", "minecraft:gravel", "minecraft:clay" -> true;
            default -> false;
        };
    }

    /** The layer that holds the floor of the ground floor: the lowest one above plain soil that came along. */
    public static int ground(Template t) {
        int y = 0;
        while (y + 1 < t.h) {
            int all = 0, soil = 0, above = 0;
            for (int i = 0; i < t.w * t.d; i++) {
                Mat m = t.get(i % t.w, y, i / t.w);
                all += empty(m) ? 0 : 1;
                soil += !empty(m) && soil(m) ? 1 : 0;
                above += empty(t.get(i % t.w, y + 1, i / t.w)) ? 0 : 1;
            }
            if (soil < all * 0.9F || above < all * 0.8F) {
                break;
            }
            y++;
        }
        return y + 1;
    }

    /** Where storeys seem to begin above the ground floor: layers that close off most of the space inside. */
    public static List<Integer> storeys(Template t, int ground) {
        float[] cover = new float[t.h];
        int[] solid = new int[t.h];
        int widest = 0;
        int[] inside = new int[t.h];
        for (int y = ground - 1; y < t.h; y++) {
            boolean[] out = outside(t, y, y);
            for (int i = 0; i < out.length; i++) {
                Mat m = t.get(i % t.w, y, i / t.w);
                inside[y] += out[i] ? 0 : 1;
                solid[y] += m != null && (m.isSolid() || m.id.endsWith("_slab")) ? 1 : 0;
            }
            cover[y] = inside[y] == 0 ? 0 : (float) solid[y] / inside[y];
            widest = Math.max(widest, inside[y]);
        }
        List<Integer> found = new ArrayList<>();
        int last = ground;
        for (int y = ground - 1; y < t.h; y++) {
            int first = y;
            while (y < t.h && cover[y] >= 0.6F && inside[y] >= widest / 5) {
                y++;
            }
            boolean slab = y > first && (y == t.h || solid[y - 1] >= 1.5F * solid[y]);
            if (slab && first + 1 - last >= STOREY) {
                last = first + 1;
                found.add(last);
            }
        }
        return found;
    }

    // ------------------------------------------------------ cutting

    /**
     * @param ground layer with the floor of the ground floor; rooms under it become the basement, the rest is left out
     * @param cuts   layers where a storey begins, the last one the roof; none for a building in one piece
     * @param exact  whether a player gave the cuts; otherwise storeys that do not fit the others join their neighbour
     * @param most   how many different floors a building may have
     */
    public static Result cut(Template t, int ground, List<Integer> cuts, boolean exact, int most) {
        DesignException.check(ground >= 1 && ground < t.h, "bad_ground", t.h - 1);
        List<Integer> starts = new ArrayList<>(cuts);
        int before = ground;
        for (int cut : starts) {
            DesignException.check(cut > before && cut <= t.h, "bad_cuts", ground + 1, t.h);
            before = cut;
        }
        if (exact) {
            for (int i = 2; i < starts.size(); i++) {
                DesignException.check(starts.get(i) - starts.get(i - 1) == starts.get(1) - starts.get(0), "uneven_floors",
                        starts.get(1) - starts.get(0), i, starts.get(i) - starts.get(i - 1));
            }
        } else if (starts.size() > 2) {
            starts = longestRun(starts);
        }
        List<Piece> pieces = new ArrayList<>();
        int top = starts.isEmpty() ? t.h + 1 : starts.get(0), storeys = Math.max(0, starts.size() - 1);
        Template base = layers(t, ground, top - 1);
        boolean[] out = outside(base, 0, 0);
        for (int i = 0; i < out.length; i++) {
            if (out[i]) {
                base.set(i % t.w, 0, i / t.w, null); // the street or the yard of the lot shows here
            }
        }
        Template below = basement(t, ground, base);
        pieces.add(new Piece("base", ground, top - 1, base));
        List<Piece> floors = new ArrayList<>();
        for (int i = 0; i < storeys; i++) {
            floors.add(new Piece("floor_" + (i + 1), starts.get(i), starts.get(i + 1) - 1,
                    layers(t, starts.get(i), starts.get(i + 1) - 1)));
        }
        pieces.addAll(floors.subList(0, different(floors, most)));
        if (!starts.isEmpty()) {
            int roof = starts.get(starts.size() - 1);
            pieces.add(new Piece("roof", roof, t.h, layers(t, roof, t.h)));
        }
        if (below != null) {
            pieces.add(new Piece("basement", 1, ground - 1, below));
        }
        return new Result(pieces, storeys);
    }

    /** Middle floors are stacked in turn, so all of them need one height. The rest goes to the ground floor and the roof. */
    private static List<Integer> longestRun(List<Integer> starts) {
        int best = 0, length = 0;
        for (int from = 0; from < starts.size() - 1; from++) {
            int to = from + 1, high = starts.get(to) - starts.get(from);
            while (to + 1 < starts.size() && starts.get(to + 1) - starts.get(to) == high) {
                to++;
            }
            if (to - from > length) {
                best = from;
                length = to - from;
            }
        }
        return starts.subList(best, best + length + 1);
    }

    /** After how many floors they begin to repeat. */
    private static int different(List<Piece> floors, int most) {
        for (int n = 1; n < Math.min(most, floors.size()); n++) {
            boolean same = true;
            for (int i = n; same && i < floors.size(); i++) {
                same = floors.get(i).blocks.same(floors.get(i % n).blocks);
            }
            if (same) {
                return n;
            }
        }
        return Math.min(most, floors.size());
    }

    private static Template layers(Template t, int from, int to) {
        Template part = new Template(t.w, to - from + 1, t.d);
        for (int y = 0; y < part.h; y++) {
            for (int z = 0; z < t.d; z++) {
                for (int x = 0; x < t.w; x++) {
                    copy(t, x, from - 1 + y, z, part, y);
                }
            }
        }
        return part;
    }

    private static void copy(Template from, int x, int y, int z, Template to, int at) {
        to.set(x, at, z, from.get(x, y, z));
        Object data = from.data.get(from.index(x, y, z));
        if (data != null) {
            to.data.put(to.index(x, at, z), data);
        }
    }

    /** Empty cells of some layers that are connected with the edge, as layer * width * depth + z * width + x. */
    private static boolean[] outside(Template t, int low, int high) {
        int layer = t.w * t.d;
        boolean[] out = new boolean[layer * (high - low + 1)];
        ArrayDeque<int[]> open = new ArrayDeque<>();
        for (int y = low; y <= high; y++) {
            for (int i = 0; i < layer; i++) {
                int x = i % t.w, z = i / t.w;
                if (x == 0 || z == 0 || x == t.w - 1 || z == t.d - 1) {
                    visit(t, out, open, low, high, x, y, z);
                }
            }
        }
        while (!open.isEmpty()) {
            int[] c = open.poll();
            for (int[] side : SIDES) {
                visit(t, out, open, low, high, c[0] + side[0], c[1], c[2] + side[1]);
            }
            visit(t, out, open, low, high, c[0], c[1] - 1, c[2]);
            visit(t, out, open, low, high, c[0], c[1] + 1, c[2]);
        }
        return out;
    }

    private static void visit(Template t, boolean[] out, ArrayDeque<int[]> open, int low, int high, int x, int y, int z) {
        if (x < 0 || z < 0 || y < low || y > high || x >= t.w || z >= t.d || !empty(t.get(x, y, z))) {
            return;
        }
        int i = ((y - low) * t.d + z) * t.w + x;
        if (!out[i]) {
            out[i] = true;
            open.add(new int[] {x, y, z});
        }
    }

    /**
     * The rooms under the ground floor, or null when there is only soil. Openings in the floor above go down with them,
     * because a copy of the building without its basement needs a whole floor.
     */
    private static Template basement(Template t, int ground, Template base) {
        int layer = t.w * t.d, deep = ground - 1;
        if (deep < STOREY) {
            return null;
        }
        boolean[] out = outside(t, 0, deep - 1);
        int rooms = 0;
        for (int i = 0; i < out.length; i++) {
            rooms += !out[i] && empty(t.get(i % t.w, i / layer, i / t.w % t.d)) ? 1 : 0;
        }
        if (rooms < 8) {
            return null;
        }
        Template below = new Template(t.w, ground, t.d);
        for (int i = 0; i < out.length; i++) {
            if (!out[i]) {
                copy(t, i % t.w, i / layer, i / t.w % t.d, below, i / layer);
            }
        }
        Mat floor = usual(base);
        for (int i = 0; i < layer; i++) {
            int x = i % t.w, z = i / t.w;
            Mat here = base.get(x, 0, z), under = t.get(x, deep - 1, z);
            boolean way = here != null && !out[(deep - 1) * layer + i] && passable(here) && (under == null || passable(under));
            if (way) {
                copy(t, x, deep, z, below, deep);
                base.set(x, 0, z, floor);
                base.data.remove(base.index(x, 0, z));
            }
        }
        return below;
    }

    private static boolean passable(Mat m) {
        return m.isAir() || m.id.endsWith("_stairs") || m.id.endsWith("ladder") || m.id.endsWith("_trapdoor") || m.id.endsWith("_slab");
    }

    /** The block most of the lowest layer is made of. */
    private static Mat usual(Template base) {
        Map<Mat, Integer> count = new HashMap<>();
        Mat best = Mat.of("minecraft:smooth_stone");
        for (int i = 0; i < base.w * base.d; i++) {
            Mat m = base.get(i % base.w, 0, i / base.w);
            if (m != null && m.isSolid()) {
                int n = count.merge(m, 1, Integer::sum);
                best = n > count.getOrDefault(best, 0) || n == 1 && count.size() == 1 ? m : best;
            }
        }
        return best;
    }

    // ------------------------------------------------------ margins

    /** Without the empty layers and rows all around, which a selection usually has. Null when nothing is left. */
    public static int[] bounds(int w, int h, int d, IntPredicate filled) {
        int[] b = {w, h, d, -1, -1, -1};
        for (int i = 0; i < w * h * d; i++) {
            if (filled.test(i)) {
                int x = i % w, y = i / (w * d), z = i / w % d;
                b[0] = Math.min(b[0], x);
                b[1] = Math.min(b[1], y);
                b[2] = Math.min(b[2], z);
                b[3] = Math.max(b[3], x);
                b[4] = Math.max(b[4], y);
                b[5] = Math.max(b[5], z);
            }
        }
        return b[3] < 0 ? null : b;
    }
}
