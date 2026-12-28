package dev.tmoa.cities.core;

import java.util.BitSet;
import java.util.Map;

/** One building or vehicle at its place, together with how much of it is still standing. */
public final class Placed extends Layout.Item {
    public enum Ruin { WHOLE, WORN, BROKEN, COLLAPSED }

    private static final int DEBRIS = 5;

    public final Library.Building building;
    public final int x, y, z, w, d, rot, floors;
    public final Ruin ruin;
    public final long seed;
    final boolean prop, abandoned;
    /** The ground floor of this copy. */
    private final Template ground;
    /** Height of all parts together. */
    final int total;
    final float lean;
    final int leanX, leanZ;
    private final Map<String, String> variant;
    private final Collapse collapse;
    /** The rooms under this copy, or null when it has none. */
    private final Basement basement;

    Placed(Settlement s, Library.Building b, int x, int base, int z, int rot, int floors, long seed) {
        this(s, b, x, base, z, rot, floors, seed,
                (b.basementChance < 0 ? s.tier.basements : b.basementChance) * s.options.basements());
    }

    private Placed(Settlement s, Library.Building b, int x, int base, int z, int rot, int floors, long seed, float basements) {
        this(b, x, b.tiers.contains("prop") ? base + 1 : base - b.sink, z, rot, floors, seed, !s.abandoned ? 0
                : s.tier.ruin * b.ruin * s.options.ruin(), s.abandoned, basements, s.tier.basementWear, s.version,
                s.lone != null && s.lone.place.squares != Place.Squares.SMALL);
    }

    /** A wreck on a country road. */
    Placed(Library.Building b, int x, int y, int z, int rot, long seed, float decay) {
        this(b, x, y, z, rot, 0, seed, 0.5F * decay, true, 0, 1, Settlement.NEW, false);
    }

    /** One building of a made-up settlement, with its north-west corner here and its front to the north. */
    public static Placed sample(Settlement s, Library.Building b, int x, int z, boolean basement) {
        int floors = b.minFloors + Rand.below(Rand.mix(s.seed ^ 0xF1), b.maxFloors - b.minFloors + 1);
        return new Placed(s, b, x, s.y, z, 0, floors, s.seed, basement ? 1 : 0);
    }

    /** How far rubble and a leaning top reach past the walls. */
    public int spread() {
        return Math.max(Math.max(x - x0, x1 - (x + w - 1)), Math.max(z - z0, z1 - (z + d - 1)));
    }

    /** @param stands whether it may be broken but never a mere heap, as in the large lone places, which nobody finds twice */
    private Placed(Library.Building b, int x, int y, int z, int rot, int floors, long seed, float decay, boolean abandoned,
            float basements, float basementWear, int version, boolean stands) {
        this.building = b;
        this.ground = b.ground(version, seed);
        this.x = x;
        this.y = y;
        this.z = z;
        this.rot = rot & 3;
        this.floors = floors;
        this.seed = seed;
        this.prop = b.tiers.contains("prop");
        this.w = (rot & 1) == 0 ? b.w : b.d;
        this.d = (rot & 1) == 0 ? b.d : b.w;
        this.total = b.baseHeight + floors * b.floorHeight + b.roofHeight;
        this.variant = b.variants.isEmpty() ? Map.of() : b.variants.get(Rand.below(Rand.mix(seed ^ 0xC0107), b.variants.size()));
        float roll = Rand.unit(Rand.mix(seed ^ 0x4D1)), kind = Rand.unit(Rand.mix(seed ^ 0x4D2));
        Ruin fate = roll >= decay ? Ruin.WHOLE : prop || kind < 0.52F ? Ruin.WORN : kind < 0.86F ? Ruin.BROKEN : total > 60 || stands ? Ruin.BROKEN
                : Ruin.COLLAPSED;
        float angle = Rand.unit(Rand.mix(seed ^ 0x4D3)) * 6.2832F, share = Rand.unit(Rand.mix(seed ^ 0x4D4));
        boolean leans = fate == Ruin.BROKEN && total > 40 && total < 140 && kind > 0.78F;
        this.ruin = leans ? Ruin.WORN : fate;
        this.lean = leans ? 0.06F + 0.06F * share : 0;
        int way = Rand.below(Rand.mix(seed ^ 0x4D5), 4);
        this.leanX = way == 0 ? 1 : way == 1 ? -1 : 0;
        this.leanZ = way == 2 ? 1 : way == 3 ? -1 : 0;
        float cutBase = this.ruin == Ruin.BROKEN ? total * (0.68F + 0.26F * share) : this.ruin == Ruin.COLLAPSED ? 3 + share * 4
                : total + 50;
        // Never steeper than about 45 degrees, or a tower looks sliced in half instead of broken at the top.
        float steep = this.ruin == Ruin.BROKEN ? Math.min(total * 0.4F, 24) : this.ruin == Ruin.COLLAPSED ? 5 : 0;
        this.collapse = new Collapse(this, cutBase, (float) Math.cos(angle) * steep, (float) Math.sin(angle) * steep);
        int margin = this.ruin.ordinal() >= Ruin.BROKEN.ordinal() ? DEBRIS : 0, shift = (int) Math.ceil(lean * total);
        this.x0 = x - margin - (leanX < 0 ? shift : 0);
        this.x1 = x + w - 1 + margin + (leanX > 0 ? shift : 0);
        this.z0 = z - margin - (leanZ < 0 ? shift : 0);
        this.z1 = z + d - 1 + margin + (leanZ > 0 ? shift : 0);
        this.abandoned = abandoned;
        // The way down would lie under the rubble of a collapsed building.
        boolean below = b.basement != null && !prop && ruin != Ruin.COLLAPSED && Rand.unit(Rand.mix(seed ^ 0xCE11A)) < basements;
        this.basement = below ? new Basement(this, basementWear, version) : null;
    }

