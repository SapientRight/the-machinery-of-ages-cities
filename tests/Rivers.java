import com.google.gson.JsonObject;
import dev.tmoa.cities.core.*;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Looks at every block of the rivers that leave a city, on made-up land with hills and a sea, and on low coasts. The real
 * ground has bumps the planner does not know about, as in the game.
 *
 * Water never lies beside air or above it, no road lies in it, other settlements stay dry, the city itself and all land
 * without a river are the same as with rivers switched off.
 *
 * Rivers &lt;data folder&gt; [cities of every type] [folder for pictures] [pictures of every type]
 */
public final class Rivers {
    private static final int SEA = 62;
    private static final Map<String, Integer> PROBLEMS = new TreeMap<>();
    private static final Mat GRASS = Mat.of("minecraft:grass_block[snowy=false]");

    private static void problem(String kind, String where) {
        if (PROBLEMS.merge(kind, 1, Integer::sum) <= 3) {
            System.out.println("PROBLEM " + kind + ": " + where);
        }
    }

    private static Object field(Object from, String name) throws Exception {
        Field f = from.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(from);
    }

    private static List<?> rivers(Planner planner, int x0, int z0, int x1, int z1) throws Exception {
        Method m = Planner.class.getDeclaredMethod("rivers", int.class, int.class, int.class, int.class);
        m.setAccessible(true);
        return (List<?>) m.invoke(planner, x0, z0, x1, z1);
    }

    public static void main(String[] args) throws Exception {
        Path data = Path.of(args[0]);
        int wanted = args.length > 1 ? Integer.parseInt(args[1]) : 12, pictures = args.length > 3 ? Integer.parseInt(args[3]) : 3;
        Map<String, JsonObject> files = Data.files(data), still = new HashMap<>();
        files.forEach((name, file) -> {
            JsonObject copy = file.deepCopy();
            if (copy.has("water_width")) {
                copy.addProperty("river_length", 0);
            }
            still.put(name, copy);
        });
        Library library = Data.library(data, files, Map.of()), without = Data.library(data, still, Map.of());
        library.problems.forEach(p -> problem("design", p.toString()));
        Placed.ageing = library.ageing;
        for (Library.Style style : library.styles.values()) {
            if (style.waterWidth == 0) {
                continue;
            }
            List<Integer> lengths = new ArrayList<>();
            int cities = 0, joined = 0, roads = 0;
            long[] time = new long[5];
            int[] chunks = new int[2];
            int rank = library.tier(style.tiers.iterator().next()).rank;
            for (long seed = 1; cities < wanted && seed < 2000; seed++) {
                Terrain land = seed % 2 == 0 ? new Coast(seed) : new City.Land(seed, null);
                Planner on = new Planner(seed, library, land), off = new Planner(seed, without, land);
                Settlement s = on.nearest(0, 0, 9, t -> t != null && t.rank >= rank, x -> x.style.name.equals(style.name) && x.water);
                if (s == null) {
                    continue;
                }
                cities++;
                int far = s.tier.radius + 38 + style.riverLength + style.waterWidth + 60;
                List<Object> own = new ArrayList<>();
                s.layout();
                long began = System.nanoTime();
                rivers(on, s.x - far, s.z - far, s.x + far, s.z + far);
                time[4] = Math.max(time[4], System.nanoTime() - began);
                for (Object river : rivers(on, s.x - s.tier.radius, s.z - far, s.x + s.tier.radius, s.z + far)) {
                    float[] out = (float[]) field(river, "out");
                    own.add((int) out[out.length - 1]);
                    lengths.add((int) out[out.length - 1]);
                    joined += (boolean) field(river, "joins") ? 1 : 0;
                }
                String where = s.name() + " of seed " + seed + " at " + s.x + " " + s.y + " " + s.z;
                int c0 = s.x - far >> 4, d0 = s.z - far >> 4, n = far * 2 / 16 + 1, size = n * 16;
                boolean draw = args.length > 2 && cities <= pictures;
                int[][] heights = new int[size][size], colours = new int[size][size];
                Painter p = new Painter(-64, 384), q = new Painter(-64, 384);
                for (int i = 0; i < n * n; i++) {
                    int cx = c0 + i % n, cz = d0 + i / n;
                    long t0 = System.nanoTime();
                    paint(q, off, cx, cz);
                    long t1 = System.nanoTime();
                    paint(p, on, cx, cz);
                    long t2 = System.nanoTime();
                    if (on.hasRiver(p.x0, p.z0, p.x0 + 17, p.z0 + 17)) {
                        chunks[1]++;
                        time[2] += t1 - t0;
                        time[3] += t2 - t1;
                        roads += look(p, q, s, land, where);
                    } else {
                        time[0] += t1 - t0;
                        time[1] += t2 - t1;
                        chunks[0]++;
                        if (on.roads(p.x0, p.z0, p.x0 + 17, p.z0 + 17).isEmpty()) {
                            same(p, q, s, where);
                        }
                    }
                    if (draw) {
                        top(p, land, heights, colours, (cx - c0) * 16, (cz - d0) * 16);
                    }
                }
                again(seed, library, land, on, s, c0, d0, n, where);
                if (draw) {
                    picture(heights, colours, Path.of(args[2], style.name + "_" + cities + ".png"));
                    System.out.println("picture " + style.name + "_" + cities + ": " + where + ", rivers " + own);
                }
            }
            Collections.sort(lengths);
            System.out.printf("%-16s %d cities, %d river ends: shortest %d, middle %d, longest %d of %d; %d run into the sea; "
                    + "%d columns of road above them; %d chunks with river: %.2f ms before, %.2f ms now; "
                    + "planning the rivers of a city %.0f ms at most; "
                    + "the other %d chunks: %.4f ms without rivers, %.4f ms with%n",
                    style.name, cities, lengths.size(), lengths.get(0), lengths.get(lengths.size() / 2), lengths.get(lengths.size() - 1),
                    style.riverLength, joined, roads, chunks[1], time[2] / 1e6 / chunks[1], time[3] / 1e6 / chunks[1], time[4] / 1e6,
                    chunks[0], time[0] / 1e6 / chunks[0], time[1] / 1e6 / chunks[0]);
        }
        System.out.println("problems: " + PROBLEMS);
        System.exit(PROBLEMS.isEmpty() ? 0 : 1);
    }

