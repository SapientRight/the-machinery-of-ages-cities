import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.tmoa.cities.core.*;

import java.nio.file.Path;
import java.util.*;

/**
 * Checks what players can do to the list of buildings: swaps, additions, removals and own cities. Looks at planned
 * settlements, not only at the lists, because a building that is allowed somewhere but never fits is no use to anybody.
 *
 * Rules &lt;data folder&gt; &lt;tests folder&gt; [shapes]: with the last word it only lists the size of every building
 */
public final class Rules {
    private static final String ANYWHERE = "\"tiers\":[\"village\"],\"climates\":[\"*\"]";
    private static Path data;
    private static Map<String, JsonObject> shipped;
    private static final Map<String, Template> PARTS = new java.util.concurrent.ConcurrentHashMap<>();
    private static int checks, failures;

    public static void main(String[] args) throws Exception {
        data = Path.of(args[0]);
        shipped = Data.files(data);
        if (args.length > 2) {
            shapes(with(Map.of())).forEach((name, shape) -> System.out.println(name + " " + shape));
            return;
        }
        Library plain = with(Map.of());
        swaps(plain);
        services(plain);
        sizes(plain);
        mistakes(plain);
        ownCities(plain);
        settings(plain);
        basements(plain);
        storeysBelow(plain);
        shops(plain);
        oldFiles(plain, Path.of(args[1]));
        System.out.printf("%d checks, %d failed%n", checks, failures);
        System.exit(failures == 0 ? 0 : 1);
    }

    /** Ground floors to choose from, containers with a kind of their own, and what older settlements know of them. */
    private static void shops(Library plain) {
        check(Json.version("1.4.0") == 10400 && Json.version("1.3") == 10300 && Json.version("2.0.11-beta") == 20011, "versions as numbers");
        check("gym".equals(Template.kind("\"loot: gym\"")) && "gym".equals(Template.kind("{\"text\":\"loot:gym\"}")), "the kind in a name");
        check(Template.kind("My loot: all of it") == null && Template.kind("") == null, "an ordinary name is no kind");
        int choices = 0;
        for (Library.Building b : plain.designs.values()) {
            if (b.grounds.size() < 2) {
                continue;
            }
            choices++;
            Set<Template> seen = new HashSet<>();
            for (long seed = 0; seed < 400; seed++) {
                seen.add(b.ground(Settlement.NEW, seed * 0x9E3779B97F4A7C15L));
                check(b.ground(10300, seed) == b.base, b.name + " keeps its shop in old cities");
            }
            check(seen.size() == b.grounds.size(), b.name + " uses all its ground floors");
            check(b.grounds.stream().skip(1).allMatch(t -> t.data.values().stream().anyMatch(k -> k instanceof String)),
                    b.name + " has containers that fit the shop");
        }
        check(choices >= 9, "enough buildings with a choice of shops: " + choices);
        for (Library.Style s : plain.styles.values()) {
            if (s.tiers.contains("town")) {
                Map<String, Integer> seen = count(plain, s.name, 200);
                int diners = plain.designs.values().stream().filter(b -> b.role.equals("diner")).mapToInt(b -> seen.getOrDefault(b.name, 0)).sum();
                System.out.println(s.name + ": " + diners + " diners in 200 towns");
                check(diners == 200, "a diner for " + s.name);
            }
            if (s.tiers.contains("mega")) {
                Map<String, Integer> seen = count(plain, s.name, 60);
                System.out.println(s.name + ": " + seen.getOrDefault("mega_hospital", 0) + " main and " + seen.getOrDefault("metro_hospital", 0)
                        + " other hospitals in 60 cities");
                check(seen.getOrDefault("mega_hospital", 0) == 60, "one main hospital for every " + s.name);
                check(seen.getOrDefault("metro_hospital", 0) >= 60, "the other hospital stays in " + s.name);
            }
        }
        for (String name : List.of("mega_hospital", "city_cafe", "city_pizzeria", "small_stairway_flats", "town_grill_timber")) {
            Library.Building b = plain.designs.get(name);
            check(b.existed(Settlement.NEW) && b.existed(10400) && !b.existed(10300), name + " only in cities from 1.4.0 on");
        }
    }

