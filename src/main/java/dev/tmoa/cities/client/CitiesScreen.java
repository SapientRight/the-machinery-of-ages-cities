package dev.tmoa.cities.client;

import com.mojang.brigadier.arguments.StringArgumentType;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.design.Imports;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.network.Overview;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.stream.IntStream;
import java.util.stream.Stream;

/**
 * City types on the left, their buildings on the right, and buttons for what can be done with the chosen ones.
 * Every button sends a command that could be typed as well; the answer of the server appears at the bottom.
 */
final class CitiesScreen extends Screen {
    /** Stands for all city types together. */
    private static final String ALL = "all";
    private static final int EDGE = 8, TOP = 36, BUTTON = 18, STEP = 20, ANSWER = 3;

    /** Kept while the game runs, so that the screen comes back the way it was left. */
    private static Overview data;
    private static String city = ALL, building;
    private static boolean onlyOwn;
    private static Component answer = Component.empty();
    /** Whether the answer is only a word to bridge the time until the server has spoken. */
    private static boolean waiting;

    /** What players made comes first, vehicles and street objects last. */
    private static final Comparator<Overview.Building> ORDER = Comparator.comparing((Overview.Building b) -> !b.own())
            .thenComparing(Overview.Building::prop);

    private Rows cities, buildings;
    private String search = "";
    /** Buttons that need a chosen building, a chosen city, or a city of the player's own. */
    private final List<Button> forBuilding = new ArrayList<>(), forCity = new ArrayList<>(), forOwnCity = new ArrayList<>(),
            forOwnBuilding = new ArrayList<>();
    /** Neither vehicles nor street objects, and something about it can be set. */
    private Button extend, settings, alone;
    private final List<Button> changing = new ArrayList<>();
    private Button site;

    private CitiesScreen() {
        super(words("title"));
    }

    static Component words(String key, Object... arguments) {
        return Component.translatable("screen.tmoa_cities." + key, arguments);
    }

    static void receive(Overview overview) {
        data = overview;
        Minecraft minecraft = Minecraft.getInstance();
        if (overview.open()) {
            answer = Component.empty();
            minecraft.setScreen(new CitiesScreen());
        } else if (minecraft.screen instanceof CitiesScreen screen) {
            screen.fill();
        }
    }

    /** Shows what the server says after a command, which may be more than one message. */
    static void answer(Component text) {
        if (Minecraft.getInstance().screen instanceof CitiesScreen) {
            answer = waiting ? text : answer.copy().append(answer.getString().isEmpty() ? "" : "\n").append(text);
            waiting = false;
        }
    }

    static List<Rows.Item> matching(List<Rows.Item> items, String search) {
        String wanted = search.trim().toLowerCase(Locale.ROOT);
        return items.stream().filter(i -> i.words().toLowerCase(Locale.ROOT).contains(wanted))
                .toList();
    }

    @Override
    protected void init() {
        List.of(forBuilding, forCity, forOwnCity, forOwnBuilding, changing).forEach(List::clear);
        int split = Math.max(120, width * 38 / 100), right = split + 4, wide = width - right - EDGE;
        int lists = height - TOP - 4 * STEP - 10 * ANSWER - 8;
        cities = addRenderableWidget(new Rows(minecraft, EDGE, TOP, split - EDGE, lists, id -> {
            city = id;
            fillBuildings();
            enable();
        }));
        EditBox box = addRenderableWidget(new EditBox(font, right + wide / 2, TOP - 18, wide / 2, 14, words("search")));
        box.setHint(words("search"));
        box.setValue(search);
        box.setResponder(text -> {
            search = text;
            fillBuildings();
            enable();
        });
        buildings = addRenderableWidget(new Rows(minecraft, right, TOP, wide, lists, id -> {
            building = id;
            enable();
            data.buildings().stream().filter(b -> b.name().equals(id)).findFirst().ifPresent(b -> {
                answer = about(b);
                waiting = true;
            });
        }));
        int y = TOP + lists + 4;
        cityButtons(EDGE, y, split - EDGE);
        buildingButtons(right, y, wide);
        fill();
    }

