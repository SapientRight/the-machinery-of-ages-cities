package dev.tmoa.cities.core;

import java.util.List;

/**
 * The rooms under one building. They are drawn after it and change nothing above the street but the opening over the
 * stairs. What is stored down there was taken from the storeys above, so a building never holds more because of it. Only containers
 * with a kind of their own, as in a vault or a weapon room, belong to their room: they are always there and take nothing from above.
 */
final class Basement {
    /** Never more than this share of the containers is found below. */
    private static final float MOST = 0.5F;
    /** Of the few places for a spawner below, this share is used, before the settlement size decides as usual. */
    private static final float NESTS = 0.5F;
    /** Layers that stay free above the lowest one of the world. */
    private static final int BEDROCK = 6;
    /** The first version whose rooms keep their own containers. Settlements begun earlier stay as they are. */
    private static final int OWN = 10400;

    private final Placed b;
    private final Template t;
    /** Share of the containers above that are gone, and of those below that are there; then the same for cupboards. */
    private final float[] taken = new float[2], kept = new float[2];

    private final float wear;
    private final boolean own;

    Basement(Placed placed, float wear, int version) {
        this.wear = wear;
        this.own = version >= OWN;
        this.b = placed;
        this.t = placed.building.basement;
        // Each kind for itself: a cupboard holds household things, a chest what the building is known for.
        for (int kind = 0; kind < 2; kind++) {
            float above = 0;
            for (int part = 0; part < b.floors + 2; part++) {
                above += b.part(part) == null ? 0 : b.part(part).stock(kind == 1);
            }
            // Some of them went down with walls and floors.
            above *= b.ruin == Placed.Ruin.BROKEN ? 0.8F : b.ruin == Placed.Ruin.WORN ? 0.95F : 1;
            float below = t.stock(kind == 1) - (own && kind == 0 ? t.named() : 0);
            taken[kind] = above == 0 ? 0 : Math.min(MOST, below / above);
            kept[kind] = below == 0 ? 0 : taken[kind] * above / below;
        }
    }

    /**
     * Several storeys as one, the upper one first. The floor of a storey stays, but for what the uppermost layer of the
     * one below it holds: the way down.
     */
    static Template stacked(List<Template> storeys) {
        if (storeys.size() < 2) {
            return storeys.isEmpty() ? null : storeys.get(0);
        }
        int high = 1;
        for (Template s : storeys) {
            high += s.h - 1;
        }
        Template all = new Template(storeys.get(0).w, high, storeys.get(0).d);
        int street = high - 1;
        for (Template s : storeys) {
            int lowest = street - (s.h - 1);
            for (int y = 0; y < s.h; y++) {
                for (int z = 0; z < s.d; z++) {
                    for (int x = 0; x < s.w; x++) {
                        Mat m = s.get(x, y, z);
                        if (m != null) {
                            int to = all.index(x, lowest + y, z);
                            Object data = s.data.get(s.index(x, y, z));
                            all.set(x, lowest + y, z, m);
                            all.data.remove(to);
                            if (data != null) {
                                all.data.put(to, data);
                            }
                        }
                    }
                }
            }
            street = lowest;
        }
        return all;
    }

    /** Whether the container with this luck was carried down. */
    boolean took(Mat m, long luck) {
        return Rand.unit(Rand.mix(luck ^ 0xCE11B)) < taken[kind(m)];
    }

    private static int kind(Mat m) {
        return m.kind == Mat.Kind.CONTAINER ? 0 : 1;
    }

    /** Not where the world ends too soon; then everything stays above. */
    boolean fits(Painter p) {
        return fits(b.y, t.h, p.minY);
    }

    static boolean fits(int y, int layers, int minY) {
        return y - layers + 1 >= minY + BEDROCK;
    }

    void paint(Painter p, int fromX, int toX, int fromZ, int toZ) {
        int lowest = b.y - t.h + 1;
        for (int layer = 0; layer < t.h; layer++) {
            for (int wz = Math.max(fromZ, b.z); wz <= Math.min(toZ, b.z + b.d - 1); wz++) {
                for (int wx = Math.max(fromX, b.x); wx <= Math.min(toX, b.x + b.w - 1); wx++) {
                    Mat m = b.cell(t, wx - b.x, layer, wz - b.z);
                    if (m != null) {
                        put(p, layer, wx, lowest + layer, wz, m.isAir() ? m : b.age(m, wx, lowest + layer, wz, wear));
                    }
                }
            }
        }
    }

    /** How often the thing at this place is there. */
    private float share(Mat m, int layer, int lx, int lz) {
        return m.kind == Mat.Kind.SPAWNER ? NESTS : own && m.kind == Mat.Kind.CONTAINER && b.named(t, lx, layer, lz) ? 1 : kept[kind(m)];
    }

    private void put(Painter p, int layer, int wx, int wy, int wz, Mat m) {
        if (m.kind == Mat.Kind.CONTAINER || m.kind == Mat.Kind.SPAWNER || m.storage) {
            long h = Rand.hash(b.seed, wx, wy, wz);
            if (Rand.unit(Rand.mix(h ^ 0xCE11C)) < share(m, layer, wx - b.x, wz - b.z)) {
                p.marks.add(new Painter.Mark(wx, wy, wz, b.kind(t, wx - b.x, layer, wz - b.z), Rand.mix(h), layer - t.h + 1));
            } else if (!m.storage) {
                m = Mat.AIR;
            }
        }
        if (!t.data.isEmpty()) {
            b.extra(p, t, wx - b.x, layer, wz - b.z, wx, wy, wz, m);
        }
        p.set(wx, wy, wz, m);
        // A carpet over the stairs has nothing to lie on.
        Mat over = layer == t.h - 1 && !m.isSolid() ? p.get(wx, wy + 1, wz) : null;
        if (over != null && (over.kind == Mat.Kind.FLOOR_BOUND || over.kind == Mat.Kind.PLANT)) {
            p.set(wx, wy + 1, wz, Mat.AIR);
        }
    }
}