    /** Footprint and heights of every building: a part that a player changed has to go on fitting to the others. */
    private static Map<String, String> shapes(Library library) {
        Map<String, String> shapes = new TreeMap<>();
        library.designs.values().forEach(b -> shapes.put(b.name, b.w + "x" + b.d + " " + b.sink + " " + b.baseHeight + " "
                + b.floors.stream().map(t -> "" + t.h).toList() + " " + (b.roof != null)));
        return shapes;
    }

    /** What players made with older versions: real files of a game with 1.3.0, and changed parts of our own buildings. */
    private static void oldFiles(Library plain, Path tests) throws Exception {
        Map<String, String> now = shapes(plain);
        for (String line : java.nio.file.Files.readAllLines(tests.resolve("shapes-1.3.0.txt"))) {
            String name = line.substring(0, line.indexOf(' '));
            check(line.substring(name.length() + 1).equals(now.get(name)), "the parts of 1.3.0 still fit: " + line + ", now " + now.get(name));
        }

        Path old = tests.resolve("old_designs/data/tmoa_cities");
        Map<String, String> files = new HashMap<>();
        Data.files(old).forEach((name, json) -> files.put(name, json.toString()));
        List<String> parts = new ArrayList<>();
        try (var all = java.nio.file.Files.walk(old.resolve("structure"))) {
            for (Path p : (Iterable<Path>) all.filter(f -> f.toString().endsWith(".nbt"))::iterator) {
                String id = old.resolve("structure").relativize(p).toString().replace('\\', '/').replace(".nbt", "");
                PARTS.put("tmoa_cities:" + id, Data.template(p));
                parts.add("tmoa_cities:" + id);
            }
        }
        // The wish to remove a school that is needed was refused already then.
        String school = files.remove("change/small_school__all");
        Library library = with(files);
        check(library.problems.isEmpty(), "old files load without a fault: " + library.problems);
        for (String made : List.of("my_house", "my_shop", "cellar_house", "my_gift")) {
            check(library.designs.containsKey(made), made + " is there");
        }
        Library.Building house = library.designs.get("my_house"), cellar = library.designs.get("cellar_house");
        check(house.w == 14 && house.d == 12 && house.floors.size() == 1 && house.grounds.size() == 1, "my_house has its shape");
        check(cellar.basement != null && cellar.basementFault() == null, "cellar_house has its basement");
        check(house.existed(10200) && house.existed(Settlement.NEW), "a design of a player goes to cities of every age");
        check(count(library, "town_savanna", 12).containsKey("my_house"), "the old swap still works");
        Map<String, Integer> town = count(library, "test_town", 30);
        check(town.containsKey("my_house") && town.containsKey("my_shop"), "the old city has the swap and the addition: " + town);
        check(!count(library, "screen_city", 2).isEmpty(), "the copy of the old city");
        Map<String, Integer> police = count(library, "small_aegean", 6);
        check(!police.containsKey("small_police") && police.containsKey("my_house"), "an old swap of a police station");
        files.put("change/small_school__all", school);
        check(!with(files).problems.isEmpty() && count(with(files), "small_aegean", 6).containsKey("small_school"), "a needed school stays");
        parts.forEach(PARTS::remove);

        // Buildings that have more ground floors since: a changed one stays the only one, swaps go on, a kept description as well.
        for (Library.Building b : plain.designs.values()) {
            if (b.grounds.size() < 2) {
                continue;
            }
            JsonObject json = shipped.get("building/" + b.name), before = json.deepCopy();
            JsonObject kept = Library.Building.keepGround(json, id -> id.endsWith("/base"));
            check(with(Map.of("building/" + b.name, kept.toString())).designs.get(b.name).grounds.size() == 1,
                    "the ground floor a player changed is the only one of " + b.name);
            check(json.equals(before) && Library.Building.keepGround(json, id -> id.endsWith("/roof")) == json, "all of them otherwise");
            before.getAsJsonObject("parts").remove("ground_floors");
            before.remove("ground_floors_since");
            check(with(Map.of("building/" + b.name, before.toString())).problems.isEmpty(), "a description of 1.3.0 for " + b.name);
            String city = plain.styles.values().stream().filter(b::standsIn).findFirst().orElseThrow().name;
            Map<String, Integer> seen = count(with(Map.of("building/box_14_12", box(14, 12), "change/a", swap("box_14_12", b.name, ""))), city, 6);
            check(!seen.containsKey(b.name) && seen.containsKey("box_14_12"), "an old swap of " + b.name);
        }
    }

