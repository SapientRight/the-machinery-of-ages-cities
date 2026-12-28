package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.List;

/**
 * The water of a strait or canal beyond the edge of its city: a river that bends, narrows and ends. All of it lies at one
 * height, so nothing ever flows. Worked out from the seed and the rough shape of the land alone.
 */
final class River {
    /** The most a style may ask for; two rivers of different cities can then never meet. */
    static final int LONGEST = 480;
    /** Land beside the water that may be shaped. */
    static final int BANK = 28;
    private static final int STEP = 6, TRIES = 16, SHORTEST = 36;
    /** How far the land may lie below the water, and above it. */
    private static final int DAM = 5, GORGE = 20;

    /** Height of the uppermost water, the same as in the city. */
    final int level;
    final long seed;
    /** Whether it runs into the sea or a lake of its own height instead of coming to an end. */
    final boolean joins;
    /** The line of the river: place, half its width, layers of water, and how far outside of the city, below 0 inside. */
    private final float[] xs, zs, half, depth, out;
    private final int minX, minZ, maxX, maxZ;

    private River(int level, long seed, boolean joins, List<float[]> line) {
        this.level = level;
        this.seed = seed;
        this.joins = joins;
        int n = line.size();
        xs = new float[n];
        zs = new float[n];
        half = new float[n];
        depth = new float[n];
        out = new float[n];
        float x0 = 1e9F, z0 = 1e9F, x1 = -1e9F, z1 = -1e9F;
        for (int i = 0; i < n; i++) {
            float[] p = line.get(i);
            xs[i] = p[0];
            zs[i] = p[1];
            half[i] = p[2];
            depth[i] = p[3];
            out[i] = p[4];
            x0 = Math.min(x0, p[0] - p[2]);
            x1 = Math.max(x1, p[0] + p[2]);
            z0 = Math.min(z0, p[1] - p[2]);
            z1 = Math.max(z1, p[1] + p[2]);
        }
        minX = (int) x0 - BANK - 4;
        minZ = (int) z0 - BANK - 4;
        maxX = (int) x1 + BANK + 4;
        maxZ = (int) z1 + BANK + 4;
    }

    /** Whether any river of this settlement could get here; knows only how long they are. */
    static boolean mayReach(Settlement s, int x0, int z0, int x1, int z1) {
        int r = s.tier.radius + Settlement.LOT_REACH + s.river + s.style.waterWidth + 2 * BANK;
        return x1 >= s.x - r && x0 <= s.x + r && z1 >= s.z - r && z0 <= s.z + r;
    }

    boolean touches(int x0, int z0, int x1, int z1) {
        if (x1 < minX || x0 > maxX || z1 < minZ || z0 > maxZ) {
            return false;
        }
        for (int i = 0; i < xs.length; i++) {
            if (reaches(i, x0, z0, x1, z1)) {
                return true;
            }
        }
        return false;
    }

    private boolean reaches(int i, int x0, int z0, int x1, int z1) {
        float r = half[i] + BANK + STEP;
        return xs[i] + r >= x0 && xs[i] - r <= x1 && zs[i] + r >= z0 && zs[i] - r <= z1;
    }

    /** First and last point that matter for this rectangle. */
    int[] range(int x0, int z0, int x1, int z1) {
        int first = -1, last = -1;
        for (int i = 0; i < xs.length; i++) {
            if (reaches(i, x0, z0, x1, z1)) {
                first = first < 0 ? i : first;
                last = i;
            }
        }
        return first < 0 ? null : new int[] {Math.max(0, first - 1), Math.min(xs.length - 1, last + 1)};
    }

    /** Distance to the edge of the water, below 0 in the water itself. */
    float edge(int x, int z) {
        float[] found = new float[4];
        return nearest(x, z, 0, xs.length - 1, found) ? found[0] : Float.MAX_VALUE;
    }

