package dev.tmoa.cities.core;

import java.util.List;

import static dev.tmoa.cities.core.Painter.*;

/** Digs the rivers that come out of a city into the land around it: water, bed, shores and the slopes of the valley. */
final class RiverPainter {
    private static final int S = Painter.S;
    /** Blocks beside the water that are solid all the way down, whatever cave or water lies behind. */
    private static final int TIGHT = 3;
    private static final Mat SAND = Mat.of("minecraft:sand"), GRAVEL = Mat.of("minecraft:gravel"), CLAY = Mat.of("minecraft:clay");
    private final Painter p;
    private final float[] found = new float[4], best = new float[4];

    RiverPainter(Painter painter) {
        this.p = painter;
    }

    void draw(List<River> rivers) {
        if (rivers.isEmpty()) {
            return;
        }
        int[][] ranges = new int[rivers.size()][];
        for (int i = 0; i < ranges.length; i++) {
            ranges[i] = rivers.get(i).range(p.x0, p.z0, p.x0 + S - 1, p.z0 + S - 1);
        }
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz), x = p.x0 + ix, z = p.z0 + iz;
                if (p.weight[c] >= 1) {
                    continue;
                }
                // Several canals of one city lie at the same height and may run into each other.
                River river = null;
                for (int i = 0; i < ranges.length; i++) {
                    if (ranges[i] != null && rivers.get(i).nearest(x, z, ranges[i][0], ranges[i][1], found)
                            && (river == null || found[0] < best[0])) {
                        river = rivers.get(i);
                        System.arraycopy(found, 0, best, 0, best.length);
                    }
                }
                if (river == null || best[0] > River.BANK) {
                    continue;
                }
                if (best[0] <= 0) {
                    water(river, c, x, z);
                } else {
                    bank(river, ix, iz, c, x, z);
                }
            }
        }
    }

    private void water(River river, int c, int x, int z) {
        // At the quay it is deep at once, further out the ground falls gently.
        float shore = Rand.clamp(best[3] * 0.12F, 0.5F, Math.max(1.5F, best[2] * 0.7F));
        int layers = 1 + Math.round((best[1] - 1) * Rand.ease(Rand.clamp((0.5F - best[0]) / shore, 0, 1)));
        int bed = river.level - layers, land = p.ground[c];
        if (river.joins && p.skin[c] == null && land < bed) {
            return;
        }
        for (int y = river.level + 1; y <= Math.max(p.top[c], land); y++) {
            p.set(x, y, z, Mat.AIR);
        }
        for (int y = river.level; y > bed; y--) {
            p.set(x, y, z, Mat.WATER);
        }
        float kind = Rand.smooth(river.seed ^ 0xBED, x, z, 9);
        p.set(x, bed, z, p.climate.barren ? p.climate.surface
                : kind < 0.36F ? SAND : kind < 0.62F ? GRAVEL : kind < 0.7F ? CLAY : p.climate.under);
        for (int y = bed - 1; y >= Math.min(bed - 2, land + 1); y--) {
            p.set(x, y, z, y == bed - 1 ? p.climate.under : p.climate.rock);
        }
        p.ground[c] = bed;
        p.top[c] = river.level;
        p.skin[c] = null;
        p.river[c] = true;
    }

    private void bank(River river, int ix, int iz, int c, int x, int z) {
        float edge = best[0], beyond = Math.max(0, edge - 1.5F);
        int land = p.ground[c], level = river.level;
        boolean wet = p.skin[c] == null && p.top[c] > land, tight = edge <= TIGHT;
        if (wet && (river.joins || !tight)) {
            return;
        }
        int most = level + (int) (beyond * 0.5F + beyond * beyond * 0.02F), least = level - (int) (Math.max(0, edge - TIGHT) * 0.6F);
        int target = Math.max(least, Math.min(most, land));
        if (wet) {
            // A dike, as high as the water behind it.
            target = Math.max(target, p.top[c]);
        } else if (target < land && besideWater(ix, iz)) {
            target = land;
        }
        boolean sandy = edge < 1.2F + 4 * Rand.smooth(river.seed ^ 0x5A4D, x, z, 12);
        if (target == land && !tight && !sandy) {
            return;
        }
        Mat natural = p.skin[c] == null ? p.climate.surface : p.skin[c];
        if (target != land || wet) {
            for (int y = target + 1; y <= Math.max(p.top[c], land); y++) {
                p.set(x, y, z, Mat.AIR);
            }
        }
        p.set(x, target, z, sandy ? shore(p.climate, river.seed, x, z) : natural);
        int down = tight ? Math.min(level - (int) best[1] - 2, land + 1) : Math.min(target - 3, land + 1);
        for (int y = target - 1; y >= down; y--) {
            p.set(x, y, z, y >= target - 3 ? p.climate.under : p.climate.rock);
        }
        p.ground[c] = target;
        p.top[c] = Math.max(target, target == land ? p.top[c] : target);
        p.skin[c] = natural;
    }

    /** What lies at the edge of the water. */
    static Mat shore(Climate climate, long seed, int x, int z) {
        float kind = Rand.smooth(seed ^ 0x5404E, x, z, 8) * 0.8F + Rand.at(seed ^ 0x5405, x, z) * 0.2F;
        return climate.barren ? climate.surface : kind < 0.42F ? SAND : kind < 0.6F ? GRAVEL : kind < 0.66F ? CLAY : climate.surface;
    }

    /** Natural water next to this column would run into a hole. */
    private boolean besideWater(int ix, int iz) {
        return natural(ix - 1, iz) || natural(ix + 1, iz) || natural(ix, iz - 1) || natural(ix, iz + 1);
    }

    private boolean natural(int ix, int iz) {
        int c = ix < 0 || iz < 0 || ix >= S || iz >= S ? -1 : column(ix, iz);
        return c >= 0 && p.skin[c] == null && !p.river[c] && p.top[c] > p.ground[c];
    }
}
