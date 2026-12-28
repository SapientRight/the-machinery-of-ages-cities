package dev.tmoa.cities.core;

/** Position-based randomness: the same place always gives the same answer, whichever chunk asks first. */
public final class Rand {
    private Rand() {
    }

    public static long mix(long h) {
        h = (h ^ (h >>> 30)) * 0xBF58476D1CE4E5B9L;
        h = (h ^ (h >>> 27)) * 0x94D049BB133111EBL;
        return h ^ (h >>> 31);
    }

    public static long hash(long seed, int a, int b) {
        return mix(mix(seed + a * 0x9E3779B97F4A7C15L) + b * 0xC2B2AE3D27D4EB4FL);
    }

    public static long hash(long seed, int a, int b, int c) {
        return mix(hash(seed, a, b) + c * 0x165667B19E3779F9L);
    }

    public static float unit(long hash) {
        return (hash >>> 40) * 0x1.0p-24F;
    }

    public static float at(long seed, int a, int b) {
        return unit(hash(seed, a, b));
    }

    public static float at(long seed, int a, int b, int c) {
        return unit(hash(seed, a, b, c));
    }

    public static int below(long hash, int bound) {
        return (int) ((hash >>> 33) % bound);
    }

    /** Smooth noise from 0 to 1 that changes over about {@code scale} blocks. */
    public static float smooth(long seed, float x, float z, float scale) {
        float fx = x / scale, fz = z / scale;
        int ix = floor(fx), iz = floor(fz);
        float tx = ease(fx - ix), tz = ease(fz - iz);
        return lerp(tz, lerp(tx, at(seed, ix, iz), at(seed, ix + 1, iz)), lerp(tx, at(seed, ix, iz + 1), at(seed, ix + 1, iz + 1)));
    }

    public static float smooth(long seed, float x, float y, float z, float scale) {
        float fy = y / scale;
        int iy = floor(fy);
        return lerp(ease(fy - iy), smooth(seed + iy * 0x5851F42D4C957F2DL, x, z, scale),
                smooth(seed + (iy + 1) * 0x5851F42D4C957F2DL, x, z, scale));
    }

    public static int floor(float v) {
        int i = (int) v;
        return v < i ? i - 1 : i;
    }

    public static float ease(float t) {
        return t * t * (3 - 2 * t);
    }

    public static float lerp(float t, float a, float b) {
        return a + (b - a) * t;
    }

    public static float clamp(float v, float lo, float hi) {
        return v < lo ? lo : Math.min(v, hi);
    }
}