    /**
     * What the river is like here: distance to the edge of the water, below 0 in the water itself, layers of water in the
     * middle, half its width, and how far outside of the city this is.
     */
    boolean nearest(int x, int z, int first, int last, float[] found) {
        float best = Float.MAX_VALUE, part = 0;
        int at = -1;
        for (int i = first; i < last; i++) {
            float bx = xs[i + 1] - xs[i], bz = zs[i + 1] - zs[i], px = x - xs[i], pz = z - zs[i], len = bx * bx + bz * bz;
            float t = len == 0 ? 0 : Rand.clamp((px * bx + pz * bz) / len, 0, 1);
            float ox = px - bx * t, oz = pz - bz * t;
            float edge = (float) Math.sqrt(ox * ox + oz * oz) - Rand.lerp(t, half[i], half[i + 1]);
            if (edge < best) {
                best = edge;
                at = i;
                part = t;
            }
        }
        if (at < 0) {
            return false;
        }
        float wide = Rand.lerp(part, half[at], half[at + 1]), away = Rand.lerp(part, out[at], out[at + 1]);
        // The shore is never a ruled line, except where it has to meet the quay.
        float rough = Math.min(4, wide * 0.35F) * Rand.clamp(away / 50, 0, 1);
        found[0] = best + (Rand.smooth(seed, x, z, 13) - 0.5F) * 2 * rough;
        found[1] = Rand.lerp(part, depth[at], depth[at + 1]);
        found[2] = wide;
        found[3] = away;
        return true;
    }

    /** Both ends of every canal and strait of a settlement. */
    static List<River> of(Planner planner, Settlement s, int cx, int cz) {
        List<River> rivers = new ArrayList<>();
        int[] land = room(planner, cx, cz);
        for (int[] span : Layout.water(s)) {
            for (int side = -1; side <= 1; side += 2) {
                River river = plan(planner, s, span, side, land);
                if (river != null) {
                    rivers.add(river);
                }
            }
        }
        return List.copyOf(rivers);
    }

