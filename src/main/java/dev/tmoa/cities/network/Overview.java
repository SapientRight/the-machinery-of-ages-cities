package dev.tmoa.cities.network;

import dev.tmoa.cities.CitiesConfig;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.design.CityEditor;
import dev.tmoa.cities.design.DesignSites;
import dev.tmoa.cities.design.Imports;
import dev.tmoa.cities.design.Texts;
import dev.tmoa.cities.world.Planners;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.UUID;
import java.util.function.Consumer;

/**
 * Everything the screen shows, sent from the server. Nothing comes back this way: the buttons of the screen send
 * ordinary commands, so the server checks rights and names in one place only.
 *
 * @param open      whether to open the screen or only to refresh it
 * @param allowed   whether designs may be changed on this server
 * @param cities    all city types
 * @param buildings all buildings
 * @param sites     buildings with a building site in this world
 * @param imports   structure files waiting to be brought in
 * @param problems  what is wrong with the data files
 */
public record Overview(boolean open, boolean allowed, List<City> cities, List<Building> buildings, List<String> sites, List<String> imports,
        List<Component> problems) implements CustomPacketPayload {
    public static final Type<Overview> TYPE = new Type<>(CitiesMod.id("overview"));
    /** More than this would only fill the screen. */
    private static final int MOST_PROBLEMS = 50;

    /** @param settings as in /cities city show; @param buildings names of what stands there */
    public record City(String name, boolean own, String copyOf, Map<String, String> settings, Set<String> buildings) {
        private static City read(RegistryFriendlyByteBuf in) {
            return new City(in.readUtf(), in.readBoolean(), in.readUtf(), in.readMap(b -> b.readUtf(), b -> b.readUtf()),
                    in.readCollection(HashSet::new, b -> b.readUtf()));
        }

        private void write(RegistryFriendlyByteBuf out) {
            out.writeUtf(name);
            out.writeBoolean(own);
            out.writeUtf(copyOf);
            out.writeMap(settings, (b, k) -> b.writeUtf(k), (b, v) -> b.writeUtf(v));
            out.writeCollection(buildings, (b, n) -> b.writeUtf(n));
        }
    }

    /**
     * @param own     made by a player, so it can be deleted
     * @param kind    its service, or what sort of building it is
     * @param alone   how often it stands far from every settlement, as in the command
     * @param country where it does
     */
    public record Building(String name, boolean own, boolean prop, int width, int depth, int min, int max, String kind,
            int basements, int shops, String alone, String country) {
        private static Building read(RegistryFriendlyByteBuf in) {
            return new Building(in.readUtf(), in.readBoolean(), in.readBoolean(), in.readVarInt(), in.readVarInt(), in.readVarInt(),
                    in.readVarInt(), in.readUtf(), in.readVarInt(), in.readVarInt(), in.readUtf(), in.readUtf());
        }

        private void write(RegistryFriendlyByteBuf out) {
            out.writeUtf(name);
            out.writeBoolean(own);
            out.writeBoolean(prop);
            out.writeVarInt(width);
            out.writeVarInt(depth);
            out.writeVarInt(min);
            out.writeVarInt(max);
            out.writeUtf(kind);
            out.writeVarInt(basements);
            out.writeVarInt(shops);
            out.writeUtf(alone);
            out.writeUtf(country);
        }
    }

    private static final StreamCodec<RegistryFriendlyByteBuf, Overview> CODEC = StreamCodec.of(Overview::write, Overview::read);

    private static Overview read(RegistryFriendlyByteBuf in) {
        return new Overview(in.readBoolean(), in.readBoolean(), in.readList(b -> City.read((RegistryFriendlyByteBuf) b)),
                in.readList(b -> Building.read((RegistryFriendlyByteBuf) b)), in.readList(b -> b.readUtf()), in.readList(b -> b.readUtf()),
                in.readList(b -> ComponentSerialization.STREAM_CODEC.decode((RegistryFriendlyByteBuf) b)));
    }

    private static void write(RegistryFriendlyByteBuf out, Overview o) {
        out.writeBoolean(o.open);
        out.writeBoolean(o.allowed);
        out.writeCollection(o.cities, (b, c) -> c.write((RegistryFriendlyByteBuf) b));
        out.writeCollection(o.buildings, (b, x) -> x.write((RegistryFriendlyByteBuf) b));
        out.writeCollection(o.sites, (b, s) -> b.writeUtf(s));
        out.writeCollection(o.imports, (b, s) -> b.writeUtf(s));
        out.writeCollection(o.problems, (b, p) -> ComponentSerialization.STREAM_CODEC.encode((RegistryFriendlyByteBuf) b, p));
    }

    @Override
    public Type<Overview> type() {
        return TYPE;
    }

    /** Set by the client; a dedicated server has no screen to show this on. */
    public static Consumer<Overview> receiver = overview -> {
    };

    public static void register(RegisterPayloadHandlersEvent event) {
        event.registrar("3").optional().playToClient(TYPE, CODEC, (overview, context) -> receiver.accept(overview));
    }

    /** Players who opened the screen since they joined. A refresh they do not need is ignored on their side. */
    @EventBusSubscriber(modid = CitiesMod.ID)
    static final class Watchers {
        private static final Set<UUID> ALL = new HashSet<>();

        private Watchers() {
        }

        @SubscribeEvent
        static void onLeave(PlayerEvent.PlayerLoggedOutEvent event) {
            ALL.remove(event.getEntity().getUUID());
        }
    }

    /** False when the player's game does not know this screen. */
    public static boolean open(ServerPlayer player) {
        if (!player.connection.hasChannel(TYPE)) {
            return false;
        }
        Watchers.ALL.add(player.getUUID());
        PacketDistributor.sendToPlayer(player, collect(player.server, true));
        return true;
    }

    /** Called after every change, on the server thread. */
    public static void update(MinecraftServer server) {
        List<ServerPlayer> watching = server.getPlayerList().getPlayers().stream()
                .filter(p -> Watchers.ALL.contains(p.getUUID()) && p.hasPermissions(2)).toList();
        if (!watching.isEmpty()) {
            Overview overview = collect(server, false);
            watching.forEach(p -> PacketDistributor.sendToPlayer(p, overview));
        }
    }

    private static String alone(Library library, String building) {
        Place place = library.places.get(building);
        return Place.Rarity.of(place == null ? 0 : place.weight).key();
    }

    private static String country(Library library, String building) {
        Place place = library.places.get(building);
        return place == null || place.climates.isEmpty() || place.climates.contains("*") ? "any"
                : String.join(",", new TreeSet<>(place.climates));
    }

    private static Overview collect(MinecraftServer server, boolean open) {
        Library library = Planners.library();
        List<City> cities = new ArrayList<>();
        for (Library.Style s : library.styles.values()) {
            Set<String> names = new TreeSet<>();
            library.buildings.values().stream().filter(b -> b.isProp() ? b.goes(s) : b.standsIn(s)).forEach(b -> names.add(b.name));
            cities.add(new City(s.name, CityEditor.own(library, s.name), s.copyOf == null ? "" : s.copyOf,
                    CityEditor.describe(library, s.name),
                    names));
        }
        List<Building> buildings = library.designs.values().stream()
                .map(b -> new Building(b.name, !library.shipped.containsKey("building/" + b.name), b.isProp(),
                b.w, b.d, b.minFloors, b.maxFloors, b.role.isEmpty() ? b.category : b.role, b.basements.size(), b.grounds.size(), alone(library, b.name),
                country(library, b.name))).toList();
        List<String> sites = DesignSites.all(server).stream().filter(s -> !s.trial()).map(DesignSites.Info::name).toList();
        List<Component> problems = library.problems.stream().limit(MOST_PROBLEMS).map(p -> (Component) Texts.of(p)).toList();
        return new Overview(open, CitiesConfig.ALLOW_DESIGNING.get(), cities, buildings, sites, Imports.waiting(), problems);
    }
}
