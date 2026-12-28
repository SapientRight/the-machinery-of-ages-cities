import com.google.gson.*;
import dev.tmoa.cities.core.*;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.IntStream;
import java.util.zip.*;

/**
 * Collects every building, its block shapes and textures for the 3D model page; maket.py puts them into it.
 * Maket &lt;data folder&gt; &lt;out folder&gt; [cities]
 * The page holds textures of the game and of other mods: for looking at home only, never to be published.
 */
public final class Maket {
    static final int WIDEST = 230;
    static Iso iso;
    static final Map<Mat, Integer> states = new LinkedHashMap<>();
    static final List<Mat> order = new ArrayList<>();
    static final Map<IntBuffer, Integer> layers = new LinkedHashMap<>();

    /** Number of a block state, 0 for nothing. */
    static synchronized int state(Mat m) {
        if (m == null || m.isAir()) return 0;
        Integer known = states.get(m);
        if (known == null) {
            order.add(m);
            states.put(m, known = order.size());
        }
        return known;
    }

    static int layer(int[] texture) {
        return layers.computeIfAbsent(IntBuffer.wrap(texture), k -> layers.size());
    }

    // ---- block shapes

    static final class Shape {
        /** Per quad: 4 x (x, y, z) in 1/256 block, 4 x (u, v) in 1/8 pixel, texture, direction. */
        final List<short[]> quads = new ArrayList<>();

