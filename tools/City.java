import dev.tmoa.cities.core.*;

import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import java.util.stream.IntStream;

/**
 * City map &lt;out.png&gt; &lt;seed&gt; [cells]          settlements and roads of a region, with statistics
 * City view &lt;out.png&gt; lone:&lt;place&gt; temperate_or_any &lt;seed&gt; [span] ...   the nearest lone place of a kind
 * City view &lt;out.png&gt; &lt;tier&gt; &lt;style&gt; &lt;seed&gt; [span] [yaw] [pitch]   part of a settlement as generated
 */
public final class City {
    /** Rolling land with a sea, only for these pictures. */
    static final class Land implements Terrain {
        final long seed;
        final String fixed;
        /** Woods on half of the land, for the places that want some. */
        boolean woods;
        int samples;

        Land(long seed, String fixed) { this.seed = seed; this.fixed = fixed; }

        public int ground(int x, int z) {
            samples++;
            double sea = Rand.smooth(seed ^ 1, x, z, 2600), hill = Rand.smooth(seed ^ 2, x, z, 420), rough = Rand.smooth(seed ^ 3, x, z, 1500), fine = Rand.smooth(seed ^ 4, x, z, 60);
            double h = fixed != null ? 70 + hill * 14 + fine * 3 : 40 + sea * 62 + hill * (10 + Math.pow(rough, 3) * 110) + fine * 4;
            return (int) h;
        }

        public String climate(int x, int z) {
            if (fixed != null) return fixed;
            if (ground(x, z) < 60) return "ocean";
            float t = Rand.smooth(seed ^ 5, x, z, 3200), w = Rand.smooth(seed ^ 6, x, z, 2700);
            return t < .25 ? "snow" : t < .4 ? "taiga" : t > .72 ? w < .5 ? "desert" : "jungle" : t > .6 ? "savanna" : w > .75 ? "swamp" : "temperate";
        }

        public int seaLevel() { return 63; }

        public String shore(int x, int z) {
            int y = ground(x, z);
            return y < 58 ? "sea" : y < 68 && Rand.smooth(seed ^ 78, x, z, 400) > .5F ? "beach" : "";
        }

        public boolean wooded(int x, int z) { return woods && Rand.smooth(seed ^ 77, x, z, 300) > .5F; }
    }

    public static void main(String[] a) throws Exception {
        Library lib = Data.library(Path.of("tmoa-mods/cities/src/main/resources/data/tmoa_cities"));
        lib.problems.forEach(p -> System.out.println("PROBLEM " + p));
        Placed.ageing = lib.ageing;
        if (a[0].equals("map")) map(lib, a); else view(lib, a);
    }

