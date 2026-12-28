package dev.tmoa.probe;

import com.mojang.logging.LogUtils;
import com.mrcrayfish.furniture.refurbished.electricity.IElectricityNode;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.components.ObjectSelectionList;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientChatReceivedEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * Plays the lines of probe.txt in the test copy like a player would: types commands, reads the answers, presses the
 * buttons of screens and takes pictures. Never part of the published mod. Every step is a log line beginning with PROBE.
 */
@Mod(value = "tmoa_probe", dist = Dist.CLIENT)
public final class Probe {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final int PATIENCE = 20 * 90;

    private final Minecraft minecraft = Minecraft.getInstance();
    private final List<String> lines = new ArrayList<>(), heard = new ArrayList<>();
    private int next, idle, waited, failed;
    private BooleanSupplier until;
    private String waitingFor = "";

    public Probe() throws IOException {
        Path script = minecraft.gameDirectory.toPath().resolve("probe.txt");
        if (Files.exists(script)) {
            Files.readAllLines(script).stream().map(String::trim).filter(l -> !l.isEmpty() && !l.startsWith("#")).forEach(lines::add);
        }
        NeoForge.EVENT_BUS.addListener((ClientChatReceivedEvent.System event) -> {
            heard.add(event.getMessage().getString());
            LOGGER.info("PROBE heard {}", event.getMessage().getString().replace("\n", " | "));
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
    }

    private void tick() {
        // The mouse stays with whoever sits at the computer.
        minecraft.mouseHandler.releaseMouse();
        if (next >= lines.size() || minecraft.getOverlay() != null) {
            return;
        }
        if (until != null) {
            if (!until.getAsBoolean()) {
                if (++waited > PATIENCE) {
                    fail("gave up waiting for " + waitingFor);
                    until = null;
                }
                return;
            }
            until = null;
        }
        if (idle > 0) {
            idle--;
            return;
        }
        String line = lines.get(next++);
        int space = line.indexOf(' ');
        try {
            run(space < 0 ? line : line.substring(0, space), space < 0 ? "" : line.substring(space + 1));
        } catch (RuntimeException e) {
            LOGGER.error("PROBE", e);
            fail(line + ": " + e);
        }
    }

    private void fail(String what) {
        failed++;
        LOGGER.info("PROBE FAILED {}", what);
    }

    private void waitFor(String what, BooleanSupplier condition) {
        waitingFor = what;
        waited = 0;
        until = condition;
    }

    private void run(String verb, String rest) {
        LOGGER.info("PROBE {} {}", verb, rest);
        switch (verb) {
            case "cmd" -> {
                heard.clear();
                minecraft.player.connection.sendUnsignedCommand(rest);
                idle = 2;
            }
            case "expect" -> waitFor(rest, () -> heard.stream().anyMatch(h -> h.contains(rest)));
            case "never" -> {
                if (heard.stream().anyMatch(h -> h.contains(rest))) {
                    fail("heard " + rest);
                }
            }
            case "wait" -> idle = Integer.parseInt(rest);
            case "ingame" -> waitFor("the world", () -> minecraft.player != null && minecraft.level != null && minecraft.screen == null);
            case "screen" -> waitFor("screen " + rest, () -> minecraft.screen != null && minecraft.screen.getClass().getSimpleName()
                    .equals(rest));
            case "hud" -> minecraft.options.hideGui = rest.equals("off");
            case "close" -> minecraft.setScreen(null);
            case "shot" -> Screenshot.grab(minecraft.gameDirectory, rest + ".png", minecraft.getMainRenderTarget(), text -> {
            });
            case "look" -> {
                String[] angles = rest.split(" ");
                minecraft.player.setYRot(Float.parseFloat(angles[0]));
                minecraft.player.setXRot(Float.parseFloat(angles[1]));
                idle = 5;
            }
            case "click" -> click(rest);
            // The n-th page of a settings screen, or with 0 the last one. Its button ends with dots in every language.
            case "section" -> {
                List<AbstractWidget> pages = widgets().stream()
                        .filter(w -> w instanceof Button && w.getMessage().getString().endsWith("...")).toList();
                int n = Integer.parseInt(rest);
                press(pages.get(n == 0 ? pages.size() - 1 : n - 1));
            }
            case "fill" -> fill(rest);
            case "select" -> select(rest);
            case "texts" -> texts();
            case "lang" -> {
                minecraft.getLanguageManager().setSelected(rest);
                minecraft.options.languageCode = rest;
                // Only the words: reading all models again needs more memory than the test copy has.
                minecraft.getLanguageManager().onResourceManagerReload(minecraft.getResourceManager());
                idle = 20;
            }
            case "config" -> {
                Screen before = minecraft.screen;
                var mod = ModList.get().getModContainerById(rest).orElseThrow();
                minecraft.setScreen(mod.getCustomExtension(IConfigScreenFactory.class).orElseThrow().createScreen(mod, before));
            }
            case "leave" -> minecraft.player.closeContainer();
            case "use" -> use(position(rest, 0));
            // Lays a cable from one block to another, like a wrench does.
            case "wire" -> server(() -> {
                IElectricityNode from = (IElectricityNode) level().getBlockEntity(position(rest, 0));
                if (!from.connectToNode((IElectricityNode) level().getBlockEntity(position(rest, 3)))) {
                    fail("no cable " + rest);
                }
            });
            case "writes" -> writes(rest);
            case "world" -> {
                if (minecraft.level != null) {
                    minecraft.level.disconnect();
                    minecraft.disconnect(new TitleScreen());
                }
                minecraft.createWorldOpenFlows().openWorld(rest, () -> fail("world " + rest + " did not open"));
            }
            case "quit" -> {
                LOGGER.info("PROBE DONE, {} failed", failed);
                minecraft.stop();
            }
            default -> fail("unknown verb " + verb);
        }
    }

    private ServerLevel level() {
        return minecraft.getSingleplayerServer().overworld();
    }

    private static BlockPos position(String rest, int from) {
        String[] n = rest.split(" ");
        return new BlockPos(Integer.parseInt(n[from]), Integer.parseInt(n[from + 1]), Integer.parseInt(n[from + 2]));
    }

    /** A right click on the front of a block, from where the player stands. */
    private void use(BlockPos at) {
        BlockState state = minecraft.level.getBlockState(at);
        Direction front = state.getProperties().stream().filter(p -> p instanceof DirectionProperty)
                .map(p -> state.getValue((DirectionProperty) p).getOpposite()).findFirst().orElse(Direction.UP);
        if (!minecraft.player.canInteractWithBlock(at, 0)) {
            fail("too far away from " + state + ", standing at " + minecraft.player.position());
            return;
        }
        InteractionResult result = minecraft.gameMode.useItemOn(minecraft.player, InteractionHand.MAIN_HAND,
                new BlockHitResult(Vec3.atCenterOf(at).relative(front, 0.5), front, at, false));
        if (!result.consumesAction()) {
            fail("nothing happens on using " + state + ": " + result);
        }
        idle = 5;
    }

    /** Does something in the thread of the world and goes on when it is done. */
    private void server(Runnable what) {
        var done = minecraft.getSingleplayerServer().submit(what);
        waitFor("the server", () -> {
            if (done.isCompletedExceptionally()) {
                fail("in the server: " + done.exceptionNow());
            }
            return done.isDone();
        });
        idle = 5;
    }

    /** "x y z least most": in how many of the next 40 ticks something reports a change in the chunk of this block. */
    private void writes(String rest) {
        String[] n = rest.split(" ");
        BlockPos at = position(rest, 0);
        int[] ticks = {-1, 0};
        AtomicBoolean done = new AtomicBoolean();
        Consumer<ServerTickEvent.Post> watch = event -> {
            LevelChunk chunk = level().getChunkAt(at);
            if (ticks[0] >= 0 && ticks[0] < 40 && chunk.isUnsaved()) {
                ticks[1]++;
            }
            // Still to be saved, whatever was counted.
            chunk.setUnsaved(++ticks[0] >= 40);
            done.set(ticks[0] >= 40);
        };
        NeoForge.EVENT_BUS.addListener(ServerTickEvent.Post.class, watch);
        waitFor("writes " + rest, () -> {
            if (!done.get()) {
                return false;
            }
            NeoForge.EVENT_BUS.unregister(watch);
            LOGGER.info("PROBE wrote in {} of 40 ticks", ticks[1]);
            if (ticks[1] < Integer.parseInt(n[3]) || ticks[1] > Integer.parseInt(n[4])) {
                fail("wrote in " + ticks[1] + " of 40 ticks: " + rest);
            }
            return true;
        });
    }

    private List<AbstractWidget> widgets() {
        List<AbstractWidget> found = new ArrayList<>();
        collect(minecraft.screen.children(), found);
        return found;
    }

    private static void collect(List<? extends GuiEventListener> from, List<AbstractWidget> into) {
        for (GuiEventListener child : from) {
            if (child instanceof AbstractWidget widget) {
                into.add(widget);
            }
            if (child instanceof net.minecraft.client.gui.components.events.ContainerEventHandler more) {
                collect(more.children(), into);
            }
        }
    }

    /** By language key or by the words on it; "Open...#2" is the second one of that name. */
    private void click(String name) {
        int which = name.indexOf('#') < 0 ? 1 : Integer.parseInt(name.substring(name.indexOf('#') + 1));
        String words = Component.translatable(name.replaceFirst("#.*", "")).getString();
        AbstractWidget button = widgets().stream().filter(w -> (w instanceof Button || w instanceof CycleButton<?>)
                && w.getMessage().getString().equals(words)).skip(which - 1).findFirst().orElse(null);
        if (button == null || !button.active) {
            fail((button == null ? "no button " : "button cannot be pressed: ") + name);
            return;
        }
        press(button);
    }

    private void press(AbstractWidget button) {
        button.onClick(button.getX() + 3, button.getY() + 3);
        idle = 5;
    }

    /** "0 text": puts text into the first box of the screen. */
    private void fill(String rest) {
        int space = rest.indexOf(' ');
        List<AbstractWidget> boxes = widgets().stream().filter(w -> w instanceof EditBox).toList();
        ((EditBox) boxes.get(Integer.parseInt(rest.substring(0, space)))).setValue(rest.substring(space + 1));
    }

    /** "1 name": chooses the row that begins with this name in the second list. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private void select(String rest) {
        int space = rest.indexOf(' ');
        List<AbstractWidget> lists = widgets().stream().filter(w -> w instanceof ObjectSelectionList).toList();
        ObjectSelectionList list = (ObjectSelectionList) lists.get(Integer.parseInt(rest.substring(0, space)));
        String name = rest.substring(space + 1);
        for (Object row : list.children()) {
            if ((((ObjectSelectionList.Entry) row).getNarration().getString() + " ").startsWith(name + " ")) {
                list.setSelected((ObjectSelectionList.Entry) row);
                return;
            }
        }
        fail("no row " + name);
    }

    /** Lists every word that does not fit its button, and every key without a translation. */
    private void texts() {
        for (AbstractWidget w : widgets()) {
            String text = w.getMessage().getString();
            if (w instanceof StringWidget && minecraft.font.width(text) > w.getWidth()) {
                fail("cut off: " + text + " (" + minecraft.font.width(text) + " of " + w.getWidth() + ")");
            }
            if (w instanceof Button && minecraft.font.width(text) > w.getWidth() - 4) {
                LOGGER.info("PROBE narrow {} ({} of {})", text, minecraft.font.width(text), w.getWidth());
            }
            if (text.contains("tmoa_cities.")) {
                fail("no words for " + text);
            }
        }
    }
}