        void add(double[][] p, double[][] uv, int[] texture) {
            double[] a = p[0], b = p[1], c = p[2];
            double nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]);
            double ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]);
            double nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
            double ax = Math.abs(nx), ay = Math.abs(ny), az = Math.abs(nz);
            if (ax + ay + az < 1e-9) return;
            int dir = ay >= ax && ay >= az ? ny > 0 ? 3 : 2 : ax >= az ? nx > 0 ? 1 : 0 : nz > 0 ? 5 : 4;
            short[] q = new short[22];
            for (int i = 0; i < 4; i++) {
                for (int k = 0; k < 3; k++) q[i * 3 + k] = (short) Math.round(p[i][k] * 256);
                for (int k = 0; k < 2; k++) q[12 + i * 2 + k] = (short) Math.max(0, Math.min(128, Math.round(uv[i][k] * 8)));
            }
            q[20] = (short) layer(texture);
            q[21] = (short) dir;
            quads.add(q);
        }
    }

    /** Corners of a face seen from outside: top left, bottom left, bottom right, top right. */
    static double[][] corners(int f, double[] a, double[] b) {
        double x0 = a[0], y0 = a[1], z0 = a[2], x1 = b[0], y1 = b[1], z1 = b[2];
        return switch (f) {
            case 0 -> new double[][] {{x0, y1, z0}, {x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}};
            case 1 -> new double[][] {{x1, y1, z1}, {x1, y0, z1}, {x1, y0, z0}, {x1, y1, z0}};
            case 2 -> new double[][] {{x0, y0, z1}, {x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}};
            case 3 -> new double[][] {{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}};
            case 4 -> new double[][] {{x1, y1, z0}, {x1, y0, z0}, {x0, y0, z0}, {x0, y1, z0}};
            default -> new double[][] {{x0, y1, z1}, {x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}};
        };
    }

    /** Where this point of an upright face lies on a texture that is not turned, in pixels. */
    static double[] flat(int f, double[] p) {
        return switch (f) {
            case 0 -> new double[] {p[2] * 16, 16 - p[1] * 16};
            case 1 -> new double[] {16 - p[2] * 16, 16 - p[1] * 16};
            case 2 -> new double[] {p[0] * 16, 16 - p[2] * 16};
            case 3 -> new double[] {p[0] * 16, p[2] * 16};
            case 4 -> new double[] {16 - p[0] * 16, 16 - p[1] * 16};
            default -> new double[] {p[0] * 16, 16 - p[1] * 16};
        };
    }

    static int turns(JsonObject o, String key) {
        return o.has(key) ? Math.floorMod(o.get(key).getAsInt() / 90, 4) : 0;
    }

    static double[] vec(JsonArray a) {
        return new double[] {a.get(0).getAsDouble() / 16, a.get(1).getAsDouble() / 16, a.get(2).getAsDouble() / 16};
    }

    static void model(Mat m, JsonObject apply, Shape out) {
        String name = apply.get("model").getAsString();
        Map<String, String> tex = new LinkedHashMap<>();
        JsonArray elements = null;
        for (int i = 0; name != null && i < 12; i++) {
            JsonObject j = iso.json(name, "models/");
            if (j == null) break;
            if (j.has("textures")) j.getAsJsonObject("textures").entrySet().forEach(e -> {
                if (e.getValue().isJsonPrimitive()) tex.putIfAbsent(e.getKey(), e.getValue().getAsString());
            });
            if (elements == null && j.has("elements")) elements = j.getAsJsonArray("elements");
            name = j.has("parent") ? j.get("parent").getAsString() : null;
        }
        if (elements == null) return;
        int rx = turns(apply, "x"), ry = turns(apply, "y");
        boolean lock = apply.has("uvlock") && apply.get("uvlock").getAsBoolean();
        for (JsonElement el : elements) {
            JsonObject o = el.getAsJsonObject();
            double[] from = vec(o.getAsJsonArray("from")), to = vec(o.getAsJsonArray("to"));
            JsonObject turn = o.has("rotation") && o.get("rotation").isJsonObject() ? o.getAsJsonObject("rotation") : null;
            for (var e : o.getAsJsonObject("faces").entrySet()) {
                int f = Iso.FACES.indexOf(e.getKey());
                JsonObject face = e.getValue().getAsJsonObject();
                String id = face.get("texture").getAsString();
                for (int i = 0; id != null && id.startsWith("#") && i < 10; i++) id = tex.get(id.substring(1));
                if (f < 0 || id == null) continue;
                double[][] p = corners(f, from, to), uv = new double[4][], turned = new double[4][];
                if (face.has("uv")) {
                    JsonArray a = face.getAsJsonArray("uv");
                    double u0 = a.get(0).getAsDouble(), v0 = a.get(1).getAsDouble(), u1 = a.get(2).getAsDouble(), v1 = a.get(3).getAsDouble();
                    uv = new double[][] {{u0, v0}, {u0, v1}, {u1, v1}, {u1, v0}};
                } else for (int i = 0; i < 4; i++) uv[i] = flat(f, p[i]);
                int spin = turns(face, "rotation");
                for (int i = 0; i < 4; i++) turned[i] = uv[(i + spin) % 4];
                if (turn != null && turn.has("axis")) for (double[] q : p) tilt(q, turn);
                for (double[] q : p) {
                    for (int i = 0; i < rx; i++) { double y = q[1]; q[1] = q[2]; q[2] = 1 - y; }
                    for (int i = 0; i < ry; i++) { double x = q[0]; q[0] = 1 - q[2]; q[2] = x; }
                }
                if (lock && turn == null && (rx | ry) != 0) {
                    int g = f;
                    for (int i = 0; i < rx; i++) g = new int[] {0, 1, 5, 4, 2, 3}[g];
                    for (int i = 0; i < ry; i++) g = new int[] {4, 5, 2, 3, 1, 0}[g];
                    for (int i = 0; i < 4; i++) turned[i] = flat(g, p[i]);
                }
                out.add(p, turned, face.has("tintindex") || m.id.endsWith("vine") ? iso.tinted(m, id) : iso.texture(id));
            }
        }
    }

    /** The slanted parts of a model. */
    static void tilt(double[] q, JsonObject turn) {
        double[] o = vec(turn.getAsJsonArray("origin"));
        double angle = Math.toRadians(turn.get("angle").getAsDouble()), c = Math.cos(angle), s = Math.sin(angle);
        double grow = turn.has("rescale") && turn.get("rescale").getAsBoolean() ? 1 / c : 1;
        int axis = "xyz".indexOf(turn.get("axis").getAsString()), a = (axis + 1) % 3, b = (axis + 2) % 3;
        double p = (q[a] - o[a]) * grow, r = (q[b] - o[b]) * grow;
        q[a] = o[a] + p * c - r * s;
        q[b] = o[b] + p * s + r * c;
    }

    static Shape shape(Mat m) {
        Shape out = new Shape();
        JsonObject state = iso.json(m.id, "blockstates/");
        if (state != null && state.has("variants")) {
            int best = -1;
            JsonObject chosen = null;
            for (var v : state.getAsJsonObject("variants").entrySet()) {
                int score = 0;
                boolean ok = true;
                for (String p : v.getKey().split(",")) {
                    String[] kv = p.split("=");
                    if (kv.length < 2) continue;
                    String have = m.props.get(kv[0]);
                    if (kv[1].equals(have)) score += 2; else if (have != null) ok = false;
                }
                if (ok && score > best) { best = score; chosen = Iso.single(v.getValue()); }
            }
            if (chosen != null && chosen.has("model")) model(m, chosen, out);
        } else if (state != null && state.has("multipart")) {
            for (JsonElement e : state.getAsJsonArray("multipart")) {
                JsonObject part = e.getAsJsonObject();
                if (!part.has("when") || Iso.when(part.getAsJsonObject("when"), m)) model(m, Iso.single(part.get("apply")), out);
            }
        }
        if (m.id.startsWith("minecraft:") && m.id.endsWith("_bed")) {
            bed(m, out);
        } else if (m.id.startsWith("minecraft:") && m.id.endsWith("_banner") && !m.id.endsWith("_wall_banner")) {
            // A pole with the cloth hanging on one side.
            int[] cloth = iso.texture("minecraft:block/" + m.id.substring(10, m.id.length() - 7) + "_wool");
            int turn = Integer.parseInt(m.props.getOrDefault("rotation", "0")) / 4 % 4;
            Mat side = Mat.of("minecraft:stone[facing=" + List.of("south", "west", "north", "east").get(turn) + "]");
            box(side, out, iso.texture("minecraft:block/oak_planks"), .46F, 0, .46F, .54F, 1.8F, .54F);
            box(side, out, cloth, .08F, .25F, .38F, .92F, 1.8F, .46F);
        } else if (out.quads.isEmpty()) {
            // Chests, water and models in other formats: simple boxes.
            Iso.Look l = iso.look(m);
            for (float[] b : l.boxes) for (int f = 0; f < 6; f++) {
                int side = new int[] {3, 1, -2, -2, 0, 2}[f];
                face(out, b, f, f == 3 ? l.top : f == 2 ? l.bottom : side == l.facing ? l.front : l.side);
            }
        }
        return out;
    }

    static void face(Shape out, float[] b, int f, int[] texture) {
        double[][] p = corners(f, new double[] {b[0], b[1], b[2]}, new double[] {b[3], b[4], b[5]}), uv = new double[4][];
        for (int i = 0; i < 4; i++) uv[i] = flat(f, p[i]);
        out.add(p, uv, texture);
    }

    /** One half of a bed: frame, two legs, blanket, and the pillow at the head. The game draws beds without a block model. */
    static void bed(Mat m, Shape out) {
        boolean head = "head".equals(m.props.get("part"));
        int[] wood = iso.texture("minecraft:block/oak_planks"), white = iso.texture("minecraft:block/white_wool"),
                cloth = iso.texture("minecraft:block/" + m.id.substring(10, m.id.length() - 4) + "_wool");
        // Drawn for a bed whose head lies north; along runs from its outer end inwards.
        box(m, out, wood, 0, .19F, 0, 1, .32F, 1);
        box(m, out, wood, 0, 0, head ? 0 : .81F, .19F, .19F, head ? .19F : 1);
        box(m, out, wood, .81F, 0, head ? 0 : .81F, 1, .19F, head ? .19F : 1);
        box(m, out, head ? white : cloth, 0, .32F, 0, 1, .56F, head ? .5F : 1);
        if (head) {
            box(m, out, cloth, 0, .32F, .5F, 1, .58F, 1);
            box(m, out, white, .1F, .56F, .06F, .9F, .64F, .42F);
        }
    }

    static void box(Mat m, Shape out, int[] texture, float x0, float y0, float z0, float x1, float y1, float z1) {
        float[] b = switch (m.props.getOrDefault("facing", "north")) {
            case "east" -> new float[] {1 - z1, y0, x0, 1 - z0, y1, x1};
            case "south" -> new float[] {1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0};
            case "west" -> new float[] {z0, y0, 1 - x1, z1, y1, 1 - x0};
            default -> new float[] {x0, y0, z0, x1, y1, z1};
        };
        for (int f = 0; f < 6; f++) face(out, b, f, texture);
    }

    // ---- output

    static String pack(short[] data) {
        ByteBuffer b = ByteBuffer.allocate(data.length * 2).order(ByteOrder.LITTLE_ENDIAN);
        b.asShortBuffer().put(data);
        Deflater d = new Deflater(9, true);
        d.setInput(b.array());
        d.finish();
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buffer = new byte[1 << 16];
        while (!d.finished()) out.write(buffer, 0, d.deflate(buffer));
        return Base64.getEncoder().encodeToString(out.toByteArray());
    }

    static short[] cells = new short[1 << 20];
    static int used;

    static JsonArray part(Template t) {
        JsonArray a = new JsonArray();
        a.add(used); a.add(t.w); a.add(t.h); a.add(t.d);
        if (used + t.w * t.h * t.d > cells.length) cells = Arrays.copyOf(cells, Math.max(cells.length * 2, used + t.w * t.h * t.d));
        // 0 leaves the block below it alone, 65535 is air.
        for (int y = 0; y < t.h; y++) for (int z = 0; z < t.d; z++) for (int x = 0; x < t.w; x++) {
            Mat m = t.get(x, y, z);
            cells[used++] = (short) (m == null ? 0 : m.isAir() ? 65535 : state(m));
        }
        return a;
    }

    static JsonArray names(Collection<String> names) {
        JsonArray a = new JsonArray();
        names.stream().sorted().forEach(a::add);
        return a;
    }

    static JsonObject building(Library.Building b) {
        JsonObject o = new JsonObject();
        o.addProperty("id", b.name);
        o.addProperty("cat", b.category);
        o.addProperty("role", b.role);
        o.add("tiers", names(b.tiers));
        o.add("styles", names(b.styles));
        o.addProperty("min", b.minFloors);
        o.addProperty("max", b.maxFloors);
        o.addProperty("sink", b.sink);
        Set<Mat> inside = new LinkedHashSet<>();
        List<Template> all = new ArrayList<>(b.floors);
        o.add("base", part(b.base));
        all.add(b.base);
        if (b.grounds.size() > 1) {
            JsonArray grounds = new JsonArray(), shops = new JsonArray();
            for (Template t : b.grounds) {
                grounds.add(part(t));
                shops.add(t.data.values().stream().filter(k -> k instanceof String).map(Object::toString).findFirst().orElse(""));
                all.add(t);
            }
            o.add("grounds", grounds);
            o.add("shops", shops);
        }
        JsonArray floors = new JsonArray();
        b.floors.forEach(t -> floors.add(part(t)));
        o.add("floors", floors);
        if (b.roof != null) { o.add("roof", part(b.roof)); all.add(b.roof); }
        if (b.basement != null) {
            o.add("basement", part(b.basement));
            all.add(b.basement);
            JsonArray cellars = new JsonArray();
            b.basements.forEach(t -> cellars.add(t.h - 1));
            o.add("cellars", cellars);
        }
        for (Template t : all) for (int y = 0; y < t.h; y++) for (int z = 0; z < t.d; z++) for (int x = 0; x < t.w; x++) if (t.get(x, y, z) != null) inside.add(t.get(x, y, z));
        JsonArray variants = new JsonArray();
        for (Map<String, String> swap : b.variants) {
            JsonArray v = new JsonArray();
            for (Mat m : inside) if (!m.isAir() && swap.containsKey(m.id)) { v.add(state(m)); v.add(state(m.withId(swap.get(m.id)))); }
            variants.add(v);
        }
        o.add("variants", variants);
        return o;
    }

    /** One example of a city type as it is generated. Cities larger than a small one have no rooms, only what is seen from outside. */
    static JsonObject city(Library lib, Library.Style style, Library.Tier tier, boolean wet, Path out) throws IOException {
        String climate = style.climates.stream().filter(c -> !c.equals("*")).sorted().reduce((p, q) -> q).orElse("temperate");
        Settlement s = null;
        Planner plan = null;
        for (int i = 0; i < 60 && s == null; i++) {
            plan = new Planner(100 + i, lib, new City.Land(100 + i, climate));
            Planner p = plan;
            s = plan.nearest(0, 0, 6, wish -> wish != null && wish.rank >= tier.rank, c -> c.tier == tier && c.style == style && c.water == wet
                    && (c.river == 0 || river(p, c, c.tier.radius + c.river * 3 / 4) != null));
        }
        if (s == null) return null;
        s.layout();
        Planner planner = plan;
        int span = Math.min(s.tier.radius + 28, WIDEST), left = s.x - span, right = s.x + span, north = s.z - span, south = s.z + span;
        if (s.river > 0) {
            // Down to the end of the river in the south. Of a city too large for that, the part around the water.
            south = s.z + s.tier.radius + s.river + 30;
            if (span < s.tier.radius) {
                int[] mouth = river(plan, s, s.tier.radius + 8);
                int middle = mouth[0] + mouth[1] >> 1;
                left = middle - 170;
                right = middle + 170;
                north = Math.max(north, south - 930);
            }
        }
        int c0x = left >> 4, c0z = north >> 4, nx = (right - left >> 4) + 1, nz = (south - north >> 4) + 1, w = nx * 16, d = nz * 16;
        boolean rooms = s.tier.rank <= 2;
        int low = s.y - 14, tall = Math.min(319 - low, 240);
        short[] grid = new short[w * d * tall];
        int[] top = new int[1];
        Mat grass = City.Climates.surface(climate), dirt = Mat.of("minecraft:dirt");
        ThreadLocal<Painter> painters = ThreadLocal.withInitial(() -> new Painter(-64, 384));
        IntStream.range(0, nx * nz).parallel().forEach(k -> {
            int cx = c0x + k % nx, cz = c0z + k / nx;
            Painter p = painters.get();
            p.reset(cx, cz);
            for (int iz = 0; iz < 18; iz++) for (int ix = 0; ix < 18; ix++) {
                int c = iz * 18 + ix;
                p.ground[c] = p.top[c] = planner.terrain.ground(p.x0 + ix, p.z0 + iz);
                p.skin[c] = grass;
            }
            boolean any = p.paint(planner);
            for (int iz = 1; iz < 17; iz++) for (int ix = 1; ix < 17; ix++) {
                int g0 = planner.terrain.ground(p.x0 + ix, p.z0 + iz);
                for (int y = 0; y < tall; y++) {
                    Mat m = any ? p.get(p.x0 + ix, low + y, p.z0 + iz) : null;
                    if (m == null && low + y <= g0) m = low + y == g0 ? grass : dirt;
                    if (m != null && !m.isAir()) {
                        grid[(y * d + (cz - c0z) * 16 + iz - 1) * w + (cx - c0x) * 16 + ix - 1] = (short) state(m);
                        if (y > top[0]) synchronized (top) { top[0] = Math.max(top[0], y); }
                    }
                }
            }
        });
        int h = Math.min(tall, top[0] + 2);
        if (!rooms) hollow(grid, w, d, h);
        JsonObject o = new JsonObject();
        o.addProperty("id", style.name);
        o.addProperty("tier", tier.name);
        if (style.waterWidth > 0 && style.waterChance < 1) o.addProperty("water", wet);
        o.addProperty("w", w);
        o.addProperty("h", h);
        o.addProperty("d", d);
        o.addProperty("ground", s.y - low);
        o.addProperty("rooms", rooms);
        o.addProperty("part", span < s.tier.radius);
        o.addProperty("buildings", s.layout().buildings.size());
        String key = style.name + "_" + tier.name + (o.has("water") ? wet ? "_su" : "_kuru" : ""), file = "sehir_" + key + ".js";
        o.addProperty("key", key);
        o.addProperty("file", file);
        Files.writeString(out.resolve(file), "maketCity(" + new JsonPrimitive(key) + ",\"" + pack(Arrays.copyOf(grid, w * d * h)) + "\");");
        System.out.println("city " + key + " " + w + "x" + h + "x" + d + ", " + Files.size(out.resolve(file)) / 1024 + " KB");
        return o;
    }

    /** First and last block from west to east with river, this far south of the middle of a city; null without one. */
    static int[] river(Planner plan, Settlement s, int south) {
        int[] found = null;
        for (int x = s.x - s.tier.radius; x <= s.x + s.tier.radius; x += 4) if (plan.hasRiver(x, s.z + south, x + 3, s.z + south + 3)) {
            if (found == null) found = new int[] {x, x};
            found[1] = x + 3;
        }
        return found;
    }

    /** Fills everything that no air connected to the sky touches, so the page has no hidden faces to draw. */
    static void hollow(short[] grid, int w, int d, int h) {
        int layer = w * d, size = layer * h;
        BitSet open = new BitSet(size), keep = new BitSet(size);
        int[] queue = new int[1 << 20];
        int head = 0, tail = 0;
        for (int i = size - layer; i < size; i++) if (grid[i] == 0) { open.set(i); queue[tail++] = i; }
        while (head < tail) {
            if (head > 1 << 22) { System.arraycopy(queue, head, queue, 0, tail - head); tail -= head; head = 0; }
            int i = queue[head++], x = i % w, z = i / w % d, y = i / layer;
            for (int k = 0; k < 6; k++) {
                if (k == 0 && x == 0 || k == 1 && x == w - 1 || k == 2 && y == 0 || k == 3 && y == h - 1 || k == 4 && z == 0 || k == 5 && z == d - 1) continue;
                int j = i + (k == 0 ? -1 : k == 1 ? 1 : k == 2 ? -layer : k == 3 ? layer : k == 4 ? -w : w);
                if (grid[j] != 0) { keep.set(j); continue; }
                if (open.get(j)) continue;
                open.set(j);
                if (tail == queue.length) queue = Arrays.copyOf(queue, queue.length * 2);
                queue[tail++] = j;
            }
        }
        short fill = (short) state(Mat.of("minecraft:gray_concrete"));
        for (int i = 0; i < size; i++) if (!keep.get(i) && !open.get(i)) grid[i] = fill;
    }

    public static void main(String[] args) throws Exception {
        Path data = Path.of(args[0]), out = Path.of(args[1]);
        Files.createDirectories(out);
        Path games = Path.of(System.getProperty("user.home"), "curseforge/minecraft");
        iso = new Iso(games.resolve("Install/versions/1.21.1/1.21.1.jar"), games.resolve("Instances/The Machinery of Ages/mods"));
        Library lib = Data.library(data);
        lib.problems.forEach(p -> System.out.println("PROBLEM " + p));
        Placed.ageing = lib.ageing;
        JsonObject all = new JsonObject();
        JsonArray buildings = new JsonArray(), cities = new JsonArray();
        for (Library.Building b : lib.designs.values()) buildings.add(building(b));
        all.add("buildings", buildings);
        if (args.length > 2) for (Library.Tier tier : lib.tiers.stream().sorted(Comparator.comparingInt(t -> t.rank)).toList())
            for (Library.Style style : lib.styles.values()) if (style.tiers.contains(tier.name)) {
                for (boolean wet : new boolean[] {true, false}) {
                    if (wet ? style.waterWidth == 0 || style.waterChance == 0 : style.waterWidth > 0 && style.waterChance >= 1) continue;
                    JsonObject o = city(lib, style, tier, wet, out);
                    if (o != null) cities.add(o);
                    else System.out.println("PROBLEM no example of " + style.name + " " + tier.name + (wet ? " with" : " without") + " water");
                }
            }
        all.add("cities", cities);
        all.addProperty("grass", state(Mat.of("minecraft:grass_block[snowy=false]")));
        all.addProperty("sand", state(Mat.of("minecraft:sand")));
        all.addProperty("road", state(Mat.of("minecraft:gray_concrete")));
        all.addProperty("cells", pack(Arrays.copyOf(cells, used)));

        List<short[]> quads = new ArrayList<>();
        JsonArray list = new JsonArray();
       for (int i = 0; i < order.size(); i++) {
            Mat m = order.get(i);
            Shape s = shape(m);
            JsonArray a = new JsonArray();
            a.add(m.key); a.add(quads.size()); a.add(s.quads.size());
            a.add(m.kind == Mat.Kind.GLASS || m.kind == Mat.Kind.LIQUID ? 1 : 0);
            list.add(a);
            quads.addAll(s.quads);
        }
        all.add("states", list);
        short[] flat = new short[quads.size() * 22];
        for (int i = 0; i < quads.size(); i++) System.arraycopy(quads.get(i), 0, flat, i * 22, 22);
        all.addProperty("quads", pack(flat));
        BufferedImage im = new BufferedImage(512, (layers.size() + 31) / 32 * 16, BufferedImage.TYPE_INT_ARGB);
        layers.forEach((t, i) -> im.setRGB(i % 32 * 16, i / 32 * 16, 16, 16, t.array(), 0, 16));
        ByteArrayOutputStream png = new ByteArrayOutputStream();
        ImageIO.write(im, "png", png);
        all.addProperty("textures", layers.size());
        all.addProperty("image", Base64.getEncoder().encodeToString(png.toByteArray()));
        Files.writeString(out.resolve("maket.json"), new Gson().toJson(all));
        System.out.printf("%d buildings, %d cities, %d block states, %d quads, %d textures, %d cells%n", buildings.size(), cities.size(), order.size(), quads.size(), layers.size(), used);
        if (!iso.unknown.isEmpty()) System.out.println("WITHOUT TEXTURE " + iso.unknown);
    }
}
