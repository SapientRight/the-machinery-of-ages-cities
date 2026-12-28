package dev.tmoa.cities.design;

import com.google.gson.JsonElement;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import com.google.gson.JsonPrimitive;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Slicer;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.world.Templates;
import net.minecraft.SharedConstants;
import net.minecraft.nbt.ByteArrayTag;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.ShortTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.nbt.visitors.CollectFields;
import net.minecraft.nbt.visitors.FieldSelector;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.util.datafix.DataFixers;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.function.Predicate;
import java.util.zip.GZIPInputStream;

/**
 * A file with a whole building: a schematic of WorldEdit (the Sponge format, versions 2 and 3) or a structure file of the
 * game, which Create writes as well. Such files come from strangers, so sizes are read and checked before anything else
 * is unpacked, and only blocks and the texts of signs are taken.
 *
 * @param blocks  the building without the empty space around it
 * @param missing ids of blocks this game does not know; there is air in their place
 * @param dropped how many blocks were left out because they run commands or lead elsewhere
 */
record Schematic(Template blocks, Set<String> missing, int dropped) {
    /** Largest file, largest content, longest side and most blocks that are read. */
    private static final int FILE = 32 << 20, UNPACKED = 192 << 20, SIDE = 512, CELLS = 8_000_000;
    private static final long MEMORY = 512L << 20;
    /** First version of the game that names blocks the way it does today (1.13). */
    private static final int FLATTENED = 1519;

    /** Palette, one index per cell (-1 for nothing), and block data in the form of a structure file. */
    private record Raw(int w, int h, int d, ListTag palette, int[] cells, ListTag data, int version) {
    }

    /** @param known whether the game has a block; @param barred whether a block must not be taken over */
    static Schematic read(Path file, Predicate<String> known, Predicate<String> barred) {
        String name = file.getFileName().toString().toLowerCase(Locale.ROOT);
        if (name.endsWith(".schematic")) {
            throw new DesignException("old_schematic");
        }
        try {
            if (Files.size(file) > FILE) {
                throw new DesignException("file_too_large", FILE >> 20);
            }
            return taken(updated(name.endsWith(".nbt") ? structure(file) : sponge(file)), known, barred);
        } catch (DesignException e) {
            throw e;
        } catch (IOException | RuntimeException e) {
            throw new DesignException("unreadable", String.valueOf(e.getMessage()));
        }
    }

    // ------------------------------------------------------ files

    /** Ends with an error when a small file unpacks to far more than any building needs. */
    private static final class Limited extends FilterInputStream {
        private long left = UNPACKED;

        Limited(InputStream in) {
            super(in);
        }

        private int count(int n) {
            left -= Math.max(0, n);
            if (left < 0) {
                throw new DesignException("too_much_inside", UNPACKED >> 20);
            }
            return n;
        }

        @Override
        public int read() throws IOException {
            int b = super.read();
            count(b < 0 ? 0 : 1);
            return b;
        }

        @Override
        public int read(byte[] to, int from, int length) throws IOException {
            return count(super.read(to, from, length));
        }

        @Override
        public long skip(long n) throws IOException {
            long done = super.skip(n);
            count((int) Math.min(Integer.MAX_VALUE, done));
            return done;
        }
    }

    private static DataInputStream open(Path file) throws IOException {
        InputStream in = Files.newInputStream(file);
        try {
            return new DataInputStream(new BufferedInputStream(new Limited(new GZIPInputStream(in, 1 << 16)), 1 << 16));
        } catch (IOException e) {
            in.close();
            throw e;
        }
    }

    /** Only some fields of the file, without keeping the rest. */
    private static CompoundTag glance(Path file, FieldSelector... fields) throws IOException {
        CollectFields visitor = new CollectFields(fields);
        try (DataInputStream in = open(file)) {
            NbtIo.parse(in, visitor, NbtAccounter.create(MEMORY));
        }
        return visitor.getResult() instanceof CompoundTag tag ? tag : new CompoundTag();
    }

    private static CompoundTag whole(Path file) throws IOException {
        try (DataInputStream in = open(file)) {
            return NbtIo.read(in, NbtAccounter.create(MEMORY));
        }
    }

