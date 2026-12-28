package dev.tmoa.cities.design;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Lots;
import dev.tmoa.cities.core.Options;
import dev.tmoa.cities.core.Painter;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.core.Placed;
import dev.tmoa.cities.core.Settlement;
import dev.tmoa.cities.world.Contents;
import dev.tmoa.cities.world.States;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

import java.util.Arrays;
import java.util.List;
import java.util.Set;

/** Builds one building next to a player the way it will be found in a city: worn, overgrown and looted. */
final class TryOut {
    private static final int AHEAD = 6, MARGIN = 4;
    /** Whoever is this close to a trial and asks again wants another look at the same place. */
    private static final int CLOSE = 40;

    private TryOut() {
    }

    /** The city type to try a building in: where it stands already, otherwise the first one with room for it. */
    static Library.Style style(Library library, Library.Building building, String wish) {
        if (wish != null) {
            Library.Style style = library.styles.get(wish);
            if (style == null) {
                throw new DesignException("unknown_city", wish);
            }
            return style;
        }
        return library.styles.values().stream().filter(s -> library.buildings.values().stream()
                .anyMatch(b -> b.name.equals(building.name) && b.standsIn(s)))
                .findFirst().or(() -> library.styles.values().stream().filter(s -> Lots.fits(building, s)).findFirst())
                .orElseThrow(() -> new DesignException("no_lot", building.name, building.w, building.d));
    }

    static Site build(ServerLevel level, BlockPos feet, Library library, Options options, String name, String city, boolean confirmed) {
        Library.Building building = Changes.known(library, name);
        // Whoever stands alone is tried that way, unless a city is named.
        Place alone = city != null ? null : library.placesOf(name).stream().findFirst().orElse(null);
        Library.Style style = alone != null ? Place.STYLE : style(library, building, city);
        Library.Tier tier = alone != null ? alone.tier : library.tiers.stream().filter(t -> style.tiers.contains(t.name)).findFirst()
                .orElseThrow(() -> new DesignException("unknown_city", style.name));
        String climate = alone != null && alone.climates.contains("shore") ? "beach" : (alone != null ? alone.climates : style.climates).stream()
                .filter(c -> !Set.of("*", "forest", "open", "mountain", "road").contains(c)).sorted().findFirst().orElse("temperate");
        // One trial at a time: a second look, for another state of decay, takes the place of the first.
        Sites sites = Sites.of(level.getServer());
        for (Site old : List.copyOf(sites.all)) {
            if (old.trial()) {
                if (old.name().equals(name) && old.dimension().equals(level.dimension().location())
                        && old.area().inflatedBy(CLOSE).isInside(feet)) {
                    feet = new BlockPos((old.area().minX() + old.area().maxX() + 1) / 2, old.ground() + 1, old.area().minZ() - AHEAD);
                }
                DesignSites.clear(level.getServer(), old);
            }
        }
        long seed = level.random.nextLong();
        Site before;
        // Whoever tries a building has often just saved it and still stands at its site.
        while ((before = sites.across(level, space(level, library, options, tier, style, climate, building, feet, seed))) != null) {
            feet = new BlockPos(feet.getX(), feet.getY(), before.area().maxZ() + 1);
        }
        int y = feet.getY() - 1;
        Settlement place = Settlement.sample(library, options, tier, style, climate, feet.getX(), y, feet.getZ(), seed);
        Placed item = item(level, place, building, feet);
        int around = around(item);
        BoundingBox area = SiteBuilder.room(level, sites, space(item, building, y), confirmed);
        String backup = Ground.keep(level, area);
        Ground.clear(level, new BoundingBox(area.minX(), y + 1, area.minZ(), area.maxX(), area.maxY(), area.maxZ()));
        Site site = new Site(name, true, level.dimension().location(), area, y, List.of(), "", backup);
        sites.add(site);
        paint(level, library, options, place, item, around, area);
        return site;
    }

    /** The building with its rubble in front of a position. */
    private static Placed item(ServerLevel level, Settlement place, Library.Building building, BlockPos feet) {
        boolean below = building.fitsBelow(place.y, level.getMinBuildHeight());
        Placed item = Placed.sample(place, building, feet.getX() - building.w / 2, feet.getZ() + AHEAD + MARGIN, below);
        int around = around(item);
        return around == MARGIN ? item : Placed.sample(place, building, item.x, feet.getZ() + AHEAD + around, below);
    }

    private static int around(Placed item) {
        return Math.max(MARGIN, item.spread() + 1);
    }

    private static BoundingBox space(Placed item, Library.Building building, int y) {
        int around = around(item);
        return new BoundingBox(item.x - around, y - Math.max(1, item.hasBasement() ? building.depth() : building.sink), item.z - around,
                item.x + item.w - 1 + around, y + item.height() + 2, item.z + item.d - 1 + around);
    }

    private static BoundingBox space(ServerLevel level, Library library, Options options, Library.Tier tier, Library.Style style,
            String climate, Library.Building building, BlockPos feet, long seed) {
        int y = feet.getY() - 1;
        Settlement place = Settlement.sample(library, options, tier, style, climate, feet.getX(), y, feet.getZ(), seed);
        return space(item(level, place, building, feet), building, y);
    }

    private static void paint(ServerLevel level, Library library, Options options, Settlement place, Placed item, int around,
            BoundingBox area) {
        Painter painter = new Painter(level.getMinBuildHeight(), level.getHeight());
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int cx = area.minX() >> 4; cx <= area.maxX() >> 4; cx++) {
            for (int cz = area.minZ() >> 4; cz <= area.maxZ() >> 4; cz++) {
                painter.reset(cx, cz);
                Arrays.fill(painter.ground, place.y);
                Arrays.fill(painter.top, place.y);
                Arrays.fill(painter.skin, null);
                painter.paintSample(library, options, place, item, around);
                for (int y = Math.max(painter.low, area.minY()); y <= Math.min(painter.high, area.maxY()); y++) {
                    for (int z = Math.max(cz * 16, area.minZ()); z <= Math.min(cz * 16 + 15, area.maxZ()); z++) {
                        for (int x = Math.max(cx * 16, area.minX()); x <= Math.min(cx * 16 + 15, area.maxX()); x++) {
                            if (painter.get(x, y, z) != null) {
                                Ground.put(level, pos.set(x, y, z), States.of(painter.get(x, y, z)));
                            }
                        }
                    }
                }
                Contents.fill(level, painter);
            }
        }
    }
}