    private Button button(String key, int x, int y, int w, Runnable action) {
        return addRenderableWidget(Button.builder(words("button." + key), b -> action.run()).bounds(x, y, w - 2, BUTTON)
                .tooltip(Tooltip.create(words("button." + key + ".tooltip"))).build());
    }

    private void cityButtons(int x, int y, int wide) {
        int w = wide / 2;
        changing.add(button("new_city", x, y, w, this::newCity));
        forOwnCity.add(button("city_settings", x + w, y, w, this::citySettings));
        forCity.add(button("go_city", x, y + STEP, w, () -> leave("city go " + quoted(city))));
        forOwnCity.add(button("delete_city", x + w, y + STEP, w,
                () -> sure("delete_city", city, "city delete " + quoted(city) + " confirm")));
        changing.add(button("new_building", x, y + 2 * STEP, w, this::newBuilding));
        changing.add(button("import", x + w, y + 2 * STEP, w, this::bringIn));
    }

    private void buildingButtons(int x, int y, int wide) {
        int w = wide / 4;
        Button edit = button("edit", x, y, w, () -> leave("edit " + quoted(building)));
        Button copy = button("copy", x + w, y, w, this::copy);
        Button swap = button("swap", x + 2 * w, y, w, () -> choose("swap", "swap %s for " + quoted(building)));
        Button add = button("add", x + 3 * w, y, w, () -> choose("add", "add %s like " + quoted(building)));
        Button remove = button("remove", x, y + STEP, w, () -> send("remove " + quoted(building) + scope()));
        Button restore = button("restore", x + w, y + STEP, w, () -> send("restore " + quoted(building) + scope()));
        Button attempt = button("try", x + 2 * w, y + STEP, w,
                () -> leave("try " + quoted(building) + (city.equals(ALL) ? "" : " " + quoted(city))));
        forBuilding.add(button("go", x + 3 * w, y + STEP, w, () -> leave("go " + quoted(building))));
        for (Button b : List.of(edit, copy, swap, add, remove, restore, attempt)) {
            forBuilding.add(b);
            changing.add(b);
        }
        site = button("save", x, y + 2 * STEP, w, () -> send("save"));
        forOwnBuilding.add(button("delete", x + w, y + 2 * STEP, w,
                () -> sure("delete", building, "delete " + quoted(building) + " confirm")));
        button("problems", x + 2 * w, y + 2 * STEP, w, this::problems);
        Button own = button(onlyOwn ? "show_all" : "show_own", x + 3 * w, y + 2 * STEP, w, () -> {
            onlyOwn = !onlyOwn;
            rebuildWidgets();
        });
        own.active = true;
        extend = button("extend", x, y + 3 * STEP, w, this::extend);
        settings = button("building_settings", x + w, y + 3 * STEP, w, this::buildingSettings);
        alone = button("alone", x + 2 * w, y + 3 * STEP, w, this::alone);
    }

    /** Puts the newest data into the lists. */
    private void fill() {
        if (data.cities().stream().noneMatch(c -> c.name().equals(city))) {
            city = ALL;
        }
        List<Rows.Item> items = new ArrayList<>();
        items.add(new Rows.Item(ALL, words("all_cities"), List.of(), null, false));
        for (Overview.City c : data.cities()) {
            items.add(new Rows.Item(c.name(), Component.literal(c.name()), List.of(Texts.sizes(sizes(c))), null, c.own()));
        }
        cities.show(items, city);
        fillBuildings();
        enable();
    }

    private void fillBuildings() {
        Overview.City here = chosenCity();
        List<Rows.Item> items = items(data.buildings().stream().sorted(ORDER)
                .filter(b -> (here == null || here.buildings().contains(b.name())) && (!onlyOwn || b.own())).toList());
        buildings.show(matching(items, search), building);
    }

    private static List<Rows.Item> items(List<Overview.Building> all) {
        return all.stream().map(b -> new Rows.Item(b.name(), Component.literal(b.name()), notes(b), about(b), b.own())).toList();
    }

