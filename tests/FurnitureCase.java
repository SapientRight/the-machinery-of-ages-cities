import com.mrcrayfish.furniture.refurbished.blockentity.BasicContainerCounter;
import com.mrcrayfish.furniture.refurbished.blockentity.IProcessingBlock;
import com.mrcrayfish.furniture.refurbished.blockentity.StoveBlockEntity;
import com.mrcrayfish.furniture.refurbished.electricity.Connection;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import net.neoforged.fml.loading.LoadingModList;
import sun.misc.Unsafe;

import java.lang.reflect.Field;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** A stove whose power is set by hand and which counts its reports of changes. Everything else is the class of the mod. */
public final class FurnitureCase {
    private static final String MOD = "com.mrcrayfish.furniture.refurbished.";
    private static Unsafe unsafe;
    private static int checks, failures;

    public static final class Stove extends StoveBlockEntity {
        boolean power;
        int reports, rolled;

        private Stove() {
            super(null, null);
        }

        @Override
        public boolean isNodePowered() {
            return power;
        }

        @Override
        public void setChanged() {
            reports++;
        }

        @Override
        public ItemStack getItem(int slot) {
            rolled++;
            return items.get(slot);
        }
    }

    private static void check(boolean fine, String what) {
        checks++;
        if (!fine && failures++ < 20) {
            System.out.println("FAILED " + what);
        }
    }

    private static Field field(Class<?> in, String name) throws Exception {
        for (Class<?> c = in; c != null; c = c.getSuperclass()) {
            for (Field f : c.getDeclaredFields()) {
                if (f.getName().equals(name)) {
                    f.setAccessible(true);
                    return f;
                }
            }
        }
        throw new NoSuchFieldException(name);
    }

    private static void put(Object into, String name, Object value) throws Exception {
        unsafe.putObject(into, unsafe.objectFieldOffset(field(into.getClass(), name)), value);
    }

    /** Without the constructor, which asks for registries that only the running game has. */
    private static Stove stove() throws Exception {
        Stove stove = (Stove) unsafe.allocateInstance(Stove.class);
        put(stove, "items", NonNullList.withSize(6, ItemStack.EMPTY));
        put(stove, "connections", new HashSet<>());
        put(stove, "powerSources", new HashSet<>());
        put(stove, "tracker", unsafe.allocateInstance(BasicContainerCounter.class));
        return stove;
    }

    private static IProcessingBlock place(Stove stove) throws Exception {
        var made = Class.forName(MOD + "blockentity.StoveBlockEntity$CookingSpace", true, FurnitureCase.class.getClassLoader())
                .getDeclaredConstructors()[0];
        made.setAccessible(true);
        return (IProcessingBlock) made.newInstance(stove, 0, 3, null);
    }

    @SuppressWarnings("unchecked")
    private static void set(Stove stove, int slot, ItemStack stack) throws Exception {
        ((NonNullList<ItemStack>) field(Stove.class, "items").get(stove)).set(slot, stack);
    }

    private static void applied(String type, String method) throws Exception {
        check(Arrays.stream(Class.forName(MOD + type, false, FurnitureCase.class.getClassLoader()).getDeclaredMethods())
                .anyMatch(m -> m.getName().contains(method)), "the mixin is in " + type);
    }

    private static void use(Stove stove, String what, boolean on) throws Exception {
        switch (what) {
            case "food" -> set(stove, 0, on ? new ItemStack(Items.POTATO) : ItemStack.EMPTY);
            case "result" -> set(stove, 5, on ? new ItemStack(Items.BAKED_POTATO, 3) : ItemStack.EMPTY);
            case "power" -> stove.power = on;
            case "supply" -> stove.setNodeReceivingPower(on);
            case "cable" -> {
                stove.getNodeConnections().clear();
                if (on) {
                    stove.getNodeConnections().add(Connection.of(BlockPos.ZERO, BlockPos.ZERO.above()));
                }
            }
            case "viewer" -> field(ContainerOpenersCounter.class, "openCount").setInt(field(Stove.class, "tracker").get(stove), on ? 1 : 0);
            case "pan" -> field(Stove.class, "processingTime").setInt(stove, on ? 9 : 0);
            default -> throw new IllegalArgumentException(what);
        }
    }

    public static String play(boolean mixed) throws Exception {
        Field u = Unsafe.class.getDeclaredField("theUnsafe");
        u.setAccessible(true);
        unsafe = (Unsafe) u.get(null);
        SharedConstants.tryDetectVersion();
        // The game asks which mods are there: none.
        var of = Arrays.stream(LoadingModList.class.getMethods()).filter(m -> m.getName().equals("of")).findFirst().orElseThrow();
        of.invoke(null, Arrays.stream(of.getParameterTypes()).map(type -> type == Map.class ? Map.of() : List.of()).toArray());
        try {
            Bootstrap.bootStrap();
        } catch (ExceptionInInitializerError e) {
            // Its last step reads the English texts, which are not among these files. Blocks and items are there by then.
            check(new ItemStack(Items.POTATO).getCount() == 1, "items are there");
        }
        if (mixed) {
            applied("blockentity.StoveBlockEntity$CookingSpace", "tmoaCities$rest");
            applied("blockentity.BasicLootBlockEntity", "tmoaCities$items");
            for (String kind : new String[]{"", "Container", "Loot", "ProcessingLoot"}) {
                applied("blockentity.ElectricityModule" + kind + "BlockEntity", "tmoaCities$wake");
            }
            applied("electricity.ElectricityTicker", "tmoaCities$sleep");
        }

        // As in a city: nothing in it, no cable.
        Stove stove = stove();
        IProcessingBlock place = place(stove);
        for (int i = 0; i < 20; i++) {
            place.processTick();
        }
        String said = "an empty stove reports " + stove.reports + " changes in 20 ticks";
        check(stove.reports == (mixed ? 0 : 20), said);
        check(stove.rolled == 0, "loot is not rolled by looking");

        // Whatever is in use reports every time, and once more afterwards.
        String[] uses = {"food", "result", "power", "supply", "cable", "viewer", "pan"};
        for (String use : uses) {
            stove = stove();
            place = place(stove);
            use(stove, use, true);
            for (int i = 0; i < 5; i++) {
                place.setProcessingTime(0);
            }
            check(stove.reports == 5, use + ": reports as before, " + stove.reports);
            use(stove, use, false);
            for (int i = 0; i < 5; i++) {
                place.setProcessingTime(0);
            }
            check(stove.reports == (mixed ? 6 : 10), use + ": one more report after use, " + stove.reports);
        }

        // Any mixture: the times are always set, and a report is left out only when nothing has happened since the last one.
        Random random = new Random(7);
        for (int round = 0; round < 300; round++) {
            stove = stove();
            place = place(stove);
            boolean[] on = new boolean[uses.length];
            boolean settled = true;
            int time = 0;
            for (int tick = 0; tick < 200; tick++) {
                if (random.nextInt(12) == 0) {
                    int k = random.nextInt(uses.length);
                    use(stove, uses[k], on[k] = !on[k]);
                }
                int next = random.nextInt(4) == 0 ? time + 1 : random.nextInt(3) == 0 ? 0 : time, had = stove.reports;
                boolean used = time != 0 || next != 0;
                for (boolean b : on) {
                    used |= b;
                }
                place.setProcessingTime(next);
                time = next;
                check(place.getProcessingTime() == next, "the time is set");
                check((stove.reports == had) == (mixed && !used && settled), "reports as before, except a second one without use");
                settled = !used;
            }
        }
        return said + "; " + checks + " checks, " + (failures == 0 ? "0 wrong" : failures + " FAILED");
    }
}