    /**
     * The land on which these rivers may lie: half of every cell around their own, so that none can meet the river of a city
     * two cells away, or only their own cell when there is another city with water next to it.
     */
    private static int[] room(Planner planner, int cx, int cz) {
        int more = (planner.bounds(cx)[1] - planner.bounds(cx)[0]) / 2 - 8;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Settlement other = dx == 0 && dz == 0 ? null : planner.settlement(cx + dx, cz + dz);
                if (other != null && other.water) {
                    more = 0;
                }
            }
        }
        return new int[] {planner.bounds(cx)[0] - more, planner.bounds(cz)[0] - more, planner.bounds(cx)[1] + more,
                planner.bounds(cz)[1] + more};
    }

    private static River plan(Planner planner, Settlement s, int[] span, int side, int[] land) {
        int w = s.style.waterWidth, edge = s.tier.radius + Settlement.LOT_REACH, near = edge, far = -1;
        for (int lx = span[0]; lx <= span[1]; lx += lx == span[1] ? 1 : Math.min(3, span[1] - lx)) {
            for (int lz = 0; lz <= edge + 1; lz++) {
                if (s.weight(s.x + lx, s.z + side * lz) >= 1) {
                    far = Math.max(far, lz);
                } else {
                    near = Math.min(near, lz);
                }
            }
        }
        // The city has no bank here at all, so there is no water to go on with.
        if (far < 0) {
            return null;
        }
        boolean narrow = w < 30;
        int level = s.y - (narrow ? 2 : 4), layers = narrow ? 3 : 6;
        float wide = w / 2F - 2, x = s.x + span[0] + w / 2F - 0.5F;
        long seed = Rand.hash(s.seed ^ 0x51BE4, span[0], side);
        Course best = null;
        for (int i = 0; i < TRIES; i++) {
            Course next = new Course(planner, s, land, level, wide, x, s.z + side * (far + 6), side, Rand.hash(seed, i, 7));
            best = best == null || next.score > best.score ? next : best;
        }
        List<float[]> line = new ArrayList<>();
        for (int lz = Math.max(0, near - 16); lz < far + 6; lz += STEP) {
            line.add(new float[] {x, s.z + side * lz, wide, layers, lz - far - 6});
        }
        float length = best.joins ? best.points.size() * STEP : Math.max(SHORTEST, best.points.size() * STEP - 6);
        for (int i = 0; i * STEP <= length && i < best.points.size(); i++) {
            float half = half(wide, i * STEP / length, length, best.joins);
            float deep = 1 + (layers - 1) * (float) Math.sqrt(Math.min(1, half / wide));
            line.add(new float[] {best.points.get(i)[0], best.points.get(i)[1], half, deep, i * STEP});
        }
        return new River(level, seed, best.joins, line);
    }

    /** Half the width at a part of the way: long rivers thin out to a stream with a pond at its end, short ones are a round bay. */
    private static float half(float wide, float part, float length, boolean joins) {
        if (joins) {
            return wide * (1 - 0.4F * Rand.ease(part));
        }
        float round = wide * (float) Math.sqrt(Math.max(0, 1 - part * part));
        float thin = Math.min(wide, 1.6F + (wide - 1.6F) * (1 - Rand.ease(Rand.clamp((part - 0.05F) / 0.85F, 0, 1))));
        float pond = Rand.clamp(1 - Math.abs(part - 0.95F) / 0.05F, 0, 1);
        thin += Math.min(5, wide * 0.4F) * (float) Math.sqrt(pond);
        return Rand.lerp(Rand.clamp((length / wide - 2) / 2, 0, 1), round, thin);
    }

    /** One try at a way through the land, as far as it is possible. */
    private static final class Course {
        final List<float[]> points = new ArrayList<>();
        final float score;
        boolean joins;

        Course(Planner planner, Settlement s, int[] land, int level, float wide, float x, float z, int side, long seed) {
            float bend = 0.5F + 0.8F * Rand.unit(Rand.mix(seed)), uneven = 0;
            int least = Math.round(SHORTEST / (float) STEP) + 1, sea = planner.terrain.seaLevel() - 1, reached = 0, rest = -1;
            for (int i = 0; i * STEP <= s.river || i < least; i++) {
                float turn = Rand.ease(Math.min(1, i * STEP / 100F)) * (Rand.smooth(seed, i * STEP, 0, 210) - 0.5F) * 2 * bend;
                if (i > 0) {
                    x += Math.sin(turn) * STEP;
                    z += side * Math.cos(turn) * STEP;
                }
                if (reached == i && rest < 0) {
                    float half = wide * (1 - 0.9F * Rand.ease(Math.min(1, i * STEP / (float) Math.max(1, s.river))));
                    int fits = look(planner, s, land, level, sea, half, x, z, turn, side);
                    if (fits == JOINS) {
                        joins = true;
                        rest = 5;
                    }
                    if (fits != BLOCKED) {
                        reached++;
                        uneven += Math.abs(ground(planner, s, Math.round(x), Math.round(z)) - level - 2);
                    }
                }
                if (rest == 0 || rest < 0 && reached <= i && i >= least) {
                    break;
                }
                rest -= rest > 0 ? 1 : 0;
                points.add(new float[] {x, z});
            }
            score = reached * STEP - 7 * uneven / Math.max(1, reached) + (joins ? 60 : 0);
        }

        /** Height of the land once it has been levelled around the city. */
        private static int ground(Planner planner, Settlement s, int x, int z) {
            return Math.round(Rand.lerp(s.weight(x, z), planner.rough(x, z), s.y));
        }

        private static final int FREE = 0, BLOCKED = 1, JOINS = 2;

        private static int look(Planner planner, Settlement s, int[] land, int level, int sea, float half, float x, float z, float turn,
                int side) {
            float ax = (float) Math.cos(turn), az = -side * (float) Math.sin(turn);
            int reach = (int) half + BANK + 6, mx = Math.round(x), mz = Math.round(z);
            if (mx - reach < land[0] || mz - reach < land[1] || mx + reach > land[2] || mz + reach > land[3]) {
                return BLOCKED;
            }
            if (level == sea && planner.rough(mx, mz) < sea - 1) {
                return JOINS;
            }
            for (int across = -2; across <= 2; across++) {
                float off = across * (half + (Math.abs(across) == 2 ? 14 : 4)) / 2;
                int px = Math.round(x + ax * off), pz = Math.round(z + az * off), ground = ground(planner, s, px, pz);
                // Lower land would need a dam, the sea at another height a dike, higher land a gorge.
                if (ground < level - DAM || level != sea && ground < sea + 1
                        || ground > level + (Math.abs(across) == 2 ? GORGE + 6 : GORGE)) {
                    return BLOCKED;
                }
                Settlement other = planner.at(px, pz);
                if (other != null && other != s && other.weight(px, pz) > 0) {
                    return BLOCKED;
                }
            }
            // The city goes on beside the water at first; the river only must not turn back into it.
            for (int bank = -1; bank <= 1; bank += 2) {
                if (s.weight(Math.round(x + ax * bank * (half + 3)), Math.round(z + az * bank * (half + 3))) >= 1) {
                    return BLOCKED;
                }
            }
            for (int[] corner : new int[][] {{-reach, -reach}, {reach, -reach}, {-reach, reach}, {reach, reach}}) {
                Settlement other = planner.at(mx + corner[0], mz + corner[1]);
                if (other != null && other != s && other.weight(mx + corner[0], mz + corner[1]) >= 1) {
                    return BLOCKED;
                }
            }
            return FREE;
        }
    }
}
