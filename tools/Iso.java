import com.google.gson.*;
import dev.tmoa.cities.core.Mat;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.IntStream;
import java.util.zip.*;

/** Draws a block grid as a textured picture without starting the game. Shapes are simplified. */
final class Iso {
    static final float[] CUBE = {0, 0, 0, 1, 1, 1};
    static final int[] MISSING = new int[256];
    static { Arrays.fill(MISSING, 0xFFFF00FF); }
    final Map<String, ZipFile> packs = new HashMap<>();
    final Map<Mat, Look> looks = new ConcurrentHashMap<>();
    final Map<String, int[]> textures = new ConcurrentHashMap<>();
    final Set<String> unknown = ConcurrentHashMap.newKeySet();

    /** One box of a block model, already turned the way the block state says. */
    static final class Elem {
        float[] from, to;
        final float[] lo = new float[3], hi = new float[3];
        final int[][] tex = new int[6][];
        final float[][] uv = new float[6][];
        int rx, ry;

        /** World to model space. */
        void back(double[] p) {
            for (int i = 0; i < ry; i++) { double x = p[0]; p[0] = p[2]; p[2] = 1 - x; }
            for (int i = 0; i < rx; i++) { double y = p[1]; p[1] = 1 - p[2]; p[2] = y; }
        }

        int color(double[] world, int axis, double dir) {
            double[] q = world.clone(), n = {.5, .5, .5};
            n[axis] += dir > 0 ? -.5 : .5;
            back(q); back(n);
            int a = Math.abs(n[0] - .5) > .4 ? 0 : Math.abs(n[1] - .5) > .4 ? 1 : 2, f = a * 2 + (n[a] > .5 ? 1 : 0);
            if (tex[f] == null) return 0;
            double[] s = new double[3];
            for (int i = 0; i < 3; i++) s[i] = to[i] == from[i] ? 0 : Math.max(0, Math.min(1, (q[i] - from[i]) / (to[i] - from[i])));
            double u = f == 0 ? s[2] : f == 1 ? 1 - s[2] : f == 4 ? 1 - s[0] : s[0], v = f == 2 ? 1 - s[2] : f == 3 ? s[2] : 1 - s[1];
            float[] r = uv[f];
            int tx = Math.max(0, Math.min(15, (int) Math.floor(r[0] + (r[2] - r[0]) * u - 1e-4))), ty = Math.max(0, Math.min(15, (int) Math.floor(r[1] + (r[3] - r[1]) * v - 1e-4)));
            return tex[f][ty * 16 + tx];
        }
    }

    static final List<String> FACES = List.of("west", "east", "down", "up", "north", "south");