    public boolean hasBasement() {
        return basement != null;
    }

    public int height() {
        return total;
    }

    @Override
    void paint(Painter p) {
        int fromX = Math.max(x0, p.x0), toX = Math.min(x1, p.x0 + Painter.S - 1), fromZ = Math.max(z0, p.z0),
                toZ = Math.min(z1, p.z0 + Painter.S - 1);
        if (fromX > toX || fromZ > toZ) {
            return;
        }
        int bottom = 0;
        for (int part = 0; part < floors + 2; part++) {
            Template t = part(part);
            if (t == null) {
                continue;
            }
            for (int layer = 0; layer < t.h; layer++) {
                paint(p, t, layer, bottom + layer, fromX, toX, fromZ, toZ);
            }
            bottom += t.h;
        }
        if (basement != null && basement.fits(p)) {
            basement.paint(p, fromX, toX, fromZ, toZ);
        }
        if (ruin.ordinal() >= Ruin.BROKEN.ordinal() && !prop) {
            debris(p, fromX, toX, fromZ, toZ);
        }
    }

    Template part(int part) {
        return part == 0 ? ground : part <= floors ? building.floors.get((part - 1) % building.floors.size()) : building.roof;
    }

    private void paint(Painter p, Template t, int layer, int up, int fromX, int toX, int fromZ, int toZ) {
        int shift = (int) (lean * up), sx = x + leanX * shift, sz = z + leanZ * shift;
        BitSet loose = collapse.loose();
        for (int wz = Math.max(fromZ, sz); wz <= Math.min(toZ, sz + d - 1); wz++) {
            for (int wx = Math.max(fromX, sx); wx <= Math.min(toX, sx + w - 1); wx++) {
                int lx = wx - sx, lz = wz - sz;
                Mat m = cell(t, lx, layer, lz);
                if (m == null || m.isAir() && shift != 0) {
                    continue;
                }
                int column = Painter.column(wx - p.x0, wz - p.z0), wy = y + up;
                if (!prop && up == building.sink) {
                    p.flag[column] = Painter.BUILDING;
                }
                if (up > building.sink && up > collapse.cut(lx, lz)) {
                    continue;
                }
                m = age(m, wx, wy, wz);
                long h = Rand.hash(seed, wx, wy, wz);
                if (!m.isAir() && (collapse.hole(m, up, wx, wy, wz, h) || loose.get((up * d + lz) * w + lx))) {
                    continue;
                }
                if (m.kind == Mat.Kind.CONTAINER || m.kind == Mat.Kind.SPAWNER || m.storage) {
                    if (basement == null || m.kind == Mat.Kind.SPAWNER || !basement.took(m, h) || !basement.fits(p)) {
                        p.marks.add(new Painter.Mark(wx, wy, wz, kind(t, lx, layer, lz), Rand.mix(h), up));
                    } else if (m.kind == Mat.Kind.CONTAINER) {
                        m = Mat.AIR;
                    }
                }
                if (m.id.endsWith("_bed") && "head".equals(m.props.get("part"))) {
                    p.beds.add(new int[] {wx, wy, wz});
                }
                if (!t.data.isEmpty()) {
                    extra(p, t, lx, layer, lz, wx, wy, wz, m);
                }
                if (prop) {
                    p.add(wx, wy, wz, m);
                } else {
                    p.set(wx, wy, wz, m);
                }
            }
        }
    }

