import dev.tmoa.cities.core.*;

import java.nio.file.Path;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Compares the same settlements with and without basements, block by block.
 *
 * Above the street only the opening over the stairs and containers that moved down may differ. Below it, a basement stays
 * inside the lot of its building and meets no other building, no street and no water.
 *
 * Basements &lt;data folder&gt; [seeds], or "rooms" to count only what stands in the rooms of single buildings
 */
public final class Basements {
    private static int problems, followed;
    /** By kind of loot: containers without and with basements. */
    private static final Map<String, int[]> LOOT = new TreeMap<>();

    private static void problem(String text) {
        if (problems++ < 20) {
            System.out.println("PROBLEM " + text);
        }
    }

    private static boolean box(Mat m) {
        return m != null && (m.kind == Mat.Kind.CONTAINER || m.storage);
    }

    public static void main(String[] args) throws Exception {
        Library library = Data.library(Path.of(args[0]));
        library.problems.forEach(p -> problem(p.toString()));
        Placed.ageing = library.ageing;
        rooms(library, 300);
        if (args.length > 1 && args[1].equals("rooms")) {
            System.exit(problems == 0 ? 0 : 1);
        }
        Options d = Options.DEFAULT, off = new Options(d.spacing(), d.spawnDistance(), d.roads(), d.hills(), d.ruin(), d.overgrowth(),
                d.cars(), d.clutter(), 0, d.alone(), d.largePlaces(), d.airports(), d.shares(), d.disabled());
        Map<String, int[]> byTier = new TreeMap<>();
        Map<String, double[]> stock = new TreeMap<>();
        LOOT.clear();
        Set<String> styles = new TreeSet<>(), used = new TreeSet<>();
        long[] time = new long[2];
        int chunks = 0;
        for (long seed = 1; seed <= (args.length > 1 ? Integer.parseInt(args[1]) : 12); seed++) {
            City.Land land = new City.Land(seed, null);
            Planner with = new Planner(seed, library, land), without = new Planner(seed, library, land, off);
            for (String style : library.styles.keySet()) {
                // Where only some have water, one with and one without it are looked at.
                boolean some = library.styles.get(style).waterChance < 1, wet = seed % 2 == 1;
                java.util.function.Predicate<Settlement> wanted = x -> x.style.name.equals(style) && (!some || x.water == wet);
                int rank = library.tier(library.styles.get(style).tiers.iterator().next()).rank;
                Settlement s = styles.contains(style + seed % 2) ? null
                        : with.nearest(0, 0, some ? 24 : 9, t -> t != null && t.rank >= rank, wanted);
                if (s == null) {
                    continue;
                }
                styles.add(style + seed % 2);
                Settlement plain = without.nearest(0, 0, some ? 24 : 9, t -> t != null && t.rank >= rank, wanted);
                List<Placed> below = new ArrayList<>();
                List<Placed> a = s.layout().buildings, b = plain.layout().buildings;
                if (a.size() != b.size()) {
                    problem("other layout in " + s.name());
                }
                int[] n = byTier.computeIfAbsent(s.tier.rank + " " + s.tier.name, k -> new int[3]);
                for (Placed p : a) {
                    if (!p.building.tiers.contains("prop")) {
                        n[0]++;
                        n[1] += p.building.basement != null ? 1 : 0;
                        n[2] += p.hasBasement() ? 1 : 0;
                    }
                    if (p.hasBasement()) {
                        below.add(p);
                        used.add(p.building.name);
                    }
                }
                double[] sum = stock.computeIfAbsent(s.tier.rank + " " + s.tier.name, k -> new double[5]);
                int reach = (s.tier.radius + 80 >> 4), step = s.tier.rank > 3 ? 3 : 1;
                for (int cx = (s.x >> 4) - reach; cx <= (s.x >> 4) + reach; cx += step) {
                    for (int cz = (s.z >> 4) - reach; cz <= (s.z >> 4) + reach; cz += step) {
                        long t0 = System.nanoTime();
                        Painter q = paint(without, cx, cz), p;
                        long t1 = System.nanoTime();
                        p = paint(with, cx, cz);
                        time[0] += t1 - t0;
                        time[1] += System.nanoTime() - t1;
                        chunks++;
                        compare(s, p, q, below, sum);
                    }
                }
            }
        }
        System.out.println("size: buildings, with a design for a basement, with a basement");
        byTier.forEach((k, v) -> System.out.printf("  %-9s %5d %5d %5d = %.0f %%%n", k, v[0], v[1], v[2], 100.0 * v[2] / v[0]));
        System.out.println("containers without basements, with them, below the street | spawners without, with");
        stock.forEach((k, v) -> System.out.printf("  %-9s %6.1f %6.1f (%+.1f %%) %6.1f | %.0f %.0f%n", k, v[0], v[1],
                100 * (v[1] / v[0] - 1), v[2], v[3], v[4]));
        System.out.println("the same by what they hold");
        LOOT.forEach((k, v) -> {
            System.out.printf("  %-12s %6d %6d (%+.1f %%)%n", k, v[0], v[1], 100.0 * v[1] / v[0] - 100);
            // Chance decides about every single one, so a few more or fewer are fine.
            // Vaults and weapon rooms lie below; what they hold is taken from the bank or station above them.
            if (!k.equals("vault") && !k.equals("weapon_room") && Math.abs(v[1] - v[0]) > 0.03 * v[0] + 3 * Math.sqrt(v[0])) {
                problem("basements change how much " + k + " there is");
            }
        });
        System.out.printf("%d chunks, %.3f ms each without basements, %.3f ms with them%n", chunks, time[0] / 1e6 / chunks,
                time[1] / 1e6 / chunks);
        System.out.println(used.size() + " different basements seen, " + followed
                + " plants and stones fell differently beside an opening or a moved container, problems: " + problems);
        System.exit(problems == 0 ? 0 : 1);
    }

