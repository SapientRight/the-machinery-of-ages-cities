package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.List;

/** One lone place on its level plot. */
public final class Lone {
    /** Half the width of a driveway. */
    private static final int DRIVE = 2;

    public final Place place;
    public final int y;
    /** First and last block of the plot. */
    final int x0, z0, x1, z1;
    public final List<Placed> buildings = new ArrayList<>();
    /** Stands for the settlement a building asks about: seed, climate, damage and loot. */
    public final Settlement ground;
    /** The road it belongs to, and which way its front looks; null in the wild. */
    Road road;
    /** On which side of the road it lies, as {@link Road#nearest} counts. */
    float side;
    private int rot;

    /** @param chosen the building for every piece of the place, null for none */
    Lone(Planner planner, Place place, List<Library.Building> chosen, int[] plot, int y, int rot, String climate, long seed) {
        this.place = place;
        this.x0 = plot[0];
        this.z0 = plot[1];
        this.x1 = plot[2];
        this.z1 = plot[3];
        this.y = y;
        this.rot = rot;
        ground = Settlement.sample(planner.library, planner.options, place.tier, Place.STYLE, climate, (x0 + x1 + 1) / 2, y, (z0 + z1 + 1) / 2, seed);
        ground.lone = this;
        for (int i = 0; i < chosen.size(); i++) {
            Library.Building b = chosen.get(i);
            if (b == null) {
                continue;
            }
            Place.Piece piece = place.pieces.get(i);
            int[] at = corner(piece, (piece.rot() & 1) == 0 ? b.w : b.d, (piece.rot() & 1) == 0 ? b.d : b.w, rot, x1 - x0 + 1, z1 - z0 + 1);
            long own = Rand.hash(seed ^ 0xB17D, i, 0);
            int floors = b.minFloors + Rand.below(Rand.mix(own ^ 0xF1), b.maxFloors - b.minFloors + 1);
            buildings.add(new Placed(ground, b, x0 + at[0], y, z0 + at[1], piece.rot() + rot & 3, floors, own));
        }
    }

    /** Where the north-west corner of a piece goes when the whole plot is turned; wide and deep are those of the turned plot. */
    private static int[] corner(Place.Piece p, int w, int d, int rot, int wide, int deep) {
        return switch (rot) {
            case 1 -> new int[] {wide - p.z() - d, p.x()};
            case 2 -> new int[] {wide - p.x() - w, deep - p.z() - d};
            case 3 -> new int[] {p.z(), deep - p.x() - w};
            default -> new int[] {p.x(), p.z()};
        };
    }

    /** 1 on the plot, falling to 0 where the natural land takes over. */
    float weight(int x, int z) {
        int ox = Math.max(0, Math.max(x0 - x, x - x1)), oz = Math.max(0, Math.max(z0 - z, z - z1));
        float away = (float) Math.sqrt(ox * ox + oz * oz);
        return away <= 0 ? 1 : away >= place.belt ? 0 : Rand.ease(1 - away / place.belt);
    }

    /** Lays what the place wants on its ground. */
    void strips(Painter p) {
        if (place.strips.isEmpty()) {
            return;
        }
        for (int iz = 0; iz < Painter.S; iz++) {
            for (int ix = 0; ix < Painter.S; ix++) {
                int c = Painter.column(ix, iz), x = p.x0 + ix, z = p.z0 + iz;
                boolean dry = p.weight[c] >= 1 || p.skin[c] != null;
                if (p.weight[c] <= 0.05F || !dry) {
                    continue;
                }
                int u = switch (rot) {
                    case 0 -> x - x0;
                    case 1 -> z - z0;
                    case 2 -> x1 - x;
                    default -> z1 - z;
                };
                int v = switch (rot) {
                    case 0 -> z - z0;
                    case 1 -> x1 - x;
                    case 2 -> z1 - z;
                    default -> x - x0;
                };
                for (int i = 0; i < place.strips.size(); i++) {
                    Strip s = place.strips.get(i);
                    if (s.covers(u, v)) {
                        lay(p, s, c, x, z, i);
                    }
                }
            }
        }
    }

    private void lay(Painter p, Strip s, int c, int x, int z, int number) {
        boolean plot = p.weight[c] >= 1;
        float luck = Rand.at(ground.seed ^ 0x57121 + number, x, z);
        if (!plot && s.y() > 0 || luck < s.wear() || luck > 0.15F + p.weight[c]) {
            return;
        }
        for (int k = s.y(); k < s.y() + s.high(); k++) {
            p.set(x, p.ground[c] + k, z, p.choose(s.blocks(), x, k, z).turn(rot));
        }
        if (s.y() == 0) {
            p.flag[c] = Painter.STREET;
        }
    }

    /** Lays asphalt from the front of the plot to the edge of the road, twice when the plot is wide. */
    void driveways(Painter p) {
        int[] range = road == null ? null : road.range(p.x0 + 1, p.z0 + 1);
        if (range == null) {
            return;
        }
        int wide = (rot & 1) == 0 ? x1 - x0 + 1 : z1 - z0 + 1;
        int[] middles = wide < 24 ? new int[] {wide / 2} : new int[] {4, wide - 5};
        for (int iz = 0; iz < Painter.S; iz++) {
            for (int ix = 0; ix < Painter.S; ix++) {
                int x = p.x0 + ix, z = p.z0 + iz;
                int out = switch (rot) {
                    case 0 -> z0 - z;
                    case 1 -> x - x1;
                    case 2 -> z - z1;
                    default -> x0 - x;
                };
                int u = (rot & 1) == 0 ? x - x0 : z - z0;
                boolean on = out > 0 && java.util.Arrays.stream(middles).anyMatch(m -> Math.abs(u - m) <= DRIVE);
                float[] near = on ? road.nearest(x, z, range, 32) : null;
                float left = near == null ? 0 : near[0] * side - road.width / 2F;
                if (left > 0) {
                    p.drive(Painter.column(ix, iz), x, Math.round(Rand.lerp(out / (out + left), y, (float) Math.floor(near[1]))), z);
                }
            }
        }
    }

    boolean touches(int minX, int minZ, int maxX, int maxZ) {
        int belt = place.belt;
        return maxX >= x0 - belt && minX <= x1 + belt && maxZ >= z0 - belt && minZ <= z1 + belt;
    }
}