    private static int cells(int w, int h, int d) {
        if (w < 1 || h < 1 || d < 1) {
            throw new DesignException("no_structure");
        }
        if (w > SIDE || h > SIDE || d > SIDE || (long) w * h * d > CELLS) {
            throw new DesignException("whole_too_large", w, h, d);
        }
        return w * h * d;
    }

    // ------------------------------------------------------ the two formats

    private static Raw sponge(Path file) throws IOException {
        List<FieldSelector> fields = new ArrayList<>();
        fields.add(new FieldSelector(IntTag.TYPE, "Version"));
        fields.add(new FieldSelector("Schematic", IntTag.TYPE, "Version"));
        for (String side : new String[] {"Width", "Height", "Length"}) {
            fields.add(new FieldSelector(ShortTag.TYPE, side));
            fields.add(new FieldSelector("Schematic", ShortTag.TYPE, side));
        }
        CompoundTag head = inner(glance(file, fields.toArray(FieldSelector[]::new)));
        int version = head.getInt("Version");
        if (version == 0) {
            throw new DesignException("no_structure");
        }
        if (version != 2 && version != 3) {
            throw new DesignException("schematic_version", version);
        }
        int w = side(head, "Width"), h = side(head, "Height"), d = side(head, "Length"), n = cells(w, h, d);

        CompoundTag tag = inner(whole(file)), blocks = version == 3 ? tag.getCompound("Blocks") : tag;
        CompoundTag names = blocks.getCompound("Palette");
        ListTag palette = new ListTag();
        for (int i = 0; i < names.size(); i++) {
            palette.add(new CompoundTag());
        }
        for (String key : names.getAllKeys()) {
            int at = names.getInt(key);
            if (at < 0 || at >= names.size() || !palette.getCompound(at).isEmpty()) {
                throw new DesignException("broken_schematic");
            }
            palette.set(at, state(key));
        }
        ListTag data = new ListTag();
        for (Tag entry : blocks.getList("BlockEntities", Tag.TAG_COMPOUND)) {
            CompoundTag old = (CompoundTag) entry;
            int[] pos = old.getIntArray("Pos");
            if (pos.length != 3) {
                continue;
            }
            CompoundTag nbt = version == 3 ? old.getCompound("Data").copy() : old.copy();
            nbt.remove("Pos");
            nbt.remove("Id");
            nbt.putString("id", old.getString("Id"));
            data.add(entry(pos[0], pos[1], pos[2], nbt));
        }
        int[] cells = unpack(blocks.getByteArray(version == 3 ? "Data" : "BlockData"), n, palette.size());
        return new Raw(w, h, d, palette, cells, data, tag.getInt("DataVersion"));
    }

    /** Version 3 wraps everything in one more compound. */
    private static CompoundTag inner(CompoundTag root) {
        return root.contains("Schematic", Tag.TAG_COMPOUND) ? root.getCompound("Schematic") : root;
    }

    private static int side(CompoundTag head, String name) {
        return head.getShort(name) & 0xFFFF;
    }

    /** Numbers of seven bits per byte, the lowest first, exactly one per cell. */
    private static int[] unpack(byte[] from, int n, int most) {
        int[] cells = new int[n];
        int at = 0;
        for (int i = 0; i < n; i++) {
            int value = 0, shift = 0;
            byte b;
            do {
                if (at >= from.length || shift > 28) {
                    throw new DesignException("broken_schematic");
                }
                b = from[at++];
                value |= (b & 127) << shift;
                shift += 7;
            } while (b < 0);
            if (value < 0 || value >= most) {
                throw new DesignException("broken_schematic");
            }
            cells[i] = value;
        }
        if (at != from.length) {
            throw new DesignException("broken_schematic");
        }
        return cells;
    }

    private static CompoundTag state(String key) {
        Mat mat = Mat.of(key);
        CompoundTag state = new CompoundTag();
        state.putString("Name", mat.id);
        if (!mat.props.isEmpty()) {
            CompoundTag props = new CompoundTag();
            mat.props.forEach(props::putString);
            state.put("Properties", props);
        }
        return state;
    }

