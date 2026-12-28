package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Predicate;

/**
 * Decides where lone places are, from the seed alone. The land is divided into squares with one place at most, which never
 * leaves its square. A chunk only compares itself with a few spots of its square; whether a spot is any good is worked out
 * once, when the first chunk comes near one. Large places and airports have larger squares of their own, and the smaller give way
 * to the larger. Places beside a road are drawn by the road instead, one at most for each.
 */
public final class Wilds {
    /** Side of a square, by the kinds of {@link Place.Squares}; the larger ones come from the settings. */
    private static final int SQUARE = 512;
    /** The strip along the edge of a square that stays free, which also limits the plot, and the spots that are tried. Few spots of real land
     * are even enough for a large plot, and a spot that is not costs next to nothing. */
    private static final int[] MARGINS = {64, 128, 288}, SPOTS = {6, 96, 512};
    /** No smaller squares than this for a large place and an airport. */
    private static final int[] LEAST = {SQUARE, 1024, 2048};
    /** The largest plot of a small place. */
    private static final int WIDEST = 98;
    /** Least distance to the last house of a settlement for a beach, which may belong to a town at the sea. */
    private static final int BY_THE_SEA = 24;
    /** How often a square stays empty, compared with the weights of the places. */
    private static final float NOTHING = 40;
    /** The same for the squares of the beaches, and the spots that are tried there. Most squares have no beach at all. */
    private static final float COAST_NOTHING = 15;
    private static final int COAST_SPOTS = 64;
    /** The same for a road, and the length a road needs. */
    private static final float NO_STOP = 18, SHORTEST = 480;
    /** Between the edge of the road and a plot beside it, and how far the road may bend along the plot. */
    private static final int VERGE = 9, BEND = 9;

    /** Land that existed before there were lone places. */
    @FunctionalInterface
    public interface OldGround {
        boolean seen(int minX, int minZ, int maxX, int maxZ);
    }

    private final Planner planner;
    private final OldGround old;
    private final List<Place> stops;
    /** The squares of all sizes, the largest first, and those of the beaches before the other small ones; what nobody wants is left out. */
    private final List<Grid> grids = new ArrayList<>();

    Wilds(Planner planner, OldGround old) {
        this.planner = planner;
        this.old = old;
        List<Place> all = planner.library.places.values().stream().filter(p -> p.weight > 0).toList();
        this.stops = planner.options.alone() <= 0 ? List.of() : all.stream().filter(Place::roadside).toList();
        int[] sides = {planner.options.alone() <= 0 ? 0 : SQUARE, planner.options.largePlaces(), planner.options.airports()};
        for (int i = sides.length - 1; i >= 0; i--) {
            Place.Squares size = Place.Squares.values()[i];
            List<Place> kinds = all.stream().filter(p -> !p.roadside() && p.squares == size).toList();
            List<Place> coast = size == Place.Squares.SMALL ? kinds.stream().filter(Place::seaside).toList() : List.of();
            add(sides[i], size, true, coast);
            add(sides[i], size, false, kinds.stream().filter(p -> !coast.contains(p)).toList());
        }
    }

    private void add(int side, Place.Squares size, boolean coast, List<Place> kinds) {
        if (side > 0 && !kinds.isEmpty()) {
            grids.add(new Grid(size, coast, Math.max(side, LEAST[size.ordinal()]), kinds));
        }
    }

    /** The widest plot that never leaves its square. */
    static int widest(Place place) {
        return 2 * (MARGINS[place.roadside() ? 0 : place.squares.ordinal()] - place.belt - 1);
    }

    boolean hasStops() {
        return !stops.isEmpty();
    }

