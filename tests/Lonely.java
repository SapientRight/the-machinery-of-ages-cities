import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.tmoa.cities.core.*;

import java.nio.file.Path;
import java.util.*;
import java.util.stream.LongStream;

/**
 * Checks the lone places: how many there are, that they keep away from everything else, that the order of asking does not
 * matter, that old land stays as it is, and that players can add, swap and remove them. Lonely &lt;data folder&gt; [seeds]
 */
public final class Lonely {
    private static final int REACH = 6144, OLD = 1000;
    private static final Map<String, Template> PARTS = new HashMap<>();
    private static Map<String, JsonObject> shipped;
    private static Path data;
    private static int checks, problems;

    /** The land of the other checks, with woods on half of it. */
    private record Woods(City.Land land, long seed) implements Terrain {
        public int ground(int x, int z) {
            return land.ground(x, z);
        }

        public String climate(int x, int z) {
            return land.climate(x, z);
        }

        public int seaLevel() {
            return land.seaLevel();
        }

        public String shore(int x, int z) {
            return land.shore(x, z);
        }

        public boolean wooded(int x, int z) {
            return Rand.smooth(seed ^ 77, x, z, 300) > .5F;
        }
    }

    private static synchronized void check(boolean fine, String what) {
        checks++;
        if (!fine && problems++ < 25) {
            System.out.println("PROBLEM " + what);
        }
    }

    private static Library with(Map<String, String> more) {
        Map<String, JsonObject> all = new HashMap<>(shipped);
        more.forEach((name, text) -> all.put(name, JsonParser.parseString(text).getAsJsonObject()));
        return Data.library(data, all, PARTS);
    }

    private static Planner planner(long seed, Library library, Options options, Wilds.OldGround old) {
        return new Planner(seed, library, new Woods(new City.Land(seed, null), seed), options, spot -> Settlement.NEW, old);
    }

    private static Planner planner(long seed, Library library) {
        return planner(seed, library, Options.DEFAULT, (a, b, c, d) -> false);
    }

    private static Options apart(int distance) {
        Options o = Options.DEFAULT;
        return new Options(distance, o.spawnDistance(), o.roads(), o.hills(), o.ruin(), o.overgrowth(), o.cars(), o.clutter(), o.basements(),
                o.alone(), o.largePlaces(), o.airports(), o.shares(), o.disabled());
    }

    private static Options often(float alone) {
        return sizes(alone, alone > 0 ? Options.DEFAULT.largePlaces() : 0, alone > 0 ? Options.DEFAULT.airports() : 0);
    }

    private static Options sizes(float alone, int large, int airports) {
        Options o = Options.DEFAULT;
        return new Options(o.spacing(), o.spawnDistance(), o.roads(), o.hills(), o.ruin(), o.overgrowth(), o.cars(), o.clutter(), o.basements(),
                alone, large, airports, o.shares(), o.disabled());
    }

    private static Lone nearest(Planner planner, String place) {
        return planner.wilds.nearest(0, 0, p -> p.name.equals(place), l -> true, 40000);
    }

    private static String squares(Lone lone) {
        JsonObject file = shipped.get("place/" + lone.place.name);
        return file != null && file.has("squares") ? file.get("squares").getAsString() : "small";
    }

    private static boolean large(Lone lone) {
        return !squares(lone).equals("small");
    }

    private static boolean airport(Lone lone) {
        return squares(lone).equals("airport");
    }

    private static String text(Lone lone) {
        StringBuilder text = new StringBuilder(lone.place.name + " " + lone.ground.x + " " + lone.y + " " + lone.ground.z);
        lone.buildings.forEach(b -> text.append(' ').append(b.building.name).append(b.x).append(',').append(b.z).append(b.rot).append(b.floors)
                .append(b.ruin).append(b.seed));
        return text.toString();
    }

