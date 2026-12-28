package dev.tmoa.cities.core;

import static dev.tmoa.cities.core.Painter.*;

/** What time did after the people left: things without a floor fall, soil and plants return. */
final class GrowthPainter {
    private static final int S = Painter.S;
    private final Painter p;
    /** Highest solid block of every column. */
    private final int[] roof = new int[S * S];

    GrowthPainter(Painter painter) {
        this.p = painter;
    }

    /** Furniture without a floor under it is gone. */
    void support() {
        if (p.settlement == null) {
            return;
        }
        for (int y = Math.max(p.settlement.y - 12, p.low + 1); y <= p.high; y++) {
            for (int z = p.z0; z < p.z0 + S; z++) {
                for (int x = p.x0; x < p.x0 + S; x++) {
                    Mat m = p.get(x, y, z);
                    if (m == null || m.kind != Mat.Kind.FLOOR_BOUND && m.kind != Mat.Kind.CONTAINER && m.kind != Mat.Kind.SPAWNER
                            || m.id.contains("wall_") || "wall".equals(m.props.get("face")) || "true".equals(m.props.get("hanging"))) {
                        continue;
                    }
                    Mat below = p.get(x, y - 1, z);
                    if (below != null && below.isAir() || below == null && y > p.ground[column(x - p.x0, z - p.z0)] + 1) {
                        p.set(x, y, z, Mat.AIR);
                    }
                }
            }
        }
    }

    /** Sand and gravel with nothing below would come down as soon as someone walks by. */
    void steady() {
        for (int y = p.low + 1; y <= p.high; y++) {
            for (int iz = 0; iz < S; iz++) {
                for (int ix = 0; ix < S; ix++) {
                    Mat m = p.get(p.x0 + ix, y, p.z0 + iz);
                    if (m == null || m.firm == null) {
                        continue;
                    }
                    Mat below = p.get(p.x0 + ix, y - 1, p.z0 + iz);
                    if (below == null ? y - 1 > p.ground[column(ix, iz)]
                            : below.isAir() || below.kind == Mat.Kind.LIQUID || below.kind == Mat.Kind.PLANT
                                    || below.kind == Mat.Kind.FLOOR_BOUND) {
                        p.set(p.x0 + ix, y, p.z0 + iz, Mat.of(m.firm));
                    }
                }
            }
        }
    }

    void overgrow() {
        if (p.low > p.high) {
            return;
        }
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz), y = p.high, x = p.x0 + ix, z = p.z0 + iz;
                for (; y > p.ground[c]; y--) {
                    Mat m = p.get(x, y, z);
                    if (m != null && !m.isAir() && m.kind != Mat.Kind.PLANT) {
                        break;
                    }
                }
                roof[c] = y;
            }
        }
        for (int iz = 1; iz < S - 1; iz++) {
            for (int ix = 1; ix < S - 1; ix++) {
                int c = column(ix, iz);
                if (p.flag[c] == WILD && p.weight[c] < 1) {
                    continue;
                }
                int x = p.x0 + ix, z = p.z0 + iz;
                surface(c, x, roof[c], z);
                if (p.weight[c] >= 1 && !p.climate.barren) {
                    ivy(ix, iz, c, x, z);
                }
            }
        }
    }

    private void surface(int c, int x, int y, int z) {
        Mat m = p.get(x, y, z), above = p.get(x, y + 1, z);
        if (m == null || !m.isSolid() || above != null && !above.isAir()) {
            return;
        }
        float patch = Rand.smooth(p.seed ^ 0x6E0, x, z, 9) * 0.65F + Rand.smooth(p.seed ^ 0x6E1, x, z, 3) * 0.35F,
                luck = Rand.at(p.seed ^ 0x6E2, x, z);
        boolean soil = m == p.climate.surface || m == p.skin[c] && m != null || m.id.endsWith("grass_block") || m.id.endsWith("moss_block");
        boolean onRoof = y > p.ground[c];
        if (!soil) {
            float need = 0.80F - p.growth * (onRoof ? 0.42F : 0.46F) - (p.climate.barren ? 0.16F : 0);
            if (patch < need) {
                return;
            }
            if (patch > need + 0.05F && luck < 0.8F) {
                m = onRoof ? p.climate.roofSoil : luck < 0.45F ? p.climate.surface
                        : p.climate.soils[Rand.below(Rand.hash(p.seed, x, z, 4), p.climate.soils.length)];
                p.set(x, y, z, m);
                soil = m == p.climate.surface || m.id.endsWith("moss_block") || m.id.endsWith("grass_block");
            } else {
                if (p.climate.carpet != null && luck < 0.6F) {
                    p.set(x, y + 1, z, p.climate.carpet);
                }
                return;
            }
        }
        // Open land inside the outline gets the plants of its biome from the game itself.
        if (!soil || p.flag[c] == WILD) {
            return;
        }
        float plant = Rand.at(p.seed ^ 0x6E3, x, z);
        float dense = p.climate.barren ? 0.05F : p.flag[c] == YARD || p.flag[c] == PARK ? 0.24F : 0.5F;
        if (p.settlement != null && !p.settlement.abandoned) {
            dense *= 0.4F;
        }
        if (plant < dense) {
            Mat green = p.climate.plants[Rand.below(Rand.hash(p.seed, x, z, 5), p.climate.plants.length)];
            if (green.id.endsWith("tall_grass") || green.id.endsWith("large_fern")) {
                p.set(x, y + 1, z, Mat.of(green.id + "[half=lower]"));
                p.set(x, y + 2, z, Mat.of(green.id + "[half=upper]"));
            } else {
                p.set(x, y + 1, z, green);
            }
        } else if (plant > 0.975F && p.climate.leaves != null) {
            p.set(x, y + 1, z, p.climate.leaves);
        }
    }

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final Mat[] VINES = {Mat.of("minecraft:vine[east=false,north=true,south=false,up=false,west=false]"),
            Mat.of("minecraft:vine[east=true,north=false,south=false,up=false,west=false]"),
            Mat.of("minecraft:vine[east=false,north=false,south=true,up=false,west=false]"),
            Mat.of("minecraft:vine[east=false,north=false,south=false,up=false,west=true]")};

    /** Climbing plants on every outside wall next to this open column. */
    private void ivy(int ix, int iz, int c, int x, int z) {
        for (int side = 0; side < 4; side++) {
            int n = column(ix + SIDES[side][0], iz + SIDES[side][1]);
            int from = Math.max(roof[c], p.ground[c]) + 1, to = roof[n];
            if (to < from) {
                continue;
            }
            int nx = x + SIDES[side][0], nz = z + SIDES[side][1], along = (side & 1) == 0 ? x : z;
            float strand = Rand.at(p.seed ^ 0x117, x * 4 + side, z);
            for (int y = from; y <= to; y++) {
                float fade = Math.max(0.25F, 1 - (y - p.ground[c]) / 80F);
                float v = Rand.smooth(p.seed ^ 0x119 + side * 77L, along, y * 0.45F, (side & 1) == 0 ? z : x, 6) + (strand - 0.5F) * 0.3F;
                if (v < 1 - p.growth * fade * 0.75F) {
                    continue;
                }
                Mat wall = p.get(nx, y, nz), here = p.get(x, y, z);
                if (wall == null || !wall.isSolid() || here != null && !here.isAir()) {
                    continue;
                }
                boolean bushy = v > 1.12F - p.growth * fade * 0.7F && strand > 0.35F && y > p.ground[c] + 2;
                p.set(x, y, z, bushy && p.climate.leaves != null ? p.climate.leaves : VINES[side]);
            }
        }
    }
}
