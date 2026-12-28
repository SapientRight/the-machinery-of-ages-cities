package dev.tmoa.cities.design;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Place;
import dev.tmoa.cities.world.Templates;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;

import java.util.List;

/** Changes to a building that need no building site. */
public final class Buildings {
    /** Highest building in storeys; more would reach out of the world. */
    public static final int TALLEST = 80;

    private Buildings() {
    }

    /** How often the middle floors are repeated. Each building of the city draws its own number between the two. */
    public static void floors(Library library, String building, int min, int max) {
        Library.Building b = Changes.known(library, building);
        if (b.floors.isEmpty()) {
            throw new DesignException("no_floors", building);
        }
        if (min < 1 || max < min || max > TALLEST) {
            throw new DesignException("bad_floors", TALLEST);
        }
        JsonObject json = library.sources.get("building/" + building).deepCopy();
        json.addProperty("min_floors", min);
        json.addProperty("max_floors", max);
        DesignFiles.writeJson("building", building, json);
    }

    /** Leaves only the first so many ground floors to choose from. More of them are laid out on a building site. */
    public static void shops(Library library, String building, int count) {
        Library.Building b = Changes.known(library, building);
        if (count < 1 || count > b.grounds.size()) {
            throw new DesignException("few_shops", building, b.grounds.size());
        }
        JsonObject json = library.sources.get("building/" + building).deepCopy(), parts = json.getAsJsonObject("parts");
        JsonArray kept = new JsonArray();
        for (int i = 0; i < b.grounds.size() - 1; i++) {
            JsonElement id = parts.getAsJsonArray("ground_floors").get(i);
            if (i < count - 1) {
                kept.add(id);
            } else {
                // Otherwise it would come back when the building is restored.
                DesignFiles.retire(DesignFiles.part(ResourceLocation.parse(id.getAsString())));
            }
        }
        parts.remove("ground_floors");
        if (count > 1) {
            parts.add("ground_floors", kept);
        }
        DesignFiles.writeJson("building", building, json);
    }

    /** Leaves only the first so many storeys below, or none. More of them are laid out on a building site. */
    public static void basements(Library library, String building, int count) {
        Library.Building b = Changes.known(library, building);
        if (count < 0 || count > b.basements.size()) {
            throw new DesignException("few_basements", building, b.basements.size());
        }
        JsonObject json = library.sources.get("building/" + building).deepCopy(), parts = json.getAsJsonObject("parts");
        List<String> ids = Library.Building.cellars(parts);
        ids.subList(count, ids.size()).forEach(id -> DesignFiles.retire(DesignFiles.part(ResourceLocation.parse(id))));
        Blueprint.setBasements(parts, ids.subList(0, count));
        DesignFiles.writeJson("building", building, json);
    }

    /**
     * How often a building stands alone in the wild, and in which kind of country. A place of the mod keeps everything else its
     * file says; without a kind of country it also keeps that.
     *
     * @param country names from {@link Place#COUNTRY} with commas between them, "any", or null to leave it as it is
     */
    public static void alone(Library library, String building, Place.Rarity rarity, String country) {
        Library.Building b = Changes.known(library, building);
        if (b.isProp()) {
            throw new DesignException("prop_alone", building);
        }
        JsonObject known = library.sources.get("place/" + building);
        if (rarity == Place.Rarity.NEVER && !library.shipped.containsKey("place/" + building)) {
            if (known == null || !DesignFiles.retire(DesignFiles.json("place", building))) {
                throw new DesignException("not_alone", building);
            }
            return;
        }
        JsonObject json = known == null ? new JsonObject() : known.deepCopy();
        if (known == null) {
            json.addProperty("building", building);
        }
        json.addProperty("weight", rarity.weight);
        if (country != null) {
            JsonArray wanted = new JsonArray();
            for (String c : country.split(",")) {
                if (!c.equals("any") && !Place.COUNTRY.contains(c)) {
                    throw new DesignException("unknown_country", c, String.join(", ", Place.COUNTRY));
                }
                wanted.add(c.equals("any") ? "*" : c);
            }
            json.add("climates", wanted);
        }
        DesignFiles.writeJson("place", building, json);
    }

    /** The long way of saving: any box of blocks becomes the part of a building. */
    public static void savePart(ServerLevel level, Library library, String building, String part, BlockPos low, Vec3i size) {
        if (size.getX() > Templates.WIDEST || size.getZ() > Templates.WIDEST || size.getY() > Templates.HIGHEST) {
            throw new DesignException("part_too_large", size.getX(), size.getY(), size.getZ(), Templates.WIDEST, Templates.HIGHEST);
        }
        boolean known = library.designs.containsKey(building);
        boolean another = part.startsWith(Blueprint.GROUND) && !Blueprint.parts(library, building).containsKey(part);
        if (another && (!known || !part.equals(Blueprint.GROUND + (library.designs.get(building).grounds.size() + 1)))) {
            throw new DesignException("next_ground", part,
                    Blueprint.GROUND + (known ? library.designs.get(building).grounds.size() + 1 : 2));
        }
        boolean below = Blueprint.isBasement(part), deeper = below && !Blueprint.parts(library, building).containsKey(part);
        int storeys = known ? library.designs.get(building).basements.size() : 0;
        if (deeper && !part.equals(Blueprint.basement(storeys + 1))) {
            throw new DesignException("next_basement", part, Blueprint.basement(storeys + 1));
        }
        CompoundTag blocks = SiteSaver.scan(level, low, size);
        DesignFiles.writePart(partId(DesignFiles.newName(building), DesignFiles.newName(part)),
                below ? SiteSaver.onlyOpenings(level, blocks, low, size, null) : blocks);
        if (deeper && known) {
            JsonObject json = library.sources.get("building/" + building).deepCopy();
            Blueprint.addBasement(json, building);
            DesignFiles.writeJson("building", building, json);
        }
        if (another) {
            JsonObject json = library.sources.get("building/" + building).deepCopy();
            Blueprint.addGround(json, building);
            DesignFiles.writeJson("building", building, json);
        }
        if (part.equals("base") && !library.sources.containsKey("building/" + building)) {
            JsonObject json = Blueprint.description(building, 0, false, false);
            json.addProperty("weight", 10);
            DesignFiles.writeJson("building", building, json);
        }
    }

    private static ResourceLocation partId(String building, String part) {
        return CitiesMod.id(building + "/" + part);
    }
}
