package dev.tmoa.cities.command;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.network.Overview;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/** The command /cities for operators. Everything the screen can do is a command too, so a server console can do it as well. */
@EventBusSubscriber(modid = CitiesMod.ID)
public final class CitiesCommand {
    /** Lines of the help text; each has a command and a sentence in the language files. */
    private static final int HELP = 16;

    private CitiesCommand() {
    }

    @SubscribeEvent
    static void register(RegisterCommandsEvent event) {
        LiteralArgumentBuilder<CommandSourceStack> root = Commands.literal("cities").requires(s -> s.hasPermission(2))
                .executes(CitiesCommand::screen)
                .then(Commands.literal("screen").executes(CitiesCommand::screen))
                .then(Commands.literal("help").executes(CitiesCommand::help));
        TravelCommands.add(root);
        SiteCommands.add(root);
        BuildingCommands.add(root);
        CityCommands.add(root);
        event.getDispatcher().register(root);
    }

    private static int screen(CommandContext<CommandSourceStack> c) {
        ServerPlayer player = c.getSource().getPlayer();
        if (player == null || !Overview.open(player)) {
            return help(c);
        }
        return 1;
    }

    private static int help(CommandContext<CommandSourceStack> c) {
        MutableComponent text = Texts.of("help.title");
        for (int i = 1; i <= HELP; i++) {
            text.append("\n").append(Texts.of("help." + i));
        }
        return Reply.say(c, text);
    }
}