    /** Low land, on which the water of a city lies at the height of the sea or below it. */
    private record Coast(long seed) implements Terrain {
        public int ground(int x, int z) {
            return (int) (54 + Rand.smooth(seed ^ 1, x, z, 1500) * 16 + Rand.smooth(seed ^ 2, x, z, 300) * 5);
        }

        public String climate(int x, int z) {
            return ground(x, z) < 61 ? "ocean" : seed % 4 == 0 ? "desert" : "temperate";
        }

        public int seaLevel() {
            return SEA + 1;
        }
    }

    private static int real(Terrain land, int x, int z) {
        return land.ground(x, z) + Math.round((Rand.smooth(77, x, z, 12) - 0.5F) * 9);
    }

    /** The same in another order and from a new planner, and the river is gone where land of the old kind exists. */
    private static void again(long seed, Library library, Terrain land, Planner first, Settlement s, int c0, int d0, int n,
            String where) throws Exception {
        Planner second = new Planner(seed, library, land);
        Painter p = new Painter(-64, 384), q = new Painter(-64, 384);
        int[] chunk = null;
        for (int i = n * n - 1; i >= 0; i -= 3) {
            int cx = c0 + i % n, cz = d0 + i / n;
            if (first.hasRiver(cx * 16, cz * 16, cx * 16 + 15, cz * 16 + 15)) {
                paint(p, first, cx, cz);
                paint(q, second, cx, cz);
                for (int y = Math.min(p.low, q.low); y <= Math.max(p.high, q.high); y++) {
                    for (int k = 0; k < 256; k++) {
                        int x = p.x0 + 1 + k % 16, z = p.z0 + 1 + k / 16;
                        if (!Objects.equals(p.get(x, y, z), q.get(x, y, z))) {
                            problem("another river in another order", x + " " + y + " " + z + " in " + where);
                        }
                    }
                }
                chunk = Math.abs(cz * 16 - s.z) > s.tier.radius + 38 + 60 ? new int[] {cx, cz} : chunk;
            }
        }
        if (chunk == null) {
            return;
        }
        Path folder = Files.createTempDirectory("old-land"), file = folder.resolve("r." + (chunk[0] >> 5) + "." + (chunk[1] >> 5) + ".mca");
        ByteBuffer head = ByteBuffer.allocate(8192);
        head.putInt((chunk[0] & 31) + (chunk[1] & 31) * 32 << 2, 2 << 8 | 1);
        Files.write(file, head.array());
        Set<Long> begun = OldLand.begun(first, folder, 10200);
        Files.delete(file);
        Files.delete(folder);
        Settlement before = new Planner(seed, library, land, Options.DEFAULT, spot -> begun.contains(spot) ? 10200 : Settlement.NEW).settlement(first.cell(s.x), first.cell(s.z));
        if (!begun.contains(s.spot()) || !before.water || before.river != 0) {
            problem("a river in land of the old kind", where);
        }
    }