    void model(Mat m, JsonObject apply, List<Elem> out) {
        String name = apply.get("model").getAsString();
        Map<String, String> tex = new LinkedHashMap<>();
        JsonArray elements = null;
        for (int i = 0; name != null && i < 10; i++) {
            JsonObject j = json(name, "models/");
            if (j == null) break;
            if (j.has("textures")) j.getAsJsonObject("textures").entrySet().forEach(e -> { if (e.getValue().isJsonPrimitive()) tex.putIfAbsent(e.getKey(), e.getValue().getAsString()); });
            if (elements == null && j.has("elements")) elements = j.getAsJsonArray("elements");
            name = j.has("parent") ? j.get("parent").getAsString() : null;
        }
        if (elements == null) return;
        for (JsonElement el : elements) {
            JsonObject o = el.getAsJsonObject();
            Elem e = new Elem();
            e.from = vec(o.getAsJsonArray("from")); e.to = vec(o.getAsJsonArray("to"));
            e.rx = apply.has("x") ? Math.floorMod(apply.get("x").getAsInt() / 90, 4) : 0;
            e.ry = apply.has("y") ? Math.floorMod(apply.get("y").getAsInt() / 90, 4) : 0;
            for (var f : o.getAsJsonObject("faces").entrySet()) {
                int k = FACES.indexOf(f.getKey());
                JsonObject face = f.getValue().getAsJsonObject();
                String id = face.get("texture").getAsString();
                for (int i = 0; id != null && id.startsWith("#") && i < 8; i++) id = tex.get(id.substring(1));
                if (k < 0 || id == null) continue;
                e.tex[k] = face.has("tintindex") || m.id.endsWith("vine") ? tinted(m, id) : texture(id);
                if (face.has("uv")) { JsonArray a = face.getAsJsonArray("uv"); e.uv[k] = new float[] {a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat(), a.get(3).getAsFloat()}; }
                else {
                    float x0 = e.from[0] * 16, y0 = e.from[1] * 16, z0 = e.from[2] * 16, x1 = e.to[0] * 16, y1 = e.to[1] * 16, z1 = e.to[2] * 16;
                    e.uv[k] = k == 0 ? new float[] {z0, 16 - y1, z1, 16 - y0} : k == 1 ? new float[] {16 - z1, 16 - y1, 16 - z0, 16 - y0} : k == 2 ? new float[] {x0, 16 - z1, x1, 16 - z0}
                            : k == 3 ? new float[] {x0, z0, x1, z1} : k == 4 ? new float[] {16 - x1, 16 - y1, 16 - x0, 16 - y0} : new float[] {x0, 16 - y1, x1, 16 - y0};
                }
            }
            float[] a = e.from.clone(), b = e.to.clone();
            for (int i = 0; i < e.rx; i++) for (float[] q : new float[][] {a, b}) { float y = q[1]; q[1] = q[2]; q[2] = 1 - y; }
            for (int i = 0; i < e.ry; i++) for (float[] q : new float[][] {a, b}) { float x = q[0]; q[0] = 1 - q[2]; q[2] = x; }
            for (int i = 0; i < 3; i++) { e.lo[i] = Math.min(a[i], b[i]); e.hi[i] = Math.max(a[i], b[i]); if (e.hi[i] - e.lo[i] < .01F) e.hi[i] = e.lo[i] + .01F; }
            out.add(e);
        }
    }

    static float[] vec(JsonArray a) { return new float[] {a.get(0).getAsFloat() / 16, a.get(1).getAsFloat() / 16, a.get(2).getAsFloat() / 16}; }

    static boolean when(JsonObject w, Mat m) {
        if (w.has("OR")) { for (JsonElement e : w.getAsJsonArray("OR")) if (when(e.getAsJsonObject(), m)) return true; return false; }
        if (w.has("AND")) { for (JsonElement e : w.getAsJsonArray("AND")) if (!when(e.getAsJsonObject(), m)) return false; return true; }
        for (var e : w.entrySet()) if (!Arrays.asList(e.getValue().getAsString().split("\\|")).contains(m.props.getOrDefault(e.getKey(), "false"))) return false;
        return true;
    }

    static JsonObject single(JsonElement e) { return e.isJsonArray() ? e.getAsJsonArray().get(0).getAsJsonObject() : e.getAsJsonObject(); }

    static final class Look {
        Elem[] elems = {};
        float[][] boxes;
        int[] top, side, bottom, front;
        int facing = -1;
        boolean see;
    }

    Iso(Path vanilla, Path mods) throws IOException {
        List<Path> jars = new ArrayList<>();
        jars.add(vanilla);
        for (Path folder : List.of(mods, Path.of("tmoa-mods/cities/extra-mods"))) {
            if (Files.isDirectory(folder)) try (DirectoryStream<Path> s = Files.newDirectoryStream(folder, "*.jar")) { s.forEach(jars::add); }
        }
        for (Path p : jars) {
            ZipFile z = new ZipFile(p.toFile());
            Set<String> spaces = new HashSet<>();
            z.stream().forEach(e -> {
                String n = e.getName();
                if (n.startsWith("assets/") && n.contains("/blockstates/")) spaces.add(n.split("/")[1]);
            });
            for (String s : spaces) packs.putIfAbsent(s, z);
        }
    }

