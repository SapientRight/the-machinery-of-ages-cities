package dev.tmoa.cities.design;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Slicer;
import dev.tmoa.cities.core.Template;
import net.minecraft.SharedConstants;
import net.minecraft.nbt.CompoundTag;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.function.Predicate;
import java.util.stream.Stream;

/** Reads the files that schematics.py made, good and bad ones, and files of other mods. Without the game. */
public final class Schematics {
    private static final Predicate<String> KNOWN = id -> !id.startsWith("missingmod:"), BARRED = id -> id.contains("command_block");
    private static int checks, failures;

    private static void check(boolean fine, String what) {
        checks++;
        if (!fine) {
            failures++;
            System.out.println("FAILED " + what);
        }
    }

    private static Imports.Plan plan(Path file, String words) {
        return Imports.plan("test", Schematic.read(file, KNOWN, BARRED), Imports.Wish.parse(words));
    }

    private static String pieces(Imports.Plan plan) {
        StringBuilder s = new StringBuilder();
        plan.cut().forEach(p -> s.append(p.label()).append(' ').append(p.from()).append('-').append(p.to()).append(' '));
        return s.toString().trim();
    }

    private static void refused(String key, Runnable what) {
        try {
            what.run();
            check(false, "should be refused as " + key);
        } catch (DesignException e) {
            check(e.key.equals(key), "refused as " + key + ", but was " + e.getMessage());
        }
    }

    public static void main(String[] args) throws Exception {
        SharedConstants.tryDetectVersion();
        Path own = Path.of(args[0]);
        for (String name : List.of("house2.schem", "house3.schem", "house.nbt")) {
            house(own.resolve(name), name);
        }
        Template two = Schematic.read(own.resolve("house2.schem"), KNOWN, BARRED).blocks();
        check(two.same(Schematic.read(own.resolve("house3.schem"), KNOWN, BARRED).blocks()), "versions 2 and 3 give the same building");
        for (int side = 0; side < 4; side++) {
            Template turned = Slicer.facing(two, side);
            check(Slicer.facing(turned, 4 - side & 3).same(two), "turned to side " + side + " and back");
        }
        for (Path file : list(own.resolve("bad"))) {
            String key = file.getFileName().toString().replaceFirst("\\..*", "").replaceFirst("-.*", "");
            long start = System.nanoTime();
            refused(key, () -> plan(file, ""));
            check(System.nanoTime() - start < 5e9, file + " is refused quickly");
        }
        words(own.resolve("house2.schem"));
        folders(own);
        damaged(own.resolve("house3.schem"), own.resolve("damaged.schem"));
        damaged(own.resolve("house.nbt"), own.resolve("damaged.nbt"));
        if (args.length > 1) {
            others(Path.of(args[1]));
        }
        System.out.println(checks + " checks, " + failures + " failed");
        System.exit(failures == 0 ? 0 : 1);
    }

    private static List<Path> list(Path folder) throws Exception {
        try (Stream<Path> all = Files.list(folder)) {
            return all.sorted().toList();
        }
    }

    private static void house(Path file, String name) {
        Schematic read = Schematic.read(file, KNOWN, BARRED);
        Template t = read.blocks();
        check(t.w == 14 && t.h == 28 && t.d == 12, name + ": empty margins are gone, " + t.w + " " + t.h + " " + t.d);
        check(read.missing().equals(java.util.Set.of("missingmod:lamp")), name + ": missing " + read.missing());
        check(read.dropped() == 1, name + ": dropped " + read.dropped());
        boolean grass = false;
        for (int i = 0; i < t.w * t.h * t.d; i++) {
            Mat m = t.get(i % t.w, i / (t.w * t.d), i / t.w % t.d);
            grass |= m != null && m.id.equals("minecraft:short_grass");
            check(m == null || !m.id.equals("minecraft:grass"), name + ": an old block name is left");
        }
        check(grass, name + ": blocks of older versions get their new names");
        check(t.data.size() == 1, name + ": only the sign keeps data, " + t.data.size());
        String text = t.data.values().toString();
        check(text.contains("SHOP") && !text.contains("clickEvent") && !text.contains("run_command"), name + ": sign " + text);
        check(((CompoundTag) t.data.values().iterator().next()).getCompound("front_text").getList("messages", 8).size() == 4,
                name + ": four lines");

        Imports.Plan auto = plan(file, "ground 6");
        check(pieces(auto).equals("base 6-10 floor_1 11-15 roof 26-28 basement 1-5"), name + ": cut " + pieces(auto));
        check(auto.storeys() == 3 && auto.front() == 1, name + ": storeys " + auto.storeys() + " front " + auto.front());
        String json = auto.blueprint().json().toString();
        check(json.contains("\"min_floors\":3,\"max_floors\":3") && json.contains("test/basement"), name + ": " + json);
        Template base = auto.cut().get(0).blocks(), below = auto.cut().get(3).blocks();
        check(base.w == 12 && base.d == 14, name + ": turned to the east door");
        int holes = 0, voids = 0;
        for (int i = 0; i < base.w * base.d; i++) {
            Mat floor = base.get(i % base.w, 0, i / base.w), top = below.get(i % base.w, 5, i / base.w);
            check(floor != null && floor.isSolid(), name + ": the ground floor is whole");
            holes += top != null ? 1 : 0;
            voids += below.get(i % base.w, 0, i / base.w) == null ? 1 : 0;
        }
        check(holes == 3 && voids == 0, name + ": openings " + holes + ", cells left alone " + voids);
        boolean door = false;
        for (int x = 0; x < base.w; x++) {
            Mat m = base.get(x, 1, 0);
            door |= m != null && m.id.endsWith("_door") && m.props.get("facing").equals("south");
        }
        check(door, name + ": the door is in the north now and turned along");
        check(pieces(plan(file, "")).startsWith("base 1-"), name + ": without a word " + pieces(plan(file, "")));
        check(pieces(plan(file, "cut whole")).equals("base 1-28"), name + ": one piece");
        check(pieces(plan(file, "ground 6 cut 11,26")).equals("base 6-10 floor_1 11-25 roof 26-28 basement 1-5"), name + ": own cuts");
        check(pieces(plan(file, "ground 6 cut 26 front west")).startsWith("base 6-25 roof 26-28"), name + ": two pieces");
    }