    /** Kind, footprint and middle floors; the last ones are left out where a row is too short for them. */
    private static List<Component> notes(Overview.Building b) {
        Component kind = Texts.kind(b.kind()), lot = kind.copy().append(", " + b.width() + "x" + b.depth());
        String floors = b.min() == b.max() ? "" + b.max() : b.min() + "-" + b.max();
        return b.max() == 0 ? List.of(lot, kind) : List.of(lot.copy().append(", ").append(words("row.floors", floors)), lot, kind);
    }

    /** The same in a whole sentence. */
    private static Component about(Overview.Building b) {
        return Texts.building(b.name(), b.width(), b.depth(), b.min(), b.max(), b.kind(), b.basements(), b.shops());
    }

    /** The ids of the sizes a city type has. */
    private static List<String> sizes(Overview.City city) {
        return Stream.of(city.settings().getOrDefault("size", "").split(",")).filter(s -> !s.isBlank()).toList();
    }

    private static Overview.City chosenCity() {
        return data.cities().stream().filter(c -> c.name().equals(city)).findFirst().orElse(null);
    }

    private void enable() {
        building = buildings.selected();
        Overview.City here = chosenCity();
        Overview.Building it = data.buildings().stream().filter(b -> b.name().equals(building)).findFirst().orElse(null);
        forBuilding.forEach(b -> b.active = it != null);
        forCity.forEach(b -> b.active = here != null);
        forOwnCity.forEach(b -> b.active = here != null && here.own() && data.allowed());
        forOwnBuilding.forEach(b -> b.active = it != null && it.own() && data.allowed());
        if (!data.allowed()) {
            changing.forEach(b -> b.active = false);
        }
        extend.active = data.allowed() && it != null && !it.prop();
        alone.active = extend.active;
        settings.active = data.allowed() && it != null && (it.max() > 0 || it.shops() > 1 || it.basements() > 0);
        site.active = data.allowed() && !data.sites().isEmpty();
    }

    private static String quoted(String name) {
        return StringArgumentType.escapeIfRequired(name);
    }

    /** The end of a command that is about the chosen city only. */
    private static String scope() {
        return city.equals(ALL) ? "" : " in " + quoted(city);
    }

    private void send(String command) {
        answer = words("working");
        waiting = true;
        if (!minecraft.player.connection.sendUnsignedCommand("cities " + command)) {
            answer = words("not_sent");
        }
    }

    /** For what happens in the world, which nobody would see behind a screen. */
    private void leave(String command) {
        minecraft.setScreen(null);
        send(command);
    }

    private void sure(String key, String name, String command) {
        minecraft.setScreen(new AskScreen(this, words("button." + key), words("sure." + key, name), List.of(), values -> send(command)));
    }

    /** Words typed into a form become one argument, whatever they hold; the server says what is wrong with them. */
    private static String argument(String typed) {
        return StringArgumentType.escapeIfRequired(typed.trim());
    }

    private void newBuilding() {
        List<AskScreen.Field> fields = List.of(AskScreen.Field.text("name", ""), AskScreen.Field.text("width", "14"),
                AskScreen.Field.text("depth", "12"),
                AskScreen.Field.choice("floors", "1", List.of("0", "1", "2", "3", "4", "5", "6", "7", "8")),
                AskScreen.Field.text("height", "5"), AskScreen.Field.question("basement"), AskScreen.Field.question("shop"));
        minecraft.setScreen(new AskScreen(this, words("button.new_building"), words("explain.new_building"), fields,
                v -> leave("new " + argument(v.get(0)) + " " + v.get(1).trim() + " " + v.get(2).trim() + " " + v.get(3)
                        + " " + v.get(4).trim() + yes(v, 5, "basement") + yes(v, 6, "shop"))));
    }

    private void copy() {
        // Vehicles and street objects have nothing below, and who has a basement keeps it and may get a deeper one.
        Overview.Building it = chosen();
        AskScreen.Field name = AskScreen.Field.text("name", "my_" + building.replace('/', '_'));
        minecraft.setScreen(new AskScreen(this, words("button.copy"), words("explain.copy", building),
                it.prop() ? List.of(name) : List.of(name, below(it), AskScreen.Field.question("shop")),
                v -> leave("edit " + quoted(building) + " as " + argument(v.get(0)) + yes(v, 1, "basement") + yes(v, 2, "shop"))));
    }

