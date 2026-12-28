package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Draws everything man-made that belongs to one chunk into a buffer. The buffer is one block wider on every side,
 * so walls and plants meet cleanly at chunk borders. One painter per thread is reused.
 */
public final class Painter {
    public static final int S = 18;
    static final byte WILD = 0, YARD = 1, STREET = 2, WALK = 3, PARK = 4, BUILDING = 5, WATERSIDE = 6;

    /** Materials that several parts of the drawing share. */
    static final Mat DECK = Mat.of("tfmg:concrete"), ASPHALT_SLAB = Mat.of("tfmg:asphalt_slab[type=bottom]");
    static final Mat RAIL = Mat.of("minecraft:stone_brick_wall[east=low,north=low,south=low,up=true,west=low]");

    /** A container or spawner placed by a building. */
    public record Mark(int x, int y, int z, String category, long luck, int height) {
    }

    /** Block data that belongs to one placed block. */
    public record Extra(int x, int y, int z, Mat mat, Object data) {
    }

    public final int minY, height;
    private final Mat[] cells;
    /** Natural height, tallest thing standing there now, and what the surface is made of. Filled in by the caller. */
    public final int[] ground = new int[S * S], top = new int[S * S];
    public final Mat[] skin = new Mat[S * S];
    final byte[] flag = new byte[S * S];
    final float[] weight = new float[S * S];
    /** Columns with the water of a river outside of the city. */
    final boolean[] river = new boolean[S * S];
    public final List<Mark> marks = new ArrayList<>();
    public final List<int[]> beds = new ArrayList<>();
    /** Text of signs and patterns of banners. */
    public final List<Extra> extras = new ArrayList<>();

    private final GroundPainter land = new GroundPainter(this);
    private final WaterPainter water = new WaterPainter(this);
    private final RiverPainter riverside = new RiverPainter(this);
    private final RoadPainter countryRoad = new RoadPainter(this);
    private final GrowthPainter time = new GrowthPainter(this);

    public int x0, z0, low, high;
    public Settlement settlement;
    Library library;
    Options options = Options.DEFAULT;
    Climate climate;
    long seed;
    /** Height of the top water block of the sea. */
    int waterline;
    /** How far nature has come, 0 to 1. */
    float growth;

    public Painter(int minY, int height) {
        this.minY = minY;
        this.height = height;
        this.cells = new Mat[S * S * height];
        this.low = Integer.MAX_VALUE;
        this.high = Integer.MIN_VALUE;
    }

    /** Prepares for another chunk. */
    public void reset(int chunkX, int chunkZ) {
        if (high >= low) {
            Arrays.fill(cells, (low - minY) * S * S, (high - minY + 1) * S * S, null);
        }
        low = Integer.MAX_VALUE;
        high = Integer.MIN_VALUE;
        x0 = chunkX * 16 - 1;
        z0 = chunkZ * 16 - 1;
        Arrays.fill(flag, WILD);
        Arrays.fill(weight, 0);
        Arrays.fill(river, false);
        marks.clear();
        beds.clear();
        extras.clear();
        settlement = null;
    }

    static int column(int ix, int iz) {
        return iz * S + ix;
    }

    boolean inside(int x, int z) {
        return x >= x0 && z >= z0 && x < x0 + S && z < z0 + S;
    }

    public Mat get(int x, int y, int z) {
        return y < minY || y >= minY + height || !inside(x, z) ? null : cells[((y - minY) * S + z - z0) * S + x - x0];
    }

    void set(int x, int y, int z, Mat mat) {
        if (y < minY || y >= minY + height || !inside(x, z)) {
            return;
        }
        cells[((y - minY) * S + z - z0) * S + x - x0] = mat;
        low = Math.min(low, y);
        high = Math.max(high, y);
    }

    /** Only where nothing stands yet. */
    void add(int x, int y, int z, Mat mat) {
        Mat there = get(x, y, z);
        if (there == null || there.isAir() || there.kind == Mat.Kind.PLANT || there.kind == Mat.Kind.FLOOR_BOUND) {
            set(x, y, z, mat);
        }
    }