    /** Keeps the text of a sign or the pattern of a banner with its block. */
    void extra(Painter p, Template t, int lx, int layer, int lz, int wx, int wy, int wz, Mat m) {
        Object data = t.data.get(index(t, lx, layer, lz));
        if (data != null && !(data instanceof String)) {
            p.extras.add(new Painter.Extra(wx, wy, wz, m, data));
        }
    }

    /** What the container at this place is stocked with: what its name says, otherwise what the building is known for. */
    String kind(Template t, int lx, int layer, int lz) {
        return t.data.isEmpty() || !(t.data.get(index(t, lx, layer, lz)) instanceof String kind) ? building.loot : kind;
    }

    /** Whether the container at this place has a name of its own. */
    boolean named(Template t, int lx, int layer, int lz) {
        return t.data.get(index(t, lx, layer, lz)) instanceof String;
    }

    private int index(Template t, int lx, int layer, int lz) {
        return switch (rot) {
            case 1 -> t.index(lz, layer, building.d - 1 - lx);
            case 2 -> t.index(building.w - 1 - lx, layer, building.d - 1 - lz);
            case 3 -> t.index(building.w - 1 - lz, layer, lx);
            default -> t.index(lx, layer, lz);
        };
    }

    /** One cell of a part, turned the way the building stands. */
    Mat cell(Template t, int lx, int layer, int lz) {
        return switch (rot) {
            case 1 -> t.get(lz, layer, building.d - 1 - lx);
            case 2 -> t.get(building.w - 1 - lx, layer, building.d - 1 - lz);
            case 3 -> t.get(building.w - 1 - lz, layer, lx);
            default -> t.get(lx, layer, lz);
        };
    }

    Mat age(Mat m, int wx, int wy, int wz) {
        return age(m, wx, wy, wz, 1);
    }

    /** Only this share of what time would have changed really is. */
    Mat age(Mat m, int wx, int wy, int wz, float wear) {
        String swap = variant.get(m.id);
        if (swap != null) {
            m = m.withId(swap);
        }
        m = m.turn(rot);
        if (abandoned && (m.kind == Mat.Kind.SOLID || m.kind == Mat.Kind.PARTIAL)) {
            Mat[] old = ageing == null ? null : ageing.get(m.id);
            if (old != null && Rand.smooth(seed ^ 0xA6E, wx, wy, wz, 4) * 0.6F + Rand.at(seed ^ 0xA6F, wx, wy, wz) * 0.4F > 0.62F
                    && (wear >= 1 || Rand.at(seed ^ 0xA71, wx, wy, wz) < wear)) {
                return m.withId(old[Rand.below(Rand.hash(seed ^ 0xA70, wx, wy, wz), old.length)].id);
            }
        }
        return m;
    }

    /** Shared by every painter; set when the library is loaded. */
    public static volatile Map<String, Mat[]> ageing;

    private void debris(Painter p, int fromX, int toX, int fromZ, int toZ) {
        int street = y + building.sink;
        for (int wz = fromZ; wz <= toZ; wz++) {
            for (int wx = fromX; wx <= toX; wx++) {
                int ox = Math.max(0, Math.max(x - wx, wx - (x + w - 1))), oz = Math.max(0, Math.max(z - wz, wz - (z + d - 1)));
                float away = (float) Math.sqrt(ox * ox + oz * oz);
                if (away > DEBRIS || away == 0 && ruin != Ruin.COLLAPSED) {
                    continue;
                }
                float n = Rand.smooth(seed ^ 0xDEB, wx, wz, 4);
                float tall = ruin == Ruin.COLLAPSED ? (1 - away / DEBRIS) * 4.5F * n + (away == 0 ? 0.5F : 0)
                        : (1 - away / DEBRIS) * 4 * (n - 0.35F);
                int c = Painter.column(wx - p.x0, wz - p.z0);
                if (p.flag[c] == Painter.WATERSIDE || Math.abs(p.ground[c] - street) > (p.flag[c] == Painter.WILD ? 0 : 2)) {
                    continue;
                }
                for (int h = 1; h <= Math.round(tall); h++) {
                    Mat m = building.rubble[Rand.below(Rand.hash(seed, wx, h, wz), building.rubble.length)];
                    p.add(wx, (away == 0 ? street : p.ground[c]) + h, wz, m);
                }
            }
        }
    }
}