    /** Draws every building that has a basement many times and counts the containers below, by their kind. */
    private static void rooms(Library library, int draws) {
        System.out.println("containers below, by building and kind: in the design, standing before the loot share, filled, left empty");
        for (Library.Building b : new TreeMap<>(library.designs).values()) {
            Map<String, double[]> kinds = new TreeMap<>();
            Set<String> special = new TreeSet<>();
            for (int i = 0; b.basement != null && i < b.basement.w * b.basement.h * b.basement.d; i++) {
                Mat m = b.basement.get(i % b.basement.w, i / b.basement.w / b.basement.d, i / b.basement.w % b.basement.d);
                if (m != null && m.kind == Mat.Kind.CONTAINER) {
                    String name = b.basement.data.get(i) instanceof String k ? k : null;
                    kinds.computeIfAbsent(name == null ? b.loot : name, k -> new double[4])[0]++;
                    if (name != null) {
                        special.add(name);
                    }
                }
            }
            if (kinds.isEmpty()) {
                continue;
            }
            Library.Tier tier = library.places.values().stream().filter(p -> p.has(b.name)).map(p -> p.tier).findFirst()
                    .orElseGet(() -> library.tiers.stream().filter(t -> b.tiers.contains(t.name)).findFirst().orElse(library.tiers.get(0)));
            int finished = 0;
            for (long seed = 1; seed <= draws; seed++) {
                Settlement s = Settlement.sample(library, Options.DEFAULT, tier, Place.STYLE, "temperate", 8, 70, 8, seed * 7919);
                Placed item = Placed.sample(s, b, 0, 0, true);
                if (!item.hasBasement()) {
                    continue;
                }
                finished++;
                for (int cx = 0; cx <= item.w - 1 >> 4; cx++) {
                    for (int cz = 0; cz <= item.d - 1 >> 4; cz++) {
                        Painter p = new Painter(-64, 384);
                        p.reset(cx, cz);
                        Arrays.fill(p.ground, s.y);
                        Arrays.fill(p.top, s.y);
                        p.paintSample(library, Options.DEFAULT, s, item, 8);
                        for (Painter.Mark m : p.marks) {
                            Mat block = p.get(m.x(), m.y(), m.z());
                            if (m.x() >> 4 == cx && m.z() >> 4 == cz && m.y() < item.y && block != null && block.kind == Mat.Kind.CONTAINER) {
                                double[] n = kinds.get(m.category());
                                float luck = Rand.unit(m.luck());
                                n[1]++;
                                n[2] += luck < tier.loot ? 1 : 0;
                                n[3] += luck >= tier.loot && luck <= tier.loot + tier.emptyContainers ? 1 : 0;
                            }
                        }
                    }
                }
            }
            for (var e : kinds.entrySet()) {
                double[] n = e.getValue();
                double all = n[0] * finished;
                System.out.printf("  %-24s %-12s %2.0f  %3.0f %%  %3.0f %%  %3.0f %%%s%n", b.name, e.getKey(), n[0], 100 * n[1] / all, 100 * n[2] / all, 100 * n[3] / all,
                        special.contains(e.getKey()) ? "  own" : "");
                if (special.contains(e.getKey()) && !e.getKey().equals(b.loot) && n[1] < all) {
                    problem("the " + e.getKey() + " below " + b.name + " has lost its container " + (all - n[1]) + " times in " + all);
                }
            }
        }
    }