    private static synchronized void check(boolean fine, String what) {
        checks++;
        if (!fine) {
            failures++;
            System.out.println("FAILED " + what);
        }
    }

    /** The shipped data with some files on top; designs "box_w_d" get a plain floor of that size. */
    private static Library with(Map<String, String> files) {
        Map<String, JsonObject> all = new HashMap<>(shipped);
        files.forEach((name, text) -> all.put(name, JsonParser.parseString(text).getAsJsonObject()));
        for (String name : files.keySet()) {
            if (name.startsWith("building/box_")) {
                String[] size = name.split("_");
                Template t = new Template(Integer.parseInt(size[1]), 5, Integer.parseInt(size[2]));
                for (int i = 0; i < t.w * t.d; i++) {
                    t.set(i % t.w, 0, i / t.w, Mat.of("minecraft:stone"));
                }
                PARTS.put("tmoa_cities:" + name.substring(9) + "/base", t);
            }
        }
        return Data.library(data, all, PARTS);
    }

    private static String box(int w, int d) {
        return "{\"parts\":{\"base\":\"tmoa_cities:box_" + w + "_" + d
                + "/base\"},\"tiers\":[\"*\"],\"styles\":[\"*\"],\"zones\":[\"*\"],\"weight\":0}";
    }

    private static String swap(String fresh, String old, String more) {
        return "{\"building\":\"" + fresh + "\",\"instead_of\":\"" + old + "\"" + more + "}";
    }

    /** How often each building stands in some settlements of one city type. */
    private static Map<String, Integer> count(Library library, String style, int settlements) {
        Map<String, Integer> seen = new HashMap<>();
        Library.Style s = library.styles.get(style);
        for (Library.Tier tier : library.tiers) {
            if (s.tiers.contains(tier.name)) {
                for (int i = 1; i <= settlements; i++) {
                    Settlement place = Settlement.sample(library, Options.DEFAULT, tier, s, "temperate", 0, 70, 0, i * 7919L);
                    place.layout().buildings.forEach(b -> seen.merge(b.building.name, 1, Integer::sum));
                }
            }
        }
        return seen;
    }

    /** An ordinary building of this city, wide enough that a design of 14 x 12 can stand in for it. */
    private static String ordinary(Library library, String style) {
        return library.buildings.values().stream()
                .filter(b -> !b.isProp() && b.role.isEmpty() && b.standsIn(library.styles.get(style)) && b.w >= 14 && b.d >= 12)
                .findFirst().orElseThrow().name;
    }