    /**
     * What is drawn for one square or road, first choice first. Every kind draws for itself, so another kind only changes what it
     * wins. The smallest number wins; how often that happens follows the weights.
     */
    private List<Place> draw(long seed, List<Place> kinds, float nothing, float often) {
        float none = nothing <= 0 ? Float.MAX_VALUE : luck(seed, "", nothing);
        java.util.Map<Place, Float> lucks = new java.util.HashMap<>();
        kinds.forEach(p -> lucks.put(p, luck(seed, p.name, p.weight * often)));
        return kinds.stream().filter(p -> lucks.get(p) < none).sorted(Comparator.comparing(lucks::get)).toList();
    }

    private static float luck(long seed, String name, float weight) {
        return (float) (-Math.log(1 - Rand.unit(Rand.mix(seed ^ name.hashCode() * 0x9E3779B97F4A7C15L))) / weight);
    }

    /** All squares of one size. */
    private final class Grid {
        final Place.Squares size;
        final int side, margin, spots;
        /** Holds the small places at the sea. They have squares of their own, because few spots lie on a beach and many must be tried. */
        final boolean coast;
        final List<Place> kinds;
        private final ConcurrentHashMap<Long, Square> squares = new ConcurrentHashMap<>();

        Grid(Place.Squares size, boolean coast, int side, List<Place> kinds) {
            this.size = size;
            this.coast = coast;
            this.side = side;
            this.kinds = kinds;
            this.margin = MARGINS[size.ordinal()];
            this.spots = coast ? COAST_SPOTS : SPOTS[size.ordinal()];
        }

        Square square(int sx, int sz) {
            long key = Planner.key(sx, sz);
            Square known = squares.get(key);
            return known != null ? known : squares.computeIfAbsent(key, k -> new Square(this, sx, sz));
        }

        /** The place whose ground reaches this rectangle. */
        Lone at(int minX, int minZ, int maxX, int maxZ) {
            for (int sx = Math.floorDiv(minX, side); sx <= Math.floorDiv(maxX, side); sx++) {
                for (int sz = Math.floorDiv(minZ, side); sz <= Math.floorDiv(maxZ, side); sz++) {
                    Square square = square(sx, sz);
                    Lone lone = square.near(minX, minZ, maxX, maxZ) ? square.lone() : null;
                    if (lone != null && lone.touches(minX, minZ, maxX, maxZ)) {
                        return lone;
                    }
                }
            }
            return null;
        }
    }

    private final class Square {
        final Grid grid;
        final long seed;
        final int[] xs, zs;
        /** What was drawn for this square, first choice first. */
        final List<Place> drawn;
        private volatile Optional<Lone> lone;

        Square(Grid grid, int sx, int sz) {
            this.grid = grid;
            boolean small = grid.size == Place.Squares.SMALL;
            seed = Rand.hash(planner.seed ^ 0xA10E + (grid.coast ? 7 : grid.size.ordinal()), sx, sz);
            // A large square is never left empty on purpose: it is rare enough that a site fits.
            drawn = draw(seed, grid.kinds, grid.coast ? COAST_NOTHING : small ? NOTHING : 0, small ? planner.options.alone() : 1);
            xs = new int[grid.spots];
            zs = new int[grid.spots];
            if (drawn.isEmpty()) {
                lone = Optional.empty();
            }
            int margin = grid.margin, room = grid.side - 2 * margin;
            for (int i = 0; i < xs.length; i++) {
                long h = Rand.hash(seed, i, 1);
                xs[i] = sx * grid.side + margin + Rand.below(h, room);
                zs[i] = sz * grid.side + margin + Rand.below(Rand.mix(h), room);
            }
        }

        boolean near(int minX, int minZ, int maxX, int maxZ) {
            int margin = grid.margin;
            for (int i = 0; i < xs.length; i++) {
                if (maxX >= xs[i] - margin && minX <= xs[i] + margin && maxZ >= zs[i] - margin && minZ <= zs[i] + margin) {
                    return true;
                }
            }
            return false;
        }

        Lone lone() {
            Optional<Lone> known = lone;
            if (known == null) {
                synchronized (this) {
                    known = lone;
                    if (known == null) {
                        lone = known = Optional.ofNullable(find());
                    }
                }
            }
            return known.orElse(null);
        }

