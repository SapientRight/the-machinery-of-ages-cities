package dev.tmoa.cities.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.ObjectSelectionList;
import net.minecraft.network.chat.Component;

import java.util.List;
import java.util.function.Consumer;

/** A plain list of names, each with a few grey words behind it. */
final class Rows extends ObjectSelectionList<Rows.Row> {
    private static final int LINE = 13, NAME = 0xE0E0E0, OWN = 0x9BE08A, NOTE = 0x9A9A9A;

    /**
     * @param id    what the row stands for
     * @param notes the grey words from the longest to the shortest wording; the first one that has room is shown
     * @param about shown while the mouse is over the row, or null
     * @param own   drawn in green, so that players find their own things
     */
    record Item(String id, Component name, List<Component> notes, Component about, boolean own) {
        /** Everything somebody may search for, the words commands use included. */
        String words() {
            return id + " " + name.getString() + (notes.isEmpty() ? "" : " " + notes.get(0).getString());
        }
    }

    private final Consumer<String> chosen;

    Rows(Minecraft minecraft, int x, int y, int width, int height, Consumer<String> chosen) {
        super(minecraft, width, height, y, LINE);
        this.chosen = chosen;
        setX(x);
    }

    /** Shows other rows and keeps the selected one where it is still there. */
    void show(List<Item> items, String selected) {
        double scroll = getScrollAmount();
        replaceEntries(items.stream().map(Row::new).toList());
        super.setSelected(children().stream().filter(r -> r.item.id.equals(selected)).findFirst().orElse(null));
        setClampedScrollAmount(scroll);
        if (getSelected() != null) {
            ensureVisible(getSelected());
        }
    }

    String selected() {
        return getSelected() == null ? null : getSelected().item.id;
    }

    @Override
    public void setSelected(Row row) {
        super.setSelected(row);
        if (row != null) {
            chosen.accept(row.item.id);
        }
    }

    @Override
    public int getRowWidth() {
        return width - 12;
    }

    @Override
    protected int getScrollbarPosition() {
        return getRight() - 6;
    }

    final class Row extends ObjectSelectionList.Entry<Row> {
        private final Item item;

        Row(Item item) {
            this.item = item;
        }

        @Override
        public Component getNarration() {
            return item.name.copy().append(" ").append(item.notes.isEmpty() ? Component.empty() : item.notes.get(0));
        }

        @Override
        public void render(GuiGraphics graphics, int index, int top, int left, int rowWidth, int rowHeight, int mouseX, int mouseY,
                boolean over, float tick) {
            var font = minecraft.font;
            String name = font.plainSubstrByWidth(item.name.getString(), rowWidth - 4);
            int end = left + 2 + graphics.drawString(font, name, left + 2, top + 1, item.own ? OWN : NAME, false) - left - 2;
            int room = left + rowWidth - 4 - end - 6;
            item.notes.stream().filter(note -> font.width(note) <= room).findFirst()
                    .ifPresent(note -> graphics.drawString(font, note, end + 6, top + 1, NOTE, false));
            if (over && item.about != null && minecraft.screen != null) {
                minecraft.screen.setTooltipForNextRenderPass(item.about);
            }
        }
    }
}
