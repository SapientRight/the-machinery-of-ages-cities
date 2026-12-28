import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.launch.platform.container.ContainerHandleVirtual;
import org.spongepowered.asm.launch.platform.container.IContainerHandle;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;
import org.spongepowered.asm.mixin.transformer.IMixinTransformerFactory;
import org.spongepowered.asm.service.IClassBytecodeProvider;
import org.spongepowered.asm.service.IClassProvider;
import org.spongepowered.asm.service.IClassTracker;
import org.spongepowered.asm.service.IGlobalPropertyService;
import org.spongepowered.asm.service.IMixinAuditTrail;
import org.spongepowered.asm.service.IMixinInternal;
import org.spongepowered.asm.service.IMixinServiceBootstrap;
import org.spongepowered.asm.service.IPropertyKey;
import org.spongepowered.asm.service.ITransformerProvider;
import org.spongepowered.asm.service.MixinServiceAbstract;

import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Puts the furniture mixins into the real classes of Refurbished as the game does, and plays the same story of a stove with
 * and without them (FurnitureCase). No game starts. Run by furniture.py.
 */
public final class Furniture {
    static IMixinTransformerFactory factory;
    private static IMixinTransformer transformer;

    public static void main(String[] args) throws Exception {
        MixinBootstrap.init();
        // Not the client, so that its mixins stay out.
        MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration("tmoa_cities.furniture.mixins.json");
        var phase = MixinEnvironment.class.getDeclaredMethod("gotoPhase", MixinEnvironment.Phase.class);
        phase.setAccessible(true);
        phase.invoke(null, MixinEnvironment.Phase.INIT);
        phase.invoke(null, MixinEnvironment.Phase.DEFAULT);
        transformer = factory.createTransformer();
        Object before = play(false), after = play(true);
        System.out.println("without the mixins: " + before);
        System.out.println("with the mixins:    " + after);
        System.exit(before.toString().contains("FAILED") || after.toString().contains("FAILED") ? 1 : 0);
    }

    private static Object play(boolean mixed) throws Exception {
        Loader loader = new Loader(mixed);
        Thread.currentThread().setContextClassLoader(loader);
        return loader.loadClass("FurnitureCase").getMethod("play", boolean.class).invoke(null, mixed);
    }

    static byte[] bytes(String name) throws ClassNotFoundException {
        try (InputStream in = Furniture.class.getClassLoader().getResourceAsStream(name.replace('.', '/') + ".class")) {
            if (in == null) {
                throw new ClassNotFoundException(name);
            }
            return in.readAllBytes();
        } catch (IOException e) {
            throw new ClassNotFoundException(name, e);
        }
    }

    /** Has its own copy of the game and the mods; Mixin itself and the libraries are shared. */
    private static final class Loader extends ClassLoader {
        private final boolean mixed;

        Loader(boolean mixed) {
            super(Furniture.class.getClassLoader());
            this.mixed = mixed;
        }

        @Override
        protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
            if (!name.matches("(net\\.minecraft|net\\.neoforged|com\\.mrcrayfish|com\\.mojang|dev\\.tmoa)\\..*|FurnitureCase.*")
                    || name.startsWith("com.mojang.logging")) {
                return super.loadClass(name, resolve);
            }
            synchronized (getClassLoadingLock(name)) {
                Class<?> known = findLoadedClass(name);
                if (known != null) {
                    return known;
                }
                byte[] plain = bytes(name), made = mixed ? transformer.transformClassBytes(name, name, plain) : plain;
                return defineClass(name, made == null ? plain : made, 0, (made == null ? plain : made).length);
            }
        }
    }

    public static final class Boot implements IMixinServiceBootstrap {
        @Override
        public String getName() {
            return "Test";
        }

        @Override
        public String getServiceClassName() {
            return "Furniture$Service";
        }

        @Override
        public void bootstrap() {
        }
    }

    public static final class Service extends MixinServiceAbstract implements IClassProvider, IClassBytecodeProvider {
        @Override
        public String getName() {
            return "Test";
        }

        @Override
        public boolean isValid() {
            return true;
        }

        @Override
        public void offer(IMixinInternal internal) {
            if (internal instanceof IMixinTransformerFactory made) {
                factory = made;
            }
            super.offer(internal);
        }

        @Override
        public MixinEnvironment.CompatibilityLevel getMaxCompatibilityLevel() {
            return MixinEnvironment.CompatibilityLevel.JAVA_21;
        }

        @Override
        public IClassProvider getClassProvider() {
            return this;
        }

        @Override
        public IClassBytecodeProvider getBytecodeProvider() {
            return this;
        }

        @Override
        public ITransformerProvider getTransformerProvider() {
            return null;
        }

        @Override
        public IClassTracker getClassTracker() {
            return null;
        }

        @Override
        public IMixinAuditTrail getAuditTrail() {
            return null;
        }

        @Override
        public Collection<String> getPlatformAgents() {
            return List.of("org.spongepowered.asm.launch.platform.MixinPlatformAgentDefault");
        }

        @Override
        public IContainerHandle getPrimaryContainer() {
            return new ContainerHandleVirtual("test");
        }

        @Override
        public InputStream getResourceAsStream(String name) {
            return Furniture.class.getClassLoader().getResourceAsStream(name);
        }

        @Override
        public URL[] getClassPath() {
            return new URL[0];
        }

        @Override
        public Class<?> findClass(String name) throws ClassNotFoundException {
            return Class.forName(name);
        }

        @Override
        public Class<?> findClass(String name, boolean initialize) throws ClassNotFoundException {
            return Class.forName(name, initialize, Furniture.class.getClassLoader());
        }

        @Override
        public Class<?> findAgentClass(String name, boolean initialize) throws ClassNotFoundException {
            return findClass(name, initialize);
        }

        @Override
        public ClassNode getClassNode(String name) throws ClassNotFoundException, IOException {
            return getClassNode(name, true);
        }

        @Override
        public ClassNode getClassNode(String name, boolean transform) throws ClassNotFoundException, IOException {
            return getClassNode(name, transform, 0);
        }

        @Override
        public ClassNode getClassNode(String name, boolean transform, int flags) throws ClassNotFoundException, IOException {
            ClassNode node = new ClassNode();
            try {
                new ClassReader(bytes(name.replace('/', '.'))).accept(node, flags);
            } catch (ClassNotFoundException e) {
                throw (IOException) new FileNotFoundException(name).initCause(e);
            }
            return node;
        }
    }

    public static final class Properties implements IGlobalPropertyService {
        private static final Map<String, Object> ALL = new HashMap<>();

        private record Key(String name) implements IPropertyKey {
        }

        @Override
        public IPropertyKey resolveKey(String name) {
            return new Key(name);
        }

        @Override
        @SuppressWarnings("unchecked")
        public <T> T getProperty(IPropertyKey key) {
            return (T) ALL.get(((Key) key).name);
        }

        @Override
        public void setProperty(IPropertyKey key, Object value) {
            ALL.put(((Key) key).name, value);
        }

        @Override
        @SuppressWarnings("unchecked")
        public <T> T getProperty(IPropertyKey key, T other) {
            return (T) ALL.getOrDefault(((Key) key).name, other);
        }

        @Override
        public String getPropertyString(IPropertyKey key, String other) {
            Object found = ALL.get(((Key) key).name);
            return found == null ? other : found.toString();
        }
    }
}
