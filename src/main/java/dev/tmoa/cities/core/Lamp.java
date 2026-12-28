package dev.tmoa.cities.core;

/** A dead street lamp: standing, headless or knocked over. */
final class Lamp extends Layout.Item {
    private static final int[][] WAY = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private final int x, y, z, way;
    private final long seed;
    private final Library.Style style;

    /** way: the direction the arm points, towards the road. */
    Lamp(Library.Style style, int x, int y, int z, int way, long seed) {
        this.x = x;
        this.y = y;
        this.z = z;
        this.way = way & 3;
        this.seed = seed;
        this.style = style;
        x0 = x - 6;
        x1 = x + 6;
        z0 = z - 6;
        z1 = z + 6;
    }

    @Override
    void paint(Painter p) {
        float luck = Rand.unit(Rand.mix(seed));
        int dx = WAY[way][0], dz = WAY[way][1];
        if (luck < 0.16F) {
            p.add(x, y + 1, z, style.lampPost);
            return;
        }
        int tall = luck < 0.35F ? 3 : 6;
        for (int h = 1; h <= tall; h++) {
            p.add(x, y + h, z, style.lampPost);
        }
        if (tall == 6) {
            p.add(x, y + 7, z, Mat.of("minecraft:polished_deepslate_slab[type=bottom]"));
            p.add(x + dx, y + 7, z + dz, Mat.of("minecraft:polished_deepslate_slab[type=bottom]"));
            p.add(x + 2 * dx, y + 7, z + 2 * dz, Mat.of("minecraft:polished_deepslate_slab[type=bottom]"));
            if (luck > 0.6F) {
                p.add(x + 2 * dx, y + 6, z + 2 * dz, style.lamp);
            }
        }
    }
}