        private Lone find() {
            for (Place place : drawn) {
                for (int i = 0; i < xs.length; i++) {
                    Lone found = place(place, xs[i], zs[i], Rand.hash(seed, i, 2));
                    if (found != null && grids.subList(0, grids.indexOf(grid)).stream().noneMatch(g -> taken(g, found))) {
                        return found;
                    }
                }
            }
            return null;
        }
    }

    /** Whether a place of these larger squares already has this land, with room for the belts of both. */
    private boolean taken(Grid grid, Lone lone) {
        int far = lone.place.belt + 16;
        return grid.at(lone.x0 - far, lone.z0 - far, lone.x1 + far, lone.z1 + far) != null;
    }

    /** The place with its centre here, or null when the land does not allow it. The cheap questions come first. */
    private Lone place(Place place, int x, int z, long seed) {
        if (place.seaside()) {
            return ashore(place, x, z, seed);
        }
        String climate = planner.terrain.climate(x, z);
        if (!place.likes(planner.terrain, x, z, climate)
                || Math.hypot(x, z) < planner.options.spawnDistance()) {
            return null;
        }
        List<Library.Building> chosen = chosen(place, seed);
        Library.Building only = chosen.get(0);
        if (place.single() && only == null) {
            return null;
        }
        int rot = Rand.below(Rand.mix(seed ^ 0x207), 4), wide = place.single() ? only.w : place.w, deep = place.single() ? only.d : place.d;
        int w = (rot & 1) == 0 ? wide : deep, d = (rot & 1) == 0 ? deep : wide;
        int[] plot = {x - w / 2, z - d / 2, x - w / 2 + w - 1, z - d / 2 + d - 1};
        int y = level(place, plot);
        return y == Integer.MIN_VALUE || !free(plot, place.belt, place.away) ? null : new Lone(planner, place, chosen, plot, y, rot, climate, seed);
    }

    /** The same at the sea: looks for the water's edge around this spot and puts the front of the plot there. */
    private Lone ashore(Place place, int x, int z, long seed) {
        Terrain land = planner.terrain;
        int sea = land.seaLevel();
        int here = land.ground(x, z);
        // Far above the sea there is no beach near, which one look tells for nearly all spots.
        if (Math.hypot(x, z) < planner.options.spawnDistance() || here < sea || here > sea + 10) {
            return null;
        }
        List<Library.Building> chosen = chosen(place, seed);
        if (place.single() && chosen.get(0) == null) {
            return null;
        }
        int wide = place.single() ? chosen.get(0).w : place.w, deep = place.single() ? chosen.get(0).d : place.d;
        // So far the plot may move and still be found by every chunk it reaches.
        int most = MARGINS[place.squares.ordinal()] - place.belt - 1 - Math.max(wide, deep) / 2 + deep / 2;
        for (int k = 0; k < 4; k++) {
            int rot = (int) (seed >>> 7) + k & 3, ox = rot == 1 ? 1 : rot == 3 ? -1 : 0, oz = rot == 0 ? -1 : rot == 2 ? 1 : 0, edge = 2;
            while (edge + 8 <= most && land.ground(x + ox * (edge + 8), z + oz * (edge + 8)) >= sea - 1) {
                edge += 8;
            }
            while (edge <= most && land.ground(x + ox * edge, z + oz * edge) >= sea - 1) {
                edge += 2;
            }
            if (edge > most || !openSea(x + ox * edge, z + oz * edge, ox, oz, wide / 2)) {
                continue;
            }
            int cx = x + ox * (edge - deep / 2 - 1), cz = z + oz * (edge - deep / 2 - 1), w = ox == 0 ? wide : deep, d = ox == 0 ? deep : wide;
            int[] plot = {cx - w / 2, cz - d / 2, cx - w / 2 + w - 1, cz - d / 2 + d - 1};
            if (onBeach(plot, ox, oz) && country(place, x + ox * (edge - deep), z + oz * (edge - deep), ox, oz)
                    && even(plot, sea, place.slope, 7, 0) && free(plot, place.belt, BY_THE_SEA)) {
                return new Lone(planner, place, chosen, plot, sea, rot, Climate.BEACH, seed);
            }
        }
        return null;
    }

