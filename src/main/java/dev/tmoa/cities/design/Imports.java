package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Slicer;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.world.Templates;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.GameMasterBlock;
import net.minecraft.world.level.block.Portal;
import net.neoforged.fml.loading.FMLPaths;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/** Whole buildings from files of WorldEdit, Create and structure blocks, cut into the parts of a building site. */
public final class Imports {
    private static final List<String> ENDINGS = List.of(".nbt", ".schem", ".schematic");
    /** Most files that are listed, and how many folders deep they are looked for. */
    private static final int MOST = 500, DEEP = 4;
    /** What a player can say about the front; the first one leaves it to the mod. */
    public static final List<String> SIDES = List.of("auto", "north", "east", "south", "west");
    public static final List<String> WORDS = List.of("as", "front", "ground", "cut", "without_missing", "confirm");

    private Imports() {
    }

    // ------------------------------------------------------ files

    /** Our own folder first, then where WorldEdit and Create keep their files. They need not be there. */
    private static Map<String, Path> folders() {
        Map<String, Path> all = new LinkedHashMap<>();
        all.put("", DesignFolder.root().resolve(DesignFolder.IMPORT));
        all.put("worldedit/", FMLPaths.CONFIGDIR.get().resolve("worldedit").resolve("schematics"));
        all.put("create/", FMLPaths.GAMEDIR.get().resolve("schematics"));
        return all;
    }

    private static Map<String, Path> found() {
        return found(folders());
    }

    static Map<String, Path> found(Map<String, Path> folders) {
        Map<String, Path> files = new TreeMap<>();
        folders.forEach((prefix, folder) -> {
            if (!Files.isDirectory(folder)) {
                return;
            }
            // Links are not followed, so nothing outside these folders can turn up here.
            try (Stream<Path> all = Files.walk(folder, DEEP)) {
                all.filter(p -> Files.isRegularFile(p, LinkOption.NOFOLLOW_LINKS) && ending(p.getFileName().toString()) != null)
                        .limit(MOST).forEach(p -> files.put(prefix + folder.relativize(p).toString().replace('\\', '/'), p));
            } catch (IOException | UncheckedIOException e) {
                CitiesMod.LOGGER.warn("Cannot look into {}: {}", folder, e.toString());
            }
        });
        return files;
    }

    private static String ending(String file) {
        String low = file.toLowerCase(Locale.ROOT);
        return ENDINGS.stream().filter(low::endsWith).findFirst().orElse(null);
    }

    /** Files that can be brought in. */
    public static List<String> waiting() {
        return List.copyOf(found().keySet());
    }

    /** Only names from the listing are opened, so no path can lead out of the folders. The ending may be left out. */
    private static Path file(String typed) {
        Map<String, Path> all = found();
        for (String ending : List.of("", ".nbt", ".schem", ".schematic")) {
            Path path = all.get(typed + ending);
            if (path != null) {
                return path;
            }
        }
        throw new DesignException("no_import", typed);
    }

    /** A name for the building, made from the name of the file. */
    public static String nameFrom(String file) {
        String end = ending(file), stem = file.substring(file.lastIndexOf('/') + 1);
        stem = (end == null ? stem : stem.substring(0, stem.length() - end.length())).toLowerCase(Locale.ROOT)
                .replaceAll("[^a-z0-9_]+", "_").replaceAll("^_+|_+$", "");
        stem = stem.isEmpty() || !Character.isLetter(stem.charAt(0)) ? "build_" + stem : stem;
        return stem.substring(0, Math.min(40, stem.length()));
    }

    // ------------------------------------------------------ wishes

    /**
     * What a player typed behind the file.
     *
     * @param name    of the new building, or null
     * @param front   number in {@link #SIDES}, 0 to find it out
     * @param ground  layer with the floor of the ground floor, 0 to find it out
     * @param cuts    where storeys begin, empty for one piece, null to find it out
     * @param missing whether to go on without blocks of missing mods
     */
    record Wish(String name, int front, int ground, List<Integer> cuts, boolean missing, boolean confirmed) {
        private static final Pattern WORD = Pattern.compile("\"([^\"]*)\"|(\\S+)");

