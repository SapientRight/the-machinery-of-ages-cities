package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.LongToIntFunction;
import java.util.function.Predicate;

/**
 * Decides where settlements and roads are, from the seed alone. Every answer is worked out on demand and
 * remembered, so chunks may ask in any order and from any thread.
 */
public final class Planner {
    /** Smallest cell: there is one settlement at most in each, and the largest one just fits. */
    public static final int CELL = 1024;
    private static final int GRID = 32;

    public final long seed;
    public final Library library;
    public final Terrain terrain;
    public final Options options;
    /** The version a settlement was begun with, by {@link Settlement#spot}; see {@link OldLand}. */
    private final LongToIntFunction begun;
    private final int cell;
    private final ConcurrentHashMap<Long, Optional<Settlement>> settlements = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<Long, List<Link>> links = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<Long, List<River>> rivers = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<Long, Integer> heights = new ConcurrentHashMap<>();
    /** How often each size is wanted, in the order of the library. */
    private final int[] weights;
    private final int totalWeight;
    public final Wilds wilds;

    public Planner(long seed, Library library, Terrain terrain) {
        this(seed, library, terrain, Options.DEFAULT);
    }

    public Planner(long seed, Library library, Terrain terrain, Options options) {
        this(seed, library, terrain, options, spot -> Settlement.NEW);
    }

    public Planner(long seed, Library library, Terrain terrain, Options options, LongToIntFunction begun) {
        this(seed, library, terrain, options, begun, (minX, minZ, maxX, maxZ) -> false);
    }

    public Planner(long seed, Library library, Terrain terrain, Options options, LongToIntFunction begun, Wilds.OldGround old) {
        this.begun = begun;
        this.options = options;
        this.cell = Math.max(CELL, options.spacing());
        this.seed = Rand.mix(seed ^ 0x746D6F61);
        this.library = library;
        this.terrain = terrain;
        this.weights = library.tiers.stream().mapToInt(t -> Math.round(t.weight * options.shares().getOrDefault(t.name, 1F))).toArray();
        this.totalWeight = Arrays.stream(weights).sum();
        this.wilds = new Wilds(this, old);
    }

    /**
     * One number for a pair, different for every pair. The factor spreads neighbours over the whole range: without it a map
     * puts all pairs with the same difference in one place, and looking one up becomes slow.
     */
    static long key(int a, int b) {
        return ((long) a << 32 | b & 0xFFFFFFFFL) * 0x9E3779B97F4A7C15L;
    }

    /** The cell of the settlement grid this block lies in. */
    public int cell(int block) {
        return Math.floorDiv(block, cell);
    }

    /** Height at a coarse grid point, remembered because roads ask for the same points again. */
    int coarse(int gx, int gz) {
        long key = key(gx, gz);
        Integer known = heights.get(key);
        return known != null ? known : heights.computeIfAbsent(key, k -> terrain.ground(gx * GRID, gz * GRID));
    }

    /** Height of the land without small bumps, between the coarse grid points. */
    int rough(int x, int z) {
        int gx = Math.floorDiv(x, GRID), gz = Math.floorDiv(z, GRID);
        float tx = (x - gx * GRID) / (float) GRID, tz = (z - gz * GRID) / (float) GRID;
        return Math.round(Rand.lerp(tz, Rand.lerp(tx, coarse(gx, gz), coarse(gx + 1, gz)),
                Rand.lerp(tx, coarse(gx, gz + 1), coarse(gx + 1, gz + 1))));
    }

    public Settlement settlement(int cx, int cz) {
        Optional<Settlement> known = settlements.get(key(cx, cz));
        if (known == null) {
            known = settlements.computeIfAbsent(key(cx, cz), k -> Optional.ofNullable(plan(cx, cz)));
        }
        return known.orElse(null);
    }

    /** The settlement whose ground, blend zone included, covers this block. */
    public Settlement at(int x, int z) {
        Settlement s = settlement(cell(x), cell(z));
        return s != null && s.touches(x, z, x, z) ? s : null;
    }

    /** The lone place whose ground reaches this rectangle of a chunk or a few, or null. */
    public Lone lone(int minX, int minZ, int maxX, int maxZ) {
        Lone lone = wilds.at(minX, minZ, maxX, maxZ);
        return lone != null ? lone : stop(minX, minZ, maxX, maxZ);
    }

