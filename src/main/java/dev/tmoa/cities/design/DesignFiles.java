package dev.tmoa.cities.design;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.ResourceLocation;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Locale;
import java.util.regex.Pattern;

/** Writes to the player's own collection. Every path is built here from checked names, never from what a client sent. */
public final class DesignFiles {
    private static final Pattern NAME = Pattern.compile("[a-z][a-z0-9_]{0,39}");
    /** "all" means every city in a command; the others cannot be file names on Windows. */
    private static final Pattern RESERVED = Pattern.compile("all|con|prn|aux|nul|com\\d|lpt\\d");

    private DesignFiles() {
    }

    /** Brings a name a player typed into the form of the files, or says what is wrong with it. */
    public static String newName(String typed) {
        String name = typed.trim().toLowerCase(Locale.ROOT).replace(' ', '_').replace('-', '_');
        if (!NAME.matcher(name).matches() || RESERVED.matcher(name).matches()) {
            throw new DesignException("bad_name", typed);
        }
        return name;
    }

    private static Path own() {
        return DesignFolder.root().resolve(DesignFolder.OWN);
    }

    private static Path inside(Path folder, String relative) {
        Path path = folder.resolve(relative).normalize();
        if (!path.startsWith(folder)) {
            throw new DesignException("bad_name", relative);
        }
        return path;
    }

    /** The file of a building, city or change. Names with a slash belong to the namespace before it. */
    static Path json(String kind, String name) {
        int slash = name.indexOf('/');
        String space = slash < 0 ? CitiesMod.ID : name.substring(0, slash);
        return inside(own(), "data/" + space + "/cities/" + kind + "/" + name.substring(slash + 1) + ".json");
    }

    static Path part(ResourceLocation id) {
        return inside(own(), "data/" + id.getNamespace() + "/structure/" + id.getPath() + ".nbt");
    }

    static void writeJson(String kind, String name, JsonObject json) {
        write(json(kind, name), file -> Files.writeString(file,
                new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create().toJson(json)
                + "\n"));
    }

    static void writePart(ResourceLocation id, CompoundTag structure) {
        write(part(id), file -> NbtIo.writeCompressed(structure, file));
    }

    private interface Writer {
        void to(Path file) throws IOException;
    }

    /** Through a second file, so that a crash never leaves half a design. */
    private static void write(Path file, Writer writer) {
        try {
            Files.createDirectories(file.getParent());
            Path fresh = file.resolveSibling(file.getFileName() + ".new");
            writer.to(fresh);
            Files.move(fresh, file, StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot write {}", file, e);
            throw new DesignException("cannot_write", String.valueOf(e.getMessage()));
        }
    }

    /** Takes a file out of use but keeps it, in case it was a mistake. Returns whether there was one. */
    static boolean retire(Path file) {
        if (!Files.exists(file)) {
            return false;
        }
        Path to = DesignFolder.root().resolve(DesignFolder.DELETED).resolve(own().relativize(file));
        for (int i = 2; Files.exists(to); i++) {
            to = to.resolveSibling(file.getFileName() + "." + i);
        }
        try {
            Files.createDirectories(to.getParent());
            Files.move(file, to);
            return true;
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot move {}", file, e);
            throw new DesignException("cannot_write", String.valueOf(e.getMessage()));
        }
    }
}
