package dev.tmoa.cities.world;

import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Mat;
import dev.tmoa.cities.core.Template;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;

import java.util.TreeMap;

/** Turns structure files into the building parts of the core package. */
public final class Templates {
    /** Largest building part. Wider ones would not fit between the streets of any city. */
    public static final int WIDEST = 46, HIGHEST = 200;

    private Templates() {
    }

    /** Reads a part that a player made: anything wrong with it is told in words instead of ending in a crash. */
    public static Template checked(CompoundTag tag) {
        ListTag size = tag.getList("size", Tag.TAG_INT);
        if (size.size() != 3) {
            throw new DesignException("no_structure");
        }
        int w = size.getInt(0), h = size.getInt(1), d = size.getInt(2);
        if (w < 1 || h < 1 || d < 1 || w > WIDEST || d > WIDEST || h > HIGHEST) {
            throw new DesignException("part_too_large", w, h, d, WIDEST, HIGHEST);
        }
        for (Tag entry : tag.getList("palette", Tag.TAG_COMPOUND)) {
            String name = ((CompoundTag) entry).getString("Name");
            ResourceLocation id = ResourceLocation.tryParse(name);
            if (id == null || !BuiltInRegistries.BLOCK.containsKey(id)) {
                throw new DesignException("missing_block", name, id == null ? "?" : id.getNamespace());
            }
        }
        return read(tag);
    }

    /** Signs keep their text and banners their pattern. */
    static Template read(CompoundTag tag) {
        ListTag size = tag.getList("size", Tag.TAG_INT), palette = tag.getList("palette", Tag.TAG_COMPOUND);
        Template template = new Template(size.getInt(0), size.getInt(1), size.getInt(2));
        Mat[] mats = new Mat[palette.size()];
        for (int i = 0; i < mats.length; i++) {
            CompoundTag entry = palette.getCompound(i), props = entry.getCompound("Properties");
            TreeMap<String, String> map = new TreeMap<>();
            props.getAllKeys().forEach(k -> map.put(k, props.getString(k)));
            mats[i] = Mat.of(entry.getString("Name"), map);
        }
        for (Tag entry : tag.getList("blocks", Tag.TAG_COMPOUND)) {
            CompoundTag block = (CompoundTag) entry;
            ListTag pos = block.getList("pos", Tag.TAG_INT);
            Mat mat = mats[block.getInt("state")];
            if (!mat.id.equals("minecraft:structure_void") && !mat.id.equals("minecraft:jigsaw")) {
                template.set(pos.getInt(0), pos.getInt(1), pos.getInt(2), mat);
                if (mat.kind == Mat.Kind.CONTAINER && block.contains("nbt")) {
                    String kind = Template.kind(block.getCompound("nbt").getString("CustomName"));
                    if (kind != null) {
                        template.data.put(template.index(pos.getInt(0), pos.getInt(1), pos.getInt(2)), kind);
                    }
                } else if (block.contains("nbt") && keepsData(mat.id)) {
                    template.data.put(template.index(pos.getInt(0), pos.getInt(1), pos.getInt(2)), block.getCompound("nbt"));
                }
            }
        }
        return template;
    }

    /** Only decoration keeps its data. What a chest holds is decided by the generator, and machines start empty. */
    public static boolean keepsData(String id) {
        return id.endsWith("_sign") || id.endsWith("_banner") || id.endsWith("_head") || id.endsWith("_skull")
                || id.equals("minecraft:decorated_pot");
    }
}
