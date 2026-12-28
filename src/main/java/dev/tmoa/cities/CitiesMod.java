package dev.tmoa.cities;

import com.mojang.logging.LogUtils;
import dev.tmoa.cities.design.DesignFolder;
import dev.tmoa.cities.network.Overview;
import dev.tmoa.cities.world.SettlementFeature;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.registries.DeferredRegister;
import org.slf4j.Logger;

/**
 * Ruined settlements and the roads between them. The planning and drawing live in the core package, free of game code;
 * world connects it to the generator, design and command let players change the buildings and cities.
 */
@Mod(CitiesMod.ID)
public final class CitiesMod {
    public static final String ID = "tmoa_cities";
    public static final Logger LOGGER = LogUtils.getLogger();
    private static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, ID);

    public CitiesMod(IEventBus bus, ModContainer container) {
        FEATURES.register("settlements", () -> new SettlementFeature(NoneFeatureConfiguration.CODEC));
        FEATURES.register(bus);
        container.registerConfig(ModConfig.Type.COMMON, CitiesConfig.SPEC);
        bus.addListener(CitiesConfig::onChange);
        bus.addListener(DesignFolder::addPacks);
        bus.addListener(Overview::register);
        DesignFolder.prepare();
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(ID, path);
    }
}