    /** All places of a region by their text, asked chunk by chunk. */
    private static Map<String, Lone> all(Planner planner, boolean backwards) {
        Map<String, Lone> found = new TreeMap<>();
        for (int i = -REACH; i < REACH; i += 16) {
            for (int j = -REACH; j < REACH; j += 16) {
                int x = backwards ? -i - 16 : i, z = backwards ? -j - 16 : j;
                Lone lone = planner.lone(x, z, x + 15, z + 15);
                if (lone != null) {
                    found.put(text(lone), lone);
                }
            }
        }
        return found;
    }

    public static void main(String[] args) throws Exception {
        data = Path.of(args[0]);
        shipped = Data.files(data);
        Template box = new Template(14, 5, 12);
        for (int i = 0; i < 14 * 12; i++) {
            box.set(i % 14, 0, i / 14, Mat.of("minecraft:sponge"));
        }
        PARTS.put("tmoa_cities:box/base", box);
        Template large = new Template(26, 5, 24);
        for (int i = 0; i < 26 * 24; i++) {
            large.set(i % 26, 0, i / 26, Mat.of("minecraft:sponge"));
        }
        PARTS.put("tmoa_cities:large/base", large);
        Library library = with(Map.of());
        library.problems.forEach(p -> check(false, p.toString()));
        Placed.ageing = library.ageing;
        int seeds = args.length > 1 ? Integer.parseInt(args[1]) : 8;
        Map<String, Integer> kinds = new TreeMap<>();
        LongStream.rangeClosed(1, seeds).parallel().forEach(seed -> region(seed, library, kinds));
        int sum = kinds.values().stream().mapToInt(i -> i).sum();
        double area = seeds * Math.pow(2 * REACH / 1000.0, 2);
        System.out.printf("%d lone places on %.0f square kilometres, one on %.2f: %s%n", sum, area, area / sum, kinds);
        // Airports are too rare for the regions above, so the nearest one counts.
        library.places.values().forEach(p -> check(kinds.containsKey(p.name) || nearest(planner(1, library), p.name) != null, "never seen: " + p.name));
        for (int distance : new int[] {1024, 1536}) {
            for (String size : List.of("large", "airport")) {
                System.out.println("settlements " + distance + " apart: " + planner(3, library, apart(distance), (a, b, c, d) -> false).wilds.count(size, 0, 0, 6));
            }
        }
        paint(library);
        players(library);
        System.out.println(checks + " checks, problems: " + problems);
        System.exit(problems == 0 ? 0 : 1);
    }

    private static void region(long seed, Library library, Map<String, Integer> kinds) {
        Planner planner = planner(seed, library);
        Map<String, Lone> found = all(planner, false);
        check(found.keySet().equals(all(planner(seed, library), true).keySet()), "another answer when asked in another order, seed " + seed);
        found.values().forEach(lone -> {
            synchronized (kinds) {
                kinds.merge(lone.place.name, 1, Integer::sum);
            }
            keepsAway(planner, lone, seed);
        });

        // Land that is there already gets nothing, the rest stays what it is.
        Map<String, Lone> beside = all(planner(seed, library, Options.DEFAULT, (minX, minZ, maxX, maxZ) -> minX < OLD), false);
        beside.values().forEach(l -> l.buildings.forEach(b -> check(b.x >= OLD, "a place on old land: " + text(l))));
        Set<String> kept = new TreeSet<>(beside.keySet());
        kept.retainAll(found.keySet());
        check(kept.size() >= beside.size() - 24 && !beside.isEmpty(), "old land changes the new land far away: " + kept.size() + " of " + beside.size());

        check(all(planner(seed, library, often(0), (a, b, c, d) -> false), false).isEmpty(), "places although they are switched off");
        int more = all(planner(seed, library, often(3), (a, b, c, d) -> false), false).size();
        check(more > found.size() * 1.3, "three times as often gives " + more + " instead of " + found.size());

        // Without the large places the small ones stay where they are, and some more come.
        Map<String, Lone> small = all(planner(seed, library, sizes(1, 0, 0), (a, b, c, d) -> false), false);
        check(small.values().stream().noneMatch(Lonely::large), "large places although they are switched off");
        // Only a place whose first spot lies on the land of a large one takes the next spot of its square.
        found.forEach((text, l) -> check(large(l) || small.containsKey(text) || small.values().stream().anyMatch(first -> first.place == l.place
                && Math.floorDiv(first.ground.x, 512) == Math.floorDiv(l.ground.x, 512) && Math.floorDiv(first.ground.z, 512) == Math.floorDiv(l.ground.z, 512)
                && found.values().stream().anyMatch(g -> large(g) && Math.hypot(g.ground.x - first.ground.x, g.ground.z - first.ground.z) < 400)),
                "moved by a large place: " + text));

        // One more kind only takes squares, it moves nothing.
        Library larger = with(Map.of("building/box", BOX, "place/box", "{\"building\":\"box\",\"weight\":6}"));
        Map<String, Lone> now = all(planner(seed, larger), false);
        now.keySet().stream().filter(t -> !t.startsWith("box ")).forEach(t -> check(found.containsKey(t), "moved by another kind: " + t));
        check(now.keySet().stream().anyMatch(t -> t.startsWith("box ")), "a place of a player is never seen, seed " + seed);
    }

