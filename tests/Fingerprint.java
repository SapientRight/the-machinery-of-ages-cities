import dev.tmoa.cities.core.*;

import java.nio.file.Path;
import java.util.*;
import java.util.stream.IntStream;

/**
 * Prints one checksum for everything the generator decides: settlements, roads, buildings and every block.
 * Two versions of the mod that print the same text make the same world.
 * Basements are left out, because they were added later on purpose; Basements.java looks after them, and Lonely.java after the lone places.
 *
 * Fingerprint &lt;data folder&gt; &lt;first seed&gt; &lt;seeds&gt; [version] [folder of old looks]
 */
public final class Fingerprint {
    private static final int CELLS = 12, MOST_CHUNKS = 900;
    private static final ThreadLocal<Painter> PAINTERS = ThreadLocal.withInitial(() -> new Painter(-64, 384));

    public static void main(String[] args) throws Exception {
        // With a version every settlement is planned as if it had been begun with it.
        int version = args.length > 3 ? Json.version(args[3]) : Settlement.NEW;
        Map<String, com.google.gson.JsonObject> files = Data.files(Path.of(args[0]));
        // Cafes and restaurants got chests of their own kind with 1.4.0.
        if (version < 10400) {
            files.values().stream().filter(f -> f.has("loot") && f.get("loot").getAsString().equals("cafe")).forEach(f -> f.remove("loot"));
        }
        Map<String, Template> before = new HashMap<>();
        if (version < 10400) {
            // Buildings whose blocks changed with 1.4.0, as they looked before. All others must still be the same.
            Path looks = Path.of(args[4]);
            try (var found = java.nio.file.Files.walk(looks)) {
                found.filter(p -> p.toString().endsWith(".nbt")).forEach(p -> before.put("tmoa_cities:"
                        + looks.relativize(p).toString().replace('\\', '/').replace(".nbt", ""), Data.template(p)));
            }
        }
        Library library = Data.library(Path.of(args[0]), files, before);
        System.out.println("problems " + library.problems.size() + ", buildings " + library.buildings.size() + ", styles "
                + library.styles.size());
        Placed.ageing = library.ageing;
        long first = Long.parseLong(args[1]), painting = 0, planning = 0;
        int chunks = 0;
        Map<String, Integer> seen = new TreeMap<>();
        for (long seed = first; seed < first + Integer.parseInt(args[2]); seed++) {
            City.Land land = new City.Land(seed, null);
            Planner planner = planner(seed, library, land, version);
            long start = System.nanoTime();
            plan(seed, planner);
            planning += System.nanoTime() - start;
            for (String style : library.styles.keySet()) {
                if (seen.getOrDefault(style, 0) >= 3) {
                    continue;
                }
                Settlement s = planner.nearest(0, 0, library.styles.get(style).tiers.iterator().next(), style, 9);
                if (s == null) {
                    continue;
                }
                seen.merge(style, 1, Integer::sum);
                int reach = s.tier.radius + 80 >> 4, side = reach * 2 + 1, step = Math.max(1, side * side / MOST_CHUNKS);
                start = System.nanoTime();
                System.out.printf("seed %d %s at %d %d: blocks %016x%n", seed, s.name(), s.x, s.z,
                        paint(planner, IntStream.range(0, side * side).filter(i -> i % step == 0)
                                .mapToObj(i -> new int[] {(s.x >> 4) - reach + i % side, (s.z >> 4) - reach + i / side}).toList()));
                painting += System.nanoTime() - start;
                chunks += side * side / step;
            }
            Set<Long> onRoads = new TreeSet<>();
            for (Road road : around(planner, 1536)) {
                for (int i = 0; i < road.points(); i += 3) {
                    onRoads.add((long) ((int) road.xs[i] >> 4) << 32 | ((int) road.zs[i] >> 4) & 0xFFFFFFFFL);
                }
            }
            System.out.printf("seed %d road chunks %d: blocks %016x%n", seed, onRoads.size(),
                    paint(planner, onRoads.stream().map(k -> new int[] {(int) (k >> 32), (int) (long) k}).toList()));
        }
        System.out.println("styles seen " + seen + ", blocks compared " + BLOCKS.sum());
        System.err.printf("planning %d ms, painting %d chunks %.2f ms each%n", planning / 1000000, chunks, painting / 1e6 / chunks);
    }

