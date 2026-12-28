package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.SplittableRandom;

/** The street map of one settlement and everything that stands on it. Coordinates are relative to the centre. */
public final class Layout {
    enum Use { NONE, BUILT, PARK, PARKING, PLAZA, WATER }

    /** Streets and blocks along one direction. */
    static final class Axis {
        /** Block spans, in order. */
        final List<int[]> blocks = new ArrayList<>();
        /** For every coordinate: block number, or -1 - street number. Street i lies between block i - 1 and block i. */
        int[] slot;
        int[] offset;
        int[] streetWidth;
        boolean[] avenue;
        int radius, main;
        int waterBlock = -1;

        int slot(int v) {
            return slot[v + radius];
        }

        int offset(int v) {
            return offset[v + radius];
        }
    }

    /** Anything with a place: a building, a vehicle or a tree. */
    abstract static class Item {
        int x0, z0, x1, z1;

        abstract void paint(Painter painter);
    }

    final Settlement settlement;
    final Library.Style style;
    final Axis ax, az;
    final Use[][] uses;
    private final Map<Long, List<Item>> index = new HashMap<>();
    public final List<Placed> buildings = new ArrayList<>();
    /** Copies of every building so far, for those with a limit. */
    private final Map<Library.Building, Integer> used = new HashMap<>();
    private final Hills hills;
    private final Map<String, List<Library.Building>> pools = new HashMap<>();
    private final Library library;
    private final SplittableRandom random;

    Layout(Settlement s, Library library) {
        this.settlement = s;
        this.style = s.style;
        this.library = library;
        this.random = new SplittableRandom(s.seed);
        int radius = s.tier.radius + Settlement.LOT_REACH;
        ax = axis(style, random, radius, s.water);
        az = axis(style, random, radius, false);
        uses = new Use[ax.blocks.size()][az.blocks.size()];
        for (int i = 0; i < ax.blocks.size(); i++) {
            for (int j = 0; j < az.blocks.size(); j++) {
                uses[i][j] = use(ax.blocks.get(i), az.blocks.get(j), i);
            }
        }
        if (s.version >= SHARING) {
            makeRoom();
        }
        hills = new Hills(s, ax, az, uses);
        services();
        // Downtown first, so the few tall towers are not used up by the outskirts.
        List<int[]> order = new ArrayList<>();
        for (int i = 0; i < uses.length; i++) {
            for (int j = 0; j < uses[i].length; j++) {
                order.add(new int[] {i, j});
            }
        }
        order.sort(java.util.Comparator.comparingDouble(at -> -middle(ax.blocks.get(at[0]), az.blocks.get(at[1]))));
        for (int[] at : order) {
            reserved = services.get(Planner.key(at[0], at[1]));
            fill(uses[at[0]][at[1]], ax.blocks.get(at[0]), az.blocks.get(at[1]));
        }
        streets(ax, az, false);
        streets(az, ax, true);
    }

    /** First and last coordinate of every canal or strait from west to east, without planning the rest. */
    static List<int[]> water(Settlement s) {
        return axis(s.style, new SplittableRandom(s.seed), s.tier.radius + Settlement.LOT_REACH, s.water).blocks.stream()
                .filter(b -> b[2] == 1).toList();
    }

    private static Axis axis(Library.Style style, SplittableRandom random, int radius, boolean water) {
        Axis a = new Axis();
        a.radius = radius;
        List<int[]> streets = new ArrayList<>();
        int half = style.avenue / 2;
        List<int[]> east = new ArrayList<>(), eastStreets = new ArrayList<>(), west = new ArrayList<>(), westStreets = new ArrayList<>();
        int waterAt = -1;
        for (int side = 0; side < 2; side++) {
            int at = half + 1, count = 0;
            while (at <= radius) {
                boolean wet = water && side == 0 && (count == style.waterAfter || style.waterRepeats
                        && count % (style.waterAfter + 1) == style.waterAfter);
                int size = wet ? style.waterWidth : style.blocks[random.nextInt(style.blocks.length)];
                if (wet && waterAt < 0) {
                    waterAt = east.size();
                }
                (side == 0 ? east : west).add(new int[] {at, at + size - 1, wet ? 1 : 0});
                at += size;
                count++;
                boolean big = count % style.avenueEvery == 0;
                int width = big ? style.avenue : style.street;
                (side == 0 ? eastStreets : westStreets).add(new int[] {at, at + width - 1, big ? 1 : 0});
                at += width;
            }
        }
        for (int i = west.size() - 1; i >= 0; i--) {
            int[] b = west.get(i), s = westStreets.get(i);
            streets.add(new int[] {-s[1], -s[0], s[2]});
            a.blocks.add(new int[] {-b[1], -b[0], b[2]});
        }
        a.main = streets.size();
        streets.add(new int[] {-half, half, 1});
        for (int i = 0; i < east.size(); i++) {
            a.blocks.add(east.get(i));
            streets.add(eastStreets.get(i));
        }
        a.waterBlock = waterAt < 0 ? -1 : west.size() + waterAt;
        a.slot = new int[radius * 2 + 1];
        a.offset = new int[radius * 2 + 1];
        a.streetWidth = new int[streets.size()];
        a.avenue = new boolean[streets.size()];
        for (int i = 0; i < streets.size(); i++) {
            a.streetWidth[i] = streets.get(i)[1] - streets.get(i)[0] + 1;
            a.avenue[i] = streets.get(i)[2] == 1;
            mark(a, streets.get(i), -1 - i);
        }
        for (int i = 0; i < a.blocks.size(); i++) {
            mark(a, a.blocks.get(i), i);
        }
        return a;
    }