    private static final String BOX = "{\"parts\":{\"base\":\"tmoa_cities:box/base\"},\"tiers\":[\"*\"],\"styles\":[\"*\"],\"zones\":[\"*\"],\"weight\":0}";

    private static void keepsAway(Planner planner, Lone lone, long seed) {
        String where = text(lone) + ", seed " + seed;
        for (Placed b : lone.buildings) {
            check(b.y == lone.y + (b.building.isProp() ? 1 : 0), "not on the plot: " + where);
        }
        check(lone.y > 62, "in the water: " + where);
        for (int cx = planner.cell(lone.ground.x) - 1; cx <= planner.cell(lone.ground.x) + 1; cx++) {
            for (int cz = planner.cell(lone.ground.z) - 1; cz <= planner.cell(lone.ground.z) + 1; cz++) {
                Settlement s = planner.settlement(cx, cz);
                if (s != null) {
                    double away = Math.hypot(s.x - lone.ground.x, s.z - lone.ground.z) - s.tier.radius;
                    check(away > (large(lone) ? 110 : 60), (int) away + " blocks to " + s.name() + ": " + where);
                }
            }
        }
        if (lone.place.climates.contains("road")) {
            besideRoad(planner, lone, where);
            return;
        }
        if (lone.place.climates.contains("shore")) {
            Placed b = lone.buildings.get(0);
            int[] out = OUT[b.rot];
            int x = b.x + b.w / 2 + out[0] * (b.w / 2 + 14), z = b.z + b.d / 2 + out[1] * (b.d / 2 + 14);
            check(planner.terrain.ground(x, z) < 62, "no sea before " + where);
            int fx = b.x + b.w / 2 + out[0] * (b.w / 2 - 1), fz = b.z + b.d / 2 + out[1] * (b.d / 2 - 1);
            check(planner.terrain.shore(b.x + b.w / 2, b.z + b.d / 2).equals("beach") && planner.terrain.shore(fx, fz).equals("beach"), "on no beach: " + where);
            check(planner.terrain.ground(lone.ground.x, lone.ground.z) >= 60, "stands in the sea: " + where);
        }
        for (Placed b : lone.buildings) {
            check(planner.roads(b.x, b.z, b.x + 15, b.z + 15).isEmpty(), "on a road: " + where);
        }
    }

