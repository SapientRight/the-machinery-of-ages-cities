package dev.tmoa.cities.client;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.network.Overview;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientChatReceivedEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.neoforged.neoforge.common.NeoForge;

/** The parts that only exist where there is a screen. */
@Mod(value = CitiesMod.ID, dist = Dist.CLIENT)
public final class CitiesClient {
    public CitiesClient(ModContainer container) {
        container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
        Overview.receiver = CitiesScreen::receive;
        NeoForge.EVENT_BUS.addListener((ClientChatReceivedEvent.System event) -> {
            if (!event.isOverlay()) {
                CitiesScreen.answer(event.getMessage());
            }
        });
    }
}