    private static void words(Path house) {
        refused("uneven_floors", () -> plan(house, "ground 6 cut 11,15,26"));
        refused("bad_cuts", () -> plan(house, "ground 6 cut 5,11"));
        refused("bad_cuts", () -> plan(house, "cut 11,99"));
        refused("bad_ground", () -> plan(house, "ground 28"));
        for (String wrong : List.of("front up", "cut 1,b", "cut -4", "x y", "ground", "ground 0", "cut 11,,99999")) {
            refused("import_word", () -> Imports.Wish.parse(wrong));
        }
        Imports.Wish wish = Imports.Wish.parse("\"My House\" front east cut 6,11 without_missing confirm");
        check(wish.name().equals("My House") && wish.front() == 2 && wish.cuts().equals(List.of(6, 11)) && wish.missing()
                && wish.confirmed(), "words " + wish);
        check(Imports.Wish.parse("confirm").name() == null && Imports.Wish.parse("old_name").name().equals("old_name"), "a name alone");
        String name = Imports.nameFrom("worldedit/My Big House (2).schem");
        check(name.equals("my_big_house_2"), name);
        check(Imports.nameFrom("7up.nbt").equals("build_7up"), Imports.nameFrom("7up.nbt"));
        check(Schematic.plain("{\"text\":\"a\","
                + "\"extra\":[\"b\",{\"text\":\"c\\\"\"}],\"clickEvent\":{\"action\":\"run_command\",\"value\":\"/op\"}}")
                .equals("\"abc\\\"\""), "words of a sign");
        check(Schematic.plain("{\"selector\":\"@e\"}").equals("\"\""), "no selectors");
        Mat rail = Mat.of("minecraft:rail[shape=south_east]");
        check(rail.turn(1).props.get("shape").equals("south_west") && rail.turn(2).props.get("shape").equals("north_west")
                && rail.turn(3).props.get("shape").equals("north_east"), "curved rails turn");
        check(Mat.of("minecraft:rail[shape=north_south]").turn(1).props.get("shape").equals("east_west")
                && Mat.of("minecraft:rail[shape=ascending_east]").turn(1).props.get("shape").equals("ascending_south"),
                "straight rails turn");
    }

    private static void folders(Path own) throws Exception {
        Path in = Files.createDirectories(own.resolve("listing/sub")), far = own.resolve("listing/none");
        Files.writeString(in.resolve("a b.schem"), "x");
        Files.writeString(in.resolve("notes.txt"), "x");
        var found = Imports.found(Map.of("", own.resolve("listing"), "worldedit/", far));
        check(found.keySet().equals(java.util.Set.of("sub/a b.schem")), "listing " + found.keySet());
    }

    /** Whatever is broken in a file, the answer is a sentence and never another error. */
    private static void damaged(Path good, Path to) throws Exception {
        byte[] packed = Files.readAllBytes(good), plain;
        try (var in = new java.util.zip.GZIPInputStream(Files.newInputStream(good))) {
            plain = in.readAllBytes();
        }
        Random random = new Random(5);
        int fine = 0;
        for (int i = 0; i < 1500; i++) {
            byte[] bytes = (i % 3 == 0 ? packed : plain).clone();
            for (int n = random.nextInt(4); n >= 0; n--) {
                bytes[random.nextInt(i % 2 == 0 ? bytes.length : Math.min(bytes.length, 900))] = (byte) random.nextInt();
            }
            int length = i % 5 == 0 ? random.nextInt(bytes.length) : bytes.length;
            try (var out = i % 3 == 0 ? Files.newOutputStream(to) : new java.util.zip.GZIPOutputStream(Files.newOutputStream(to))) {
                out.write(bytes, 0, length);
            }
            try {
                plan(to, "");
                fine++;
            } catch (DesignException e) {
                checks++;
            } catch (Throwable e) {
                check(false, "damaged file " + i + ": " + e);
                e.printStackTrace(System.out);
                return;
            }
        }
        System.out.println(good.getFileName() + ": 1500 damaged copies, " + fine + " still readable, the rest refused in words");
        Files.delete(to);
    }

    /** Files that other programs wrote. */
    private static void others(Path folder) throws Exception {
        int read = 0;
        for (Path file : list(folder)) {
            try {
                Schematic s = Schematic.read(file, id -> true, BARRED);
                Imports.Plan plan = Imports.plan("test", s, Imports.Wish.parse(""));
                read++;
                if (file.toString().endsWith(".schem") || read % 40 == 0) {
                    Template t = s.blocks();
                    System.out.printf("%s: %d x %d x %d, %s, front %s%n", file.getFileName(), t.w, t.h, t.d, pieces(plan),
                            Imports.SIDES.get(plan.front() + 1));
                }
            } catch (DesignException e) {
                System.out.println("refused " + file.getFileName() + ": " + e.getMessage());
            }
        }
        System.out.println(read + " files of other mods read");
        check(read > 0, "files of other mods");
    }
}