    private static Painter paint(Planner planner, int cx, int cz) {
        Painter p = new Painter(-64, 384);
        p.reset(cx, cz);
        Mat grass = Mat.of("minecraft:grass_block[snowy=false]");
        for (int iz = 0; iz < Painter.S; iz++) {
            for (int ix = 0; ix < Painter.S; ix++) {
                int c = iz * Painter.S + ix, y = planner.terrain.ground(p.x0 + ix, p.z0 + iz);
                p.ground[c] = y;
                p.top[c] = Math.max(y, 62);
                p.skin[c] = y < 62 ? null : grass;
            }
        }
        if (p.wanted(planner)) {
            p.paint(planner);
        }
        return p;
    }

    private static void compare(Settlement s, Painter with, Painter without, List<Placed> below, double[] sum) {
        for (Painter p : List.of(without, with)) {
            int at = p == with ? 1 : 0;
            for (Painter.Mark m : p.marks) {
                Mat block = p.get(m.x(), m.y(), m.z());
                double worth = block == null ? 0 : block.kind == Mat.Kind.CONTAINER ? 1 : block.storage ? 0.4 : 0;
                sum[at] += worth;
                if (worth > 0) {
                    LOOT.computeIfAbsent(block.kind == Mat.Kind.CONTAINER ? m.category() : "cupboards", k -> new int[2])[at]++;
                }
                sum[2] += at == 1 && inside(below, m.x(), m.y(), m.z(), true) != null ? worth : 0;
                sum[3 + at] += block != null && block.kind == Mat.Kind.SPAWNER ? 1 : 0;
            }
        }
        for (int z = with.z0; z < with.z0 + Painter.S; z++) {
            for (int x = with.x0; x < with.x0 + Painter.S; x++) {
                for (int y = with.minY; y < 320; y++) {
                    Mat a = with.get(x, y, z), b = without.get(x, y, z);
                    if (Objects.equals(a, b)) {
                        continue;
                    }
                    String where = " at " + x + " " + y + " " + z + " in " + s.name() + ": " + key(b) + " became " + key(a);
                    Placed owner = inside(below, x, y, z, false);
                    if (owner == null) {
                        problem("change away from every basement" + where);
                    } else if (y > owner.y) {
                        // Containers that went down, and carpets over the opening.
                        if (!(a != null && a.isAir() && b != null
                                && (box(b) || b.kind == Mat.Kind.FLOOR_BOUND || b.kind == Mat.Kind.PLANT || hangs(b)))) {
                            if (follows(with, without, x, y, z, owner.y)) {
                                followed++;
                                continue;
                            }
                            problem("change above the street, " + owner.building.name + where);
                        }
                    } else if (y < owner.y && b != null && !natural(b)) {
                        problem("meets something below the street, " + owner.building.name + where);
                    }
                }
            }
        }
    }

    /** Ivy, snow and rubble settle on what is there, so they differ next to a container that is gone or an opening. */
    private static boolean follows(Painter with, Painter without, int x, int y, int z, int street) {
        for (int i = -3; i <= 3; i++) {
            for (int j = -8; j <= 3; j++) {
                for (int k = -3; k <= 3; k++) {
                    int a = x + i, b = y + j, c = z + k;
                    if (a < with.x0 || c < with.z0 || a >= with.x0 + Painter.S || c >= with.z0 + Painter.S) {
                        continue;
                    }
                    Mat now = with.get(a, b, c), then = without.get(a, b, c);
                    if (!Objects.equals(now, then) && (b == street || box(then))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** Things that go with the block that held them. */
    private static boolean hangs(Mat m) {
        return m.id.endsWith("button") || m.id.endsWith("candle") || m.id.contains("vine") || m.id.endsWith("_sign");
    }

    private static final Set<String> SOIL = new TreeSet<>();

    private static boolean natural(Mat m) {
        boolean soil = m.isAir() || List.of("dirt", "stone", "sand", "sandstone", "gravel", "grass_block", "coarse_dirt", "red_sand",
                "red_sandstone", "terracotta", "mud", "clay", "deepslate").contains(m.id.substring(m.id.indexOf(':') + 1));
        if (!soil) {
            SOIL.add(m.id);
        }
        return soil;
    }

    private static String key(Mat m) {
        return m == null ? "nothing" : m.key;
    }

    private static Placed inside(List<Placed> below, int x, int y, int z, boolean under) {
        for (Placed p : below) {
            if (x >= p.x && x < p.x + p.w && z >= p.z && z < p.z + p.d && y > p.y - p.building.basement.h && (!under || y < p.y)) {
                return p;
            }
        }
        return null;
    }
}
