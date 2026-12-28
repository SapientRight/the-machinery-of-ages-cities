package dev.tmoa.cities.command;

import com.mojang.brigadier.Command;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.world.Planners;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;

import java.util.Map;
import java.util.function.Consumer;

/** Answers of the commands. A {@link DesignException} becomes a red sentence, with a button where a second word is enough. */
final class Reply {
    /** Refusals that the same command gets past with one more word at the end. */
    private static final Map<String, String> PAST = Map.of("not_empty", "confirm", "unsaved", "confirm",
            "import_missing", "without_missing");

    private Reply() {
    }

    static int say(CommandContext<CommandSourceStack> c, Component text) {
        c.getSource().sendSuccess(() -> text, false);
        return 1;
    }

    static int say(CommandContext<CommandSourceStack> c, String key, Object... arguments) {
        return say(c, Texts.of(key, arguments));
    }

    static int fail(CommandContext<CommandSourceStack> c, String key, Object... arguments) {
        c.getSource().sendFailure(Texts.of(key, arguments));
        return 0;
    }

    /** Runs a command and turns whatever goes wrong into an answer. */
    static Command<CommandSourceStack> safe(Command<CommandSourceStack> command) {
        return c -> {
            try {
                return command.run(c);
            } catch (CommandSyntaxException e) {
                throw e;
            } catch (RuntimeException e) {
                return failed(c, e);
            }
        };
    }

    /** The same for commands that change designs, which the owner of a server can switch off. */
    static Command<CommandSourceStack> design(Command<CommandSourceStack> command) {
        return safe(c -> CitiesConfig.ALLOW_DESIGNING.get() ? command.run(c) : fail(c, "designing_off"));
    }

    private static int failed(CommandContext<CommandSourceStack> c, Throwable error) {
        if (!(error instanceof DesignException e)) {
            CitiesMod.LOGGER.error("Command failed: {}", c.getInput(), error);
            return fail(c, "failed", String.valueOf(error.getMessage()));
        }
        MutableComponent text = Texts.of(e);
        String word = PAST.get(e.key);
        if (word != null && !(c.getInput() + " ").contains(" " + word + " ")) {
            text.append(" ").append(button("button.confirm", "/" + c.getInput().replaceFirst("^/", "") + " " + word, true));
        }
        c.getSource().sendFailure(text);
        return 0;
    }

    /** Words that do or prepare a command when they are clicked. */
    static MutableComponent button(String key, String command, boolean atOnce) {
        ClickEvent click = new ClickEvent(atOnce ? ClickEvent.Action.RUN_COMMAND : ClickEvent.Action.SUGGEST_COMMAND, command);
        HoverEvent hover = new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal(command));
        return Component.literal("[").append(Texts.of(key)).append("]")
                .withStyle(style -> style.withColor(ChatFormatting.AQUA).withClickEvent(click).withHoverEvent(hover));
    }

    /** Reads all designs again and goes on when new chunks use them. */
    static int refresh(CommandContext<CommandSourceStack> c, Consumer<Library> then) {
        Planners.refresh(c.getSource().getServer()).whenComplete((library, error) -> {
            try {
                if (error != null) {
                    failed(c, error);
                } else {
                    then.accept(library);
                }
            } catch (RuntimeException e) {
                failed(c, e);
            }
        });
        return 1;
    }
}
