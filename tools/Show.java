import dev.tmoa.cities.core.*;

import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.util.*;
import java.util.List;

/** Show &lt;out.png&gt; &lt;building&gt;...: every building from the front-left, the back-right and cut open at the first floors.
 *  A name with "/ground_2" behind it shows that ground floor, with "/basement" the rooms below, then the ground floor with the way down. */
public final class Show {
    public static void main(String[] args) throws Exception {
        Path here = Path.of("tmoa-mods/cities");
        Library lib = Data.library(here.resolve("src/main/resources/data/tmoa_cities"));
        lib.problems.forEach(p -> System.out.println("PROBLEM " + p));
        Iso iso = new Iso(Path.of(System.getProperty("user.home"), "curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar").toAbsolutePath().normalize(), Path.of(System.getProperty("user.home"), "curseforge/minecraft/Instances/The Machinery of Ages/mods"));
        List<BufferedImage> rows = new ArrayList<>();
        for (String arg : Arrays.copyOfRange(args, 1, args.length)) {
            String name = arg.replaceAll("/.*", "");
            Library.Building b = lib.designs.get(name);
            if (b == null) {
                System.out.println("no building called " + name);
                continue;
            }
            if (arg.contains("/ground_")) {
                rows.add(ground(iso, arg, b.grounds.get(Integer.parseInt(arg.substring(arg.indexOf("/ground_") + 8)) - 1)));
                continue;
            }
            if (arg.endsWith("/basement")) {
                rows.add(basement(iso, name, b));
                continue;
            }
            int floors = Math.min(b.maxFloors, Math.max(b.minFloors, 5));
            int h = b.baseHeight + floors * b.floorHeight + b.roofHeight;
            Mat[][][] grid = new Mat[b.w + 2][h + 1][b.d + 2];
            Map<String, String> swap = b.variants.isEmpty() ? Map.of() : b.variants.get(Math.floorMod(name.hashCode(), b.variants.size()));
            Mat ground = Mat.of("minecraft:smooth_stone");
            for (int x = 0; x < b.w + 2; x++) for (int z = 0; z < b.d + 2; z++) grid[x][b.sink][z] = ground;
            for (int part = 0, y = 0; part < floors + 2; part++) {
                Template t = part == 0 ? b.base : part <= floors ? b.floors.get((part - 1) % b.floors.size()) : b.roof;
                if (t == null) continue;
                for (int i = 0; i < t.h; i++, y++) for (int z = 0; z < t.d; z++) for (int x = 0; x < t.w; x++) {
                    Mat m = t.get(x, i, z);
                    if (m != null) grid[x + 1][y][z + 1] = m.withId(swap.getOrDefault(m.id, m.id));
                }
            }
            int cut = b.baseHeight + (floors > 0 ? b.floorHeight - 1 : 0);
            double scale = Math.max(4, Math.min(12, 420.0 / Math.max(b.w + b.d, h)));
            BufferedImage[] views = {
                    iso.draw((x, y, z) -> grid[x][y][z], b.w + 2, h + 1, b.d + 2, 35, 28, scale),
                    iso.draw((x, y, z) -> grid[x][y][z], b.w + 2, h + 1, b.d + 2, 215, 28, scale),
                    iso.draw((x, y, z) -> y >= b.baseHeight - 1 ? null : grid[x][y][z], b.w + 2, h + 1, b.d + 2, 20, 60, scale * 1.2),
                    iso.draw((x, y, z) -> y >= cut ? null : grid[x][y][z], b.w + 2, h + 1, b.d + 2, 20, 60, scale * 1.2)};
            rows.add(row(name + "  " + b.w + "x" + b.d + "  height " + h + "  floors " + b.minFloors + "-" + b.maxFloors, views));
        }
        sheet(rows, args[0]);
        if (!iso.unknown.isEmpty()) System.out.println("UNKNOWN BLOCKS " + iso.unknown);
    }

    /** One of the ground floors alone: from the street, then without its ceiling. */
    static BufferedImage ground(Iso iso, String name, Template t) {
        Mat[][][] grid = new Mat[t.w][t.h][t.d];
        for (int x = 0; x < t.w; x++) for (int y = 0; y < t.h; y++) for (int z = 0; z < t.d; z++) grid[x][y][z] = t.get(x, y, z);
        double scale = Math.max(10, Math.min(24, 900.0 / (t.w + t.d)));
        BufferedImage[] views = {
                iso.draw((x, y, z) -> grid[x][y][z], t.w, t.h, t.d, 20, 20, scale),
                iso.draw((x, y, z) -> y >= Math.min(3, t.h - 1) ? null : grid[x][y][z], t.w, t.h, t.d, 20, 60, scale)};
        return row(name, views);
    }

    static BufferedImage basement(Iso iso, String name, Library.Building b) {
        Template t = b.basement;
        int deep = t.h - 1, h = deep + b.baseHeight;
        Mat[][][] grid = new Mat[b.w][h][b.d];
        for (int x = 0; x < b.w; x++) for (int z = 0; z < b.d; z++) {
            for (int y = 0; y < b.baseHeight; y++) grid[x][y + deep][z] = b.base.get(x, y, z);
            for (int y = 0; y < t.h; y++) if (t.get(x, y, z) != null) grid[x][y][z] = t.get(x, y, z);
        }
        double scale = Math.max(10, Math.min(22, 900.0 / (b.w + b.d)));
        BufferedImage[] views = {
                iso.draw((x, y, z) -> y >= deep - 1 ? null : grid[x][y][z], b.w, h, b.d, 20, 60, scale),
                iso.draw((x, y, z) -> y >= deep + Math.min(4, b.baseHeight) ? null : grid[x][y][z], b.w, h, b.d, 20, 60, scale)};
        // One more view for every storey under the first, cut off below the ceiling.
        List<BufferedImage> all = new ArrayList<>(List.of(views));
        for (int i = 1, top = deep; i < b.basements.size(); i++) {
            top -= b.basements.get(i - 1).h - 1;
            int cut = top - 1;
            all.add(iso.draw((x, y, z) -> y >= cut ? null : grid[x][y][z], b.w, h, b.d, 20, 60, scale));
        }
        return row(name + ", basement", all.toArray(BufferedImage[]::new));
    }

    static BufferedImage row(String title, BufferedImage[] views) {
        int w = 0, tall = 0;
        for (BufferedImage v : views) { w += v.getWidth(); tall = Math.max(tall, v.getHeight()); }
        BufferedImage row = new BufferedImage(w, tall + 16, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = row.createGraphics();
        g.setColor(Color.WHITE);
        g.drawString(title, 4, 12);
        int at = 0;
        for (BufferedImage v : views) { g.drawImage(v, at, 16 + tall - v.getHeight(), null); at += v.getWidth(); }
        return row;
    }

    static void sheet(List<BufferedImage> rows, String file) throws Exception {
        int w = 1, h = 0;
        for (BufferedImage r : rows) { w = Math.max(w, r.getWidth()); h += r.getHeight(); }
        BufferedImage out = new BufferedImage(w, Math.max(1, h), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = out.createGraphics();
        int y = 0;
        for (BufferedImage r : rows) { g.drawImage(r, 0, y, null); y += r.getHeight(); }
        ImageIO.write(out, "png", new java.io.File(file));
        System.out.println(file + " " + out.getWidth() + "x" + out.getHeight());
    }
}
