package dev.tmoa.cities.core;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;

/**
 * Works the wishes of players into the list of buildings. Where a wish would leave a city without one of its public
 * services, without any building, or with one that fits on no lot, the old building simply stays.
 */
final class Changer {
    private final Library library;
    private int copies;

    Changer(Library library) {
        this.library = library;
    }

    void apply() {
        for (Change change : library.changes) {
            try {
                apply(change);
            } catch (DesignException e) {
                library.problems.add(Problem.of("change/" + change.file(), e));
            }
        }
    }

    private void apply(Change change) {
        DesignException.check(library.designs.containsKey(change.target()), "unknown_building", change.target());
        Library.Building fresh = change.building() == null ? null : library.designs.get(change.building());
        DesignException.check(change.kind() == Change.Kind.REMOVE || fresh != null, "unknown_building", String.valueOf(change.building()));
        List<Library.Building> targets = library.buildings.values().stream().filter(b -> b.name.equals(change.target())).toList();
        List<String> kept = new ArrayList<>();
        boolean any = false, touched = false;
        int[] room = {0, 0};
        for (Library.Building old : targets) {
            Set<String> possible = new HashSet<>();
            for (Library.Style style : library.styles.values()) {
                if (!change.covers(style) || !old.goes(style)) {
                    continue;
                }
                touched = true;
                int[] here = Lots.room(old, style);
                room = here[1] > room[1] ? here : room;
                if (fresh != null ? Lots.fits(fresh, old, style) : dispensable(old, style)) {
                    possible.add(style.name);
                } else {
                    kept.add(style.name);
                }
            }
            any |= !possible.isEmpty();
            Predicate<Library.Style> before = old.where, chosen = style -> possible.contains(style.name);
            if (fresh != null && !possible.isEmpty()) {
                DesignException.check(fresh.isProp() == old.isProp(), "prop_and_building", fresh.name, old.name);
                // Sorted right behind the old one, so that the rest of the city is drawn as before.
                library.buildings.put(old.name + "\u0001" + copies++, fresh.inPlaceOf(old, chosen));
            }
            if (change.kind() != Change.Kind.LIKE) {
                old.where = style -> before.test(style) && !chosen.test(style);
            }
        }
        if (touched && !any) {
            throw fresh != null ? new DesignException("fits_nowhere", fresh.name, fresh.w, fresh.d, change.target(), room[0], room[1])
                    : new DesignException("still_needed", change.target());
        }
        if (change.cities().contains("*")) {
            alone(change, fresh, touched);
        }
        if (!kept.isEmpty()) {
            library.problems.add(new Problem("change/" + change.file(), fresh != null ? "too_large_in" : "still_needed_in",
                    List.of(change.target(), String.join(", ", kept))));
        }
    }

    /**
     * The same wish at lone places. A building that also stands in cities keeps its lone places when the new one is too large there:
     * the wish was fulfilled in the cities, and must not fail because a place of the mod uses the same building.
     */
    private void alone(Change change, Library.Building fresh, boolean inCities) {
        String target = change.target();
        List<Place> places = library.places.values().stream().filter(p -> p.has(target)).toList();
        if (places.isEmpty()) {
            return;
        }
        Library.Building old = library.designs.get(target);
        if (fresh != null && places.stream().anyMatch(p -> !p.single()) && (fresh.w > old.w || fresh.d > old.d)) {
            if (inCities) {
                return;
            }
            throw new DesignException("fits_nowhere", fresh.name, fresh.w, fresh.d, target, old.w, old.d);
        }
        List<Library.Building> now = new ArrayList<>(library.standing(target));
        if (change.kind() != Change.Kind.LIKE) {
            now.remove(old);
        }
        if (fresh != null) {
            now.add(fresh);
        }
        library.standing.put(target, now);
    }

    /** Whether every size of this city still has the same service, and something to build at all, without this building. */
    private boolean dispensable(Library.Building old, Library.Style style) {
        if (old.isProp()) {
            return true;
        }
        for (String name : style.tiers) {
            Library.Tier tier = library.tier(name);
            if (tier == null || !old.inTier(name, style)) {
                continue;
            }
            boolean service = tier.needs(old.role);
            boolean another = library.buildings.values().stream()
                    .anyMatch(b -> b != old && !b.isProp() && b.existed(Settlement.NEW) && b.goes(style) && b.inTier(name, style)
                    && (!service || b.role.equals(old.role)));
            if (!another) {
                return false;
            }
        }
        return true;
    }
}
