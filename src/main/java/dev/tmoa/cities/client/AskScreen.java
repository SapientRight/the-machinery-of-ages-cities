package dev.tmoa.cities.client;

import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.design.Imports;
import dev.tmoa.cities.design.Texts;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.MultiLineTextWidget;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.Consumer;

/** A small form: a few lines to fill in, or only a question to agree to. */
final class AskScreen extends Screen {
    private static final int WIDTH = 300, LONGEST = 200;
    static final String YES = "yes";
    private static final List<String> NO_YES = List.of("no", YES);

    /** @param choices what can be picked; empty for free text; @param sizes the size ids this field takes, otherwise empty */
    record Field(Component label, String start, List<String> choices, List<String> sizes) {
        /** A field for sizes: it takes their ids and shows their names. */
        static Field size(String start, List<String> sizes) {
            return new Field(CitiesScreen.words("field.size"), start, List.of(), sizes);
        }

        static Field text(String key, String start) {
            return new Field(CitiesScreen.words("field." + key), start, List.of(), List.of());
        }

        /** Yes or no, at first no. */
        static Field question(String key) {
            return new Field(CitiesScreen.words("field." + key), NO_YES.get(0), NO_YES, List.of());
        }

        /** The side of a building from a file that becomes the front. */
        static Field front() {
            return new Field(CitiesScreen.words("field.front"), Imports.SIDES.get(0), Imports.SIDES, List.of());
        }

        static Field choice(String key, String start, List<String> choices) {
            return new Field(CitiesScreen.words("field." + key), start, choices, List.of());
        }
    }

    private final Screen parent;
    private final Component explanation;
    private final List<Field> fields;
    private final Consumer<List<String>> done;
    /** What is filled in, kept when the window changes its size. */
    private final List<String> values = new ArrayList<>();

    AskScreen(Screen parent, Component title, Component explanation, List<Field> fields, Consumer<List<String>> done) {
        super(title);
        this.parent = parent;
        this.explanation = explanation;
        this.fields = fields;
        this.done = done;
        fields.forEach(f -> values.add(f.start));
    }

    @Override
    protected void init() {
        int wide = Math.min(WIDTH, width - 20), left = (width - wide) / 2;
        MultiLineTextWidget text = addRenderableWidget(new MultiLineTextWidget(left, 26, explanation, font).setMaxWidth(wide));
        int y = 26 + text.getHeight() + 8;
        // Closer together where the window is low.
        line = Math.min(24, (height - 32 - y) / Math.max(1, fields.size()));
        for (int i = 0; i < fields.size(); i++, y += line) {
            addRenderableWidget(widget(i, left + wide / 2, y, wide / 2));
        }
        int buttons = Math.min(y + 6, height - 26);
        addRenderableWidget(Button.builder(CommonComponents.GUI_OK, b -> finish()).bounds(left, buttons, wide / 2 - 2, 20).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_CANCEL, b -> onClose())
                .bounds(left + wide / 2 + 2, buttons, wide / 2 - 2, 20)
                .build());
        firstLine = 26 + text.getHeight() + 14;
        lineLeft = left;
    }

    private int firstLine, lineLeft, line;

    private AbstractWidget widget(int i, int x, int y, int w) {
        Field field = fields.get(i);
        if (!field.choices.isEmpty()) {
            return CycleButton.builder((String s) -> shown(field, s))
                    .withValues(field.choices).withInitialValue(values.get(i))
                    .displayOnlyValue()
                    .create(x, y, w, 20, field.label, (button, value) -> values.set(i, value));
        }
        EditBox box = new EditBox(font, x, y, w, 20, field.label);
        box.setMaxLength(LONGEST);
        box.setValue(values.get(i));
        box.setResponder(value -> values.set(i, value));
        if (!field.sizes.isEmpty()) {
            MutableComponent all = Component.empty();
            field.sizes.forEach(id -> all.append("\n" + id + ": ").append(Texts.size(id)));
            box.setTooltip(Tooltip.create(CitiesScreen.words("field.size.tooltip", all)));
        }
        if (i == 0) {
            setInitialFocus(box);
        }
        return box;
    }

    private static Component shown(Field field, String choice) {
        if (field.choices == Imports.SIDES) {
            return Texts.of("side." + choice);
        }
        if (field.choices == Place.Rarity.KEYS) {
            return Texts.of("rarity." + choice);
        }
        return field.choices != NO_YES ? Component.literal(choice)
                : choice.equals(YES) ? CommonComponents.GUI_YES : CommonComponents.GUI_NO;
    }

    private void finish() {
        // First back, so that what happens next can open another screen or none.
        minecraft.setScreen(parent);
        done.accept(List.copyOf(values));
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (key == 257 || key == 335) {
            finish();
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float tick) {
        super.render(graphics, mouseX, mouseY, tick);
        graphics.drawCenteredString(font, title, width / 2, 10, 0xFFFFFF);
        for (int i = 0; i < fields.size(); i++) {
            graphics.drawString(font, label(i), lineLeft, firstLine + i * line, 0xC8C8C8, false);
        }
    }

    /** The label; for sizes with the names of what is typed, as far as there is room. */
    private FormattedCharSequence label(int i) {
        Field field = fields.get(i);
        MutableComponent text = field.label.copy();
        List<String> known = Arrays.stream(values.get(i).split("[,\\s]+")).filter(field.sizes::contains).toList();
        if (!known.isEmpty()) {
            text.append(" (").append(Texts.sizes(known)).append(")");
        }
        int room = Math.min(WIDTH, width - 20) / 2 - 4;
        return font.width(text) <= room ? text.getVisualOrderText() : field.label.getVisualOrderText();
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
    }
}
