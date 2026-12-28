package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** Floating words over a building site. Every player reads them in the language of their game. */
@EventBusSubscriber(modid = CitiesMod.ID)
final class Labels {
    private static final String TAG = "tmoa_cities_label";

    private Labels() {
    }

    static void put(ServerLevel level, double x, double y, double z, float size, Component text) {
        Display.TextDisplay label = EntityType.TEXT_DISPLAY.create(level);
        if (label == null) {
            return;
        }
        CompoundTag tag = label.saveWithoutId(new CompoundTag());
        tag.putString("text", Component.Serializer.toJson(text, level.registryAccess()));
        tag.putString("billboard", "center");
        tag.putInt("line_width", 400);
        CompoundTag shape = new CompoundTag();
        shape.put("scale", floats(size, size, size));
        shape.put("translation", floats(0, 0, 0));
        shape.put("left_rotation", floats(0, 0, 0, 1));
        shape.put("right_rotation", floats(0, 0, 0, 1));
        tag.put("transformation", shape);
        label.load(tag);
        label.moveTo(x, y, z, 0, 0);
        label.addTag(TAG);
        level.addFreshEntity(label);
    }

    private static ListTag floats(float... values) {
        ListTag list = new ListTag();
        for (float value : values) {
            list.add(FloatTag.valueOf(value));
        }
        return list;
    }

    static void clear(ServerLevel level, BoundingBox area) {
        level.getEntitiesOfClass(Display.TextDisplay.class, AABB.of(area), label -> label.getTags().contains(TAG))
                .forEach(Display.TextDisplay::discard);
    }

    /** Labels far from any player are not loaded when their site is cleared; they go when somebody comes near. */
    @SubscribeEvent
    static void onJoin(EntityJoinLevelEvent event) {
        if (event.loadedFromDisk() && event.getLevel() instanceof ServerLevel level
                && event.getEntity() instanceof Display.TextDisplay label
                && label.getTags().contains(TAG) && Sites.of(level.getServer()).at(level, label.blockPosition()) == null) {
            event.setCanceled(true);
        }
    }
}
