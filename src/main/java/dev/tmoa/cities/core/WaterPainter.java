package dev.tmoa.cities.core;

import static dev.tmoa.cities.core.Painter.*;

/** Canals and straits that run through a settlement, with their quays and bridges. Outside, {@link RiverPainter} goes on. */
final class WaterPainter {
    private final Painter p;

    WaterPainter(Painter painter) {
        this.p = painter;
    }

    private static final Mat STEEL = Mat.of("tfmg:gray_concrete"), CABLE = Mat.of("minecraft:chain[axis=y]");

    void water(Settlement s, Layout l, int x, int z, int lx, int lz, int i, int j) {
        int c = column(x - p.x0, z - p.z0), y = s.y, ox = l.ax.offset(lx), w = style(s).waterWidth;
        boolean open = s.river > 0
                || s.weight(x, z - 5) >= 1 && s.weight(x, z + 5) >= 1 && s.weight(x - 5, z) >= 1 && s.weight(x + 5, z) >= 1;
        boolean narrow = w < 30;
        int depth = narrow ? 4 : 9, level = narrow ? 2 : 4;
        p.flag[c] = WATERSIDE;
        if (s.river > 0 && (ox < 2 || ox >= w - 2)) {
            quay(s, c, x, y, z, ox == 1 || ox == w - 2, j >= 0, depth, level);
        } else if (!open || ox < 2 || ox >= w - 2) {
            for (int d = 0; d <= depth + 1; d++) {
                p.set(x, y - d, z, p.choose(style(s).quay, x, y - d, z));
            }
            if (open && (ox == 1 || ox == w - 2) && Rand.at(p.seed, x, z) < 0.75F && j >= 0) {
                p.set(x, y + 1, z, RAIL);
            }
        } else {
            for (int d = 0; d <= depth; d++) {
                p.set(x, y - d, z, d < level ? Mat.AIR : Mat.WATER);
            }
            p.set(x, y - depth - 1, z, p.climate.under);
            p.set(x, y - depth - 2, z, p.climate.rock);
        }
        if (s.river == 0 || ox >= 2 && ox < w - 2) {
            p.ground[c] = open && ox >= 2 && ox < w - 2 ? y - depth - 1 : y;
        }
        if (j >= 0) {
            return;
        }
        int sj = -1 - j;
        if (!narrow && !l.az.avenue[sj] || !(l.az.main == sj || l.built(i - 1, sj) || l.built(i - 1, sj - 1) || l.built(i + 1, sj)
                || l.built(i + 1, sj - 1))) {
            return;
        }
        if (s.river > 0 && l.az.main != sj && !spans(s, l, x - ox, z - l.az.offset(lz), w, l.az.streetWidth[sj])) {
            return;
        }
        bridge(s, l, x, y, z, ox, w, l.az.offset(lz), l.az.streetWidth[sj], narrow, sj);
    }

    /** Whether the city has both ends of a bridge; with a river beyond its edge half a bridge would stand in open water. */
    private static boolean spans(Settlement s, Layout l, int x, int z, int w, int width) {
        return s.weight(x, z) >= 1 && s.weight(x + w - 1, z) >= 1 && s.weight(x, z + width - 1) >= 1
                && s.weight(x + w - 1, z + width - 1) >= 1;
    }

    /** The quay of a city whose water goes on as a river: towards the edge it crumbles, sinks and turns into a bank. */
    private void quay(Settlement s, int c, int x, int y, int z, boolean front, boolean rail, int depth, int level) {
        int far = 0;
        for (int d = 4; d <= 16; d += 4) {
            far += s.weight(x, z - d) < 1 || s.weight(x, z + d) < 1 ? 1 : 0;
        }
        float wild = far / 4F;
        int top = y - Math.round(wild * (level - 1) * (0.6F + 0.4F * Rand.smooth(p.seed ^ 0x9A4, x, z, 5)));
        for (int h = y; h >= y - depth - 1; h--) {
            Mat mat = h > top ? Mat.AIR : Rand.unit(Rand.hash(p.seed ^ 0x9A5, x, h, z)) >= wild * 0.85F ? p.choose(style(s).quay, x, h, z)
                    : h == top ? RiverPainter.shore(p.climate, p.seed, x, z) : p.climate.under;
            p.set(x, h, z, mat);
        }
        if (front && rail && far == 0 && Rand.at(p.seed, x, z) < 0.75F) {
            p.set(x, y + 1, z, RAIL);
        }
        p.ground[c] = top;
    }

    private static Library.Style style(Settlement s) {
        return s.style;
    }

    private void bridge(Settlement s, Layout l, int x, int y, int z, int ox, int w, int oz, int width, boolean narrow, int sj) {
        boolean side = oz == 0 || oz == width - 1;
        // Part of the deck has fallen into the water, but a way across always stays.
        float gap = Math.abs(ox - w * (0.3F + 0.4F * Rand.at(p.seed ^ 0xB41D, sj, 3)));
        boolean broken = s.abandoned && oz > width / 2 && gap < 5 + Rand.smooth(p.seed, x, z, 4) * 7;
        if (!broken) {
            p.set(x, y, z, side ? DECK : oz == width / 2 && Math.floorMod(ox, 7) < 4 ? s.style.line : p.choose(s.style.road, x, y, z));
            if (oz % 4 == 0 || narrow) {
                p.set(x, y - 1, z, DECK);
            }
            if (side) {
                p.set(x, y + 1, z, RAIL);
            }
        }
        if (narrow || l.az.main != sj) {
            if (!narrow && ox % 20 >= 9 && ox % 20 < 12 && oz > 1 && oz < width - 2) {
                for (int d = 1; d <= 11; d++) {
                    p.set(x, y - d, z, DECK);
                }
            }
            return;
        }
        // The main avenue crosses on a suspension bridge with two pylons.
        int foot = w / 6, tall = Math.min(46, w / 2 + 6);
        for (int pylon : new int[] {foot, w - 1 - foot}) {
            if (Math.abs(ox - pylon) <= 1) {
                if (oz < 2 || oz >= width - 2) {
                    for (int h = -11; h <= tall; h++) {
                        p.set(x, y + h, z, STEEL);
                    }
                } else if (ox == pylon) {
                    for (int h : new int[] {tall - 1, tall - 2, tall / 2, tall / 2 + 1}) {
                        p.set(x, y + h, z, STEEL);
                    }
                }
            }
        }
        if (side) {
            float u = ox < foot ? (float) (ox + 4) / (foot + 4) : ox > w - 1 - foot ? (float) (w + 3 - ox) / (foot + 4)
                    : (float) Math.pow(Math.abs(ox - (w - 1) / 2F) / (w / 2F - foot), 2) * 0.88F + 0.12F;
            int cable = y + Math.max(2, Math.round((ox < foot || ox > w - 1 - foot ? u * u : u) * tall));
            boolean snapped = s.abandoned && oz > 0 && ox > w * 0.45F && ox < w * 0.7F;
            if (!snapped) {
                p.set(x, cable, z, STEEL);
                if (ox % 4 == 0) {
                    for (int h = y + 2; h < cable; h++) {
                        p.set(x, h, z, CABLE);
                    }
                }
            }
        }
    }
}