    /** Whether the front corners, the middle of the front and the middle of the plot lie on a natural sandy beach; the rear may reach beyond. */
    private boolean onBeach(int[] plot, int ox, int oz) {
        int cx = plot[0] + plot[2] >> 1, cz = plot[1] + plot[3] >> 1;
        int fx = ox > 0 ? plot[2] : ox < 0 ? plot[0] : cx, fz = oz > 0 ? plot[3] : oz < 0 ? plot[1] : cz;
        int[][] points = {{cx, cz}, {fx, fz}, {ox == 0 ? plot[0] : fx, oz == 0 ? plot[1] : fz}, {ox == 0 ? plot[2] : fx, oz == 0 ? plot[3] : fz}};
        return Arrays.stream(points).allMatch(p -> planner.terrain.shore(p[0], p[1]).equals("beach"));
    }

    /** Whether the place likes the first country behind the beach, read inland from here. */
    private boolean country(Place place, int x, int z, int ox, int oz) {
        for (int back = 8; back <= 120; back += 16) {
            int bx = x - ox * back, bz = z - oz * back;
            String climate = planner.terrain.climate(bx, bz);
            if (!climate.equals("ocean")) {
                return place.likes(planner.terrain, bx, bz, climate);
            }
        }
        return false;
    }

    /** Whether the sea lies before the whole front and goes on, so that it is no pond, no stream and no river. */
    private boolean openSea(int x, int z, int ox, int oz, int half) {
        // The water ends one block below the sea level, so ground at that height is dry.
        int sea = planner.terrain.seaLevel() - 1;
        for (int side = -1; side <= 1; side++) {
            // A coast that runs aslant is reached later at the sides.
            for (int out = side == 0 ? 8 : 24; out <= 56; out += 16) {
                if (planner.terrain.ground(x + ox * out + oz * side * half, z + oz * out + ox * side * half) >= sea) {
                    return false;
                }
            }
        }
        return planner.terrain.shore(x + ox * 56, z + oz * 56).equals("sea");
    }

    private List<Library.Building> chosen(Place place, long seed) {
        List<Library.Building> chosen = new ArrayList<>();
        for (int i = 0; i < place.pieces.size(); i++) {
            List<Library.Building> all = planner.library.standing(place.pieces.get(i).building());
            chosen.add(all.isEmpty() ? null : all.get(Rand.below(Rand.hash(seed, i, 3), all.size())));
        }
        return chosen;
    }

    /** What stands beside this road, somewhere in its middle, or null. */
    Lone beside(Road road) {
        float length = road.along[road.points() - 1];
        if (length < SHORTEST) {
            return null;
        }
        long seed = Rand.mix(road.seed ^ 0x57A7);
        for (Place place : draw(seed, stops, NO_STOP, planner.options.alone())) {
            for (int i = 0; i < 12; i++) {
                long h = Rand.hash(seed, i, 4);
                Lone found = beside(road, place, Math.round(road.points() * (0.25F + 0.5F * Rand.unit(h))), (Rand.mix(h) & 1) == 0, Rand.hash(seed, i, 5));
                if (found != null) {
                    return found;
                }
            }
        }
        return null;
    }