    private static boolean water(Mat m) {
        return m != null && m.id.equals("minecraft:water");
    }

    /** What is at a place in the end: what was painted, otherwise the land. */
    private static Mat block(Painter p, Terrain land, int x, int y, int z) {
        Mat m = p.get(x, y, z);
        if (m != null) {
            return m;
        }
        int ground = real(land, x, z);
        return y <= ground ? GRASS : y <= SEA && ground < SEA ? Mat.WATER : Mat.AIR;
    }

    private static int look(Painter p, Painter q, Settlement s, Terrain land, String where) throws Exception {
        boolean[] river = (boolean[]) field(p, "river");
        float[] weight = (float[]) field(p, "weight");
        Method water = Class.forName("dev.tmoa.cities.core.Layout").getDeclaredMethod("water", Settlement.class);
        water.setAccessible(true);
        @SuppressWarnings("unchecked")
        List<int[]> spans = (List<int[]>) water.invoke(null, s);
        int roads = 0;
        for (int iz = 1; iz < 17; iz++) {
            for (int ix = 1; ix < 17; ix++) {
                int c = iz * 18 + ix, x = p.x0 + ix, z = p.z0 + iz;
                String at = x + " " + z + " in " + where;
                boolean inside = weight[c] >= 1, edge = false;
                if (river[c] && inside) {
                    problem("river inside a settlement", at);
                }
                for (int d = 4; d <= 20 && inside; d += 4) {
                    edge |= s.weight(x, z - d) < 1 || s.weight(x, z + d) < 1 || s.weight(x - d, z) < 1 || s.weight(x + d, z) < 1;
                }
                // Bridges of which the city has only one end are left out.
                for (int[] span : spans) {
                    boolean beside = inside && x >= s.x + span[0] && x <= s.x + span[1];
                    for (int d = -24; d <= 24 && beside; d += 4) {
                        edge |= s.weight(s.x + span[0], z + d) < 1 || s.weight(s.x + span[1], z + d) < 1;
                    }
                }
                for (int y = Math.min(p.low, q.low); y <= Math.max(p.high, q.high); y++) {
                    Mat m = p.get(x, y, z);
                    if (inside && !edge && !Objects.equals(m, q.get(x, y, z))) {
                        problem("the city changed", y + " at " + at);
                    }
                    if (!water(m) || inside && !edge) {
                        continue;
                    }
                    if (block(p, land, x, y - 1, z).isAir()) {
                        problem("water above air", y + " at " + at);
                    }
                    for (int side = 0; side < 4; side++) {
                        Mat beside = block(p, land, x + X[side], y, z + Z[side]);
                        if (!water(beside) && !beside.isSolid()) {
                            problem("water beside " + beside.id, y + " at " + at);
                        }
                    }
                    Mat above = block(p, land, x, y + 1, z);
                    if (river[c] && !water(above) && !above.isAir()) {
                        problem("something on the water: " + above.id, y + " at " + at);
                    }
                }
                if (river[c]) {
                    roads += road(p, x, z, p.ground[c], at);
                    continue;
                }
                // Natural water must not have been given a way down into the valley.
                for (int y = p.ground[c] + 1; y <= SEA && !inside; y++) {
                    for (int side = 0; side < 4 && block(p, land, x, y, z).isAir(); side++) {
                        if (water(block(p, land, x + X[side], y, z + Z[side]))) {
                            problem("a hole beside water", y + " at " + at);
                        }
                    }
                }
            }
        }
        return roads;
    }

