package dev.tmoa.cities.client;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;

import java.util.List;
import java.util.function.Consumer;

/** Choose one thing out of a list, with a box to search in it. */
final class PickScreen extends Screen {
    private final Screen parent;
    private final List<Rows.Item> items;
    private final Consumer<String> done;
    private Rows rows;
    private Button ok;
    private String search = "", chosen;

    PickScreen(Screen parent, Component title, List<Rows.Item> items, Consumer<String> done) {
        super(title);
        this.parent = parent;
        this.items = items;
        this.done = done;
    }

    @Override
    protected void init() {
        int wide = Math.min(360, width - 20), left = (width - wide) / 2;
        EditBox box = addRenderableWidget(new EditBox(font, left, 24, wide, 16, CitiesScreen.words("search")));
        box.setHint(CitiesScreen.words("search"));
        box.setValue(search);
        box.setResponder(text -> {
            search = text;
            fill();
        });
        rows = addRenderableWidget(new Rows(minecraft, left, 44, wide, height - 44 - 32, id -> {
            chosen = id;
            ok.active = true;
        }));
        ok = addRenderableWidget(Button.builder(CommonComponents.GUI_OK, b -> {
            minecraft.setScreen(parent);
            done.accept(chosen);
        }).bounds(left, height - 26, wide / 2 - 2, 20).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_CANCEL, b -> onClose())
                .bounds(left + wide / 2 + 2, height - 26, wide / 2 - 2, 20)
                .build());
        fill();
    }

    private void fill() {
        rows.show(CitiesScreen.matching(items, search), chosen);
        ok.active = rows.selected() != null;
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float tick) {
        super.render(graphics, mouseX, mouseY, tick);
        graphics.drawCenteredString(font, title, width / 2, 10, 0xFFFFFF);
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
    }
}