    /** One road passes the front of the plot and stays off it; no other road is near. */
    private static void besideRoad(Planner planner, Lone lone, String where) {
        Placed b = lone.buildings.get(0);
        Set<Road> roads = new HashSet<>();
        for (int x = b.x - 32; x < b.x + b.w + 32; x += 16) {
            for (int z = b.z - 32; z < b.z + b.d + 32; z += 16) {
                roads.addAll(planner.roads(x, z, x + 15, z + 15));
            }
        }
        check(roads.size() == 1, roads.size() + " roads beside " + where);
        double near = 1e9;
        for (Road road : roads) {
            for (int i = 0; i < road.points(); i++) {
                double ox = Math.max(0, Math.max(b.x - road.xs[i], road.xs[i] - b.x - b.w + 1)), oz = Math.max(0, Math.max(b.z - road.zs[i],
                        road.zs[i] - b.z - b.d + 1));
                near = Math.min(near, Math.hypot(ox, oz) - road.width / 2.0);
            }
        }
        check(near >= 3 && near <= 14, near + " blocks from the edge of the road to " + where);
    }

    /** Which way the front of a building looks when it is turned. */
    private static final int[][] OUT = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};

    private static long cell(int x, int y, int z) {
        return (long) (x + 8000000) << 36 | (long) (y + 64) << 25 | z + 8000000;
    }

    /** Drives from the edge of the plot to the road without a gap and without a step higher than one block. */
    private static void drive(Planner planner, Lone lone, Map<Long, Mat> blocks) {
        Placed b = lone.buildings.get(0);
        int[] out = OUT[b.rot];
        Road road = planner.roads(b.x, b.z, b.x + b.w - 1, b.z + b.d - 1).stream().findFirst().orElse(null);
        if (road == null) {
            road = planner.roads(b.x + out[0] * 16, b.z + out[1] * 16, b.x + b.w - 1 + out[0] * 16, b.z + b.d - 1 + out[1] * 16).get(0);
        }
        int wide = b.rot % 2 == 0 ? b.w : b.d;
        for (int u : new int[] {4, wide - 5}) {
            int x = out[0] == 0 ? b.x + u : out[0] > 0 ? b.x + b.w - 1 : b.x, z = out[1] == 0 ? b.z + u : out[1] > 0 ? b.z + b.d - 1 : b.z;
            int y = lone.y;
            boolean arrived = false;
            for (int i = 0; i < 40 && !arrived; i++) {
                x += out[0];
                z += out[1];
                int next = Integer.MIN_VALUE;
                for (int k = y + 1; k >= y - 1 && next == Integer.MIN_VALUE; k--) {
                    if (solid(blocks.get(cell(x, k, z))) && !solid(blocks.get(cell(x, k + 1, z))) && !solid(blocks.get(cell(x, k + 2, z)))) {
                        next = k;
                    }
                }
                if (next == Integer.MIN_VALUE) {
                    break;
                }
                y = next;
                for (int p = 0; p < road.points(); p++) {
                    arrived |= Math.hypot(road.xs[p] - x, road.zs[p] - z) < road.width / 2.0 + 1;
                }
            }
            check(arrived, "the driveway " + u + " ends at " + x + " " + y + " " + z + ": " + text(lone));
        }
    }

    private static boolean solid(Mat m) {
        return m != null && !m.isAir() && m.kind != Mat.Kind.PLANT && m.kind != Mat.Kind.FLOOR_BOUND;
    }

    /** Draws every kind a few times: all blocks of its buildings are there, and nothing fails. */
    private static void paint(Library library) {
        Map<String, Integer> drawn = new TreeMap<>();
        long time = 0;
        int chunks = 0, containers = 0, spawners = 0;
        for (long seed = 1; seed <= 6; seed++) {
            Planner planner = planner(seed, library);
            List<Lone> lones = new ArrayList<>(all(planner, false).values());
            if (seed <= 2) {
                lones.add(nearest(planner, "airport"));
                keepsAway(planner, lones.get(lones.size() - 1), seed);
            }
            for (Lone lone : lones) {
                if (drawn.merge(lone.place.name, 1, Integer::sum) > 6) {
                    continue;
                }
                int blocks = 0, height = 0, far = airport(lone) ? 22 : large(lone) ? 9 : 4;
                Map<Long, Mat> all = new HashMap<>();
                Set<String> laid = new HashSet<>();
                for (int cx = (lone.ground.x >> 4) - far; cx <= (lone.ground.x >> 4) + far; cx++) {
                    for (int cz = (lone.ground.z >> 4) - far; cz <= (lone.ground.z >> 4) + far; cz++) {
                        Painter p = new Painter(-64, 384);
                        p.reset(cx, cz);
                        ground(p, planner);
                        long start = System.nanoTime();
                        if (!p.wanted(planner) || !p.paint(planner)) {
                            continue;
                        }
                        time += System.nanoTime() - start;
                        chunks++;
                        for (int y = p.low; y <= p.high; y++) {
                            for (int i = 0; i < 256; i++) {
                                Mat m = p.get((cx << 4) + i % 16, y, (cz << 4) + i / 16);
                                if (m != null) {
                                    laid.add(m.id.replaceAll("\\[.*", ""));
                                }
                                if (m != null && !m.id.equals("minecraft:air") && y <= lone.y) {
                                    all.put(cell((cx << 4) + i % 16, y, (cz << 4) + i / 16), m);
                                } else if (m != null && !m.id.equals("minecraft:air")) {
                                    blocks++;
                                    all.put(cell((cx << 4) + i % 16, y, (cz << 4) + i / 16), m);
                                    height = Math.max(height, y - lone.y);
                                }
                            }
                        }
                        for (Painter.Mark m : p.marks) {
                            if (m.x() >> 4 == cx && m.z() >> 4 == cz) {
                                containers++;
                                spawners += m.category().equals("spawner") ? 1 : 0;
                            }
                        }
                    }
                }
                if (lone.place.climates.contains("road")) {
                    drive(planner, lone, all);
                }
                JsonObject file = shipped.get("place/" + lone.place.name);
                for (JsonElement strip : file.has("strips") ? file.getAsJsonArray("strips") : new JsonArray()) {
                    JsonElement of = strip.getAsJsonObject().get("blocks");
                    check(laid.stream().anyMatch(id -> of.toString().contains(id)), "a strip is missing, " + of + ": " + text(lone));
                }
                check(blocks > 60 && height > 2, "nothing stands there: " + text(lone) + ", " + blocks + " blocks, " + height + " high");
            }
        }
        System.out.printf("%d chunks drawn in %.2f ms each, %d containers and spawners marked%n", chunks, time / 1e6 / chunks, containers);
        check(containers > 0, "no containers");
    }

    private static void ground(Painter p, Planner planner) {
        Mat grass = Mat.of("minecraft:grass_block[snowy=false]");
        for (int c = 0; c < Painter.S * Painter.S; c++) {
            int y = planner.terrain.ground(p.x0 + c % Painter.S, p.z0 + c / Painter.S);
            p.ground[c] = y;
            p.top[c] = Math.max(y, 62);
            p.skin[c] = y < 62 ? null : grass;
        }
    }

    private static Map<String, Integer> standing(Library library) {
        Map<String, Integer> seen = new TreeMap<>();
        for (long seed = 1; seed <= 3; seed++) {
            all(planner(seed, library), false).values().forEach(l -> l.buildings.forEach(b -> seen.merge(b.building.name, 1, Integer::sum)));
        }
        return seen;
    }

    private static void players(Library plain) {
        Map<String, Integer> before = standing(plain);
        String box = "building/box";
        for (String old : List.of("lone_cabin", "lone_farmhouse", "lone_prepper")) {
            Library swapped = with(Map.of(box, BOX, "change/a", "{\"building\":\"box\",\"instead_of\":\"" + old + "\"}"));
            Map<String, Integer> seen = standing(swapped);
            check(swapped.problems.isEmpty() && !seen.containsKey(old) && seen.getOrDefault("box", 0) > 0, "swap of " + old + ": "
                    + swapped.problems + seen);
            Library both = with(Map.of(box, BOX, "change/a", "{\"building\":\"box\",\"like\":\"" + old + "\"}"));
            seen = standing(both);
            check(both.problems.isEmpty() && seen.containsKey(old) && seen.getOrDefault("box", 0) > 0, "one more beside " + old + ": "
                    + both.problems + seen);
            Library gone = with(Map.of("change/a", "{\"remove\":\"" + old + "\"}"));
            check(gone.problems.isEmpty() && !standing(gone).containsKey(old), "removal of " + old + ": " + gone.problems);
        }
        // Buildings of the cities that also stand at a place: what a player wished for the cities goes on as before.
        String depot = "building/large", yard = "{\"parts\":{\"base\":\"tmoa_cities:large/base\"},\"tiers\":[\"*\"],\"styles\":[\"*\"],\"zones\":[\"*\"],\"weight\":0}";
        Library station = with(Map.of(depot, yard, "change/a", "{\"building\":\"large\",\"instead_of\":\"small_fire_station\"}"));
        check(station.problems.isEmpty() && station.standing("small_fire_station").get(0).name.equals("small_fire_station"),
                "a larger fire station for the cities only: " + station.problems);
        Library closed = with(Map.of("change/a", "{\"remove\":\"small_fire_station\"}"));
        check(closed.problems.toString().contains("still_needed"), "a fire station that is still needed: " + closed.problems);
        check(before.containsKey("village_barn_plains"), "the barn of the farm: " + before);

        Library never = with(Map.of("place/lone_cabin", "{\"building\":\"lone_cabin\",\"weight\":0}"));
        check(never.problems.isEmpty() && !standing(never).containsKey("lone_cabin"), "a cabin that was switched off");
        Library woods = with(Map.of(box, BOX, "place/box", "{\"building\":\"box\",\"weight\":12,\"climates\":[\"forest\",\"taiga\"]}"));
        for (long seed = 1; seed <= 3; seed++) {
            Planner planner = planner(seed, woods);
            all(planner, false).values().stream().filter(l -> l.place.name.equals("box")).forEach(l -> check(l.ground.climate.equals("taiga"),
                    "a wish for the woods of the taiga: " + l.ground.climate));
        }
        mistake("unknown_building", "{\"building\":\"not_there\"}");
        mistake("unknown_country", "{\"building\":\"box\",\"climates\":[\"moon\"]}");
        mistake("outside_plot", "{\"size\":[20,20],\"pieces\":[{\"building\":\"box\",\"x\":10}]}");
        mistake("bad_number", "{\"size\":[200,20],\"pieces\":[{\"building\":\"box\"}]}");
        mistake("bad_number", "{\"building\":\"box\",\"weight\":-1}");
        mistake("bad_number", "{\"building\":\"box\",\"belt\":1}");
        mistake("bad_number", "{\"building\":\"box\",\"strips\":[{\"size\":[0,4],\"blocks\":\"minecraft:stone\"}]}");
        mistake("unknown_squares", "{\"building\":\"box\",\"squares\":\"huge\"}");
        Library large = with(Map.of(box, BOX, "place/box", "{\"squares\":\"large\",\"weight\":60,\"size\":[140,60],\"pieces\":[{\"building\":\"box\","
                + "\"x\":100,\"z\":20}],\"strips\":[{\"x\":4,\"z\":4,\"size\":[80,6],\"blocks\":\"minecraft:gravel\"}]}"));
        check(large.problems.isEmpty() && standing(large).containsKey("box"), "a large place of a player: " + large.problems);
    }

    private static void mistake(String key, String place) {
        Library library = with(Map.of("building/box", BOX, "place/box", place));
        check(library.problems.toString().contains(key) && !library.places.containsKey("box"), key + " is reported: " + library.problems);
    }
}