    private static void mark(Axis a, int[] span, int value) {
        for (int v = Math.max(span[0], -a.radius); v <= Math.min(span[1], a.radius); v++) {
            a.slot[v + a.radius] = value;
            a.offset[v + a.radius] = v - span[0];
        }
    }

    private Use use(int[] bx, int[] bz, int i) {
        float cx = (bx[0] + bx[1]) / 2F, cz = (bz[0] + bz[1]) / 2F;
        if (bx[2] == 1) {
            return Use.WATER;
        }
        if (Math.hypot(cx, cz) > settlement.outline(cx, cz)) {
            return Use.NONE;
        }
        float roll = random.nextFloat();
        if ((roll -= style.empty) < 0) {
            return Use.NONE;
        }
        if ((roll -= style.parks) < 0) {
            return Use.PARK;
        }
        if ((roll -= style.parking) < 0) {
            return Use.PARKING;
        }
        return (roll - style.plazas) < 0 ? Use.PLAZA : Use.BUILT;
    }

    boolean built(int i, int j) {
        return i >= 0 && j >= 0 && i < uses.length && j < uses[0].length && uses[i][j] != Use.NONE && uses[i][j] != Use.WATER;
    }

    /** 1 in the centre of the nearest core, 0 at the edge. */
    float heat(float x, float z) {
        float best = 9;
        for (int[] core : style.cores) {
            best = Math.min(best, (float) Math.hypot(x - core[0], z - core[1]) / settlement.tier.radius);
        }
        return Rand.clamp(1 - best, 0, 1);
    }

    private float middle(int[] bx, int[] bz) {
        return heat((bx[0] + bx[1]) / 2F, (bz[0] + bz[1]) / 2F);
    }

    static String zone(float heat) {
        return heat > 0.62F ? "core" : heat > 0.33F ? "mid" : "edge";
    }

    /** Names everything that decides which buildings are to choose from. */
    private String key(String kind, String name) {
        return kind + "/" + settlement.version + "/" + settlement.tier.name + "/" + style.name + "/" + name;
    }

    private List<Library.Building> pool(String zone) {
        return pools.computeIfAbsent(zone, z -> library.pool(key("zone", z),
                b -> b.weight > 0 && b.existed(settlement.version) && b.fits(settlement.tier.name, style, z)).stream()
                .filter(b -> b.development <= settlement.development).toList());
    }

    /** Used by {@link #pick} only, over and over. */
    private final List<Library.Building> options = new ArrayList<>();

    private Library.Building pick(String zone, int width, int depth, int minDepth, Library.Building previous) {
        List<Library.Building> options = this.options;
        options.clear();
        int total = 0;
        for (Library.Building b : pool(zone)) {
            if (b.w > width || b.d > depth || b.d < minDepth || b.max > 0 && used.getOrDefault(b, 0) >= b.max) {
                continue;
            }
            options.add(b);
            total += b == previous ? 1 + b.weight / 5 : b.weight * 2;
        }
        if (options.isEmpty()) {
            return null;
        }
        int roll = random.nextInt(total);
        for (Library.Building b : options) {
            if ((roll -= b == previous ? 1 + b.weight / 5 : b.weight * 2) < 0) {
                return b;
            }
        }
        return options.get(0);
    }

    private final Map<Long, List<Library.Building>> services = new HashMap<>();
    private List<Library.Building> reserved;

