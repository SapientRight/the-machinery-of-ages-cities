import com.google.gson.*;
import dev.tmoa.cities.core.*;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;
import java.util.zip.GZIPInputStream;

/** Loads the module's data from the source folder, the way the game loads it from the jar. */
final class Data {
    static Library library(Path data) throws IOException {
        return library(data, files(data), Map.of());
    }

    /** All data files by "kind/name". */
    static Map<String, JsonObject> files(Path data) throws IOException {
        Map<String, JsonObject> files = new HashMap<>();
        Path root = data.resolve("cities");
        try (Stream<Path> s = Files.walk(root)) {
            for (Path p : (Iterable<Path>) s.filter(x -> x.toString().endsWith(".json"))::iterator) {
                String name = root.relativize(p).toString().replace('\\', '/');
                files.put(name.substring(0, name.length() - 5), JsonParser.parseString(Files.readString(p)).getAsJsonObject());
            }
        }
        return files;
    }

    /** The library of these files; {@code made} holds building parts that are in no file. */
    static Library library(Path data, Map<String, JsonObject> files, Map<String, Template> made) {
        Map<String, Template> cache = new HashMap<>(made);
        return Library.read(files, id -> cache.computeIfAbsent(id, k -> template(data.resolve("structure/" + k.substring(k.indexOf(':') + 1) + ".nbt"))));
    }

    @SuppressWarnings("unchecked")
    static Template template(Path file) {
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(file))))) {
            in.readByte();
            in.readUTF();
            Map<String, Object> root = (Map<String, Object>) read(in, 10);
            List<Integer> size = (List<Integer>) root.get("size");
            Template t = new Template(size.get(0), size.get(1), size.get(2));
            List<Mat> palette = new ArrayList<>();
            for (Object o : (List<Object>) root.get("palette")) {
                Map<String, Object> m = (Map<String, Object>) o;
                TreeMap<String, String> props = new TreeMap<>();
                if (m.get("Properties") != null) ((Map<String, Object>) m.get("Properties")).forEach((k, v) -> props.put(k, (String) v));
                palette.add(Mat.of((String) m.get("Name"), props));
            }
            for (Object o : (List<Object>) root.get("blocks")) {
                Map<String, Object> m = (Map<String, Object>) o;
                List<Integer> pos = (List<Integer>) m.get("pos");
                Mat mat = palette.get((Integer) m.get("state"));
                if (!mat.id.equals("minecraft:structure_void")) t.set(pos.get(0), pos.get(1), pos.get(2), mat);
                if (mat.kind == Mat.Kind.CONTAINER && m.get("nbt") instanceof Map<?, ?> nbt && Template.kind(String.valueOf(nbt.get("CustomName"))) != null)
                    t.data.put(t.index(pos.get(0), pos.get(1), pos.get(2)), Template.kind(String.valueOf(nbt.get("CustomName"))));
            }
            return t;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static Object read(DataInputStream in, int type) throws IOException {
        switch (type) {
            case 1: return in.readByte();
            case 2: return in.readShort();
            case 3: return in.readInt();
            case 4: return in.readLong();
            case 5: return in.readFloat();
            case 6: return in.readDouble();
            case 7: return in.readNBytes(in.readInt());
            case 8: return in.readUTF();
            case 9: {
                int kind = in.readByte(), n = in.readInt();
                List<Object> list = new ArrayList<>(n);
                for (int i = 0; i < n; i++) list.add(read(in, kind));
                return list;
            }
            case 10: {
                Map<String, Object> map = new HashMap<>();
                for (int k = in.readByte(); k != 0; k = in.readByte()) map.put(in.readUTF(), read(in, k));
                return map;
            }
            case 11: { int n = in.readInt(); int[] a = new int[n]; for (int i = 0; i < n; i++) a[i] = in.readInt(); return a; }
            case 12: { int n = in.readInt(); long[] a = new long[n]; for (int i = 0; i < n; i++) a[i] = in.readLong(); return a; }
            default: throw new IOException("tag " + type);
        }
    }
}