    static void map(Library lib, String[] a) throws Exception {
        long seed = Long.parseLong(a[2]);
        int cells = a.length > 3 ? Integer.parseInt(a[3]) : 12, step = 16, size = cells * Planner.CELL / step;
        Land land = new Land(seed, null);
        Planner planner = new Planner(seed, lib, land);
        BufferedImage im = new BufferedImage(size, size, BufferedImage.TYPE_INT_RGB);
        int half = cells / 2 * Planner.CELL;
        for (int y = 0; y < size; y++) for (int x = 0; x < size; x++) {
            int h = land.ground(x * step - half, y * step - half);
            int v = Math.max(0, Math.min(255, 90 + (h - 63) * 2));
            im.setRGB(x, y, h < 63 ? 0x3A5F9A : v / 2 << 16 | Math.min(255, v + 40) << 8 | v / 2);
        }
        Graphics2D g = im.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        long t = System.nanoTime();
        int before = land.samples;
        Set<Road> roads = new LinkedHashSet<>();
        for (int cx = -cells / 2; cx < cells / 2; cx++) for (int cz = -cells / 2; cz < cells / 2; cz++)
            for (int i = 0; i < 256; i++) { int x = cx * 1024 + (i % 16) * 64, z = cz * 1024 + (i / 16) * 64; roads.addAll(planner.roads(x, z, x + 63, z + 63)); }
        System.out.printf("roads %d, planned in %d ms with %d height samples%n", roads.size(), (System.nanoTime() - t) / 1000000, land.samples - before);
        g.setColor(new Color(40, 40, 40));
        for (Road r : roads) {
            g.setStroke(new BasicStroke(r.width / 5F));
            for (int i = 1; i < r.points(); i++) g.drawLine((int) (r.xs[i - 1] + half) / step, (int) (r.zs[i - 1] + half) / step, (int) (r.xs[i] + half) / step, (int) (r.zs[i] + half) / step);
        }
        Map<String, Integer> count = new TreeMap<>();
        double area = 0;
        Color[] colors = {Color.WHITE, Color.YELLOW, Color.ORANGE, new Color(255, 110, 40), Color.RED, new Color(170, 0, 200)};
        int empty = 0;
        for (int cx = -cells / 2; cx < cells / 2; cx++) for (int cz = -cells / 2; cz < cells / 2; cz++) {
            Settlement s = planner.settlement(cx, cz);
            if (s == null) { empty++; continue; }
            count.merge(s.name(), 1, Integer::sum);
            count.merge("= " + s.tier.name, 1, Integer::sum);
            if (s.tier.rank == 0) count.merge(s.abandoned ? "villages abandoned" : "villages inhabited", 1, Integer::sum);
            area += Math.PI * s.tier.radius * s.tier.radius;
            int r = Math.max(3, s.tier.radius / step);
            g.setColor(colors[s.tier.rank]);
            g.fillOval((s.x + half) / step - r, (s.z + half) / step - r, 2 * r, 2 * r);
        }
        System.out.println(count + ", empty cells " + empty);
        System.out.printf("built-up area %.1f%%%n", 100 * area / Math.pow(cells * 1024.0, 2));
        ImageIO.write(im, "png", new java.io.File(a[1]));
    }

