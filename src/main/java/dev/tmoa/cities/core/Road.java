package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/** A finished country road: a smooth line with a height for every point. */
public final class Road {
    private static final int GRID = 32;
    private static final int BUCKET = 6;
    /** Height of a road above the water of a river. */
    private static final int CLEARANCE = 3;
    private static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

    public final int width;
    public final long seed;
    public final float[] xs, zs, ys, along;
    private final int minX, minZ, maxX, maxZ;
    /** First and last point index per 64 block square, to answer chunks quickly. */
    private final Map<Long, int[]> index = new HashMap<>();

    private Road(int width, long seed, float[] xs, float[] zs, float[] ys) {
        this.width = width;
        this.seed = seed;
        this.xs = xs;
        this.zs = zs;
        this.ys = ys;
        this.along = new float[xs.length];
        float x0 = 1e9F, z0 = 1e9F, x1 = -1e9F, z1 = -1e9F;
        for (int i = 0; i < xs.length; i++) {
            if (i > 0) {
                along[i] = along[i - 1] + (float) Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]);
            }
            x0 = Math.min(x0, xs[i]);
            x1 = Math.max(x1, xs[i]);
            z0 = Math.min(z0, zs[i]);
            z1 = Math.max(z1, zs[i]);
            int reach = 32;
            for (int bx = (int) Math.floor(xs[i] - reach) >> BUCKET; bx <= (int) Math.floor(xs[i] + reach) >> BUCKET; bx++) {
                for (int bz = (int) Math.floor(zs[i] - reach) >> BUCKET; bz <= (int) Math.floor(zs[i] + reach) >> BUCKET; bz++) {
                    int at = i;
                    index.merge(Planner.key(bx, bz), new int[] {i, i}, (old, fresh) -> {
                        old[1] = at;
                        return old;
                    });
                }
            }
        }
        minX = (int) x0 - 32;
        minZ = (int) z0 - 32;
        maxX = (int) x1 + 32;
        maxZ = (int) z1 + 32;
    }

    public boolean touches(int x0, int z0, int x1, int z1) {
        return x1 >= minX && x0 <= maxX && z1 >= minZ && z0 <= maxZ && range(x0, z0) != null;
    }

    int[] range(int x, int z) {
        return index.get(Planner.key(x + 8 >> BUCKET, z + 8 >> BUCKET));
    }

    /** Finds a gentle, mostly dry route. Null when the sea is too wide. */
    static Road search(Planner planner, Settlement a, Settlement b) {
        int[] from = gate(a, b), to = gate(b, a);
        int sx = Math.floorDiv(from[2], GRID), sz = Math.floorDiv(from[3], GRID), tx = Math.floorDiv(to[2], GRID),
                tz = Math.floorDiv(to[3], GRID);
        int pad = 7, x0 = Math.min(sx, tx) - pad, z0 = Math.min(sz, tz) - pad, w = Math.abs(sx - tx) + 2 * pad + 1, d = Math.abs(sz - tz)
                + 2 * pad + 1;
        float[] cost = new float[w * d];
        int[] back = new int[w * d];
        boolean[] done = new boolean[w * d];
        Arrays.fill(cost, Float.MAX_VALUE);
        int start = (sz - z0) * w + sx - x0, goal = (tz - z0) * w + tx - x0;
        PriorityQueue<float[]> open = new PriorityQueue<>((p, q) -> Float.compare(p[0], q[0]));
        cost[start] = 0;
        back[start] = -1;
        open.add(new float[] {0, start});
        int sea = planner.terrain.seaLevel();
        while (!open.isEmpty()) {
            int at = (int) open.poll()[1];
            if (done[at]) {
                continue;
            }
            done[at] = true;
            if (at == goal) {
                break;
            }
            int gx = at % w + x0, gz = at / w + z0, here = Math.max(planner.coarse(gx, gz), sea);
            for (int[] step : STEPS) {
                int nx = gx + step[0], nz = gz + step[1], ix = nx - x0, iz = nz - z0;
                if (ix < 0 || iz < 0 || ix >= w || iz >= d || done[iz * w + ix]) {
                    continue;
                }
                int ground = planner.coarse(nx, nz);
                float slope = Math.abs(Math.max(ground, sea) - here) / (float) GRID;
                float length = (step[0] != 0 && step[1] != 0 ? 1.414F : 1) * GRID;
                float price = length * (1 + slope * 6 + (ground < sea - 1 ? 2.5F : 0));
                Settlement other = planner.at(nx * GRID, nz * GRID);
                if (other != null && other.weight(nx * GRID, nz * GRID) > 0.5F) {
                    price += length * 8;
                }
                float total = cost[at] + price;
                int next = iz * w + ix;
                if (total < cost[next]) {
                    cost[next] = total;
                    back[next] = at;
                    open.add(new float[] {total + (float) Math.hypot(nx - tx, nz - tz) * GRID, next});
                }
            }
        }
        if (!done[goal]) {
            return null;
        }
        List<float[]> line = new ArrayList<>();
        line.add(new float[] {to[0], to[1]});
        int water = 0, widest = 0;
        for (int at = goal; at >= 0; at = back[at]) {
            int gx = at % w + x0, gz = at / w + z0;
            water = planner.coarse(gx, gz) < sea - 1 ? water + GRID : 0;
            widest = Math.max(widest, water);
            line.add(new float[] {gx * GRID, gz * GRID});
        }
        line.add(new float[] {from[0], from[1]});
        if (widest > 420) {
            return null;
        }
        return finish(planner, a, b, line);
    }

    /** The gate itself and a point further out, so that the road leaves straight. */
    private static int[] gate(Settlement s, Settlement other) {
        int dx = other.x - s.x, dz = other.z - s.z, near = s.gate(), far = near + 56;
        return Math.abs(dx) > Math.abs(dz)
                ? new int[] {s.x + Integer.signum(dx) * near, s.z, s.x + Integer.signum(dx) * far, s.z}
                : new int[] {s.x, s.z + (dz < 0 ? -1 : 1) * near, s.x, s.z + (dz < 0 ? -1 : 1) * far};
    }

    private static Road finish(Planner planner, Settlement a, Settlement b, List<float[]> line) {
        java.util.Collections.reverse(line);
        for (int round = 0; round < 3; round++) {
            List<float[]> next = new ArrayList<>();
            next.add(line.get(0));
            for (int i = 0; i + 1 < line.size(); i++) {
                float[] p = line.get(i), q = line.get(i + 1);
                next.add(new float[] {p[0] * .75F + q[0] * .25F, p[1] * .75F + q[1] * .25F});
                next.add(new float[] {p[0] * .25F + q[0] * .75F, p[1] * .25F + q[1] * .75F});
            }
            next.add(line.get(line.size() - 1));
            line = next;
        }
        // Even spacing of about four blocks.
        List<float[]> even = new ArrayList<>();
        even.add(line.get(0));
        float left = 4;
        for (int i = 0; i + 1 < line.size(); i++) {
            float[] p = line.get(i), q = line.get(i + 1);
            float length = (float) Math.hypot(q[0] - p[0], q[1] - p[1]), at = left;
            for (; at < length; at += 4) {
                even.add(new float[] {Rand.lerp(at / length, p[0], q[0]), Rand.lerp(at / length, p[1], q[1])});
            }
            left = at - length;
        }
        even.add(line.get(line.size() - 1));
        int n = even.size(), sea = planner.terrain.seaLevel();
        float[] xs = new float[n], zs = new float[n], ys = new float[n];
        int last = 0;
        for (int i = 0; i < n; i++) {
            xs[i] = even.get(i)[0];
            zs[i] = even.get(i)[1];
            if (i % 5 == 0 || i == n - 1) {
                ys[i] = Math.max(planner.terrain.ground(Math.round(xs[i]), Math.round(zs[i])), sea + 3);
                for (int k = last + 1; k < i; k++) {
                    ys[k] = Rand.lerp((k - last) / (float) (i - last), ys[last], ys[i]);
                }
                last = i;
            }
        }
        ys[0] = a.y;
        ys[n - 1] = b.y;
        for (int round = 0; round < 30; round++) {
            float before = ys[0];
            for (int i = 1; i + 1 < n; i++) {
                float here = ys[i];
                ys[i] = (before + here * 2 + ys[i + 1]) / 4;
                before = here;
            }
        }
        // At most one block up or down every five blocks, measured from both ends.
        float climb = 0.8F;
        for (int i = 1; i < n; i++) {
            ys[i] = Rand.clamp(ys[i], ys[i - 1] - climb, ys[i - 1] + climb);
        }
        ys[n - 1] = b.y;
        for (int i = n - 2; i > 0; i--) {
            ys[i] = Rand.clamp(ys[i], ys[i + 1] - climb, ys[i + 1] + climb);
        }
        int width = Math.min(a.tier.roadWidth, b.tier.roadWidth);
        clear(planner, xs, zs, ys, width / 2F + 6, climb);
        return new Road(width, Rand.mix(a.seed ^ b.seed * 31), xs, zs, ys);
    }

    /** Lifts the road over every river that comes out of a city, with ramps on both sides. */
    private static void clear(Planner planner, float[] xs, float[] zs, float[] ys, float beside, float climb) {
        int n = xs.length, reach = (int) beside + 1;
        boolean lifted = false;
        for (int i = 1; i < n - 1; i++) {
            int x = Math.round(xs[i]), z = Math.round(zs[i]);
            for (River river : planner.rivers(x - reach, z - reach, x + reach, z + reach)) {
                if (ys[i] < river.level + CLEARANCE && river.edge(x, z) < beside) {
                    ys[i] = river.level + CLEARANCE;
                    lifted = true;
                }
            }
        }
        if (lifted) {
            for (int i = 2; i < n - 1; i++) {
                ys[i] = Math.max(ys[i], ys[i - 1] - climb);
            }
            for (int i = n - 3; i > 0; i--) {
                ys[i] = Math.max(ys[i], ys[i + 1] - climb);
            }
        }
    }

    /** Nearest point of the road: distance, height, position along the road and direction. Null when out of reach. */
    float[] nearest(int x, int z, int[] range, float reach) {
        float best = reach * reach;
        int at = -1;
        float part = 0;
        for (int i = range[0]; i < range[1]; i++) {
            float ax = xs[i], az = zs[i], bx = xs[i + 1] - ax, bz = zs[i + 1] - az, px = x - ax, pz = z - az;
            float len = bx * bx + bz * bz;
            float t = len == 0 ? 0 : Rand.clamp((px * bx + pz * bz) / len, 0, 1);
            float ox = px - bx * t, oz = pz - bz * t, dist = ox * ox + oz * oz;
            if (dist < best) {
                best = dist;
                at = i;
                part = t;
            }
        }
        if (at < 0) {
            return null;
        }
        float dx = xs[at + 1] - xs[at], dz = zs[at + 1] - zs[at];
        float side = dx * (z - zs[at]) - dz * (x - xs[at]) < 0 ? -1 : 1;
        return new float[] {(float) Math.sqrt(best) * side, Rand.lerp(part, ys[at], ys[at + 1]),
                Rand.lerp(part, along[at], along[at + 1]), dx, dz};
    }

    public int points() {
        return xs.length;
    }
}
