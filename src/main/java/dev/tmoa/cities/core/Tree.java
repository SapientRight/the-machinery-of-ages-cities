package dev.tmoa.cities.core;

/** A tree that found its way through the pavement. */
final class Tree extends Layout.Item {
    private final int x, y, z;
    private final long seed;

    Tree(int x, int y, int z, long seed) {
        this.x = x;
        this.y = y;
        this.z = z;
        this.seed = seed;
        x0 = x - 4;
        x1 = x + 4;
        z0 = z - 4;
        z1 = z + 4;
    }

    @Override
    void paint(Painter p) {
        Climate climate = p.climate;
        float luck = Rand.unit(Rand.mix(seed));
        if (climate.barren) {
            if (luck < 0.6F) {
                for (int h = 1; h <= 2 + (int) (luck * 6); h++) {
                    p.add(x, y + h, z, h > 3 ? Mat.of("minecraft:acacia_fence") : climate.log);
                }
            }
            return;
        }
        boolean dead = luck < 0.1F, big = luck > 0.62F, conifer = climate.log.id.contains("spruce");
        int trunk = big ? 8 + (int) (luck * 5) : 4 + (int) (luck * 4);
        // The roots lift the pavement around the trunk.
        for (int dz = -1; dz <= 1; dz++) {
            for (int dx = -1; dx <= 1; dx++) {
                if (p.inside(x + dx, z + dz) && p.flag[Painter.column(x + dx - p.x0, z + dz - p.z0)] != Painter.BUILDING
                        && Rand.at(seed, dx, dz) < 0.8F) {
                    p.set(x + dx, p.ground[Painter.column(x + dx - p.x0, z + dz - p.z0)], z + dz, climate.surface);
                }
            }
        }
        for (int h = 1; h <= trunk; h++) {
            p.add(x, y + h, z, climate.log);
        }
        if (dead) {
            return;
        }
        int first = conifer ? 3 : trunk - (big ? 4 : 2), last = trunk + (conifer ? 2 : big ? 2 : 1);
        for (int h = first; h <= last; h++) {
            float r = conifer ? Math.max(0.4F, (last - h) * 0.42F % 3.2F + ((last - h) % 2 == 0 ? 0.6F : 0))
                    : (big ? 3.9F : 2.7F) * (float) Math.sqrt(Math.max(0.12,
                            1 - Math.pow((h - (first + last) / 2F) / ((last - first) / 2F + 0.8F), 2)));
            r = Math.min(r, 4);
            for (int dz = -4; dz <= 4; dz++) {
                for (int dx = -4; dx <= 4; dx++) {
                    float dist = (float) Math.sqrt(dx * dx + dz * dz);
                    if (dist <= r - (dist > r - 1 && Rand.at(seed + h, dx, dz) < 0.35F ? 1 : 0) && !(dx == 0 && dz == 0 && h <= trunk)) {
                        Mat there = p.get(x + dx, y + h, z + dz);
                        if (there == null || there.isAir()) {
                            p.set(x + dx, y + h, z + dz, climate.leaves);
                        }
                    }
                }
            }
        }
    }
}