    /** Since this version small public services may share a block on purpose. */
    private static final int SHARING = 10400;

    /** Turns parks, car parks and empty blocks of a small place into building land until its public services have room. */
    private void makeRoom() {
        long wanted = settlement.tier.services.stream().filter(s -> s.existed(settlement.version)).count();
        // Two small services share a block; one more for a large one.
        long missing = wanted == 0 ? 0 : (wanted + 1) / 2 + 1;
        for (Use[] row : uses) {
            missing -= java.util.Arrays.stream(row).filter(use -> use == Use.BUILT).count();
        }
        for (int i = 0; i < uses.length; i++) {
            for (int j = 0; j < uses[i].length && missing > 0; j++) {
                int[] bx = ax.blocks.get(i), bz = az.blocks.get(j);
                float cx = (bx[0] + bx[1]) / 2F, cz = (bz[0] + bz[1]) / 2F;
                if (uses[i][j] != Use.BUILT && uses[i][j] != Use.WATER && Math.hypot(cx, cz) <= settlement.outline(cx, cz)) {
                    uses[i][j] = Use.BUILT;
                    missing--;
                }
            }
        }
    }

    /** Schools, police, pharmacies and the like get their block before ordinary buildings are chosen. */
    private void services() {
        List<int[]> free = new ArrayList<>();
        for (int i = 0; i < uses.length; i++) {
            for (int j = 0; j < uses[i].length; j++) {
                if (uses[i][j] == Use.BUILT) {
                    free.add(new int[] {i, j});
                }
            }
        }
        boolean sharing = settlement.version >= SHARING;
        int left = settlement.tier.services.size();
        for (Library.Service service : settlement.tier.services) {
            if (!service.existed(settlement.version)) {
                continue;
            }
            String role = service.role();
            List<Library.Building> options = library.pool(key("role", role),
                    b -> b.role.equals(role) && b.existed(settlement.version) && b.inTier(settlement.tier.name, style) && b.goes(style));
            left--;
            // Where blocks are few, two small services share one, so that the large ones find room as well.
            boolean tight = sharing && free.size() - services.size() <= left + 2;
            for (int attempt = 0; attempt < (sharing ? 200 : 40) && !options.isEmpty() && !free.isEmpty(); attempt++) {
                Library.Building b = options.get(random.nextInt(options.size()));
                int[] at = free.get(random.nextInt(free.size())), bx = ax.blocks.get(at[0]), bz = az.blocks.get(at[1]);
                int w = bx[1] - bx[0] + 1, d = bz[1] - bz[0] + 1, half = Math.min(w, d) / 2;
                String zone = zone(heat((bx[0] + bx[1]) / 2F, (bz[0] + bz[1]) / 2F));
                boolean whole = b.d > half - style.setback;
                long key = Planner.key(at[0], at[1]);
                if (attempt < 25 && !Library.allows(b.zones, zone) || Math.max(b.w, b.d) > Math.max(w, d)
                        || Math.min(b.w, b.d) > Math.min(w, d)
                        || whole && services.containsKey(key) || !whole && b.w > Math.max(w, d)) {
                    continue;
                }
                if (tight && !whole && attempt < 100 && !services.containsKey(key)) {
                    continue;
                }
                services.computeIfAbsent(key, k -> new ArrayList<>()).add(b);
                used.merge(b, 1, Integer::sum);
                if (whole || services.get(key).size() > 1) {
                    free.remove(at);
                }
                break;
            }
        }
    }

