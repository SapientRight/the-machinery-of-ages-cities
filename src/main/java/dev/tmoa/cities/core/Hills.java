package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.List;

/** Height of the streets, blocks and parks of one settlement: every block is flat, the streets between them climb. */
final class Hills {
    /** Width of a row of parked cars, which must stand level. */
    private static final int PARKED = 3;

    private final Settlement settlement;
    private final Library.Style style;
    private final Layout.Axis ax, az;
    private final Layout.Use[][] uses;

    Hills(Settlement settlement, Layout.Axis ax, Layout.Axis az, Layout.Use[][] uses) {
        this.settlement = settlement;
        this.style = settlement.style;
        this.ax = ax;
        this.az = az;
        this.uses = uses;
        raise();
    }

    /** Keeps the ground of a park flat where something stands on it. */
    void flatten(int x0, int z0, int x1, int z1) {
        flats.add(new int[] {x0, z0, x1, z1});
    }

    /** Height of every block above or below the settlement's own height. A block is flat; the streets between take up the difference. */
    private int[][] levels;
    /** Places in parks and on empty land that must stay flat: x0, z0, x1, z1. */
    private final List<int[]> flats = new ArrayList<>();

    /** Columns of a street over which it climbs. Wide streets keep a flat lane for parked cars on both sides. */
    private int ramp(int width) {
        int lane = width - 2 * style.sidewalk;
        return lane >= 2 * PARKED + 3 ? lane - 2 * PARKED : lane;
    }

    private int climb(int width) {
        return ramp(width) >= 5 && width >= 9 ? 2 : 1;
    }

    /** Gentle hills: part of the natural slope and some of our own, never steeper than the streets can take. */
    void raise() {
        int n = uses.length, m = uses[0].length;
        int[][] free = new int[n][m], h = new int[n][m];
        int far = settlement.tier.radius;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < m; j++) {
                int[] bx = ax.blocks.get(i), bz = az.blocks.get(j);
                int x = (bx[0] + bx[1]) / 2, z = (bz[0] + bz[1]) / 2;
                // Water is level, and country roads arrive at the settlement's own height.
                boolean gate = (i == ax.main || i == ax.main - 1) && Math.max(Math.abs(bz[0]), Math.abs(bz[1])) >= far
                        || (j == az.main || j == az.main - 1) && Math.max(Math.abs(bx[0]), Math.abs(bx[1])) >= far;
                free[i][j] = gate || uses[i][j] == Layout.Use.WATER ? 0 : 99;
                float natural = Rand.clamp((settlement.land.applyAsInt(settlement.x + x, settlement.z + z) - settlement.y) * 0.5F, -4, 5);
                float hilly = settlement.options.hills();
                float own = (Rand.smooth(settlement.seed ^ 0x4111, x, z, 190) - 0.5F) * 15
                        + (Rand.smooth(settlement.seed ^ 0x4112, x, z, 85) - 0.5F) * 6;
                h[i][j] = Math.max(Math.round((natural + own * (settlement.tier.rank == 0 ? 0.6F : 1)) * hilly),
                        settlement.lowest - settlement.y);
            }
        }
        relax(free);
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < m; j++) {
                h[i][j] = Math.max(-free[i][j], Math.min(free[i][j], h[i][j]));
            }
        }
        relax(h);
        levels = h;
    }

    /** Lowers every value to what its neighbours allow. */
    private void relax(int[][] h) {
        for (boolean moved = true; moved;) {
            moved = false;
            for (int i = 0; i < h.length; i++) {
                for (int j = 0; j < h[i].length; j++) {
                    int most = h[i][j];
                    most = i > 0 ? Math.min(most, h[i - 1][j] + climb(ax.streetWidth[i])) : most;
                    most = i + 1 < h.length ? Math.min(most, h[i + 1][j] + climb(ax.streetWidth[i + 1])) : most;
                    most = j > 0 ? Math.min(most, h[i][j - 1] + climb(az.streetWidth[j])) : most;
                    most = j + 1 < h[i].length ? Math.min(most, h[i][j + 1] + climb(az.streetWidth[j + 1])) : most;
                    moved |= most < h[i][j];
                    h[i][j] = most;
                }
            }
        }
    }

    /** The two blocks this coordinate lies between (the same one twice inside a block) and how far it is from the first to the second. */
    private float between(Layout.Axis a, int v, int[] pair) {
        v = Math.max(-a.radius, Math.min(a.radius, v));
        int slot = a.slot(v), last = a.blocks.size() - 1;
        if (slot >= 0) {
            pair[0] = pair[1] = slot;
            return 0;
        }
        int street = -1 - slot, width = a.streetWidth[street], ramp = ramp(width);
        pair[0] = Math.max(0, street - 1);
        pair[1] = Math.min(last, street);
        return Rand.clamp((a.offset(v) - (width - ramp) / 2 + 1F) / (ramp + 1), 0, 1);
    }

    /** Height of the ground at this place above the settlement's own height, in steps of half a block. */
    float rise(int lx, int lz) {
        int[] i = new int[2], j = new int[2];
        float tx = between(ax, lx, i), tz = between(az, lz, j);
        float h = Rand.lerp(tz, Rand.lerp(tx, levels[i[0]][j[0]], levels[i[1]][j[0]]),
                Rand.lerp(tx, levels[i[0]][j[1]], levels[i[1]][j[1]]));
        if (i[0] == i[1] && j[0] == j[1] && (uses[i[0]][j[0]] == Layout.Use.PARK || uses[i[0]][j[0]] == Layout.Use.NONE)) {
            return h + mound(lx, lz, ax.blocks.get(i[0]), az.blocks.get(j[0]));
        }
        return (float) Math.floor(h * 2 + 0.5F) / 2;
    }

    private int mound(int lx, int lz, int[] bx, int[] bz) {
        float edge = Math.min(Math.min(lx - bx[0], bx[1] - lx), Math.min(lz - bz[0], bz[1] - lz)) - 1;
        for (int[] f : flats) {
            edge = Math.min(edge, Math.max(Math.max(f[0] - lx, lx - f[2]), Math.max(f[1] - lz, lz - f[3])) - 1);
        }
        return edge <= 0 ? 0 : Math.round(Rand.clamp(edge / 9, 0, 1) * Rand.smooth(settlement.seed ^ 0x4113, lx, lz,
                15) * 4.5F * settlement.options.hills());
    }

    /** Absolute height of the ground here. */
    int height(int lx, int lz) {
        return settlement.y + (int) Math.floor(rise(lx, lz));
    }

    boolean level(int x, int z, int w, int d) {
        float h = rise(x, z);
        for (int dz = 0; dz < d; dz++) {
            for (int dx = 0; dx < w; dx++) {
                if (rise(x + dx, z + dz) != h) {
                    return false;
                }
            }
        }
        return h == Math.floor(h);
    }
}
