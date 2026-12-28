package dev.tmoa.cities.core;

import static dev.tmoa.cities.core.Painter.*;

/** Shapes the land under a settlement and draws its streets, pavements, squares and yards. */
final class GroundPainter {
    private static final int S = Painter.S;
    private final Painter p;
    /** Columns whose pavement lies half a block higher. */
    private final boolean[] half = new boolean[S * S];

    GroundPainter(Painter painter) {
        this.p = painter;
    }

    void land(Settlement s) {
        Layout layout = s.alone() ? null : s.layout();
        boolean beach = s.climate.equals(Climate.BEACH);
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz);
                float w = s.weight(p.x0 + ix, p.z0 + iz);
                p.weight[c] = w;
                half[c] = false;
                if (w > 0) {
                    float rise = layout == null ? 0 : layout.rise(p.x0 + ix - s.x, p.z0 + iz - s.z), down = (float) Math.floor(rise);
                    half[c] = w >= 1 && rise > down;
                    level(ix, iz, Math.round(Rand.lerp(w, p.ground[c], s.y + down)), w >= 1, beach);
                }
            }
        }
    }

    /** Raises or lowers one column of land and gives it a natural surface again. */
    private void level(int ix, int iz, int target, boolean settled, boolean beach) {
        int c = column(ix, iz), x = p.x0 + ix, z = p.z0 + iz, natural = p.ground[c], sea;
        boolean wet = p.skin[c] == null;
        if (!settled && wet && target <= p.waterline) {
            sea = p.waterline;
        } else {
            sea = target;
        }
        if (!settled && target == natural) {
            return;
        }
        for (int y = Math.max(target, sea) + 1; y <= Math.max(p.top[c], natural); y++) {
            p.set(x, y, z, Mat.AIR);
        }
        // At the sea every block of land keeps its own surface: only a beach is sand.
        Mat surface = wet || p.climate.barren && !beach ? p.climate.surface : p.skin[c];
        p.set(x, target, z, surface);
        int deep = Math.min(natural + 1, settled ? target - 7 : target - 4);
        for (int y = target - 1; y >= deep; y--) {
            p.set(x, y, z, y >= target - 3 ? p.climate.under : p.climate.rock);
        }
        p.ground[c] = target;
    }

    void streets(Settlement s) {
        Layout layout = s.layout();
        Library.Style style = s.style;
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz), x = p.x0 + ix, z = p.z0 + iz, lx = x - s.x, lz = z - s.z;
                if (p.weight[c] < 1 || Math.abs(lx) > layout.ax.radius || Math.abs(lz) > layout.az.radius) {
                    continue;
                }
                int i = layout.ax.slot(lx), j = layout.az.slot(lz);
                if (i >= 0 && layout.uses[i][Math.max(0, j >= 0 ? j : Math.min(-1 - j, layout.uses[0].length - 1))] == Layout.Use.WATER) {
                    p.water().water(s, layout, x, z, lx, lz, i, j);
                    continue;
                }
                if (i >= 0 && j >= 0) {
                    block(style, layout.uses[i][j], c, x, p.ground[c], z, layout.ax.offset(lx), layout.az.offset(lz));
                } else {
                    street(s, layout, c, x, z, lx, lz, i, j);
                }
            }
        }
    }

    private void block(Library.Style style, Layout.Use use, int c, int x, int y, int z, int ox, int oz) {
        switch (use) {
            case NONE -> {
            }
            case PARKING -> {
                p.flag[c] = STREET;
                p.set(x, y, z, ox % 5 == 0 && oz % 11 > 2 && Rand.at(p.seed, x, z) < 0.8F ? style.line : p.choose(style.road, x, y, z));
            }
            case PLAZA -> {
                p.flag[c] = WALK;
                p.set(x, y, z, (ox % 6 == 0) != (oz % 6 == 0) ? p.choose(style.curb, x, y, z) : p.choose(style.walk, x, y, z));
            }
            case PARK -> {
                p.flag[c] = PARK;
                float path = Math.abs(Rand.smooth(p.seed ^ 0x9A7, x, z, 17) - 0.5F);
                if (path < 0.045F) {
                    p.set(x, y, z, p.choose(style.walk, x, y, z));
                } else {
                    p.set(x, y, z, p.climate.surface);
                }
            }
            default -> {
                p.flag[c] = YARD;
                p.set(x, y, z, p.choose(style.yard, x, y, z));
            }
        }
    }

    private void street(Settlement s, Layout l, int c, int x, int z, int lx, int lz, int i, int j) {
        Library.Style style = s.style;
        int y = p.ground[c];
        boolean inX = i < 0, inZ = j < 0;
        int si = -1 - i, sj = -1 - j;
        // A stretch exists when it borders a used block; the main avenues run through to the edge.
        boolean runZ = inX && (inZ ? stretch(l, si, sj - 1, true) || stretch(l, si, sj, true) : stretch(l, si, j, true));
        boolean runX = inZ && (inX ? stretch(l, si - 1, sj, false) || stretch(l, si, sj, false) : stretch(l, i, sj, false));
        if (!runZ && !runX) {
            return;
        }
        int wx = inX ? l.ax.streetWidth[si] : 0, wz = inZ ? l.az.streetWidth[sj] : 0;
        int ox = inX ? l.ax.offset(lx) : 0, oz = inZ ? l.az.offset(lz) : 0, walk = style.sidewalk;
        boolean laneX = runZ && ox >= walk && ox < wx - walk, laneZ = runX && oz >= walk && oz < wz - walk;
        if (!laneX && !laneZ) {
            p.flag[c] = WALK;
            boolean edge = runZ && (ox == walk - 1 || ox == wx - walk) || runX && (oz == walk - 1 || oz == wz - walk);
            p.set(x, y, z, p.choose(edge ? style.curb : style.walk, x, y, z));
            step(style, c, x, y, z, WALK_SLAB);
            return;
        }
        p.flag[c] = STREET;
        Mat mat = p.choose(style.road, x, y, z);
        boolean crossing = laneX && laneZ;
        int width = laneX ? wx : wz, offset = laneX ? ox : oz, pos = laneX ? lz : lx;
        if (!crossing && width - 2 * walk >= 7) {
            Layout.Axis along = laneX ? l.az : l.ax;
            int slot = along.slot(pos), room = slot >= 0 ? along.blocks.get(slot)[1] - along.blocks.get(slot)[0] + 1 : 0;
            int at = slot >= 0 ? along.offset(pos) : -1;
            boolean faded = Rand.smooth(p.seed ^ 0xFADE, x, z, 6) > 0.62F || Rand.at(p.seed ^ 0xFA, x, z) < 0.2F;
            if (!faded && slot >= 0) {
                if (at == 1 || at == 2 || at == room - 2 || at == room - 3) {
                    mat = (offset - walk) % 2 == 1 ? style.line : mat;
                } else if (offset == width / 2 && Math.floorMod(pos, 7) < 4) {
                    mat = style.line;
                }
            }
        }
        p.set(x, y, z, mat);
        step(style, c, x, y, z, ASPHALT_SLAB);
    }

    private static final Mat WALK_SLAB = Mat.of("minecraft:smooth_stone_slab[type=bottom]");

    /** Half a block of snow: nothing settles on a slab, so it would stay a dark line in a white street. */
    private static final Mat SNOW = Mat.of("minecraft:snow[layers=5]");

    /** The half step of a street that climbs. Dirt roads just have a small ledge. */
    private void step(Library.Style style, int c, int x, int y, int z, Mat slab) {
        if (half[c] && style.road[0].id.equals("tfmg:asphalt")) {
            p.set(x, y + 1, z, p.settlement.climate.equals("snow") ? SNOW : slab);
        }
    }

    /** Street number and block number along it. */
    private static boolean stretch(Layout l, int a, int b, boolean alongZ) {
        if (alongZ) {
            return a == l.ax.main && b >= 0 && b < l.az.blocks.size() || l.built(a - 1, b) || l.built(a, b);
        }
        return b == l.az.main && a >= 0 && a < l.ax.blocks.size() || l.built(a, b - 1) || l.built(a, b);
    }
}