    private static AskScreen.Field below(Overview.Building it) {
        return AskScreen.Field.question(it.basements() > 0 ? "deeper" : "basement");
    }

    private static Overview.Building chosen() {
        return data.buildings().stream().filter(b -> b.name().equals(building)).findFirst().orElseThrow();
    }

    /** Adds parts to a building and lays it out. */
    private void extend() {
        minecraft.setScreen(new AskScreen(this, words("button.extend"), words("explain.extend", building),
                List.of(AskScreen.Field.question("shop"), below(chosen())),
                v -> leave("edit " + quoted(building) + yes(v, 1, "basement") + yes(v, 0, "shop"))));
    }

    /** Middle floors, and how many of the ground floors and storeys below stay. Only what was changed is sent. */
    private void buildingSettings() {
        Overview.Building it = chosen();
        List<AskScreen.Field> fields = new ArrayList<>();
        if (it.max() > 0) {
            fields.add(AskScreen.Field.text("least_floors", "" + it.min()));
            fields.add(AskScreen.Field.text("most_floors", "" + it.max()));
        }
        if (it.shops() > 1) {
            fields.add(AskScreen.Field.choice("shops", "" + it.shops(),
                    IntStream.rangeClosed(1, it.shops()).mapToObj(String::valueOf).toList()));
        }
        int shops = fields.size() - 1;
        if (it.basements() > 0) {
            fields.add(AskScreen.Field.choice("basements", "" + it.basements(),
                    IntStream.rangeClosed(0, it.basements()).mapToObj(String::valueOf).toList()));
        }
        minecraft.setScreen(new AskScreen(this, words("button.building_settings"), words("explain.building_settings", building),
                fields, v -> {
            String about = "building " + quoted(building);
            if (it.max() > 0 && !(v.get(0).trim() + " " + v.get(1).trim()).equals(it.min() + " " + it.max())) {
                send(about + " floors " + v.get(0).trim() + " " + v.get(1).trim());
            }
            if (it.shops() > 1 && !v.get(shops).equals("" + it.shops())) {
                send(about + " shops " + v.get(shops));
            }
            if (it.basements() > 0 && !v.get(v.size() - 1).equals("" + it.basements())) {
                send(about + " basements " + v.get(v.size() - 1));
            }
        }));
    }

    /** How often the building stands far from every settlement, and in which country. */
    private void alone() {
        Overview.Building it = chosen();
        minecraft.setScreen(new AskScreen(this, words("button.alone"), words("explain.alone", building, String.join(", ", Place.COUNTRY)),
                List.of(AskScreen.Field.choice("rarity", it.alone(), Place.Rarity.KEYS), AskScreen.Field.text("country", it.country())),
                v -> send("alone " + quoted(building) + " " + v.get(0) + " " + argument(v.get(1).replaceAll("\\s+", "").isEmpty() ? "any"
                        : v.get(1).replaceAll("\\s+", "")))));
    }

    /** A word at the end of a command when the form asked for it. */
    private static String yes(List<String> values, int at, String word) {
        return at < values.size() && values.get(at).equals(AskScreen.YES) ? " " + word : "";
    }

    /** Asks which building comes in; the player's own ones are at the top. */
    private void choose(String key, String command) {
        Overview.Building old = data.buildings().stream().filter(b -> b.name().equals(building)).findFirst().orElseThrow();
        List<Overview.Building> all = data.buildings().stream().sorted(ORDER)
                .filter(b -> b.prop() == old.prop() && !b.name().equals(building)).toList();
        Component where = city.equals(ALL) ? words("all_cities") : Component.literal(city);
        minecraft.setScreen(new PickScreen(this, words("pick." + key, building, where), items(all),
                name -> send(command.formatted(quoted(name)) + scope())));
    }

    private void bringIn() {
        if (data.imports().isEmpty()) {
            answer = Component.translatable("message.tmoa_cities.import_empty");
            waiting = true;
            return;
        }
        List<Rows.Item> files = data.imports().stream().map(f -> new Rows.Item(f, Component.literal(f), List.of(), null, false)).toList();
        minecraft.setScreen(new PickScreen(this, words("button.import"), files, this::bringIn));
    }