    private static CompoundTag entry(int x, int y, int z, CompoundTag nbt) {
        CompoundTag block = new CompoundTag();
        ListTag pos = new ListTag();
        for (int v : new int[] {x, y, z}) {
            pos.add(IntTag.valueOf(v));
        }
        block.put("pos", pos);
        block.putInt("state", 0);
        block.put("nbt", nbt);
        return block;
    }

    private static Raw structure(Path file) throws IOException {
        ListTag size = glance(file, new FieldSelector(ListTag.TYPE, "size")).getList("size", Tag.TAG_INT);
        if (size.size() != 3) {
            throw new DesignException("no_structure");
        }
        int w = size.getInt(0), h = size.getInt(1), d = size.getInt(2), n = cells(w, h, d);
        CompoundTag tag = whole(file);
        ListTag palette = tag.contains("palettes", Tag.TAG_LIST) && !tag.getList("palettes", Tag.TAG_LIST).isEmpty()
                ? tag.getList("palettes", Tag.TAG_LIST).getList(0) : tag.getList("palette", Tag.TAG_COMPOUND);
        int[] cells = new int[n];
        Arrays.fill(cells, -1);
        ListTag data = new ListTag();
        for (Tag entry : tag.getList("blocks", Tag.TAG_COMPOUND)) {
            CompoundTag block = (CompoundTag) entry;
            ListTag pos = block.getList("pos", Tag.TAG_INT);
            int x = pos.getInt(0), y = pos.getInt(1), z = pos.getInt(2), state = block.getInt("state");
            if (pos.size() != 3 || x < 0 || y < 0 || z < 0 || x >= w || y >= h || z >= d || state < 0 || state >= palette.size()) {
                throw new DesignException("broken_schematic");
            }
            cells[(y * d + z) * w + x] = state;
            if (block.contains("nbt", Tag.TAG_COMPOUND)) {
                data.add(entry(x, y, z, block.getCompound("nbt")));
            }
        }
        return new Raw(w, h, d, palette, cells, data, NbtUtils.getDataVersion(tag, 500));
    }

    // ------------------------------------------------------ blocks

    /** Renames blocks and rewrites signs of older versions of the game, with the game's own rules. */
    private static Raw updated(Raw raw) {
        int now = SharedConstants.getCurrentVersion().getDataVersion().getVersion();
        if (raw.version < FLATTENED || raw.version >= now) {
            return raw;
        }
        CompoundTag tag = new CompoundTag();
        tag.put("palette", raw.palette);
        tag.put("blocks", raw.data);
        tag.put("entities", new ListTag());
        tag = DataFixTypes.STRUCTURE.updateToCurrentVersion(DataFixers.getDataFixer(), tag, raw.version);
        ListTag palette = tag.getList("palette", Tag.TAG_COMPOUND);
        return palette.size() != raw.palette.size() ? raw
                : new Raw(raw.w, raw.h, raw.d, palette, raw.cells, tag.getList("blocks", Tag.TAG_COMPOUND), now);
    }