    private void fill(Use use, int[] bx, int[] bz) {
        int w = bx[1] - bx[0] + 1, d = bz[1] - bz[0] + 1;
        float heat = heat((bx[0] + bx[1]) / 2F, (bz[0] + bz[1]) / 2F);
        String zone = zone(heat);
        switch (use) {
            case BUILT -> {
                int half = Math.min(w, d) / 2;
                if (reserved != null && reserved.get(0).d > half - style.setback) {
                    Library.Building b = reserved.get(0);
                    boolean turned = b.w > w || b.d > d;
                    int bw = turned ? b.d : b.w, bd = turned ? b.w : b.d;
                    put(b, bx[0] + (w - bw) / 2, bz[0] + (d - bd) / 2, (turned ? 1 : 0) + (random.nextBoolean() ? 2 : 0), heat);
                    return;
                }
                if (reserved == null && random.nextFloat() < style.landmarks) {
                    boolean turned = random.nextBoolean();
                    Library.Building big = pick(zone, turned ? d : w, turned ? w : d, half + 1, null);
                    if (big != null) {
                        int rot = (turned ? 1 : 0) + (random.nextBoolean() ? 2 : 0);
                        int bw = turned ? big.d : big.w, bd = turned ? big.w : big.d;
                        put(big, bx[0] + (w - bw) / 2, bz[0] + (d - bd) / 2, rot, heat);
                        return;
                    }
                }
                // Two rows back to back, facing the longer streets.
                if (w >= d) {
                    row(zone, heat, bx[0], w, bz[0], d, true);
                } else {
                    row(zone, heat, bz[0], d, bx[0], w, false);
                }
            }
            case PARK -> {
                props("park", bx, bz, 26, 0.5F);
                trees(bx, bz, 7, 0.75F);
            }
            case PARKING -> {
                for (int x = bx[0] + 2; x + 3 <= bx[1]; x += 5) {
                    for (int z = bz[0] + 3; z + 6 <= bz[1]; z += 11) {
                        if (random.nextFloat() < 0.35F * settlement.options.cars()) {
                            prop("car", x, z, random.nextBoolean() ? 1 : 3);
                        }
                    }
                }
            }
            case PLAZA -> {
                props("park", bx, bz, 20, 0.6F);
                trees(bx, bz, 13, 0.5F);
            }
            default -> {
            }
        }
    }

    private void row(String zone, float heat, int from, int length, int across, int depth, boolean alongX) {
        boolean single = depth < 26;
        for (int side = 0; side < (single ? 1 : 2); side++) {
            Library.Building previous = null;
            int at = from + (style.gap > 0 ? random.nextInt(style.gap + 1) : 0), end = from + length;
            int room = (single ? depth : depth / 2) - style.setback;
            while (at < end) {
                Library.Building b = reserved != null && side < reserved.size() && previous == null ? reserved.get(side)
                        : pick(zone, end - at, room, 0, previous);
                if (b == null) {
                    break;
                }
                int inset = style.setback == 0 ? 0 : random.nextInt(style.setback + 1);
                int x, z, rot;
                if (alongX) {
                    x = at;
                    z = side == 0 ? across + inset : across + depth - b.d - inset;
                    rot = side == 0 ? 0 : 2;
                } else {
                    z = at;
                    x = side == 0 ? across + inset : across + depth - b.d - inset;
                    rot = side == 0 ? 3 : 1;
                }
                put(b, x, z, rot, heat);
                previous = b;
                at += b.w + (style.gap == 0 ? 0 : 1 + random.nextInt(style.gap));
            }
        }
        if (!single && random.nextFloat() < style.trees) {
            int mid = across + depth / 2;
            for (int v = from + 4; v < from + length - 4; v += 9 + random.nextInt(8)) {
                tree(alongX ? v : mid, alongX ? mid : v);
            }
        }
    }

    private void put(Library.Building b, int x, int z, int rot, float heat) {
        if (reserved == null || !reserved.contains(b)) {
            used.merge(b, 1, Integer::sum);
        }
        float grow = Rand.clamp(((float) Math.pow(heat, 1.25) + (random.nextFloat() - 0.5F) * 0.55F) * (0.45F
                + 0.65F * settlement.development), 0, 1);
        int base = hills.height(x + 1, z + 1);
        int floors = b.minFloors + Math.round((b.maxFloors - b.minFloors) * grow);
        if (b.floorHeight > 0) {
            floors = Math.min(floors, (314 - base - b.baseHeight + b.sink - b.roofHeight) / b.floorHeight);
        }
        Placed placed = new Placed(settlement, b, settlement.x + x, base, settlement.z + z, rot,
                Math.max(b.floors.isEmpty() ? 0 : 1, floors), random.nextLong());
        buildings.add(placed);
        add(placed);
    }

    private void prop(String category, int x, int z, int rot) {
        List<Library.Building> options = library.pool(key("prop", category),
                b -> b.tiers.contains("prop") && b.existed(settlement.version) && b.category.equals(category) && b.goes(style));
        int total = 0;
        for (Library.Building b : options) {
            total += b.weight;
        }
        if (total > 0) {
            int roll = random.nextInt(total);
            for (Library.Building b : options) {
                if ((roll -= b.weight) < 0) {
                    int w = (rot & 1) == 0 ? b.w : b.d, d = (rot & 1) == 0 ? b.d : b.w;
                    long luck = random.nextLong();
                    if (category.equals("park")) {
                        hills.flatten(x, z, x + w - 1, z + d - 1);
                    }
                    // Nothing is parked on a slope.
                    if (hills.level(x, z, w, d)) {
                        add(new Placed(settlement, b, settlement.x + x, hills.height(x, z), settlement.z + z, rot, 0, luck));
                    }
                    return;
                }
            }
        }
    }

