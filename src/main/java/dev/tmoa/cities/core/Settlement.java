package dev.tmoa.cities.core;

import java.lang.ref.SoftReference;
import java.util.function.IntBinaryOperator;

/** One planned village, town or city. The layout is worked out the first time a chunk needs it. */
public final class Settlement {
    public final int x, z, y;
    public final long seed;
    public final Library.Tier tier;
    public final Library.Style style;
    public final String climate;
    public final boolean abandoned;
    /** How prosperous the place was, 0 to 1. Decides about towers, malls and building heights. */
    public final float development;
    /** Whether it has the canals or the strait of its style. */
    public final boolean water;
    /** Version of the mod it was begun with, or {@link #NEW}: it goes on with the buildings and the water of that version. */
    public final int version;
    /** How far this water goes on beyond the edge, 0 for not at all. */
    public final int river;
    /** The version of settlements that nobody has seen yet. */
    public static final int NEW = 1_000_000;
    /** Before this version all water ended at the edge of the city, and no city went without it. */
    static final int RIVERS = 10300;
    final Options options;
    private final Library library;
    /** Rough natural height, by which the streets rise and fall a little. */
    final IntBinaryOperator land;
    /** Let go when memory runs short: the same settlement always gets the same layout again. */
    private volatile SoftReference<Layout> layout = new SoftReference<>(null);

    /** Set when this only stands for the ground of a lone place, which has no streets. */
    Lone lone;

    /** Streets and lots reach at most this far past the outline. */
    static final int LOT_REACH = 38;
    static final int BLEND = 40;

    Settlement(Library library, IntBinaryOperator land, int lowest, int x, int y, int z, long seed,
            Library.Tier tier, Library.Style style, String climate) {
        this(library, Options.DEFAULT, land, lowest, x, y, z, seed, tier, style, climate, NEW);
    }

    Settlement(Library library, Options options, IntBinaryOperator land, int lowest, int x, int y, int z, long seed,
            Library.Tier tier, Library.Style style, String climate, int version) {
        this.version = version;
        boolean asBefore = version < RIVERS;
        this.options = options;
        this.library = library;
        this.land = land;
        this.lowest = lowest;
        this.x = x;
        this.y = y;
        this.z = z;
        this.seed = seed;
        this.tier = tier;
        this.style = style;
        this.climate = climate;
        this.development = Rand.lerp(Rand.unit(Rand.mix(seed ^ 0xDE7E)), tier.poorest, tier.richest);
        this.abandoned = Rand.unit(Rand.mix(seed ^ 0xABAD)) < tier.abandoned;
        // From a number of its own, so that nothing else moves in a settlement that has its water.
        this.water = style.waterWidth > 0 && (asBefore || Rand.unit(Rand.mix(seed ^ 0x3A7E4)) < style.waterChance);
        this.river = water && !asBefore ? style.riverLength : 0;
    }

    /** One number for the place it stands at. */
    public long spot() {
        return spot(x, z);
    }

    static long spot(int x, int z) {
        return (long) x << 32 | z & 0xFFFFFFFFL;
    }

    /** No street lies below this height, so that the sea stays out. */
    final int lowest;

    /** A made-up settlement of this type, only to show how a single building looks in it. Abandoned where the size allows that. */
    public static Settlement sample(Library library, Options options, Library.Tier tier, Library.Style style, String climate, int x, int y,
            int z, long seed) {
        for (int i = 0; i < 200 && Rand.unit(Rand.mix(seed ^ 0xABAD)) >= tier.abandoned; i++) {
            seed = Rand.mix(seed + 1);
        }
        return new Settlement(library, options, (a, b) -> y, y, x, y, z, seed, tier, style, climate, NEW);
    }

    /** Height of the ground or pavement here, for places inside the outline. */
    public int surface(int wx, int wz) {
        return lone != null ? y : y + (int) Math.floor(layout().rise(wx - x, wz - z));
    }

    public Layout layout() {
        Layout known = layout.get();
        if (known == null) {
            synchronized (this) {
                known = layout.get();
                if (known == null) {
                    known = new Layout(this, library);
                    layout = new SoftReference<>(known);
                }
            }
        }
        return known;
    }

    /** Distance from the centre to the ragged edge in this direction. Always full along the main avenues. */
    float outline(float dx, float dz) {
        float distance = (float) Math.sqrt(dx * dx + dz * dz);
        if (distance < 1) {
            return tier.radius;
        }
        float nx = dx / distance, nz = dz / distance;
        float bite = Rand.smooth(seed ^ 0x0F17, nx * 3 + 50, nz * 3 + 50, 1) * 0.34F;
        float free = Rand.clamp((Math.min(Math.abs(nx), Math.abs(nz)) - 0.06F) * 5, 0, 1);
        return tier.radius * (1 - bite * free);
    }

    static int reach(Library.Tier tier) {
        return tier.radius + LOT_REACH + BLEND;
    }

    /** 1 on settled ground, falling to 0 where the natural land takes over. */
    public float weight(int wx, int wz) {
        if (lone != null) {
            return lone.weight(wx, wz);
        }
        float dx = wx - x, dz = wz - z;
        if (Math.abs(dx) > reach(tier) || Math.abs(dz) > reach(tier)) {
            return 0;
        }
        float over = (float) Math.sqrt(dx * dx + dz * dz) - outline(dx, dz) - LOT_REACH;
        return over <= 0 ? 1 : over >= BLEND ? 0 : Rand.ease(1 - over / BLEND);
    }

    /** Where country roads meet the main avenue. side: 0 north, 1 east, 2 south, 3 west. */
    int gate() {
        return tier.radius + LOT_REACH - 6;
    }

    public boolean touches(int minX, int minZ, int maxX, int maxZ) {
        if (lone != null) {
            return lone.touches(minX, minZ, maxX, maxZ);
        }
        int r = reach(tier);
        return maxX >= x - r && minX <= x + r && maxZ >= z - r && minZ <= z + r;
    }

    public String name() {
        return tier.name + "/" + style.name;
    }

    /** Whether this is a lone place; then the name of its size is the name of the place. */
    public boolean alone() {
        return lone != null;
    }
}
