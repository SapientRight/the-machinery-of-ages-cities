package dev.tmoa.cities.core;

import java.util.List;

import static dev.tmoa.cities.core.Painter.*;

/** Country roads between settlements: asphalt, bridges, tunnels, banks, poles and wrecks. */
final class RoadPainter {
    private static final int S = Painter.S;
    private final Painter p;

    RoadPainter(Painter painter) {
        this.p = painter;
    }

    private static final Mat ASPHALT = Mat.of("tfmg:asphalt"), YELLOW = Mat.of("minecraft:yellow_concrete");
    private static final Mat[] CRACKED = {ASPHALT, Mat.of("minecraft:gravel"), Mat.of("minecraft:coarse_dirt"),
            Mat.of("minecraft:cobbled_deepslate")};
    private static final Mat POLE = Mat.of("minecraft:stripped_spruce_log[axis=y]"), ARM = Mat.of("minecraft:spruce_slab[type=top]");

    void draw(Planner planner, Road road) {
        int[] range = road.range(p.x0 + 1, p.z0 + 1);
        if (range == null) {
            return;
        }
        float half = road.width / 2F;
        int reach = (int) half + 14;
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz), x = p.x0 + ix, z = p.z0 + iz;
                if (p.weight[c] >= 1) {
                    continue;
                }
                float[] near = road.nearest(x, z, range, reach);
                if (near == null) {
                    continue;
                }
                float off = Math.abs(near[0]);
                int y = (int) Math.floor(near[1]), land = p.ground[c];
                boolean step = near[1] - y >= 0.5F;
                boolean bridge = y - land > 6 || p.skin[c] == null && y > p.waterline && land < p.waterline - 2;
                bridge |= p.river[c];
                boolean tunnel = land - y > 11;
                if (off <= half) {
                    lane(road, near, c, x, y, z, step, bridge, tunnel, off, half, land);
                } else if (tunnel) {
                    if (off <= half + 1) {
                        for (int h = -1; h <= 6; h++) {
                            p.set(x, y + h, z, DECK);
                        }
                    }
                } else if (!bridge) {
                    slope(c, x, y, z, off - half, land);
                }
            }
        }
        furniture(planner, road, range, half);
    }

    private void lane(Road road, float[] near, int c, int x, int y, int z, boolean step, boolean bridge, boolean tunnel, float off,
            float half, int land) {
        p.flag[c] = STREET;
        float along = near[2];
        float wear = Rand.smooth(road.seed, x, z, 8);
        Mat mat = wear > 0.68F ? CRACKED[Rand.below(Rand.hash(road.seed, x, z), CRACKED.length)] : ASPHALT;
        if (mat == ASPHALT && off < 0.75F && along % 9 < 5 && road.width >= 7) {
            mat = YELLOW;
        }
        if (bridge) {
            boolean lost = Rand.smooth(road.seed ^ 0xB4, x, z, 9) > 0.78F && near[0] > 0;
            if (!lost) {
                p.set(x, y, z, mat);
                p.set(x, y - 1, z, DECK);
                if (step) {
                    p.set(x, y + 1, z, ASPHALT_SLAB);
                }
                if (off > half - 1) {
                    p.set(x, y + 1, z, RAIL);
                }
            }
            if (along % 26 < 3 && off < half - 1) {
                for (int h = y - 2; h > land - 3; h--) {
                    p.set(x, h, z, DECK);
                }
            }
            return;
        }
        for (int h = y + 1; h <= (tunnel ? y + 5 : Math.max(p.top[c], land)); h++) {
            p.set(x, h, z, Mat.AIR);
        }
        if (tunnel) {
            p.set(x, y + 6, z, DECK);
            for (int h = y + 7; h <= y + 8; h++) {
                p.set(x, h, z, p.climate.rock);
            }
        }
        p.set(x, y, z, mat);
        if (step) {
            p.set(x, y + 1, z, ASPHALT_SLAB);
        }
        for (int h = y - 1; h >= Math.min(land + 1, y - 2); h--) {
            p.set(x, h, z, h >= y - 2 ? Mat.of("minecraft:gravel").equals(mat) ? p.climate.rock : p.climate.under : p.climate.rock);
        }
        p.ground[c] = y;
    }

    /** One block of a driveway beside the road. */
    void drive(int c, int x, int y, int z) {
        for (int h = y + 1; h <= Math.max(Math.max(p.top[c], p.ground[c]), y + 9); h++) {
            p.set(x, h, z, Mat.AIR);
        }
        p.set(x, y, z, Rand.smooth(p.seed ^ 0xD21, x, z, 8) > 0.7F ? CRACKED[Rand.below(Rand.hash(p.seed, x, z), CRACKED.length)] : ASPHALT);
        for (int h = y - 1; h >= Math.min(p.ground[c] + 1, y - 2); h--) {
            p.set(x, h, z, p.climate.under);
        }
        p.flag[c] = STREET;
        p.ground[c] = y;
    }

    /** Banks beside the road, gentle enough to climb. */
    private void slope(int c, int x, int y, int z, float beyond, int land) {
        int up = y + (int) (Math.max(0, beyond - 2) * 0.9F), down = y - (int) (Math.max(0, beyond - 2) * 0.7F);
        Mat surface = p.skin[c] == null ? p.climate.surface : p.skin[c];
        if (land > up) {
            for (int h = up + 1; h <= Math.max(p.top[c], land); h++) {
                p.set(x, h, z, Mat.AIR);
            }
            p.set(x, up, z, surface);
            for (int h = up - 1; h >= up - 2; h--) {
                p.set(x, h, z, p.climate.under);
            }
            p.ground[c] = up;
        } else if (land < down && down > (p.skin[c] == null ? p.waterline : p.minY)) {
            p.set(x, down, z, surface);
            for (int h = down - 1; h > land - 1; h--) {
                p.set(x, h, z, h >= down - 3 ? p.climate.under : p.climate.rock);
            }
            for (int h = down + 1; h <= p.top[c]; h++) {
                p.set(x, h, z, Mat.AIR);
            }
            p.ground[c] = down;
        } else if (beyond <= 3 && p.top[c] > land && p.skin[c] != null) {
            for (int h = land + 1; h <= p.top[c]; h++) {
                p.set(x, h, z, Mat.AIR);
            }
        }
    }

    /** Utility poles and wrecks. */
    private void furniture(Planner planner, Road road, int[] range, float half) {
        for (int i = Math.max(1, range[0] - 4); i <= Math.min(range[1] + 4, road.points() - 1); i++) {
            float a = road.along[i - 1], b = road.along[i];
            float dx = road.xs[i] - road.xs[i - 1], dz = road.zs[i] - road.zs[i - 1], len = Math.max(0.01F, (float) Math.hypot(dx, dz));
            if ((int) (a / 46) != (int) (b / 46)) {
                int number = (int) (b / 46);
                int px = Math.round(road.xs[i] - dz / len * (half + 3.5F)), pz = Math.round(road.zs[i] + dx / len * (half + 3.5F));
                if (Rand.at(road.seed, number, 7) < 0.8F && p.inside(px, pz) && p.weight[column(px - p.x0, pz - p.z0)] < 1
                        && p.skin[column(px - p.x0, pz - p.z0)] != null) {
                    int base = p.ground[column(px - p.x0, pz - p.z0)], tall = Rand.at(road.seed, number, 8) < 0.25F ? 3 : 8;
                    for (int h = 1; h <= tall; h++) {
                        p.set(px, base + h, pz, POLE);
                    }
                    if (tall == 8) {
                        boolean alongX = Math.abs(dx) > Math.abs(dz);
                        for (int o = -1; o <= 1; o += 2) {
                            p.set(px + (alongX ? 0 : o), base + 7, pz + (alongX ? o : 0), ARM);
                        }
                    }
                }
            }
            if ((int) (a / 58) != (int) (b / 58) && Rand.at(road.seed, (int) (b / 58), 9) < 0.45F * p.options.cars()) {
                int number = (int) (b / 58);
                Library.Building car = wreck(Rand.hash(road.seed, number, 10));
                boolean alongX = Math.abs(dx) > Math.abs(dz);
                if (car != null && Math.abs(road.ys[i] - Math.floor(road.ys[i])) < 0.5F) {
                    int w = alongX ? car.w : car.d, d = alongX ? car.d : car.w;
                    int cx = Math.round(road.xs[i] - dz / len * half * 0.45F) - w / 2,
                            cz = Math.round(road.zs[i] + dx / len * half * 0.45F) - d / 2;
                    if (planner.at(cx, cz) == null) {
                        new Placed(car, cx, (int) Math.floor(road.ys[i]) + 1, cz, alongX ? 0 : 1, Rand.hash(road.seed, number, 11),
                                p.options.ruin()).paint(p);
                    }
                }
            }
        }
    }

    private Library.Building wreck(long luck) {
        List<Library.Building> cars = p.library.buildings.values().stream()
                .filter(b -> b.tiers.contains("prop") && b.category.equals("car"))
                .toList();
        return cars.isEmpty() ? null : cars.get(Rand.below(luck, cars.size()));
    }
}