        static Wish parse(String typed) {
            List<String> words = new ArrayList<>();
            for (Matcher m = WORD.matcher(typed); m.find();) {
                words.add(m.group(1) != null ? m.group(1) : m.group(2));
            }
            String name = null;
            int front = 0, ground = 0;
            List<Integer> cuts = null;
            boolean missing = false, confirmed = false;
            for (int i = 0; i < words.size(); i++) {
                String word = words.get(i);
                if (i == 0 && !WORDS.contains(word)) {
                    name = word;
                    continue;
                }
                boolean takes = List.of("as", "front", "ground", "cut").contains(word);
                if (takes && i + 1 >= words.size()) {
                    throw new DesignException("import_word", word);
                }
                String value = takes ? words.get(++i) : "";
                switch (word) {
                    case "as" -> name = value;
                    case "front" -> {
                        front = SIDES.indexOf(value);
                        if (front < 0) {
                            throw new DesignException("import_word", value);
                        }
                    }
                    case "ground" -> ground = value.equals("auto") ? 0 : number(value);
                    case "cut" -> cuts = value.equals("auto") ? null : value.equals("whole") ? List.of()
                            : Stream.of(value.split(",")).filter(s -> !s.isBlank()).map(Wish::number).toList();
                    case "without_missing" -> missing = true;
                    case "confirm" -> confirmed = true;
                    default -> throw new DesignException("import_word", word);
                }
            }
            return new Wish(name, front, ground, cuts, missing, confirmed);
        }

        private static int number(String text) {
            if (!text.trim().matches("[1-9][0-9]{0,2}")) {
                throw new DesignException("import_word", text);
            }
            return Integer.parseInt(text.trim());
        }
    }

    // ------------------------------------------------------ building

    /** @param front side of the file that is the front now, 0 for north; @param cut what became of which layers */
    record Plan(Blueprint blueprint, int front, int layers, List<Slicer.Piece> cut, int storeys, int dropped) {
        /** "ground floor 1-5, floor 1 6-10, roof 11-14" */
        MutableComponent pieces() {
            MutableComponent text = Component.empty();
            for (Slicer.Piece piece : cut) {
                text.append(text.getSiblings().isEmpty() ? "" : ", ").append(SiteBuilder.name(piece.label()))
                        .append(" " + piece.from() + "-" + piece.to());
            }
            return text;
        }
    }

    static Plan plan(Library library, String typed, Wish wish) {
        Path file = file(typed);
        String name = DesignFiles.newName(wish.name == null ? nameFrom(typed) : wish.name);
        Blueprint.free(library, name);
        Schematic read = Schematic.read(file, Imports::known, Imports::barred);
        if (!read.missing().isEmpty() && !wish.missing) {
            String mods = read.missing().stream().map(id -> id.substring(0, Math.max(0, id.indexOf(':')))).distinct()
                    .collect(Collectors.joining(", "));
            String some = read.missing().stream().limit(6).collect(Collectors.joining(", ")) + (read.missing().size() > 6 ? ", ..." : "");
            throw new DesignException("import_missing", read.missing().size(), some, mods);
        }
        return plan(name, read, wish);
    }

    /** The part that needs nothing of the running game. */
    static Plan plan(String name, Schematic read, Wish wish) {
        Template t = read.blocks();
        int ground = wish.ground > 0 ? wish.ground : Slicer.ground(t);
        int front = wish.front > 0 ? wish.front - 1 : Slicer.front(t, ground);
        t = Slicer.facing(t, front);
        boolean whole = wish.cuts != null && wish.cuts.isEmpty();
        List<Integer> cuts = wish.cuts == null ? Slicer.storeys(t, ground) : wish.cuts;
        Slicer.Result result = t.h == 1 ? new Slicer.Result(List.of(new Slicer.Piece("base", 1, 1, t)), 0)
                : Slicer.cut(t, ground, cuts, wish.cuts != null && !whole, Blueprint.MOST_FLOORS);
        if (result.storeys() > Buildings.TALLEST) {
            throw new DesignException("bad_floors", Buildings.TALLEST);
        }
        for (Slicer.Piece piece : result.pieces()) {
            if (piece.blocks().h > Templates.HIGHEST) {
                throw new DesignException("part_too_large", t.w, piece.blocks().h, t.d, Templates.WIDEST, Templates.HIGHEST);
            }
        }
        return new Plan(Blueprint.cut(name, result), front, t.h, result.pieces(), result.storeys(), read.dropped());
    }

    private static boolean known(String id) {
        ResourceLocation at = ResourceLocation.tryParse(id);
        return at != null && BuiltInRegistries.BLOCK.containsKey(at);
    }

    /** Command and structure blocks, and portals. */
    private static boolean barred(String id) {
        Block block = known(id) ? BuiltInRegistries.BLOCK.get(ResourceLocation.parse(id)) : null;
        return block instanceof GameMasterBlock || block instanceof Portal || id.contains("command_block");
    }
}
