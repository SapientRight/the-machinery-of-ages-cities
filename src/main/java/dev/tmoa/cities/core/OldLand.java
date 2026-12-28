package dev.tmoa.cities.core;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.BitSet;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Looks at the land a world already has when it is opened with a newer version of the mod. A settlement that was begun has to go
 * on with the buildings and the water of the older version, or it would be cut in two at the edge of the old land.
 */
public final class OldLand {
    /** Chunks along the side of a region file. */
    private static final int SIDE = 32;
    private static final int FAR = Planner.CELL;
    private static final Pattern NAME = Pattern.compile("r\\.(-?\\d{1,6})\\.(-?\\d{1,6})\\.mca");

    private OldLand() {
    }

    /** Whether there is any land yet. */
    public static boolean any(Path regions) throws IOException {
        if (!Files.isDirectory(regions)) {
            return false;
        }
        try (DirectoryStream<Path> files = Files.newDirectoryStream(regions, "r.*.mca")) {
            for (Path file : files) {
                if (Files.size(file) > 0) {
                    return true;
                }
            }
        }
        return false;
    }

    /** The settlements of whose land some already exists, by {@link Settlement#spot}. @param version the one that made this land */
    public static Set<Long> begun(Planner planner, Path regions, int version) throws IOException {
        Set<Long> found = new TreeSet<>();
        if (!Files.isDirectory(regions)) {
            return found;
        }
        try (DirectoryStream<Path> files = Files.newDirectoryStream(regions)) {
            for (Path file : files) {
                Matcher name = NAME.matcher(file.getFileName().toString());
                if (name.matches()) {
                    look(planner, file, Integer.parseInt(name.group(1)) * SIDE, Integer.parseInt(name.group(2)) * SIDE, version, found);
                }
            }
        }
        return found;
    }

    /** Every chunk that exists, as one set of bits for each region, by {@link Settlement#spot} of the region. */
    public static Map<Long, BitSet> all(Path regions) throws IOException {
        Map<Long, BitSet> found = new TreeMap<>();
        try (DirectoryStream<Path> files = Files.newDirectoryStream(regions)) {
            for (Path file : files) {
                Matcher name = NAME.matcher(file.getFileName().toString());
                if (name.matches()) {
                    boolean[] exists = chunks(file);
                    BitSet bits = new BitSet(exists.length);
                    for (int i = 0; i < exists.length; i++) {
                        bits.set(i, exists[i]);
                    }
                    if (!bits.isEmpty()) {
                        found.put(Settlement.spot(Integer.parseInt(name.group(1)), Integer.parseInt(name.group(2))), bits);
                    }
                }
            }
        }
        return found;
    }

    /** Whether one of the chunks in this rectangle of blocks belongs to that land. */
    public static boolean touches(Map<Long, BitSet> land, int minX, int minZ, int maxX, int maxZ) {
        for (int cx = minX >> 4; cx <= maxX >> 4 && !land.isEmpty(); cx++) {
            for (int cz = minZ >> 4; cz <= maxZ >> 4; cz++) {
                BitSet region = land.get(Settlement.spot(Math.floorDiv(cx, SIDE), Math.floorDiv(cz, SIDE)));
                if (region != null && region.get(Math.floorMod(cz, SIDE) * SIDE + Math.floorMod(cx, SIDE))) {
                    return true;
                }
            }
        }
        return false;
    }

    /** One region file, beginning with this chunk. The file is only read when a settlement reaches into it. */
    private static void look(Planner planner, Path file, int chunkX, int chunkZ, int version, Set<Long> found) {
        int minX = chunkX * 16, minZ = chunkZ * 16, maxX = minX + SIDE * 16 - 1, maxZ = minZ + SIDE * 16 - 1;
        boolean[] exists = null;
        // A settlement never leaves its cell, and a river goes no further than into the next one.
        for (int cx = planner.cell(minX - FAR); cx <= planner.cell(maxX + FAR); cx++) {
            for (int cz = planner.cell(minZ - FAR); cz <= planner.cell(maxZ + FAR); cz++) {
                Settlement s = planner.settlement(cx, cz);
                if (s == null || found.contains(s.spot()) || !reaches(s, version, minX, minZ, maxX, maxZ)) {
                    continue;
                }
                exists = exists == null ? chunks(file) : exists;
                for (int i = 0; i < exists.length; i++) {
                    int x = minX + i % SIDE * 16, z = minZ + i / SIDE * 16;
                    if (exists[i] && reaches(s, version, x, z, x + 15, z + 15)) {
                        found.add(s.spot());
                        break;
                    }
                }
            }
        }
    }

    /** Whether this land is part of it. A river that did not exist in that version counts as well: it would end at the old land. */
    private static boolean reaches(Settlement s, int version, int minX, int minZ, int maxX, int maxZ) {
        return s.touches(minX, minZ, maxX, maxZ)
                || version < Settlement.RIVERS && s.river > 0 && River.mayReach(s, minX, minZ, maxX, maxZ);
    }

    /** Which chunks a region file holds: it begins with one number for each, 0 for none. */
    private static boolean[] chunks(Path file) {
        boolean[] exists = new boolean[SIDE * SIDE];
        try (InputStream in = Files.newInputStream(file)) {
            ByteBuffer head = ByteBuffer.wrap(in.readNBytes(exists.length * 4));
            for (int i = 0; i < exists.length && head.remaining() >= 4; i++) {
                exists[i] = head.getInt() != 0;
            }
        } catch (IOException e) {
            // Better an old city too many than half a new one.
            Arrays.fill(exists, true);
        }
        return exists;
    }
}