    private static void swaps(Library plain) {
        String city = "small_aegean", old = ordinary(plain, city), fresh = "box_14_12";
        String other = plain.styles.values().stream().filter(s -> !s.name.equals(city) && plain.designs.get(old).standsIn(s))
                .map(s -> s.name)
                .findFirst().orElse(null);
        int before = count(plain, city, 12).getOrDefault(old, 0);
        check(before > 0, old + " stands in " + city + " to begin with");

        Library everywhere = with(Map.of("building/" + fresh, box(14, 12), "change/a", swap(fresh, old, "")));
        Map<String, Integer> seen = count(everywhere, city, 12);
        check(everywhere.problems.isEmpty(), "a swap without problems: " + everywhere.problems);
        check(!seen.containsKey(old) && seen.getOrDefault(fresh, 0) > 0, "swap everywhere: old " + seen.get(old) + ", new "
                + seen.get(fresh)
                + ", before " + before);
        check(everywhere.buildings.values().stream().filter(b -> b.name.equals(fresh)).allMatch(b -> old.equals(b.standsFor)),
                "the new one knows whom it stands for");

        Library one = with(Map.of("building/" + fresh, box(14, 12), "change/a", swap(fresh, old, ",\"cities\":[\"" + city + "\"]")));
        check(!count(one, city, 12).containsKey(old), "a swap in one city takes the old one out there");
        if (other != null) {
            Map<String, Integer> there = count(one, other, 12);
            check(there.getOrDefault(old, 0) > 0 && !there.containsKey(fresh), "and leaves " + other + " alone");
        }

        Library both = with(Map.of("building/" + fresh, box(14, 12), "change/a", "{\"building\":\"" + fresh + "\",\"like\":\"" + old
                + "\"}"));
        seen = count(both, city, 30);
        check(seen.getOrDefault(old, 0) > 0 && seen.getOrDefault(fresh, 0) > 0, "an addition stands next to the old one");

        Library gone = with(Map.of("change/a", "{\"remove\":\"" + old + "\"}"));
        check(gone.problems.isEmpty() && !count(gone, city, 12).containsKey(old), "a removal: " + gone.problems);

        Library chain = with(Map.of("building/" + fresh, box(14, 12), "building/box_12_12", box(12, 12),
                "change/a", swap(fresh, old, ",\"order\":1"), "change/b", swap("box_12_12", fresh, ",\"order\":2")));
        seen = count(chain, city, 12);
        check(!seen.containsKey(old) && !seen.containsKey(fresh) && seen.getOrDefault("box_12_12", 0) > 0, "a swap of a swapped building: "
                + chain.problems);

        Library idle = with(Map.of("building/" + fresh, box(14, 12)));
        check(count(idle, city, 5).equals(count(plain, city, 5)), "a design without a place changes nothing");
    }

    /** Whatever is removed or swapped, no city may lose a public service. */
    private static void services(Library plain) {
        Set<String> roles = new TreeSet<>();
        plain.tiers.forEach(t -> t.services.forEach(s -> roles.add(s.role())));
        for (String role : roles) {
            Map<String, String> files = new HashMap<>();
            for (Library.Building b : plain.designs.values()) {
                if (b.role.equals(role)) {
                    files.put("change/" + b.name, "{\"order\":" + files.size() + ",\"remove\":\"" + b.name + "\"}");
                }
            }
            Library stripped = with(files);
            check(!stripped.problems.isEmpty(), "removing every " + role + " is reported");
            for (Library.Style s : stripped.styles.values()) {
                for (String tier : s.tiers) {
                    if (stripped.tier(tier).needs(role)) {
                        check(serves(plain, role, tier, s.name) == serves(stripped, role, tier, s.name), role + " survives in "
                                + s.name + " "
                                + tier);
                    }
                }
            }
        }
        for (Library.Building b : plain.designs.values()) {
            Library.Style home = b.role.isEmpty() || b.isProp() ? null : plain.styles.values().stream().filter(b::standsIn).findFirst()
                    .orElse(null);
            if (home != null) {
                Library swapped = with(Map.of("building/box_20_16", box(20, 16), "change/a", swap("box_20_16", b.name, "")));
                check(swapped.buildings.values().stream()
                        .anyMatch(x -> x.name.equals("box_20_16") && x.role.equals(b.role) && x.goes(swapped.styles.get(home.name))),
                        "the design takes over the role of " + b.name);
            }
        }
    }

    private static boolean serves(Library library, String role, String tier, String style) {
        Library.Style s = library.styles.get(style);
        return library.buildings.values().stream().anyMatch(b -> b.role.equals(role) && b.goes(s) && b.inTier(tier, s));
    }

