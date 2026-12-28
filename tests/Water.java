import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.tmoa.cities.core.*;

import java.lang.reflect.Field;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Compares the shipped cities with the same ones when all of them have their water, as before 1.3.0.
 * The quay is a block nobody else uses, and the painter marks every column of water, quay and bridge.
 *
 * Water &lt;data folder&gt; [seeds]
 */
public final class Water {
    private static final byte WATERSIDE = 6;
    private static final String QUAY = "minecraft:sponge";
    private static final int CELLS = 24, PAINTED = 6;
    private static int problems;

    private static void check(boolean fine, String what) {
        if (!fine && problems++ < 20) {
            System.out.println("PROBLEM " + what);
        }
    }

    public static void main(String[] args) throws Exception {
        Path data = Path.of(args[0]);
        Map<String, JsonObject> files = Data.files(data);
        files.forEach((name, file) -> {
            // Rivers outside of the cities have a check of their own, Rivers.java.
            if (file.has("water_width")) {
                file.addProperty("river_length", 0);
            }
            if (file.has("quay")) {
                file.add("quay", JsonParser.parseString("[\"" + QUAY + "\"]"));
            }
        });
        Library now = Data.library(data, files, Map.of());
        Map<String, JsonObject> old = new HashMap<>();
        files.forEach((name, file) -> {
            JsonObject copy = file.deepCopy();
            copy.remove("water_chance");
            old.put(name, copy);
        });
        Library before = Data.library(data, old, Map.of());
        now.problems.forEach(p -> check(false, p.toString()));
        Placed.ageing = now.ageing;

        Map<String, int[]> share = new TreeMap<>();
        int wetPainted = 0, dryPainted = 0, chunks = 0, roads = 0, kept = 0;
        long watery = 0;
        for (long seed = 1; seed <= (args.length > 1 ? Integer.parseInt(args[1]) : 40); seed++) {
            City.Land land = new City.Land(seed, null);
            Planner a = new Planner(seed, now, land), b = new Planner(seed, before, land), again = new Planner(seed, now, land);
            for (int cx = -CELLS; cx < CELLS; cx++) {
                for (int cz = -CELLS; cz < CELLS; cz++) {
                    Settlement s = a.settlement(cx, cz), t = b.settlement(cx, cz);
                    if (s == null || t == null) {
                        check(s == t, "a settlement is missing in cell " + cx + " " + cz);
                        continue;
                    }
                    String where = s.name() + " of seed " + seed + " at " + s.x + " " + s.z;
                    check(s.name().equals(t.name()) && s.x == t.x && s.y == t.y && s.z == t.z && s.development == t.development
                            && s.abandoned == t.abandoned && t.water == t.style.waterWidth > 0, "another plan for " + where);
                    if (s.style.waterWidth == 0) {
                        check(!s.water, "water from nowhere in " + where);
                        continue;
                    }
                    share.computeIfAbsent(s.style.name, k -> new int[2])[s.water ? 0 : 1]++;
                    if (s.style.waterChance == 1) {
                        check(s.water, "no water in " + where);
                        continue;
                    }
                    check(s.water == again.settlement(cx, cz).water, "another answer when asked again: " + where);
                    if ((s.water ? wetPainted : dryPainted) >= PAINTED) {
                        continue;
                    }
                    if (s.water) {
                        wetPainted++;
                    } else {
                        dryPainted++;
                        kept += oldLand(seed, now, land, a, new Planner(seed, before, land, Options.DEFAULT, spot -> 10200).settlement(cx, cz), cx, cz, where);
                        dry(s, where);
                    }
                    roads += roads(a, b, s, where);
                    int reach = s.tier.radius + 80 >> 4;
                    for (int x = (s.x >> 4) - reach; x <= (s.x >> 4) + reach; x += 2) {
                        for (int z = (s.z >> 4) - reach; z <= (s.z >> 4) + reach; z++) {
                            Painter p = paint(a, x, z);
                            chunks++;
                            if (s.water) {
                                same(p, paint(b, x, z), where);
                                watery += waterside(p);
                            } else {
                                check(waterside(p) == 0, "water, quay or bridge in the dry " + where + ", chunk " + x + " " + z);
                            }
                        }
                    }
                }
            }
        }
        share.forEach((style, n) -> System.out.printf("%-16s with water %5d, dry %5d: %.1f %% have water%n", style, n[0], n[1],
                100.0 * n[0] / (n[0] + n[1])));
        share.forEach((style, n) -> {
            double chance = now.styles.get(style).waterChance, all = n[0] + n[1];
            check(Math.abs(n[0] - chance * all) <= 4 * Math.sqrt(all * chance * (1 - chance)), "the share of " + style);
        });
        check(wetPainted == PAINTED && dryPainted == PAINTED && watery > 0,
                "too few cities of both kinds: " + wetPainted + ", " + dryPainted);
        System.out.printf("painted %d cities with water and %d dry ones, %d chunks; %d columns of water, quay and bridge; "
                + "%d roads equal; %d cities on old land kept their water%n",
                wetPainted, dryPainted, chunks, watery, roads, kept);
        System.out.println("problems: " + problems);
        System.exit(problems == 0 ? 0 : 1);
    }

    private static Object field(Object from, String name) throws Exception {
        Field f = from.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(from);
    }