    /** The options record grew over the versions: basements and lone places are set to none. */
    private static Planner planner(long seed, Library library, City.Land land, int version) throws Exception {
        var parts = Options.class.getRecordComponents();
        Object[] values = new Object[parts.length];
        for (int i = 0; i < parts.length; i++) {
            values[i] = Set.of("basements", "alone").contains(parts[i].getName()) ? (Object) 0F : parts[i].getAccessor().invoke(Options.DEFAULT);
        }
        Class<?>[] types = Arrays.stream(parts).map(java.lang.reflect.RecordComponent::getType).toArray(Class<?>[]::new);
        return new Planner(seed, library, land, Options.class.getDeclaredConstructor(types).newInstance(values), spot -> version);
    }

    /** Every settlement and road of the region, and what stands in the settlements next to the centre. */
    private static void plan(long seed, Planner planner) {
        long places = 0, buildings = 0, roads = 0;
        int count = 0, built = 0;
        for (int cx = -CELLS; cx < CELLS; cx++) {
            for (int cz = -CELLS; cz < CELLS; cz++) {
                Settlement s = planner.settlement(cx, cz);
                if (s == null) {
                    places = Rand.mix(places + 7);
                    continue;
                }
                count++;
                places = Rand.mix(places + (s.name() + s.climate + s.x + "," + s.y + "," + s.z + s.abandoned + s.development).hashCode());
                if (Math.max(Math.abs(cx), Math.abs(cz)) <= 5) {
                    for (Placed b : s.layout().buildings) {
                        built++;
                        buildings = Rand.mix(buildings + (b.building.name + b.x + "," + b.y + "," + b.z + "," + b.rot + b.floors + b.ruin
                                + b.seed).hashCode());
                    }
                }
            }
        }
        Set<Road> all = around(planner, 5120);
        for (Road r : all) {
            roads = Rand.mix(roads + Arrays.hashCode(r.xs) + 31L * Arrays.hashCode(r.zs) + 961L * Arrays.hashCode(r.ys) + r.width);
        }
        System.out.printf("seed %d settlements %d %016x, buildings %d %016x, roads %d %016x%n", seed, count, places, built, buildings,
                all.size(), roads);
    }

    /** The planner answers for areas of chunk size only, so the region is asked piece by piece. */
    private static Set<Road> around(Planner planner, int reach) {
        Set<Road> all = new LinkedHashSet<>();
        for (int x = -reach; x < reach; x += 64) {
            for (int z = -reach; z < reach; z += 64) {
                all.addAll(planner.roads(x, z, x + 63, z + 63));
            }
        }
        return all;
    }

    private static final java.util.concurrent.atomic.LongAdder BLOCKS = new java.util.concurrent.atomic.LongAdder();

    private static long paint(Planner planner, List<int[]> chunks) {
        return chunks.parallelStream().mapToLong(c -> paint(planner, c[0], c[1])).sum();
    }

    /** Since 1.3.0 fewer cupboards, fridges and stoves stand open; that alone makes no other world. */
    private static String shut(Mat m) {
        return m.id.endsWith("_storage_cabinet") || m.id.endsWith("_fridge") || m.id.endsWith("_stove")
                ? m.key.replace("open=true", "open=false") : m.key;
    }

    private static long paint(Planner planner, int cx, int cz) {
        Painter p = PAINTERS.get();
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
        long sum = p.wanted(planner) && p.paint(planner) ? 1 : 0;
        for (int y = p.low; sum != 0 && y <= p.high; y++) {
            for (int z = p.z0; z < p.z0 + Painter.S; z++) {
                for (int x = p.x0; x < p.x0 + Painter.S; x++) {
                    Mat m = p.get(x, y, z);
                    if (m != null) {
                        BLOCKS.increment();
                        sum += Rand.hash(shut(m).hashCode(), x, y, z);
                    }
                }
            }
        }
        for (Painter.Mark m : p.marks) {
            sum += Rand.hash(m.category().hashCode() ^ m.luck(), m.x(), m.y(), m.z());
        }
        for (int[] bed : p.beds) {
            sum += Rand.hash(99, bed[0], bed[1], bed[2]);
        }
        return Rand.mix(sum + cx * 31L + cz);
    }
}