    private static Schematic taken(Raw raw, Predicate<String> known, Predicate<String> barred) {
        Mat[] mats = new Mat[raw.palette.size()];
        boolean[] left = new boolean[mats.length];
        TreeMap<Integer, String> unknown = new TreeMap<>();
        for (int i = 0; i < mats.length; i++) {
            CompoundTag state = raw.palette.getCompound(i), props = state.getCompound("Properties");
            String id = state.getString("Name");
            TreeMap<String, String> map = new TreeMap<>();
            props.getAllKeys().forEach(k -> map.put(k, props.getString(k)));
            left[i] = barred.test(id);
            if (id.equals("minecraft:structure_void")) {
                mats[i] = null;
            } else if (left[i] || id.endsWith(":cave_air") || id.endsWith(":void_air")) {
                mats[i] = Mat.AIR;
            } else if (!known.test(id)) {
                mats[i] = Mat.AIR;
                unknown.put(i, id);
            } else {
                mats[i] = Mat.of(id, map);
            }
        }
        int dropped = 0;
        Set<String> missing = new TreeSet<>();
        for (int cell : raw.cells) {
            dropped += cell >= 0 && left[cell] ? 1 : 0;
            if (cell >= 0 && unknown.containsKey(cell)) {
                missing.add(unknown.get(cell));
            }
        }
        int[] b = Slicer.bounds(raw.w, raw.h, raw.d, i -> raw.cells[i] >= 0 && mats[raw.cells[i]] != null && !mats[raw.cells[i]].isAir());
        if (b == null) {
            throw missing.isEmpty() ? new DesignException("nothing_inside")
                    : new DesignException("only_missing", String.join(", ", missing));
        }
        int w = b[3] - b[0] + 1, h = b[4] - b[1] + 1, d = b[5] - b[2] + 1;
        if (w > Templates.WIDEST || d > Templates.WIDEST) {
            throw new DesignException("whole_too_wide", w, d, Templates.WIDEST);
        }
        Template t = new Template(w, h, d);
        for (int y = 0; y < h; y++) {
            for (int z = 0; z < d; z++) {
                for (int x = 0; x < w; x++) {
                    int cell = raw.cells[((y + b[1]) * raw.d + z + b[2]) * raw.w + x + b[0]];
                    t.set(x, y, z, cell < 0 ? null : mats[cell]);
                }
            }
        }
        for (Tag entry : raw.data) {
            CompoundTag block = (CompoundTag) entry;
            ListTag pos = block.getList("pos", Tag.TAG_INT);
            int x = pos.getInt(0) - b[0], y = pos.getInt(1) - b[1], z = pos.getInt(2) - b[2];
            Mat mat = x < 0 || y < 0 || z < 0 || x >= w || y >= h || z >= d ? null : t.get(x, y, z);
            if (mat != null && mat.kind == Mat.Kind.CONTAINER) {
                String kind = Template.kind(block.getCompound("nbt").getString("CustomName"));
                if (kind != null) {
                    t.data.put(t.index(x, y, z), kind);
                }
            } else if (mat != null && Templates.keepsData(mat.id)) {
                t.data.put(t.index(x, y, z), harmless(block.getCompound("nbt")));
            }
        }
        return new Schematic(t, missing, dropped);
    }

    /** Signs can run commands when they are clicked and pots can hold treasure. Only what is seen from outside stays. */
    private static CompoundTag harmless(CompoundTag from) {
        CompoundTag tag = new CompoundTag();
        for (String key : List.of("patterns", "sherds", "profile", "note_block_sound", "is_waxed")) {
            if (from.contains(key)) {
                tag.put(key, from.get(key).copy());
            }
        }
        for (String side : List.of("front_text", "back_text")) {
            if (from.contains(side, Tag.TAG_COMPOUND)) {
                CompoundTag old = from.getCompound(side), text = new CompoundTag();
                for (String key : List.of("color", "has_glowing_text")) {
                    if (old.contains(key)) {
                        text.put(key, old.get(key).copy());
                    }
                }
                for (String key : List.of("messages", "filtered_messages")) {
                    if (old.contains(key, Tag.TAG_LIST)) {
                        ListTag lines = new ListTag();
                        old.getList(key, Tag.TAG_STRING).forEach(line -> lines.add(StringTag.valueOf(plain(line.getAsString()))));
                        text.put(key, lines);
                    }
                }
                tag.put(side, text);
            }
        }
        return tag;
    }

    /** The words of a text component without everything a click or the server could act on. */
    static String plain(String json) {
        StringBuilder words = new StringBuilder();
        try {
            words(JsonParser.parseString(json), words);
        } catch (JsonParseException | IllegalStateException e) {
            return "\"\"";
        }
        return new JsonPrimitive(words.toString()).toString();
    }

    private static void words(JsonElement from, StringBuilder to) {
        if (from.isJsonPrimitive()) {
            to.append(from.getAsString());
        } else if (from.isJsonArray()) {
            from.getAsJsonArray().forEach(e -> words(e, to));
        } else if (from.isJsonObject()) {
            for (String key : List.of("text", "extra")) {
                if (from.getAsJsonObject().has(key)) {
                    words(from.getAsJsonObject().get(key), to);
                }
            }
        }
    }
}