    /** Everything may stay as it is: then the mod finds out where the front is and where the storeys begin. */
    private void bringIn(String file) {
        minecraft.setScreen(new AskScreen(this, words("button.import"), words("explain.import", file),
                List.of(AskScreen.Field.text("name", Imports.nameFrom(file)), AskScreen.Field.front(),
                        AskScreen.Field.text("ground", "auto"), AskScreen.Field.text("cut", "auto")),
                v -> leave("import " + quoted(file) + " as " + argument(v.get(0)) + " front " + v.get(1) + " ground " + value(v.get(2))
                        + " cut " + value(v.get(3)))));
    }

    /** Numbers with commas, whatever spaces were typed between them; nothing means the usual. */
    private static String value(String typed) {
        String value = typed.replaceAll("\\s+", "");
        return value.isEmpty() ? "auto" : value;
    }

    private void newCity() {
        List<String> names = data.cities().stream().map(Overview.City::name).toList();
        String from = names.contains(city) ? city : names.get(0);
        minecraft.setScreen(new AskScreen(this, words("button.new_city"), words("explain.new_city"),
                List.of(AskScreen.Field.text("name", ""), AskScreen.Field.choice("from", from, names)),
                v -> send("city new " + argument(v.get(0)) + " from " + quoted(v.get(1)))));
    }

    /** Only the simple things; the rest is in the file and in /cities city set. */
    private void citySettings() {
        Map<String, String> now = chosenCity().settings();
        List<String> names = List.of("size", "climate", "frequency", "street_width", "parks", "road", "pavement");
        List<String> shown = names.stream().filter(now::containsKey).toList();
        String name = city;
        List<String> sizes = data.cities().stream().flatMap(c -> sizes(c).stream()).distinct().toList();
        minecraft.setScreen(new AskScreen(this, words("button.city_settings"), words("explain.city_settings", name),
                shown.stream().map(n -> n.equals("size") ? AskScreen.Field.size(now.get(n), sizes)
                        : AskScreen.Field.text(n, now.get(n))).toList(), v -> {
                    for (int i = 0; i < shown.size(); i++) {
                        if (!v.get(i).trim().equals(now.get(shown.get(i)))) {
                            send("city set " + quoted(name) + " " + shown.get(i) + " " + v.get(i).trim());
                        }
                    }
                }));
    }

    private void problems() {
        Component text = data.problems().isEmpty() ? Component.translatable("message.tmoa_cities.no_problems") : Component.empty();
        for (Component problem : data.problems()) {
            text = text.copy().append(problem).append("\n");
        }
        minecraft.setScreen(new AskScreen(this, words("button.problems"), text, List.of(), v -> {
        }));
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float tick) {
        super.render(graphics, mouseX, mouseY, tick);
        graphics.drawCenteredString(font, title, width / 2, 6, 0xFFFFFF);
        graphics.drawString(font, words("cities"), EDGE, TOP - 12, 0xC8C8C8, false);
        graphics.drawString(font, words("buildings"), Math.max(120, width * 38 / 100) + 4, TOP - 12, 0xC8C8C8, false);
        List<FormattedCharSequence> lines = font.split(answer, width - 2 * EDGE);
        for (int i = 0; i < Math.min(ANSWER, lines.size()); i++) {
            graphics.drawString(font, lines.get(i), EDGE, answerTop() + i * 10, 0xE8D9A0, false);
        }
    }

    private int answerTop() {
        return height - 10 * ANSWER - 1;
    }

    /** Buttons inside the answer, such as [Undo], work here as in the chat. */
    @Override
    public boolean mouseClicked(double x, double y, int button) {
        List<FormattedCharSequence> lines = font.split(answer, width - 2 * EDGE);
        int line = (int) Math.floor((y - answerTop()) / 10);
        if (line >= 0 && line < Math.min(ANSWER, lines.size()) && x >= EDGE) {
            Style style = font.getSplitter().componentStyleAtWidth(lines.get(line), (int) x - EDGE);
            if (style != null && style.getClickEvent() != null) {
                answer = words("working");
                waiting = true;
                return handleComponentClicked(style);
            }
        }
        return super.mouseClicked(x, y, button);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