    /** A size that counts as fitting must turn up in planned cities, or the old building would be gone for nothing. */
    private static void sizes(Library plain) {
        int[][] footprints = {{5, 5}, {9, 20}, {20, 9}, {14, 24}, {24, 14}, {30, 18}, {18, 30}, {30, 30}, {44, 20}, {20, 44}, {40, 40},
                {46, 46}};
        for (int[] f : footprints) {
            with(Map.of("building/box_" + f[0] + "_" + f[1], box(f[0], f[1])));
        }
        // The most frequent building of each city, and the largest one, which has a block of its own.
        plain.styles.values().parallelStream().forEach(style -> List.of(Comparator.<Library.Building>comparingInt(b -> b.weight),
                Comparator.<Library.Building>comparingInt(b -> b.d)).forEach(most -> {
            Library.Building old = plain.buildings.values().stream()
                    .filter(b -> !b.isProp() && b.role.isEmpty() && b.standsIn(style) && b.max == 0).max(most).orElse(null);
            for (int[] f : old == null ? new int[0][] : footprints) {
                String name = "box_" + f[0] + "_" + f[1];
                Library swapped = with(Map.of("building/" + name, box(f[0], f[1]), "change/a",
                        swap(name, old.name, ",\"cities\":[\"" + style.name + "\"]")));
                boolean said = swapped.problems.isEmpty();
                int seen = count(swapped, style.name, 40).getOrDefault(name, 0);
                if (said && seen == 0) {
                    // Large ones are rare in towns, whose few blocks mostly go to the public services.
                    seen = count(swapped, style.name, 400).getOrDefault(name, 0);
                }
                check(said == seen > 0, style.name + ": " + name + " for " + old.name + " (" + old.w + "x" + old.d + ") said to fit " + said
                        + ", seen " + seen);
            }
        }));
    }

    private static void reported(String what, String key, Map<String, String> files) {
        Library library = with(files);
        check(library.problems.toString().contains(key), what + ": " + library.problems);
    }

    private static void mistakes(Library plain) {
        String old = ordinary(plain, "small_aegean");
        String car = plain.buildings.values().stream().filter(Library.Building::isProp).findFirst().orElseThrow().name;
        Library lost = with(Map.of("change/a", swap("not_there", old, "")));
        check(lost.problems.toString().contains("unknown_building") && count(lost, "small_aegean", 12).containsKey(old),
                "a lost design leaves the old one");
        reported("a house is no car", "prop_and_building", Map.of("building/box_9_9", box(9, 9), "change/a", swap("box_9_9", car, "")));
        reported("a wish without a target", "change_without_target", Map.of("change/a", "{\"cities\":[\"small_aegean\"]}"));
        reported("a building without parts", "no_parts", Map.of("building/broken", "{\"weight\":5}"));
        reported("a city without blocks", "bad_number", Map.of("style/broken", "{" + ANYWHERE + ",\"blocks\":[]}"));
        reported("more water than always", "water_chance", Map.of("style/broken", "{" + ANYWHERE + ",\"water_chance\":1.5}"));
        reported("a copy of nothing", "no_original", Map.of("style/orphan", "{\"copy_of\":\"nobody\"," + ANYWHERE + "}"));
        // Only has to come to an end.
        with(Map.of("style/a", "{\"copy_of\":\"b\"," + ANYWHERE + "}", "style/b", "{\"copy_of\":\"a\"," + ANYWHERE + "}"));
    }

    private static void ownCities(Library plain) {
        JsonObject copy = shipped.get("style/small_aegean").deepCopy();
        copy.addProperty("copy_of", "small_aegean");
        Library same = with(Map.of("style/my_town", copy.toString()));
        check(count(same, "my_town", 8).equals(count(plain, "small_aegean", 8)), "a copy has the buildings of its original");

        JsonObject second = copy.deepCopy();
        second.addProperty("copy_of", "my_town");
        Library twice = with(Map.of("style/my_town", copy.toString(), "style/my_other_town", second.toString()));
        check(count(twice, "my_other_town", 8).equals(count(plain, "small_aegean", 8)), "a copy of a copy as well");

        for (String size : List.of("village", "town", "medium", "large", "mega")) {
            JsonObject moved = copy.deepCopy();
            moved.add("tiers", JsonParser.parseString("[\"" + size + "\"]"));
            int buildings = count(with(Map.of("style/my_town", moved.toString())), "my_town", 1).values().stream().mapToInt(i -> i).sum();
            check(buildings > 8, "a copy as " + size + " has buildings: " + buildings);
        }
        String old = ordinary(plain, "small_aegean");
        Library only = with(Map.of("style/my_town", copy.toString(), "change/a", "{\"remove\":\"" + old + "\",\"cities\":[\"my_town\"]}"));
        check(!count(only, "my_town", 12).containsKey(old) && count(only, "small_aegean", 12).containsKey(old),
                "a removal in the copy leaves the original alone");
        Library from = with(Map.of("style/my_town", copy.toString(), "change/a", "{\"remove\":\"" + old
                + "\",\"cities\":[\"small_aegean\"]}"));
        check(!count(from, "my_town", 12).containsKey(old), "a removal in the original counts for the copy");
        Planner planner = new Planner(5, same, new City.Land(5, null));
        check(planner.nearest(0, 0, 12, Objects::nonNull, s -> s.style.name.equals("my_town")) != null,
                "the new city is planned somewhere");
    }