    /** Quick answer for the many chunks without settlements or roads. */
    public boolean wanted(Planner planner) {
        Settlement s = planner.settlement(planner.cell(x0 + S / 2), planner.cell(z0 + S / 2));
        return s != null && s.touches(x0, z0, x0 + S - 1, z0 + S - 1) || !planner.roads(x0, z0, x0 + S - 1, z0 + S - 1).isEmpty()
                || planner.hasRiver(x0, z0, x0 + S - 1, z0 + S - 1) || planner.lone(x0, z0, x0 + S - 1, z0 + S - 1) != null;
    }

    /** True when there is anything to write. */
    public boolean paint(Planner planner) {
        library = planner.library;
        options = planner.options;
        waterline = planner.terrain.seaLevel() - 1;
        int mx = x0 + S / 2, mz = z0 + S / 2;
        Settlement s = planner.settlement(planner.cell(mx), planner.cell(mz));
        if (s != null && !s.touches(x0, z0, x0 + S - 1, z0 + S - 1)) {
            s = null;
        }
        Lone lone = s == null ? planner.lone(x0, z0, x0 + S - 1, z0 + S - 1) : null;
        s = lone == null ? s : lone.ground;
        settlement = s;
        seed = planner.seed;
        List<Road> roads = planner.roads(x0, z0, x0 + S - 1, z0 + S - 1);
        List<River> rivers = planner.rivers(x0, z0, x0 + S - 1, z0 + S - 1);
        if (s == null && roads.isEmpty() && rivers.isEmpty()) {
            return false;
        }
        climate = Climate.of(s != null ? s.climate : planner.terrain.climate(mx, mz));
        growth = climate.growth * options.overgrowth();
        if (s != null) {
            seed = s.seed;
            growth *= s.abandoned ? 1 : 0.2F;
            land.land(s);
        }
        if (lone != null) {
            lone.strips(this);
        } else if (s != null) {
            land.streets(s);
        }
        riverside.draw(rivers);
        if (lone != null) {
            lone.buildings.forEach(b -> b.paint(this));
        } else if (s != null) {
            for (Layout.Item item : s.layout().items(x0 + 1 >> 4, z0 + 1 >> 4)) {
                item.paint(this);
            }
        }
        for (Road road : roads) {
            countryRoad.draw(planner, road);
        }
        if (lone != null) {
            lone.driveways(this);
        }
        age();
        return low <= high;
    }

    void drive(int c, int x, int y, int z) {
        countryRoad.drive(c, x, y, z);
    }

    private void age() {
        time.support();
        time.overgrow();
        time.steady();
    }

    WaterPainter water() {
        return water;
    }

    /** The first material mostly, the others here and there. */
    Mat choose(Mat[] mats, int x, int y, int z) {
        if (mats.length == 1) {
            return mats[0];
        }
        long h = Rand.hash(seed ^ 0xC0B, x, y, z);
        return Rand.unit(h) < 0.72F ? mats[0] : mats[1 + Rand.below(Rand.mix(h), mats.length - 1)];
    }

    /**
     * Draws one building on levelled ground instead of a whole settlement, so that a design can be looked at
     * the way it will be found. The ground covers {@code margin} blocks around it.
     */
    public boolean paintSample(Library from, Options with, Settlement s, Placed item, int margin) {
        library = from;
        options = with;
        settlement = s;
        seed = s.seed;
        climate = Climate.of(s.climate);
        growth = climate.growth * options.overgrowth() * (s.abandoned ? 1 : 0.2F);
        waterline = minY;
        for (int iz = 0; iz < S; iz++) {
            for (int ix = 0; ix < S; ix++) {
                int c = column(ix, iz), x = x0 + ix, z = z0 + iz;
                if (x < item.x - margin || z < item.z - margin || x >= item.x + item.w + margin || z >= item.z + item.d + margin) {
                    continue;
                }
                for (int y = s.y + 1; y <= Math.max(top[c], s.y + item.height() + 1); y++) {
                    set(x, y, z, Mat.AIR);
                }
                set(x, s.y, z, choose(s.style.yard, x, s.y, z));
                set(x, s.y - 1, z, climate.under);
                ground[c] = s.y;
                flag[c] = YARD;
                weight[c] = 1;
            }
        }
        item.paint(this);
        age();
        return low <= high;
    }
}