    /** The plot at this point of the road, where the road runs straight and level enough along it. */
    private Lone beside(Road road, Place place, int at, boolean after, long seed) {
        List<Library.Building> chosen = chosen(place, seed);
        if (place.single() && chosen.get(0) == null) {
            return null;
        }
        int wide = place.single() ? chosen.get(0).w : place.w, deep = place.single() ? chosen.get(0).d : place.d;
        int window = wide / 8 + 3, first = at - window, last = at + window;
        if (first < 0 || last >= road.points()) {
            return null;
        }
        boolean alongX = Math.abs(road.xs[last] - road.xs[first]) > Math.abs(road.zs[last] - road.zs[first]);
        float[] across = alongX ? road.zs : road.xs;
        float near = across[at], far = near, low = road.ys[at], high = low;
        for (int i = first; i <= last; i++) {
            near = Math.min(near, across[i]);
            far = Math.max(far, across[i]);
            low = Math.min(low, road.ys[i]);
            high = Math.max(high, road.ys[i]);
        }
        if (far - near > BEND || high - low > 4) {
            return null;
        }
        int edge = road.width / 2 + VERGE, begin = after ? Math.round(far) + edge : Math.round(near) - edge - deep + 1;
        int middle = Math.round(alongX ? road.xs[at] : road.zs[at]) - wide / 2;
        int[] plot = alongX ? new int[] {middle, begin, middle + wide - 1, begin + deep - 1} : new int[] {begin, middle, begin + deep - 1, middle + wide - 1};
        int x = plot[0] + plot[2] >> 1, z = plot[1] + plot[3] >> 1, y = (int) Math.floor(road.ys[at]);
        String climate = planner.terrain.climate(x, z);
        if (!place.likes(planner.terrain, x, z, climate) || Math.hypot(x, z) < planner.options.spawnDistance()
                || level(place, plot) < planner.terrain.seaLevel() || !even(plot, y, place.slope + 3, 3, 0) || !away(plot, place.belt, 40) || !onlyRoad(road, plot)) {
            return null;
        }
        // The front looks at the road: north, east, south or west.
        int rot = alongX ? after ? 0 : 2 : after ? 3 : 1;
        Lone lone = new Lone(planner, place, chosen, plot, y, rot, climate, seed);
        lone.road = road;
        lone.side = (road.xs[last] - road.xs[first]) * (z - road.zs[at]) - (road.zs[last] - road.zs[first]) * (x - road.xs[at]) < 0 ? -1 : 1;
        return lone;
    }

    /** A look at sixteen points: none higher or lower than this, none deeper below the sea, and no more than so many in the water. */
    private boolean even(int[] plot, int y, int most, int deep, int wet) {
        int sea = planner.terrain.seaLevel();
        for (int i = 0; i < 16; i++) {
            int ground = planner.terrain.ground(plot[0] + (plot[2] - plot[0]) * (i % 4) / 3, plot[1] + (plot[3] - plot[1]) * (i / 4) / 3);
            if (wet > 0 && ground < sea) {
                wet--;
            } else if (ground < sea - deep || Math.abs(ground - y) > most) {
                return false;
            }
        }
        return true;
    }