    private static void basements(Library plain) {
        int have = 0;
        for (Library.Building b : plain.buildings.values()) {
            have += b.basement == null ? 0 : 1;
            check(b.basementFault() == null, "the way down is open in " + b.name + ": " + b.basementFault());
        }
        check(have > 100, have + " buildings have a design for a basement");
        // An own building: closed at first, then opened, then with a wardrobe on the hatch.
        Template cellar = new Template(14, 6, 12);
        PARTS.put("tmoa_cities:box_14_12/basement", cellar);
        String text = box(14, 12).replace("/base\"", "/base\",\"basement\":\"tmoa_cities:box_14_12/basement\"");
        Library own = with(Map.of("building/box_14_12", text));
        Library.Building mine = own.designs.get("box_14_12");
        check("basement_closed".equals(fault(mine)), "a closed basement is noticed");
        cellar.set(4, 5, 4, Mat.AIR);
        check(mine.basementFault() == null, "an opened basement is fine: " + mine.basementFault());
        mine.base.set(4, 1, 4, Mat.of("minecraft:bookshelf"));
        check("basement_blocked".equals(fault(mine)), "a blocked way out is noticed");
        PARTS.put("tmoa_cities:box_14_12/basement", new Template(13, 6, 12));
        check(!with(Map.of("building/box_14_12", text)).problems.isEmpty(), "a basement of another size is refused");
        PARTS.remove("tmoa_cities:box_14_12/basement");
        String old = ordinary(plain, "small_aegean");
        PARTS.put("tmoa_cities:box_14_12/basement", cellar);
        Library swapped = with(Map.of("building/box_14_12", text, "change/a", swap("box_14_12", old, "")));
        check(swapped.buildings.values().stream().filter(b -> old.equals(b.standsFor)).allMatch(b -> b.basement != null),
                "a swap brings its basement along");
        PARTS.remove("tmoa_cities:box_14_12/basement");
    }

    private static String fault(Library.Building b) {
        return b.basementFault() == null ? null : b.basementFault().key;
    }

