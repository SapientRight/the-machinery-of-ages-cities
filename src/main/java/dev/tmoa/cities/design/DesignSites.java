package dev.tmoa.cities.design;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Options;
import dev.tmoa.cities.world.Templates;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

import java.util.List;

/** What the commands can do with building sites. Everything wrong comes back as a {@link DesignException}. */
public final class DesignSites {
    private DesignSites() {
    }

    /** What a command says about a site. */
    public record Info(String name, boolean trial, String dimension, BlockPos stand, int parts) {
        static Info of(Site site) {
            BoundingBox a = site.area();
            return new Info(site.name(), site.trial(), site.dimension().toString(),
                    new BlockPos((a.minX() + a.maxX()) / 2, site.ground() + 1, a.minZ() - 2), site.plots().size());
        }
    }

    public static Info create(ServerLevel level, BlockPos feet, Library library, String typed, int width, int depth, int floors, int height,
            Extra extra, boolean confirmed) {
        boolean lot = width >= 3 && depth >= 3 && width <= Templates.WIDEST && depth <= Templates.WIDEST;
        if (!lot || height < 3 || height > 40 || floors < 0 || floors > Blueprint.MOST_FLOORS) {
            throw new DesignException("bad_lot", 3, Templates.WIDEST, Blueprint.MOST_FLOORS, 40);
        }
        String name = DesignFiles.newName(typed);
        return Info.of(SiteBuilder.build(level, feet, Blueprint.empty(library, name, width, depth, floors, height, extra), confirmed));
    }

    public static Info edit(ServerLevel level, BlockPos feet, Library library, String building, String typed, Extra extra,
            boolean confirmed) {
        Blueprint plan = typed == null ? Blueprint.of(library, building, extra)
                : Blueprint.copy(library, building, DesignFiles.newName(typed), extra);
        return Info.of(SiteBuilder.build(level, feet, plan, confirmed));
    }

    /**
     * What a file has become.
     *
     * @param pieces  which layers went into which part
     * @param front   number of the side of the file that is the front now, as in {@link Imports#SIDES}
     * @param layers  layers of the whole building
     * @param storeys how many middle floors it has, not all of them different
     * @param dropped blocks that were left out because they run commands or lead elsewhere
     */
    public record Brought(Info site, MutableComponent pieces, int front, int layers, int storeys, int dropped) {
    }

    /** Lays out a building from a file. Doing it again with other words replaces the site as long as nobody built on it. */
    public static Brought bring(ServerLevel level, BlockPos feet, Library library, String file, String words) {
        Imports.Wish wish = Imports.Wish.parse(words);
        Imports.Plan plan = Imports.plan(library, file, wish);
        Site old = Sites.of(level.getServer()).named(plan.blueprint().name(), false);
        if (old != null && !old.description().isEmpty() && !SiteSaver.unsaved(level(level.getServer(), old), old)) {
            clear(level.getServer(), old);
        }
        Info site = Info.of(SiteBuilder.build(level, feet, plan.blueprint(), wish.confirmed()));
        return new Brought(site, plan.pieces(), plan.front() + 1, plan.layers(), plan.storeys(), plan.dropped());
    }

    public static Info tryOut(ServerLevel level, BlockPos feet, Library library, Options options, String building, String city,
            boolean confirmed) {
        return Info.of(TryOut.build(level, feet, library, options, building, city, confirmed));
    }

    public static String cityFor(Library library, String building, String city) {
        return TryOut.style(library, Changes.known(library, building), city).name;
    }

    /** Which site is meant; without a name the one around the player or the nearest. */
    private static Site pick(ServerLevel level, BlockPos pos, String name, boolean trials) {
        Sites sites = Sites.of(level.getServer());
        if (name == null) {
            return sites.near(level, pos, trials);
        }
        Site site = sites.trialOrSite(name, trials);
        if (site == null) {
            throw new DesignException("no_site_of", name);
        }
        return site;
    }

    public record Saved(String building, int parts, boolean first) {
    }

    public static Saved save(ServerLevel level, BlockPos pos, String name) {
        Site site = pick(level, pos, name, false);
        return new Saved(site.name(), SiteSaver.save(level(level.getServer(), site), site), !site.description().isEmpty());
    }

    public static Info where(ServerLevel level, BlockPos pos, String name) {
        return Info.of(pick(level, pos, name, true));
    }

    /** Clears a site away and puts the land back. Work that is in no file yet needs a second word. */
    public static Info remove(ServerLevel level, BlockPos pos, String name, boolean confirmed) {
        Site site = pick(level, pos, name, true);
        ServerLevel there = level(level.getServer(), site);
        if (!confirmed && !site.trial() && SiteSaver.unsaved(there, site)) {
            throw new DesignException("unsaved", site.name());
        }
        clear(level.getServer(), site);
        return Info.of(site);
    }

    static void clear(MinecraftServer server, Site site) {
        ServerLevel level = level(server, site);
        BoundingBox a = site.area();
        for (int cx = a.minX() >> 4; cx <= a.maxX() >> 4; cx++) {
            for (int cz = a.minZ() >> 4; cz <= a.maxZ() >> 4; cz++) {
                level.getChunk(cx, cz);
            }
        }
        Ground.restore(level, a, site.backup());
        Labels.clear(level, a);
        Sites.of(server).remove(site);
    }

    public static List<Info> all(MinecraftServer server) {
        return Sites.of(server).all.stream().map(Info::of).toList();
    }

    public static ServerLevel level(MinecraftServer server, String dimension) {
        ServerLevel level = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(dimension)));
        if (level == null) {
            throw new DesignException("no_dimension", dimension);
        }
        return level;
    }

    /** The place in front of a site where a player can stand, on top of whatever has been there before. */
    public static BlockPos footing(ServerLevel level, Info site) {
        BlockPos.MutableBlockPos pos = site.stand().mutable();
        while (pos.getY() < level.getMaxBuildHeight() && !(free(level, pos) && free(level, pos.above()))) {
            pos.move(0, 1, 0);
        }
        return pos.immutable();
    }

    private static boolean free(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    private static ServerLevel level(MinecraftServer server, Site site) {
        return level(server, site.dimension().toString());
    }
}