    static void view(Library lib, String[] a) throws Exception {
        String style = a[3];
        long seed = Long.parseLong(a[4]);
        boolean alone = a[2].startsWith("lone:");
        Library.Style wanted = lib.styles.get(style);
        String climate = alone ? "temperate" : wanted.climates.stream().filter(c -> !c.equals("*")).sorted().reduce((p, q) -> q).orElse("temperate");
        Settlement found = null;
        Planner planner = null;
        if (a[2].startsWith("cell:")) { // cell:-7:3 shows the city of that cell
            String[] cell = a[2].split(":");
            planner = new Planner(seed, lib, new Land(seed, climate));
            found = planner.settlement(Integer.parseInt(cell[1]), Integer.parseInt(cell[2]));
        }
        if (alone) {
            Land land = new Land(seed, null);
            land.woods = true;
            planner = new Planner(seed, lib, land);
            Lone lone = planner.wilds.nearest(0, 0, p -> p.name.equals(a[2].substring(5)), l -> true, 30000);
            if (lone == null) { System.out.println("none found"); return; }
            found = lone.ground;
        }
        for (int i = 0; i < 400 && found == null; i++) {
            planner = new Planner(seed + i, lib, new Land(seed + i, climate));
            found = planner.nearest(0, 0, a[2], style, 6);
        }
        if (found == null) { System.out.println("none found"); return; }
        Settlement s = found;
        Planner plan = planner;
        System.out.printf("%s at %d %d %d, development %.2f, abandoned %s%n", s.name(), s.x, s.y, s.z, s.development, s.abandoned);
        int span = a.length > 5 ? Integer.parseInt(a[5]) : s.tier.radius + 60;
        double yaw = a.length > 6 ? Double.parseDouble(a[6]) : 35, pitch = a.length > 7 ? Double.parseDouble(a[7]) : 30;
        int ox = a.length > 8 ? Integer.parseInt(a[8]) : 0, oz = a.length > 9 ? Integer.parseInt(a[9]) : 0;
        int c0x = s.x + ox - span >> 4, c0z = s.z + oz - span >> 4, n = (span * 2 >> 4) + 1, low = s.y - 16, tall = Math.min(319 - low, 230);
        Mat[] grid = new Mat[n * 16 * n * 16 * tall];
        int side = n * 16;
        long t = System.nanoTime();
        if (!alone) {
            s.layout();
            System.out.printf("layout %d ms, %d buildings%n", (System.nanoTime() - t) / 1000000, s.layout().buildings.size());
            Map<String, Integer> census = new TreeMap<>();
            s.layout().buildings.forEach(b -> census.merge(b.building.name, 1, Integer::sum));
            System.out.println(census);
        }
        long[] work = new long[n * n];
        int[] top = new int[1];
        Mat grass = Climates.surface(climate), dirt = Mat.of("minecraft:dirt");
        ThreadLocal<Painter> painters = ThreadLocal.withInitial(() -> new Painter(-64, 384));
        int[] marks = new int[2];
        IntStream.range(0, n * n).parallel().forEach(k -> {
            int cx = c0x + k % n, cz = c0z + k / n;
            Painter p = painters.get();
            long t0 = System.nanoTime();
            p.reset(cx, cz);
            for (int iz = 0; iz < 18; iz++) for (int ix = 0; ix < 18; ix++) {
                int c = iz * 18 + ix;
                p.ground[c] = p.top[c] = plan.terrain.ground(p.x0 + ix, p.z0 + iz);
                boolean wet = p.ground[c] < 62;
                p.top[c] = wet ? 62 : p.top[c];
                p.skin[c] = wet ? null : grass;
            }
            boolean any = p.paint(plan);
            work[k] = System.nanoTime() - t0;
            synchronized (marks) { p.marks.forEach(m -> marks[p.get(m.x(), m.y(), m.z()) != null && p.get(m.x(), m.y(), m.z()).kind == Mat.Kind.SPAWNER ? 1 : 0]++); }
            for (int iz = 1; iz < 17; iz++) for (int ix = 1; ix < 17; ix++) for (int y = 0; y < tall; y++) {
                Mat m = any ? p.get(p.x0 + ix, low + y, p.z0 + iz) : null;
                int g0 = plan.terrain.ground(p.x0 + ix, p.z0 + iz);
                if (m == null && low + y <= Math.max(g0, 62)) m = low + y > g0 ? Mat.WATER : low + y == g0 ? grass : dirt;
                if (m != null && !m.isAir()) {
                    grid[(y * side + (cz - c0z) * 16 + iz - 1) * side + (cx - c0x) * 16 + ix - 1] = m;
                    if (y > top[0]) synchronized (top) { top[0] = Math.max(top[0], y); }
                }
            }
        });
        Arrays.sort(work);
        System.out.printf("chunk paint time: median %.1f ms, slowest %.1f ms; containers %d spawners %d before thinning%n", work[work.length / 2] / 1e6, work[work.length - 1] / 1e6, marks[0], marks[1]);
        Iso iso = new Iso(Path.of(System.getProperty("user.home"), "curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar").toAbsolutePath().normalize(), Path.of(System.getProperty("user.home"), "curseforge/minecraft/Instances/The Machinery of Ages/mods"));
        int h = top[0] + 2;
        double scale = Math.max(1, Math.min(10, 1500.0 / (side * 1.4)));
        BufferedImage im = iso.draw((x, y, z) -> y >= tall ? null : grid[(y * side + z) * side + x], side, h, side, yaw, pitch, scale);
        ImageIO.write(im, "png", new java.io.File(a[1]));
        if (!iso.unknown.isEmpty()) System.out.println("UNKNOWN " + iso.unknown);
        System.out.println(a[1] + " " + im.getWidth() + "x" + im.getHeight());
    }

    static final class Climates {
        static Mat surface(String c) { return Mat.of(c.equals("desert") ? "minecraft:sand" : c.equals("badlands") ? "minecraft:red_sand" : "minecraft:grass_block[snowy=false]"); }
    }
}