    byte[] read(String space, String path) {
        ZipFile z = packs.get(space);
        try {
            ZipEntry e = z == null ? null : z.getEntry("assets/" + space + "/" + path);
            if (e == null) return null;
            try (InputStream in = z.getInputStream(e)) { return in.readAllBytes(); }
        } catch (IOException e) { return null; }
    }

    JsonObject json(String id, String folder) {
        String[] p = id.contains(":") ? id.split(":") : new String[] {"minecraft", id};
        byte[] b = read(p[0], folder + p[1] + ".json");
        try { return b == null ? null : JsonParser.parseString(new String(b, StandardCharsets.UTF_8)).getAsJsonObject(); }
        catch (RuntimeException e) { return null; }
    }

    int[] texture(String id) {
        return textures.computeIfAbsent(id, k -> {
            String[] p = k.contains(":") ? k.split(":") : new String[] {"minecraft", k};
            byte[] b = read(p[0], "textures/" + p[1] + ".png");
            if (b == null) return MISSING;
            try {
                BufferedImage im = ImageIO.read(new ByteArrayInputStream(b));
                int w = im.getWidth();
                int[] out = new int[256];
                for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) out[y * 16 + x] = im.getRGB(x * w / 16, Math.min(im.getHeight() - 1, y * w / 16));
                return out;
            } catch (IOException e) { return MISSING; }
        });
    }

    static String firstModel(JsonElement e) {
        if (e == null) return null;
        if (e.isJsonArray()) return e.getAsJsonArray().isEmpty() ? null : firstModel(e.getAsJsonArray().get(0));
        return e.getAsJsonObject().has("model") ? e.getAsJsonObject().get("model").getAsString() : null;
    }

    Look look(Mat m) {
        return looks.computeIfAbsent(m, k -> {
            Look l = new Look();
            JsonObject state = json(k.id, "blockstates/");
            String model = null;
            JsonObject chosen = null;
            List<Elem> elems = new ArrayList<>();
            if (state != null && state.has("variants")) {
                int best = -1;
                for (var v : state.getAsJsonObject("variants").entrySet()) {
                    int score = 0; boolean ok = true;
                    for (String p : v.getKey().split(",")) {
                        String[] kv = p.split("=");
                        if (kv.length < 2) continue;
                        String have = k.props.get(kv[0]);
                        if (kv[1].equals(have)) score += 2; else if (have != null) ok = false;
                    }
                    if (ok && score > best) { best = score; model = firstModel(v.getValue()); chosen = single(v.getValue()); }
                }
                if (chosen != null) model(k, chosen, elems);
            } else if (state != null && state.has("multipart")) {
                model = firstModel(state.getAsJsonArray("multipart").get(0).getAsJsonObject().get("apply"));
                for (JsonElement e : state.getAsJsonArray("multipart")) {
                    JsonObject part = e.getAsJsonObject();
                    if (!part.has("when") || when(part.getAsJsonObject("when"), k)) model(k, single(part.get("apply")), elems);
                }
            }
            l.elems = elems.toArray(new Elem[0]);
            Map<String, String> tex = new LinkedHashMap<>();
            for (int i = 0; model != null && i < 8; i++) {
                JsonObject j = json(model, "models/");
                if (j == null) break;
                if (j.has("textures")) j.getAsJsonObject("textures").entrySet().forEach(e -> {
                    JsonElement v = e.getValue();
                    if (v.isJsonPrimitive()) tex.putIfAbsent(e.getKey(), v.getAsString());
                });
                model = j.has("parent") ? j.get("parent").getAsString() : null;
            }
            if (tex.isEmpty()) unknown.add(k.id);
            String side = pick(tex, "side", "all", "wall", "texture", "pane", "front", "cross", "plant", "particle", "end");
            l.side = tinted(k, side);
            l.top = tinted(k, pick(tex, "top", "up", "end", "all", "texture", "particle", "side"));
            l.bottom = tinted(k, pick(tex, "bottom", "down", "end", "all", "texture", "particle", "side"));
            String front = tex.containsKey("front") ? pick(tex, "front") : null;
            l.front = front == null ? l.side : tinted(k, front);
            l.facing = facing(k.props.get("facing"));
            l.boxes = boxes(k);
            l.see = l.boxes.length != 1 || l.boxes[0][0] > 0 || l.boxes[0][3] < 1 || l.boxes[0][1] > 0 || l.boxes[0][4] < 1 || l.boxes[0][2] > 0 || l.boxes[0][5] < 1;
            return l;
        });
    }

    static String pick(Map<String, String> tex, String... names) {
        for (String n : names) {
            String v = tex.get(n);
            for (int i = 0; v != null && v.startsWith("#") && i < 8; i++) v = tex.get(v.substring(1));
            if (v != null && !v.startsWith("#")) return v;
        }
        for (String v : tex.values()) if (!v.startsWith("#")) return v;
        return null;
    }

    int[] tinted(Mat m, String id) {
        if (id == null) return MISSING;
        int[] t = texture(id);
        int tint = m.id.endsWith("grass_block") && id.endsWith("_top") || m.id.endsWith("short_grass") || m.id.endsWith("tall_grass") || m.id.endsWith("fern") ? 0x7FB24A
                : m.id.endsWith("spruce_leaves") ? 0x4F7A4F : m.id.endsWith("oak_leaves") || m.id.endsWith("vine") || m.id.endsWith("jungle_leaves") ? 0x5F9A2C
                : m.id.endsWith("birch_leaves") ? 0x80A755 : m.id.equals("minecraft:water") ? 0x3F76E4 : 0xFFFFFF;
        if (tint == 0xFFFFFF) return t;
        int[] out = new int[256];
        for (int i = 0; i < 256; i++) {
            int c = t[i];
            out[i] = c & 0xFF000000 | (c >> 16 & 255) * (tint >> 16) / 255 << 16 | (c >> 8 & 255) * (tint >> 8 & 255) / 255 << 8 | (c & 255) * (tint & 255) / 255;
        }
        return out;
    }

    static int facing(String f) { return f == null ? -1 : List.of("north", "east", "south", "west").indexOf(f); }

    static float[][] boxes(Mat m) {
        String n = m.id.substring(m.id.indexOf(':') + 1);
        String half = m.props.getOrDefault("half", "bottom"), type = m.props.getOrDefault("type", "bottom");
        int f = facing(m.props.get("facing"));
        if (n.endsWith("_slab")) return type.equals("double") ? cube() : type.equals("top") ? one(0, .5, 0, 1, 1, 1) : one(0, 0, 0, 1, .5, 1);
        if (n.endsWith("_stairs") && !n.contains("catwalk")) {
            double lo = half.equals("top") ? .5 : 0, hi = half.equals("top") ? 0 : .5;
            float[] step = f == 0 ? b(0, hi, 0, 1, hi + .5, .5) : f == 1 ? b(.5, hi, 0, 1, hi + .5, 1) : f == 2 ? b(0, hi, .5, 1, hi + .5, 1) : b(0, hi, 0, .5, hi + .5, 1);
            return new float[][] {b(0, lo, 0, 1, lo + .5, 1), step};
        }
        if (n.endsWith("carpet") || n.endsWith("rail") || n.endsWith("plate") || n.equals("snow")) return one(0, 0, 0, 1, .08, 1);
        if (n.endsWith("_door")) { boolean o = "true".equals(m.props.get("open")); int s = o ? (f + ("left".equals(m.props.get("hinge")) ? 1 : 3)) & 3 : f; return slabOn((s + 2) & 3, .19); }
        if (n.endsWith("trapdoor")) return "true".equals(m.props.get("open")) ? slabOn((f + 2) & 3, .19) : half.equals("top") ? one(0, .81, 0, 1, 1, 1) : one(0, 0, 0, 1, .19, 1);
        if (n.equals("ladder") || n.endsWith("wall_sign") || n.endsWith("railing")) return slabOn(n.endsWith("railing") ? f : (f + 2) & 3, .1);
        if (n.equals("vine")) {
            List<float[]> l = new ArrayList<>();
            for (int s = 0; s < 4; s++) if ("true".equals(m.props.get(List.of("north", "east", "south", "west").get(s)))) l.add(slabOn(s, .06)[0]);
            return l.isEmpty() ? one(0, .94, 0, 1, 1, 1) : l.toArray(new float[0][]);
        }
        if (n.endsWith("_pane") || n.endsWith("_bars") || n.endsWith("_fence") || n.endsWith("_wall")) {
            double r = n.endsWith("_wall") ? .25 : n.endsWith("_fence") ? .125 : .0625, h = n.endsWith("_wall") ? .85 : 1;
            List<float[]> l = new ArrayList<>();
            l.add(b(.5 - r, 0, .5 - r, .5 + r, 1, .5 + r));
            r *= .75;
            if (on(m, "north")) l.add(b(.5 - r, 0, 0, .5 + r, h, .5));
            if (on(m, "south")) l.add(b(.5 - r, 0, .5, .5 + r, h, 1));
            if (on(m, "west")) l.add(b(0, 0, .5 - r, .5, h, .5 + r));
            if (on(m, "east")) l.add(b(.5, 0, .5 - r, 1, h, .5 + r));
            return l.toArray(new float[0][]);
        }
        if (n.endsWith("_bed")) return one(0, .1, 0, 1, .56, 1);
        if (n.equals("chain") || n.endsWith("rod") || n.endsWith("lightning_rod") || n.endsWith("_post") || n.endsWith("lamp_shaft") || n.endsWith("lamp_foot")) {
            String a = m.props.getOrDefault("axis", f == 0 || f == 2 ? "z" : f > 0 ? "x" : "y");
            return a.equals("x") ? one(0, .42, .42, 1, .58, .58) : a.equals("z") ? one(.42, .42, 0, .58, .58, 1) : one(.42, 0, .42, .58, 1, .58);
        }
        if (n.endsWith("lantern")) return one(.31, 0, .31, .69, .56, .69);
        if (n.endsWith("button") || n.endsWith("torch") || n.endsWith("candle")) return one(.4, 0, .4, .6, .6, .6);
        if (n.endsWith("chair") || n.endsWith("sofa") || n.endsWith("pouf") || n.endsWith("stool")) return one(.06, 0, .06, .94, .6, .94);
        if (n.endsWith("_table") && !n.contains("crafting") && !n.contains("smithing") && !n.contains("cartography") && !n.contains("fletching"))
            return new float[][] {b(0, .85, 0, 1, 1, 1), b(.4, 0, .4, .6, .85, .6)};
        if (n.equals("short_grass") || n.equals("tall_grass") || n.endsWith("fern") || n.endsWith("bush") || n.endsWith("_sapling") || n.equals("cobweb") || n.equals("sugar_cane")
                || n.endsWith("dandelion") || n.endsWith("poppy") || n.endsWith("daisy") || n.endsWith("cornflower") || n.endsWith("tulip") || n.equals("wheat"))
            return new float[][] {b(.49, 0, 0, .51, 1, 1), b(0, 0, .49, 1, 1, .51)};
        if (n.equals("water")) return one(0, 0, 0, 1, .88, 1);
        return cube();
    }

    static boolean on(Mat m, String side) { String v = m.props.get(side); return v != null && !v.equals("false") && !v.equals("none"); }
    static float[] b(double... v) { float[] o = new float[6]; for (int i = 0; i < 6; i++) o[i] = (float) v[i]; return o; }
    static float[][] one(double... v) { return new float[][] {b(v)}; }
    static float[][] cube() { return one(0, 0, 0, 1, 1, 1); }
    static float[][] slabOn(int side, double t) {
        return side == 0 ? one(0, 0, 0, 1, 1, t) : side == 1 ? one(1 - t, 0, 0, 1, 1, 1) : side == 2 ? one(0, 0, 1 - t, 1, 1, 1) : one(0, 0, 0, t, 1, 1);
    }

    interface Grid { Mat at(int x, int y, int z); }

    /**
     * Orthographic picture. yaw 0 looks south, so it shows the north face; pitch in degrees looks down.
     * scale is pixels per block.
     */
    BufferedImage draw(Grid g, int sx, int sy, int sz, double yaw, double pitch, double scale) {
        double cy = Math.cos(Math.toRadians(yaw)), syaw = Math.sin(Math.toRadians(yaw)), cp = Math.cos(Math.toRadians(pitch)), sp = Math.sin(Math.toRadians(pitch));
        double[] dir = {syaw * cp, -sp, cy * cp}, right = {-cy, 0, syaw}, up = {syaw * sp, cp, cy * sp};
        double minU = 1e9, maxU = -1e9, minV = 1e9, maxV = -1e9;
        for (int i = 0; i < 8; i++) {
            double x = (i & 1) * sx, y = (i >> 1 & 1) * sy, z = (i >> 2) * sz;
            double u = x * right[0] + z * right[2], v = x * up[0] + y * up[1] + z * up[2];
            minU = Math.min(minU, u); maxU = Math.max(maxU, u); minV = Math.min(minV, v); maxV = Math.max(maxV, v);
        }
        int w = (int) ((maxU - minU) * scale) + 8, h = (int) ((maxV - minV) * scale) + 8;
        BufferedImage im = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        double far = sx + sy + sz + 10, u0 = minU, v1 = maxV;
        IntStream.range(0, h).parallel().forEach(py -> {
            for (int px = 0; px < w; px++) {
                double u = u0 + (px - 4) / scale, v = v1 - (py - 4) / scale;
                double[] o = new double[3];
                for (int a = 0; a < 3; a++) o[a] = right[a] * u + up[a] * v - dir[a] * far;
                im.setRGB(px, py, trace(g, sx, sy, sz, o, dir, py * 100 / h));
            }
        });
        return im;
    }

    int trace(Grid g, int sx, int sy, int sz, double[] o, double[] d, int sky) {
        int background = 0xC8D8E8 - (sky / 3) * 0x010101;
        int[] n = {sx, sy, sz};
        double t0 = 0, t1 = 1e9;
        for (int a = 0; a < 3; a++) {
            if (Math.abs(d[a]) < 1e-9) { if (o[a] < 0 || o[a] >= n[a]) return background; continue; }
            double p = (0 - o[a]) / d[a], q = (n[a] - o[a]) / d[a];
            t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q));
        }
        if (t0 >= t1) return background;
        double t = t0 + 1e-6;
        int[] c = new int[3], s = new int[3];
        double[] tm = new double[3], td = new double[3];
        for (int a = 0; a < 3; a++) {
            double p = o[a] + d[a] * t;
            c[a] = Math.max(0, Math.min(n[a] - 1, (int) Math.floor(p)));
            s[a] = d[a] > 0 ? 1 : -1;
            td[a] = Math.abs(d[a]) < 1e-9 ? 1e18 : Math.abs(1 / d[a]);
            tm[a] = Math.abs(d[a]) < 1e-9 ? 1e18 : (c[a] + (d[a] > 0 ? 1 : 0) - o[a]) / d[a];
        }
        double cr = 0, cg = 0, cb = 0, clear = 1;
        while (true) {
            Mat m = g.at(c[0], c[1], c[2]);
            if (m != null && !m.isAir()) {
                Look l = look(m);
                double best = 1e18; int face = 0; float[] hit = null; int color = 0;
                for (Elem e : l.elems) {
                    double a0 = -1e18, a1 = 1e18; int f = 0;
                    for (int a = 0; a < 3; a++) {
                        if (Math.abs(d[a]) < 1e-9) { double q = o[a] - c[a]; if (q < e.lo[a] || q > e.hi[a]) { a0 = 1e18; } continue; }
                        double p = (c[a] + e.lo[a] - o[a]) / d[a], q = (c[a] + e.hi[a] - o[a]) / d[a];
                        if (Math.min(p, q) > a0) { a0 = Math.min(p, q); f = a; }
                        a1 = Math.min(a1, Math.max(p, q));
                    }
                    if (a0 <= a1 && a0 < best) {
                        int col = e.color(new double[] {o[0] + d[0] * a0 - c[0], o[1] + d[1] * a0 - c[1], o[2] + d[2] * a0 - c[2]}, f, d[f]);
                        if (col >>> 24 > 24) { best = a0; face = f; hit = CUBE; color = col; }
                    }
                }
                if (l.elems.length == 0) for (float[] b : l.boxes) {
                    double a0 = -1e18, a1 = 1e18; int f = 0;
                    for (int a = 0; a < 3; a++) {
                        if (Math.abs(d[a]) < 1e-9) { double q = o[a] - c[a]; if (q < b[a] || q > b[a + 3]) { a0 = 1e18; } continue; }
                        double p = (c[a] + b[a] - o[a]) / d[a], q = (c[a] + b[a + 3] - o[a]) / d[a];
                        double lo = Math.min(p, q), hi = Math.max(p, q);
                        if (lo > a0) { a0 = lo; f = a; }
                        a1 = Math.min(a1, hi);
                    }
                    if (a0 <= a1 && a0 < best) {
                        double x = o[0] + d[0] * a0 - c[0], y = o[1] + d[1] * a0 - c[1], z = o[2] + d[2] * a0 - c[2];
                        int tx, ty; int[] tex;
                        if (f == 1) { tx = i16(x); ty = i16(z); tex = d[1] < 0 ? l.top : l.bottom; }
                        else { tx = i16(f == 0 ? z : x); ty = i16(1 - y); int side = f == 0 ? (d[0] > 0 ? 3 : 1) : (d[2] > 0 ? 0 : 2); tex = side == l.facing ? l.front : l.side; }
                        int col = tex[ty * 16 + tx];
                        if (col >>> 24 > 24) { best = a0; face = f; hit = b; color = col; }
                    }
                }
                if (hit != null) {
                    double shade = face == 1 ? 1 : face == 0 ? .62 : .8, alpha = m.kind == Mat.Kind.GLASS || m.kind == Mat.Kind.LIQUID ? Math.max(.45, (color >>> 24) / 255.0) : 1;
                    if (face == 1 && c[1] + 1 < sy) {
                        int occluders = 0;
                        for (int k = 1; k < 9 && c[1] + k < sy; k++) {
                            int ax = c[0] - k, az = c[2] - k / 2;
                            if (ax < 0 || az < 0) break;
                            Mat q = g.at(ax, c[1] + k, az);
                            if (q != null && q.isSolid()) { occluders = 1; break; }
                        }
                        if (occluders > 0) shade = .7;
                    }
                    cr += clear * alpha * (color >> 16 & 255) * shade; cg += clear * alpha * (color >> 8 & 255) * shade; cb += clear * alpha * (color & 255) * shade;
                    clear *= 1 - alpha;
                    if (clear < .05) break;
                }
            }
            int a = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2);
            c[a] += s[a];
            if (c[a] < 0 || c[a] >= n[a]) break;
            tm[a] += td[a];
        }
        cr += clear * (background >> 16 & 255); cg += clear * (background >> 8 & 255); cb += clear * (background & 255);
        return (int) Math.min(255, cr) << 16 | (int) Math.min(255, cg) << 8 | (int) Math.min(255, cb);
    }

    static int i16(double v) { return Math.max(0, Math.min(15, (int) (v * 16))); }
}