    /** Whether every other road is so far away that not even what stands beside it could reach this plot. */
    private boolean onlyRoad(Road road, int[] plot) {
        int far = WIDEST;
        for (int x = plot[0] - far; x <= plot[2] + far; x += 32) {
            for (int z = plot[1] - far; z <= plot[3] + far; z += 32) {
                for (Road other : planner.roads(x, z, x + 15, z + 15)) {
                    if (other != road) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    /** The middle height of the plot, or the smallest number when it is too wet or too uneven. */
    private int level(Place place, int[] plot) {
        // A quick look at sixteen points spares most of the unfit sites the long one.
        int first = planner.terrain.ground(plot[0], plot[1]);
        if (place.squares != Place.Squares.SMALL && !even(plot, first, place.slope, 0, (int) Math.ceil(16 * place.wet))) {
            return Integer.MIN_VALUE;
        }
        int nx = Math.max(3, (plot[2] - plot[0]) / 16 + 2), nz = Math.max(3, (plot[3] - plot[1]) / 16 + 2);
        int[] sample = new int[nx * nz];
        int sea = planner.terrain.seaLevel(), wet = 0;
        for (int i = 0; i < sample.length; i++) {
            sample[i] = planner.terrain.ground(plot[0] + (plot[2] - plot[0]) * (i % nx) / (nx - 1),
                    plot[1] + (plot[3] - plot[1]) * (i / nx) / (nz - 1));
            if (sample[i] < sea && ++wet > place.wet * sample.length) {
                return Integer.MIN_VALUE;
            }
        }
        Arrays.sort(sample);
        int y = Math.max(sample[sample.length / 2], sea + 1);
        // A brook or a pond is filled in and does not count as uneven.
        return sample[sample.length - 1] - sample[wet] > place.slope || place.grade > 0 && steep(place, plot, y) ? Integer.MIN_VALUE : y;
    }

    /** Whether the belt around the plot would have to rise or fall faster than the place allows. */
    private boolean steep(Place place, int[] plot, int y) {
        // The belt is steepest in its middle, one and a half times as steep as an even slope.
        float most = place.grade * place.belt / 1.5F;
        for (int out = 0; out <= place.belt / 2; out += Math.max(1, place.belt / 2)) {
            int x0 = plot[0] - out, z0 = plot[1] - out, x1 = plot[2] + out, z1 = plot[3] + out;
            for (int i = 0; i <= 12; i++) {
                int x = x0 + (x1 - x0) * i / 12, z = z0 + (z1 - z0) * i / 12;
                for (int[] at : new int[][] {{x, z0}, {x, z1}, {x0, z}, {x1, z}}) {
                    if (Math.abs(Math.max(planner.terrain.ground(at[0], at[1]), planner.terrain.seaLevel() - 1) - y) > most) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** Whether no settlement, river, road or old land is near. */
    private boolean free(int[] plot, int belt, int far) {
        int minX = plot[0] - belt, minZ = plot[1] - belt, maxX = plot[2] + belt, maxZ = plot[3] + belt;
        if (!away(plot, belt, far) || planner.stop(minX - 16, minZ - 16, maxX + 16, maxZ + 16) != null) {
            return false;
        }
        // Roads answer for one chunk at a time, and for the land some 30 blocks around it.
        for (int x = minX; x < maxX + 16; x += 16) {
            for (int z = minZ; z < maxZ + 16; z += 16) {
                if (!planner.roads(x, z, x + 15, z + 15).isEmpty()) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Whether no old land and no river reaches the plot, and no settlement comes this near. */
    private boolean away(int[] plot, int belt, int far) {
        int minX = plot[0] - belt, minZ = plot[1] - belt, maxX = plot[2] + belt, maxZ = plot[3] + belt;
        if (old.seen(minX, minZ, maxX, maxZ)) {
            return false;
        }
        for (int cx = planner.cell(minX - far); cx <= planner.cell(maxX + far); cx++) {
            for (int cz = planner.cell(minZ - far); cz <= planner.cell(maxZ + far); cz++) {
                Settlement s = planner.settlement(cx, cz);
                if (s != null && s.touches(minX - far, minZ - far, maxX + far, maxZ + far)) {
                    return false;
                }
            }
        }
        return !planner.hasRiver(minX, minZ, maxX, maxZ);
    }

    /** The place whose ground reaches this rectangle, or null. */
    Lone at(int minX, int minZ, int maxX, int maxZ) {
        for (Grid grid : grids) {
            Lone lone = grid.at(minX, minZ, maxX, maxZ);
            if (lone != null) {
                return lone;
            }
        }
        return null;
    }

    private Lone nearestStop(int x, int z, Predicate<Place> kind, Predicate<Lone> wanted, int reach) {
        int cx = planner.cell(x), cz = planner.cell(z), side = planner.bounds(0)[1] + 1;
        Lone best = null;
        for (int ring = 0; ring <= reach / side; ring++) {
            // A road may lead two cells away from the one it begins in.
            if (best != null && Math.hypot(best.ground.x - x, best.ground.z - z) < (ring - 4) * side) {
                return best;
            }
            for (int dx = -ring; dx <= ring; dx++) {
                for (int dz = -ring; dz <= ring; dz += Math.abs(dx) == ring ? 1 : Math.max(1, 2 * ring)) {
                    for (Lone lone : planner.stops(cx + dx, cz + dz)) {
                        if (kind.test(lone.place) && (best == null || Math.hypot(lone.ground.x - x, lone.ground.z - z)
                                < Math.hypot(best.ground.x - x, best.ground.z - z)) && wanted.test(lone)) {
                            best = lone;
                        }
                    }
                }
            }
        }
        return best;
    }

    /** The nearest place of one of these kinds that passes the test, searched outwards by squares. Slow. */
    public Lone nearest(int x, int z, Predicate<Place> kind, Predicate<Lone> wanted, int reach) {
        Lone best = stops.stream().anyMatch(kind) ? nearestStop(x, z, kind, wanted, reach) : null;
        for (Grid grid : grids) {
            Lone other = grid.kinds.stream().anyMatch(kind) ? nearest(grid, x, z, kind, wanted, Math.max(reach / grid.side, 4)) : null;
            if (other != null && (best == null || distance(other, x, z) < distance(best, x, z))) {
                best = other;
            }
        }
        return best;
    }

    private static double distance(Lone lone, int x, int z) {
        return Math.hypot(lone.ground.x - x, lone.ground.z - z);
    }

    private static Lone nearest(Grid grid, int x, int z, Predicate<Place> kind, Predicate<Lone> wanted, int rings) {
        int sx = Math.floorDiv(x, grid.side), sz = Math.floorDiv(z, grid.side);
        Lone best = null;
        for (int ring = 0; ring <= rings; ring++) {
            // One more ring could still hold a nearer one, the next cannot.
            if (best != null && distance(best, x, z) < (ring - 1) * (double) grid.side) {
                return best;
            }
            for (int dx = -ring; dx <= ring; dx++) {
                for (int dz = -ring; dz <= ring; dz += Math.abs(dx) == ring ? 1 : Math.max(1, 2 * ring)) {
                    Square square = grid.square(sx + dx, sz + dz);
                    Lone lone = square.drawn.stream().anyMatch(kind) ? square.lone() : null;
                    if (lone != null && kind.test(lone.place) && (best == null || distance(lone, x, z) < distance(best, x, z)) && wanted.test(lone)) {
                        best = lone;
                    }
                }
            }
        }
        return best;
    }

    /** For measuring: how many of the squares of this size around a block find a site, square by square outwards until the time is up. */
    public String count(String size, int x, int z, int seconds) {
        long start = System.nanoTime(), end = start + seconds * 1_000_000_000L;
        for (Grid grid : grids) {
            if (!(grid.coast ? "beach" : grid.size.name()).equalsIgnoreCase(size)) {
                continue;
            }
            java.util.Map<String, Integer> kinds = new java.util.TreeMap<>();
            int found = 0, all = 0;
            for (int ring = 0; System.nanoTime() < end; ring++) {
                for (int dx = -ring; dx <= ring; dx++) {
                    for (int dz = -ring; dz <= ring && System.nanoTime() < end; dz += Math.abs(dx) == ring ? 1 : Math.max(1, 2 * ring)) {
                        Lone lone = grid.square(Math.floorDiv(x, grid.side) + dx, Math.floorDiv(z, grid.side) + dz).lone();
                        all++;
                        if (lone != null) {
                            found++;
                            kinds.merge(lone.place.name, 1, Integer::sum);
                        }
                    }
                }
            }
            return String.format(java.util.Locale.ROOT, "%d of %d %s squares of %d blocks have a site (%.0f %%), %.0f ms each: %s", found, all,
                    size, grid.side, 100.0 * found / all, (System.nanoTime() - start) / 1e6 / all, kinds);
        }
        return "no " + size + " squares in this world";
    }
}