    private static final int[] X = {1, -1, 0, 0}, Z = {0, 0, 1, -1};

    /** 1 when a road crosses the river in this column. */
    private static int road(Painter p, int x, int z, int bed, String at) {
        int level = bed, found = 0;
        while (water(p.get(x, level + 1, z))) {
            level++;
        }
        for (int y = bed; y <= level + 60; y++) {
            Mat m = p.get(x, y, z);
            if (m != null && (m.id.startsWith("tfmg:asphalt") || m.id.equals("minecraft:yellow_concrete"))) {
                found = 1;
                if (y < level + 2) {
                    problem("a road in the water", y + " at " + at);
                }
            }
        }
        return found;
    }

    private static void same(Painter p, Painter q, Settlement s, String where) {
        for (int y = Math.min(p.low, q.low); y <= Math.max(p.high, q.high); y++) {
            for (int z = p.z0 + 1; z < p.z0 + 17; z++) {
                for (int x = p.x0 + 1; x < p.x0 + 17; x++) {
                    if (!Objects.equals(p.get(x, y, z), q.get(x, y, z)) && !(s.weight(x, z - 20) < 1
                            || s.weight(x, z + 20) < 1 || s.weight(x - 100, z) < 1 || s.weight(x + 100, z) < 1)) {
                        problem("land without a river changed", x + " " + y + " " + z + " near " + where);
                        return;
                    }
                }
            }
        }
    }

    private static void top(Painter p, Terrain land, int[][] heights, int[][] colours, int left, int up) {
        for (int iz = 0; iz < 16; iz++) {
            for (int ix = 0; ix < 16; ix++) {
                int x = p.x0 + 1 + ix, z = p.z0 + 1 + iz, y = Math.max(Math.max(p.high, real(land, x, z)), SEA);
                while (block(p, land, x, y, z).isAir()) {
                    y--;
                }
                heights[up + iz][left + ix] = y;
                colours[up + iz][left + ix] = colour(block(p, land, x, y, z));
            }
        }
    }

    private static int colour(Mat m) {
        String id = m.id;
        return water(m) ? 0x3A6BC0 : m == GRASS ? 0x86B05A
                : id.contains("grass") || id.contains("moss") || id.contains("leaves") || id.contains("vine")
                        || id.contains("fern") ? 0x7AA04E
                : id.equals("minecraft:sand") ? 0xE3D9A0 : id.endsWith("gravel") ? 0xA39B96 : id.endsWith("clay") ? 0xA0A8B8
                : id.contains("dirt") ? 0x86603F : id.contains("asphalt") ? 0x505055 : id.contains("yellow") ? 0xE0B020 : 0xB4B0A8;
    }

    private static void picture(int[][] heights, int[][] colours, Path file) throws Exception {
        int size = heights.length;
        BufferedImage picture = new BufferedImage(size, size, BufferedImage.TYPE_INT_RGB);
        for (int z = 1; z < size; z++) {
            for (int x = 1; x < size; x++) {
                int slope = heights[z][x] * 2 - heights[z][x - 1] - heights[z - 1][x], rgb = 0;
                double light = 0.72 + Math.min(150, heights[z][x]) * 0.003 + Math.max(-4, Math.min(4, slope)) * 0.05;
                for (int shift = 0; shift <= 16; shift += 8) {
                    rgb |= (int) Math.min(255, (colours[z][x] >> shift & 255) * light) << shift;
                }
                picture.setRGB(x, z, rgb);
            }
        }
        ImageIO.write(picture, "png", file.toFile());
    }

    private static void paint(Painter p, Planner planner, int cx, int cz) {
        p.reset(cx, cz);
        for (int iz = 0; iz < Painter.S; iz++) {
            for (int ix = 0; ix < Painter.S; ix++) {
                int c = iz * Painter.S + ix, y = real(planner.terrain, p.x0 + ix, p.z0 + iz);
                p.ground[c] = y;
                p.top[c] = Math.max(y, SEA);
                p.skin[c] = y < SEA ? null : GRASS;
            }
        }
        if (p.wanted(planner)) {
            p.paint(planner);
        }
    }
}