    /** The place beside a road that reaches this rectangle, or null. */
    Lone stop(int minX, int minZ, int maxX, int maxZ) {
        if (!options.roads() || !wilds.hasStops()) {
            return null;
        }
        int cx = cell(minX), cz = cell(minZ);
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                for (Link link : links(cx + dx, cz + dz)) {
                    Lone stop = link.near(minX, minZ, maxX, maxZ) ? link.stop() : null;
                    if (stop != null && stop.touches(minX, minZ, maxX, maxZ)) {
                        return stop;
                    }
                }
            }
        }
        return null;
    }

    /** The places beside the roads that begin in this cell. */
    List<Lone> stops(int cx, int cz) {
        return !options.roads() || !wilds.hasStops() ? List.of() : links(cx, cz).stream().map(Link::stop).filter(java.util.Objects::nonNull).toList();
    }

    /** The settlement at this block, or what stands for one at a lone place. */
    public Settlement around(int x, int z) {
        Settlement s = at(x, z);
        Lone lone = s == null ? lone(x, z, x, z) : null;
        return lone == null ? s : lone.ground;
    }

    private Library.Tier wish(int cx, int cz) {
        if (totalWeight <= 0) {
            return null;
        }
        int roll = Rand.below(Rand.hash(seed ^ 0x71E2, cx, cz), totalWeight);
        Library.Tier tier = library.tiers.get(0);
        for (int i = 0; i < weights.length; i++) {
            tier = library.tiers.get(i);
            if ((roll -= weights[i]) < 0) {
                break;
            }
        }
        // New worlds start among villages, not in the middle of a metropolis.
        boolean start = cx >= -1 && cx <= 0 && cz >= -1 && cz <= 0;
        return start && tier.rank > 1 ? library.tiers.get(0) : tier;
    }

    /** Bigger cities keep their distance: of two neighbours only the bigger one keeps its size. */
    private Library.Tier tier(int cx, int cz) {
        Library.Tier mine = wish(cx, cz);
        if (mine == null || mine.rank < 3) {
            return mine;
        }
        long luck = Rand.hash(seed ^ 0x5A11, cx, cz);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Library.Tier other = dx == 0 && dz == 0 ? null : wish(cx + dx, cz + dz);
                if (other != null && other.rank >= 3 && (other.rank > mine.rank
                        || other.rank == mine.rank && Rand.hash(seed ^ 0x5A11, cx + dx, cz + dz) > luck)) {
                    return library.tiers.get(Math.min(2, library.tiers.size() - 1));
                }
            }
        }
        return mine;
    }

    private Settlement plan(int cx, int cz) {
        Library.Tier wanted = tier(cx, cz);
        long own = Rand.hash(seed, cx, cz);
        for (int i = wanted == null ? -1 : library.tiers.indexOf(wanted); i >= 0; i--) {
            // A size the owner switched off is no way out either.
            Settlement s = weights[i] > 0 ? place(cx, cz, library.tiers.get(i), own) : null;
            if (s != null) {
                return s;
            }
        }
        return null;
    }

    private Settlement place(int cx, int cz, Library.Tier tier, long own) {
        int room = Math.max(0, cell / 2 - Settlement.reach(tier) - 4);
        int bestX = 0, bestZ = 0, bestY = 0;
        float best = Float.MAX_VALUE;
        for (int attempt = 0; attempt < 5; attempt++) {
            long h = Rand.hash(own, attempt, tier.rank);
            int x = cx * cell + cell / 2 + Math.round((Rand.unit(h) * 2 - 1) * room);
            int z = cz * cell + cell / 2 + Math.round((Rand.unit(Rand.mix(h)) * 2 - 1) * room);
            String climate = terrain.climate(x, z);
            boolean atSpawn = Math.hypot(x, z) - Settlement.reach(tier) < options.spawnDistance() && options.spawnDistance() > 0;
            if (atSpawn || climate.equals("ocean") || climate.equals("mountain")) {
                continue;
            }
            // A checkerboard of 13 points; sampling land that does not exist yet is the slow part.
            int[] sample = new int[13];
            int wet = 0;
            for (int k = 0; k < 13; k++) {
                int i = k * 2;
                sample[k] = coarse(Math.floorDiv(x + (i % 5 - 2) * tier.radius / 2, GRID),
                        Math.floorDiv(z + (i / 5 - 2) * tier.radius / 2, GRID));
                if (sample[k] < terrain.seaLevel() - 1) {
                    wet++;
                }
            }
            Arrays.sort(sample);
            float uneven = sample[11] - sample[1];
            float score = uneven + wet * 4;
            if (wet <= 3 && uneven <= tier.slope && score < best) {
                best = score;
                bestX = x;
                bestZ = z;
                bestY = Math.max(sample[6], terrain.seaLevel() + 1);
                if (score <= tier.slope / 2) {
                    break;
                }
            }
        }
        if (best == Float.MAX_VALUE) {
            return null;
        }
        String climate = terrain.climate(bestX, bestZ);
        Library.Style style = style(tier, climate, own);
        return style == null ? null : new Settlement(library, options, (x, z) -> coarse(Math.floorDiv(x, GRID), Math.floorDiv(z, GRID)),
                terrain.seaLevel() + 1, bestX, bestY, bestZ, own, tier, style, climate,
                begun.applyAsInt(Settlement.spot(bestX, bestZ)));
    }

    /** A style made for this climate wins over one that goes anywhere. */
    private Library.Style style(Library.Tier tier, String climate, long own) {
        for (int pass = 0; pass < 2; pass++) {
            int total = 0;
            List<Library.Style> fits = new ArrayList<>();
            for (Library.Style s : library.styles.values()) {
                if (s.tiers.contains(tier.name) && s.climates.contains(pass == 0 ? climate : "*") && !options.disabled().contains(s.name)) {
                    fits.add(s);
                    total += s.weight;
                }
            }
            if (total > 0) {
                int roll = Rand.below(Rand.mix(own ^ 0x57F1E), total);
                for (Library.Style s : fits) {
                    if ((roll -= s.weight) < 0) {
                        return s;
                    }
                }
            }
        }
        return null;
    }

    /** Rivers that come out of a city and reach this rectangle. */
    List<River> rivers(int minX, int minZ, int maxX, int maxZ) {
        List<River> found = null;
        int cx = cell(minX + maxX >> 1), cz = cell(minZ + maxZ >> 1);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Settlement s = settlement(cx + dx, cz + dz);
                if (s == null || s.river == 0 || !River.mayReach(s, minX, minZ, maxX, maxZ)) {
                    continue;
                }
                List<River> known = rivers.get(key(cx + dx, cz + dz));
                if (known == null) {
                    known = River.of(this, s, cx + dx, cz + dz);
                    List<River> earlier = rivers.putIfAbsent(key(cx + dx, cz + dz), known);
                    known = earlier == null ? known : earlier;
                }
                for (River river : known) {
                    if (river.touches(minX, minZ, maxX, maxZ)) {
                        found = found == null ? new ArrayList<>(2) : found;
                        found.add(river);
                    }
                }
            }
        }
        return found == null ? List.of() : found;
    }

    /** Whether a river of a city, its banks included, reaches this rectangle. */
    public boolean hasRiver(int minX, int minZ, int maxX, int maxZ) {
        return !rivers(minX, minZ, maxX, maxZ).isEmpty();
    }

    /** The edges of a cell: first and last block. */
    int[] bounds(int c) {
        return new int[] {c * cell, c * cell + cell - 1};
    }

    /** Every settlement within the ring of cells around a cell. */
    private List<Settlement> around(int cx, int cz, int ring) {
        List<Settlement> list = new ArrayList<>();
        for (int dx = -ring; dx <= ring; dx++) {
            for (int dz = -ring; dz <= ring; dz++) {
                Settlement s = settlement(cx + dx, cz + dz);
                if (s != null) {
                    list.add(s);
                }
            }
        }
        return list;
    }

    /** A planned road between two settlements; the route is searched when a chunk first needs it. */
    private final class Link {
        final Settlement a, b;
        private volatile Optional<Road> road;
        private final AtomicReference<Optional<Lone>> stop = new AtomicReference<>();

        Link(Settlement a, Settlement b) {
            this.a = a;
            this.b = b;
        }

        boolean near(int minX, int minZ, int maxX, int maxZ) {
            int reach = 300;
            return maxX >= Math.min(a.x, b.x) - reach && minX <= Math.max(a.x, b.x) + reach
                    && maxZ >= Math.min(a.z, b.z) - reach && minZ <= Math.max(a.z, b.z) + reach;
        }

        /** Worked out without a lock, because it asks for the roads around it, and those may be asking back. */
        Lone stop() {
            if (stop.get() == null) {
                Road mine = road();
                stop.compareAndSet(null, Optional.ofNullable(mine == null ? null : wilds.beside(mine)));
            }
            return stop.get().orElse(null);
        }

        Road road() {
            Optional<Road> known = road;
            if (known == null) {
                synchronized (this) {
                    known = road;
                    if (known == null) {
                        road = known = Optional.ofNullable(Road.search(Planner.this, a, b));
                    }
                }
            }
            return known.orElse(null);
        }
    }

    /**
     * Roads that start in this cell. Two settlements are joined unless a third one lies closer to both,
     * which gives a sparse network without isolated places.
     */
    private List<Link> links(int cx, int cz) {
        List<Link> known = links.get(key(cx, cz));
        if (known != null) {
            return known;
        }
        List<Link> list = new ArrayList<>();
        Settlement a = settlement(cx, cz);
        if (a != null) {
            List<Settlement> others = around(cx, cz, 3);
            for (Settlement b : others) {
                if (b.x < a.x || b.x == a.x && b.z <= a.z || Math.abs(cell(b.x) - cx) > 2 || Math.abs(cell(b.z) - cz) > 2) {
                    continue;
                }
                double length = distance(a, b);
                boolean direct = true;
                for (Settlement c : others) {
                    if (c != a && c != b && Math.max(distance(a, c), distance(b, c)) < length) {
                        direct = false;
                        break;
                    }
                }
                if (direct) {
                    list.add(new Link(a, b));
                }
            }
        }
        List<Link> earlier = links.putIfAbsent(key(cx, cz), list);
        return earlier == null ? list : earlier;
    }

    static double distance(Settlement a, Settlement b) {
        return Math.hypot(a.x - b.x, a.z - b.z);
    }

    /** Roads that come near this rectangle. */
    public List<Road> roads(int minX, int minZ, int maxX, int maxZ) {
        List<Road> found = new ArrayList<>(2);
        if (!options.roads()) {
            return found;
        }
        int cx = cell(minX), cz = cell(minZ);
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                for (Link link : links(cx + dx, cz + dz)) {
                    if (link.near(minX, minZ, maxX, maxZ)) {
                        Road road = link.road();
                        if (road != null && road.touches(minX, minZ, maxX, maxZ)) {
                            found.add(road);
                        }
                    }
                }
            }
        }
        return found;
    }

    /** Nearest settlement of a tier (or any tier for null), searched outwards by cells. The style "inhabited" asks for people,
     * "waterside" for canals or a strait and "dry" for a place without them. */
    public Settlement nearest(int x, int z, String tier, String style, int maxRing) {
        int rank = tier == null ? 0 : library.tier(tier).rank;
        // Working out the wished size is quick, a whole settlement is not.
        return nearest(x, z, maxRing, wish -> tier == null || wish != null && wish.rank >= rank,
                s -> (tier == null || s.tier.name.equals(tier))
                && (style == null || s.style.name.equals(style) || style.equals("inhabited") && !s.abandoned
                || style.equals("waterside") && s.water || style.equals("dry") && !s.water));
    }

    /** Nearest settlement that passes both tests; the first one only sees the size a cell was drawn for. */
    public Settlement nearest(int x, int z, int maxRing, Predicate<Library.Tier> drawn, Predicate<Settlement> wanted) {
        int cx = cell(x), cz = cell(z);
        Settlement best = null;
        for (int ring = 0; ring <= maxRing; ring++) {
            for (int dx = -ring; dx <= ring; dx++) {
                for (int dz = -ring; dz <= ring; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != ring) {
                        continue;
                    }
                    Settlement s = drawn.test(tier(cx + dx, cz + dz)) ? settlement(cx + dx, cz + dz) : null;
                    if (s != null && (best == null || Math.hypot(s.x - x, s.z - z) < Math.hypot(best.x - x, best.z - z))
                            && wanted.test(s)) {
                        best = s;
                    }
                }
            }
            if (best != null) {
                return best;
            }
        }
        return null;
    }
}
