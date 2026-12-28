package dev.tmoa.cities.core;

import java.util.Arrays;
import java.util.BitSet;

/** Which cells of a damaged building are gone: holes, a broken top, and everything that lost its hold with them. */
final class Collapse {
    private final Placed b;
    private final int w, d;
    private final float cutBase, tiltX, tiltZ;

    Collapse(Placed placed, float cutBase, float tiltX, float tiltZ) {
        this.b = placed;
        this.w = placed.w;
        this.d = placed.d;
        this.cutBase = cutBase;
        this.tiltX = tiltX;
        this.tiltZ = tiltZ;
    }

    /** Broken panes, and holes knocked into walls and floors. */
    boolean hole(Mat m, int up, int wx, int wy, int wz, long h) {
        if (m.kind == Mat.Kind.GLASS && Rand.below(h, 100) < (b.ruin == Placed.Ruin.WHOLE ? b.abandoned ? 14 : 0
                : b.ruin == Placed.Ruin.WORN
                ? 45 : 70)) {
            return true;
        }
        return !b.prop && b.ruin != Placed.Ruin.WHOLE && up > b.building.sink
                && Rand.smooth(b.seed ^ 0x401E, wx, wy, wz, 4.5F)
                        + (Rand.unit(h) - 0.5F) * 0.08F > (b.ruin == Placed.Ruin.WORN ? 0.79F : 0.72F);
    }

    /** How far a piece may reach out from what carries it. */
    private static final int REACH = 6, FAR = 60;
    private static final BitSet NONE = new BitSet(0);
    private volatile BitSet loose;

    /** Cells that lost their hold when the building broke, so no storey hangs in the air above a hole. */
    BitSet loose() {
        if (b.prop || !b.abandoned) {
            return NONE;
        }
        BitSet known = loose;
        if (known == null) {
            synchronized (this) {
                known = loose;
                if (known == null) {
                    loose = known = findLoose();
                }
            }
        }
        return known;
    }

    private BitSet findLoose() {
        BitSet built = new BitSet(b.total * w * d), left = new BitSet(b.total * w * d);
        int up = 0;
        for (int part = 0; part < b.floors + 2; part++) {
            Template t = b.part(part);
            for (int layer = 0; t != null && layer < t.h; layer++, up++) {
                int shift = (int) (b.lean * up), wy = b.y + up;
                for (int lz = 0, i = up * d * w; lz < d; lz++) {
                    for (int lx = 0; lx < w; lx++, i++) {
                        Mat m = b.cell(t, lx, layer, lz);
                        if (m == null || m.isAir()) {
                            continue;
                        }
                        built.set(i);
                        int wx = b.x + b.leanX * shift + lx, wz = b.z + b.leanZ * shift + lz;
                        if ((up <= b.building.sink || up <= cut(lx, lz)) && !hole(m, up, wx, wy, wz, Rand.hash(b.seed, wx, wy, wz))) {
                            left.set(i);
                        }
                    }
                }
            }
        }
        byte[] after = hold(left, hold(built, null));
        BitSet loose = new BitSet();
        for (int i = left.nextSetBit(0); i >= 0; i = left.nextSetBit(i + 1)) {
            if (after[i] >= FAR) {
                loose.set(i);
            }
        }
        return loose;
    }

    /**
     * For every cell the sideways distance to something that carries it; FAR when nothing does. Worked out storey by storey:
     * an upright wall counts as sound again a few layers above a hole, so damage does not add up over a high tower.
     * With the distances of the undamaged building, whatever reaches out much further than before falls and carries nothing;
     * wide halls were built with long spans and keep them.
     */
    private byte[] hold(BitSet solid, byte[] before) {
        int layer = w * d;
        byte[] far = new byte[layer * b.total];
        Arrays.fill(far, (byte) FAR);
        int[][] queue = new int[FAR + 1][];
        int[] size = new int[FAR + 1];
        // Up for what stands, down for what hangs, and up again for what stands on hanging parts.
        for (int pass = 0; pass < 3; pass++) {
            for (int n = 0; n < b.total; n++) {
                int up = pass == 1 ? b.total - 1 - n : n, first = up * layer, from = pass == 1 ? layer : -layer;
                boolean edge = pass == 1 ? up == b.total - 1 : up == 0;
                Arrays.fill(size, 0);
                for (int i = solid.nextSetBit(first); i >= 0 && i < first + layer; i = solid.nextSetBit(i + 1)) {
                    int best = far[i];
                    if (up < b.building.sink + 2) {
                        best = 0;
                    } else if (!edge) {
                        int lx = (i - first) % w, lz = (i - first) / w, j = i + from;
                        best = Math.min(best, pass == 1 || far[j] == FAR ? far[j] + 1 : Math.max(0, far[j] - (up & 1)));
                        best = lx > 0 ? Math.min(best, far[j - 1] + 2) : best;
                        best = lx < w - 1 ? Math.min(best, far[j + 1] + 2) : best;
                        best = lz > 0 ? Math.min(best, far[j - w] + 2) : best;
                        best = lz < d - 1 ? Math.min(best, far[j + w] + 2) : best;
                    }
                    if (best < FAR && best <= reach(before, i)) {
                        far[i] = (byte) best;
                        push(queue, size, best, i);
                    }
                }
                for (int step = 0; step < FAR - 1; step++) {
                    for (int at = 0; at < size[step]; at++) {
                        int i = queue[step][at], lx = (i - first) % w, lz = (i - first) / w;
                        if (far[i] == step) {
                            for (int side = 0; side < 4; side++) {
                                int j = side == 0 && lx > 0 ? i - 1 : side == 1 && lx < w - 1 ? i + 1 : side == 2 && lz > 0 ? i - w
                                        : side == 3
                                        && lz < d - 1 ? i + w : -1;
                                if (j >= 0 && step + 1 < far[j] && solid.get(j) && step + 1 <= reach(before, j)) {
                                    far[j] = (byte) (step + 1);
                                    push(queue, size, step + 1, j);
                                }
                            }
                        }
                    }
                }
            }
        }
        return far;
    }

    private static int reach(byte[] before, int i) {
        return before == null ? FAR : Math.max(REACH, before[i] + 3);
    }

    private static void push(int[][] queue, int[] size, int step, int value) {
        if (step >= queue.length) {
            return;
        }
        if (queue[step] == null) {
            queue[step] = new int[256];
        } else if (size[step] == queue[step].length) {
            queue[step] = Arrays.copyOf(queue[step], size[step] * 2);
        }
        queue[step][size[step]++] = value;
    }

    /** The layer above which this column has fallen. */
    float cut(int lx, int lz) {
        if (b.ruin == Placed.Ruin.WHOLE || b.prop) {
            return Float.MAX_VALUE;
        }
        float rough = (Rand.smooth(b.seed ^ 0xC07, lx, lz, 5) - 0.5F) * Math.min(16, 4 + b.total * 0.2F);
        if (b.ruin == Placed.Ruin.WORN) {
            // One corner of the top may be gone.
            if ((b.seed & 3) != 0 || b.lean != 0) {
                return Float.MAX_VALUE;
            }
            int cx = (b.seed & 4) == 0 ? 0 : w, cz = (b.seed & 8) == 0 ? 0 : d;
            return b.total * 0.68F + (float) Math.hypot(lx - cx, lz - cz) * 1.4F + rough;
        }
        return cutBase + tiltX * ((float) lx / w - 0.5F) + tiltZ * ((float) lz / d - 0.5F) + rough;
    }
}