    /** No gap: every block between the streets is one of the ordinary sizes. */
    private static void dry(Settlement s, String where) throws Exception {
        Object ax = field(s.layout(), "ax");
        check((int) field(ax, "waterBlock") == -1, "a water block in the dry " + where);
        for (Object o : (List<?>) field(ax, "blocks")) {
            int[] block = (int[]) o;
            check(block[2] == 0 && block[1] - block[0] < s.style.largestBlock(), "a gap in the dry " + where);
        }
        for (Object[] row : (Object[][]) field(s.layout(), "uses")) {
            check(Arrays.stream(row).noneMatch(use -> use.toString().equals("WATER")), "a lot of water in the dry " + where);
        }
    }

    private static int roads(Planner a, Planner b, Settlement s, String where) {
        Set<String> now = new TreeSet<>(), before = new TreeSet<>();
        int reach = s.tier.radius + 256;
        for (int x = s.x - reach; x < s.x + reach; x += 64) {
            for (int z = s.z - reach; z < s.z + reach; z += 64) {
                a.roads(x, z, x + 63, z + 63).forEach(r -> now.add(text(r)));
                b.roads(x, z, x + 63, z + 63).forEach(r -> before.add(text(r)));
            }
        }
        check(now.equals(before), "other roads at " + where);
        return now.size();
    }

    private static String text(Road r) {
        return Arrays.toString(r.xs) + Arrays.toString(r.zs) + Arrays.toString(r.ys) + r.width;
    }

    /** A dry city of which one chunk exists gets its water back, exactly as it was; one whose land is new stays dry. */
    private static int oldLand(long seed, Library now, City.Land land, Planner planner, Settlement before, int cx, int cz,
            String where) throws Exception {
        Settlement s = planner.settlement(cx, cz);
        Path folder = Files.createTempDirectory("old-land");
        try {
            int x = s.x + s.tier.radius >> 4, z = s.z >> 4;
            region(folder, x, z);
            Files.write(folder.resolve("r.0.x.mca"), new byte[9]);
            Files.write(folder.resolve("r.9000.9000.mca"), new byte[0]);
            Set<Long> begun = OldLand.begun(planner, folder, 10200);
            check(begun.equals(Set.of(s.spot())), "the begun city is not found: " + where + ", " + begun.size());
            Settlement again = new Planner(seed, now, land, Options.DEFAULT, spot -> begun.contains(spot) ? 10200 : Settlement.NEW)
                    .settlement(cx, cz);
            check(again.water && plan(again).equals(plan(before)), "a begun city changed: " + where);
            try (var files = Files.list(folder)) {
                for (Path file : files.toList()) {
                    Files.delete(file);
                }
            }
            check(OldLand.begun(planner, folder, 10200).isEmpty(), "begun without land: " + where);
            // The corner of a cell lies outside of every settlement that stands in its middle.
            int far = (s.x + s.tier.radius + 80 >> 4) + 2;
            region(folder, far, z);
            check(!OldLand.begun(planner, folder, 10200).contains(s.spot()), "begun by land beside it: " + where);
        } finally {
            try (var files = Files.walk(folder)) {
                for (Path file : files.sorted(Comparator.reverseOrder()).toList()) {
                    Files.delete(file);
                }
            }
        }
        return 1;
    }

    /** A region file in which only this chunk exists. */
    private static void region(Path folder, int x, int z) throws Exception {
        ByteBuffer head = ByteBuffer.allocate(8192);
        head.putInt((x & 31) + (z & 31) * 32 << 2, 2 << 8 | 1);
        Files.write(folder.resolve("r." + (x >> 5) + "." + (z >> 5) + ".mca"), head.array());
    }

    private static String plan(Settlement s) {
        StringBuilder text = new StringBuilder();
        for (Placed p : s.layout().buildings) {
            text.append(p.building.name).append(p.x).append(',').append(p.y).append(',').append(p.z).append(p.rot).append(p.floors)
                    .append(p.ruin).append(p.seed).append(p.hasBasement());
        }
        return text.toString();
    }

    private static int waterside(Painter p) throws Exception {
        int n = 0;
        for (byte flag : (byte[]) field(p, "flag")) {
            n += flag == WATERSIDE ? 1 : 0;
        }
        for (int y = p.low; n == 0 && y <= p.high; y++) {
            for (int z = p.z0; z < p.z0 + Painter.S; z++) {
                for (int x = p.x0; x < p.x0 + Painter.S; x++) {
                    Mat m = p.get(x, y, z);
                    n += m != null && m.id.equals(QUAY) ? 1 : 0;
                }
            }
        }
        return n;
    }

    private static void same(Painter p, Painter q, String where) {
        for (int y = Math.min(p.low, q.low); y <= Math.max(p.high, q.high); y++) {
            for (int z = p.z0; z < p.z0 + Painter.S; z++) {
                for (int x = p.x0; x < p.x0 + Painter.S; x++) {
                    if (!Objects.equals(p.get(x, y, z), q.get(x, y, z))) {
                        check(false, "another block at " + x + " " + y + " " + z + " in " + where);
                        return;
                    }
                }
            }
        }
        check(p.marks.equals(q.marks), "other containers in " + where);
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
}