    /** Several storeys below: how they are stacked, what is noticed, and what becomes of files from before. */
    private static void storeysBelow(Library plain) {
        String text = box(14, 12).replace("/base\"", "/base\",\"basement\":[\"tmoa_cities:deep/basement\",\"tmoa_cities:deep/basement_2\"]");
        Template upper = new Template(14, 6, 12), lower = new Template(14, 5, 12);
        for (Template t : List.of(upper, lower)) {
            for (int i = 0; i < t.w * t.d; i++) {
                t.set(i % t.w, 0, i / t.w, Mat.of("minecraft:stone"));
                for (int y = 1; y < t.h - 1; y++) {
                    t.set(i % t.w, y, i / t.w, Mat.AIR);
                }
            }
        }
        upper.set(4, 5, 4, Mat.AIR);
        lower.set(2, 1, 2, Mat.of("minecraft:chest"));
        lower.data.put(lower.index(2, 1, 2), "vault");
        PARTS.put("tmoa_cities:deep/basement", upper);
        PARTS.put("tmoa_cities:deep/basement_2", lower);
        Library.Building deep = with(Map.of("building/box_14_12", text)).designs.get("box_14_12");
        check(deep.basements.size() == 2 && deep.basement.h == 10 && deep.depth() == 9, "two storeys make one of ten layers");
        check("deeper_closed".equals(fault(deep)), "a storey without a way up is noticed: " + fault(deep));
        lower.set(9, 4, 9, Mat.AIR);
        deep = with(Map.of("building/box_14_12", text)).designs.get("box_14_12");
        check(fault(deep) == null, "both storeys are open: " + fault(deep));
        check(deep.basement.get(9, 4, 9).isAir() && deep.basement.get(8, 4, 9).isSolid(), "the way between them goes through the floor");
        check("vault".equals(deep.basement.data.get(deep.basement.index(2, 1, 2))), "a chest keeps its kind");
        ownChests(lower);
        upper.set(9, 1, 9, Mat.of("minecraft:bookshelf"));
        check("deeper_blocked".equals(fault(deep)), "a wardrobe on the way up is noticed");
        upper.set(9, 1, 9, null);
        check("deeper_blocked".equals(fault(deep)), "a way up into the soil is noticed");
        PARTS.put("tmoa_cities:deep/basement_2", new Template(14, 5, 11));
        check(!with(Map.of("building/box_14_12", text)).problems.isEmpty(), "a lower storey of another size is refused");
        PARTS.remove("tmoa_cities:deep/basement");
        PARTS.remove("tmoa_cities:deep/basement_2");
        int several = 0;
        for (Library.Building b : plain.designs.values()) {
            if (b.basements.size() < 2) {
                continue;
            }
            several++;
            JsonObject json = shipped.get("building/" + b.name);
            JsonObject kept = Library.Building.keepGround(json, id -> id.endsWith("/basement"));
            check(with(Map.of("building/" + b.name, kept.toString())).designs.get(b.name).basements.size() == 1,
                    "the basement a player changed is the only one of " + b.name);
            check(Library.Building.keepGround(json, id -> id.contains("/basement")) == json, "a deep one that was saved whole stays whole");
        }
        System.out.println(several + " buildings with several storeys below");
    }

    /** A chest with a kind of its own stays below even where the storeys above hold nothing; one without it does not appear. */
    private static void ownChests(Template lower) {
        lower.set(4, 1, 2, Mat.of("minecraft:chest"));
        Library library = with(Map.of("building/box_14_12", box(14, 12).replace("/base\"", "/base\",\"basement\":\"tmoa_cities:deep/basement_2\"")));
        Library.Building b = library.designs.get("box_14_12");
        int own = 0, other = 0, stood = 0;
        for (long seed = 1; seed <= 60; seed++) {
            Settlement s = Settlement.sample(library, Options.DEFAULT, library.tiers.get(0), Place.STYLE, "temperate", 8, 70, 8, seed * 7919);
            Placed item = Placed.sample(s, b, 0, 0, true);
            if (item.hasBasement()) {
                Painter p = new Painter(-64, 384);
                p.reset(0, 0);
                Arrays.fill(p.ground, s.y);
                Arrays.fill(p.top, s.y);
                p.paintSample(library, Options.DEFAULT, s, item, 8);
                stood++;
                own += (int) p.marks.stream().filter(m -> m.y() < item.y && m.category().equals("vault")).count();
                other += (int) p.marks.stream().filter(m -> m.y() < item.y && !m.category().equals("vault")).count();
            }
        }
        check(stood > 0 && own == stood && other == 0, "chests below a building of a player: " + own + " own and " + other + " others in " + stood);
        lower.set(4, 1, 2, Mat.AIR);
    }

    private static void settings(Library plain) {
        Options few = new Options(2048, 3000, false, 0, 0, 0, 0, 0, 0, 0, 0, 0, Map.of("mega", 0F, "large", 0F), Set.of("small_aegean"));
        Planner sparse = new Planner(5, plain, new City.Land(5, null), few);
        int places = 0;
        for (int x = -6; x <= 6; x++) {
            for (int z = -6; z <= 6; z++) {
                Settlement s = sparse.settlement(x, z);
                if (s != null) {
                    places++;
                    check(s.tier.rank < 4 && !s.style.name.equals("small_aegean") && Math.hypot(s.x, s.z) > 3000, "settings are obeyed by "
                            + s.name() + " at " + s.x + " " + s.z);
                }
            }
        }
        check(places > 20 && sparse.roads(-5000, -5000, 5000, 5000).isEmpty(), "settings leave " + places + " settlements and no roads");
    }
}