    private void props(String category, int[] bx, int[] bz, int step, float chance) {
        for (int x = bx[0] + 5; x + 13 <= bx[1]; x += step) {
            for (int z = bz[0] + 5; z + 13 <= bz[1]; z += step) {
                if (random.nextFloat() < chance) {
                    prop(category, x, z, random.nextInt(4));
                }
            }
        }
    }

    private void trees(int[] bx, int[] bz, int step, float chance) {
        for (int x = bx[0] + 3; x <= bx[1] - 3; x += step) {
            for (int z = bz[0] + 3; z <= bz[1] - 3; z += step) {
                if (random.nextFloat() < chance) {
                    tree(x + random.nextInt(4) - 1, z + random.nextInt(4) - 1);
                }
            }
        }
    }

    private void tree(int x, int z) {
        add(new Tree(settlement.x + x, hills.height(x, z), settlement.z + z, random.nextLong()));
    }

    /** Vehicles, street trees and clutter along every used stretch of street. */
    private void streets(Axis across, Axis along, boolean turned) {
        float clutter = settlement.options.clutter();
        float lamps = style.lamps * 0.5F * clutter, trees = style.trees * 0.45F * clutter;
        // Written this way because 1 - 0.06F is not exactly 0.94F, and old seeds must keep their streets.
        float other = clutter == 1 ? 0.94F : 1 - 0.06F * clutter;
        for (int s = 0; s < across.streetWidth.length; s++) {
            int width = across.streetWidth[s], start = 0;
            for (int v = -across.radius; v <= across.radius; v++) {
                if (across.slot(v) == -1 - s) {
                    start = v - across.offset(v);
                    break;
                }
            }
            for (int j = 0; j < along.blocks.size(); j++) {
                boolean used = turned ? built(j, s - 1) || built(j, s) : built(s - 1, j) || built(s, j);
                if (!used || turned && along.blocks.get(j)[2] == 1) {
                    continue;
                }
                int[] block = along.blocks.get(j);
                int walk = style.sidewalk, lane = width - 2 * walk;
                for (int v = block[0] + 1; v + 7 <= block[1]; v += 9) {
                    if (random.nextFloat() < style.cars * settlement.options.cars() && lane >= 3) {
                        boolean big = lane >= 9 && random.nextFloat() < 0.14F && v + 13 <= block[1];
                        boolean near = random.nextBoolean();
                        int o = start + (near ? walk : width - walk - (big ? 4 : 3));
                        int rot = (turned ? 0 : 1) + (near ? 0 : 2);
                        prop(big ? "truck" : "car", turned ? v : o, turned ? o : v, rot);
                        if (big) {
                            v += 6;
                        }
                    }
                }
                if (walk < 2) {
                    continue;
                }
                for (int v = block[0] + 4; v < block[1] - 4; v += 11) {
                    for (int side = 0; side < 2; side++) {
                        int o = start + (side == 0 ? walk - 1 : width - walk);
                        float roll = random.nextFloat();
                        if (roll < lamps) {
                            add(new Lamp(settlement.style, settlement.x + (turned ? v : o), hills.height(turned ? v : o, turned ? o : v),
                                    settlement.z + (turned ? o : v),
                                    (turned ? 0 : 1) + (side == 0 ? 2 : 0), random.nextLong()));
                        } else if (roll < lamps + trees) {
                            tree(turned ? v : o, turned ? o : v);
                        } else if (roll > other && walk >= 3) {
                            int c = side == 0 ? start : start + width - walk;
                            prop("street", turned ? v : c, turned ? c : v, (turned ? 0 : 3) + (side == 0 ? 2 : 0));
                        }
                    }
                }
            }
        }
    }

    private void add(Item item) {
        for (int cx = item.x0 >> 4; cx <= item.x1 >> 4; cx++) {
            for (int cz = item.z0 >> 4; cz <= item.z1 >> 4; cz++) {
                index.computeIfAbsent(Planner.key(cx, cz), k -> new ArrayList<>()).add(item);
            }
        }
    }

    /** Height of the ground at this place above the settlement's own height, in steps of half a block. */
    float rise(int lx, int lz) {
        return hills.rise(lx, lz);
    }

    List<Item> items(int cx, int cz) {
        return index.getOrDefault(Planner.key(cx, cz), List.of());
    }
}
