package dev.tmoa.cities.design;

import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.Problem;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.FilePackResources;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackSelectionConfig;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackCompatibility;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.server.packs.resources.CloseableResourceManager;
import net.minecraft.server.packs.resources.MultiPackResourceManager;
import net.minecraft.world.flag.FeatureFlagSet;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.event.AddPackFindersEvent;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.stream.Stream;
import java.util.zip.ZipFile;

/**
 * config/tmoa_cities: one folder or zip per collection of designs, read by every world and every server. Each is an
 * ordinary data pack, so sharing means copying it, and it may bring loot tables of its own.
 */
public final class DesignFolder {
    /** What the commands write to. */
    static final String OWN = "my_designs";
    /** Structure files waiting for /cities import, and what was taken out of use. Neither is read as a design. */
    static final String IMPORT = "import", DELETED = "deleted";
    /** How the ids of our data packs begin. */
    public static final String PACKS = CitiesMod.ID + "/";
    private static final String META =
            "{\"pack\": {\"pack_format\": 48, \"description\": \"Buildings and cities for The Machinery of Ages: Cities\"}}\n";
    private static final String README = """
            Own buildings and cities of the mod "The Machinery of Ages: Cities".

            my_designs   everything made in the game with /cities. Copy or zip this folder to share it.
            import       put a schematic of WorldEdit (.schem) or a structure file (.nbt) here, then use /cities import.
            deleted      what was deleted or restored in the game. Nothing in here is used.

            To use the designs of somebody else, put their folder or zip next to my_designs. It must hold a folder "data".
            Then restart the world or use /cities reload.
            """;

    private DesignFolder() {
    }

    public static Path root() {
        return FMLPaths.CONFIGDIR.get().toAbsolutePath().normalize().resolve(CitiesMod.ID);
    }

    /** Makes the folders, so that a player finds them without having to know their names. */
    public static void prepare() {
        try {
            Files.createDirectories(root().resolve(OWN).resolve("data").resolve(CitiesMod.ID));
            Files.createDirectories(root().resolve(IMPORT));
            write(root().resolve("README.txt"), README);
            write(root().resolve(OWN).resolve("pack.mcmeta"), META);
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot prepare the design folder {}", root(), e);
        }
    }

    private static void write(Path file, String text) throws IOException {
        if (!Files.exists(file)) {
            Files.writeString(file, text);
        }
    }

    /** All collections in the order they are read; the player's own one is last and wins. */
    private static List<Path> collections() {
        List<Path> found = new ArrayList<>();
        try (Stream<Path> all = Files.list(root())) {
            all.filter(p -> usable(p) && !name(p).equals(OWN)).sorted().forEach(found::add);
        } catch (IOException e) {
            CitiesMod.LOGGER.error("Cannot read the design folder {}", root(), e);
        }
        if (usable(root().resolve(OWN))) {
            found.add(root().resolve(OWN));
        }
        return found;
    }

    private static String name(Path path) {
        return path.getFileName().toString();
    }

    private static boolean zip(Path path) {
        return name(path).toLowerCase(Locale.ROOT).endsWith(".zip") && Files.isRegularFile(path);
    }

    private static boolean candidate(Path path) {
        return (zip(path) || Files.isDirectory(path)) && !name(path).equals(IMPORT) && !name(path).equals(DELETED);
    }

    private static boolean usable(Path path) {
        if (!candidate(path)) {
            return false;
        }
        if (!zip(path)) {
            return Files.isDirectory(path.resolve("data"));
        }
        try (ZipFile file = new ZipFile(path.toFile())) {
            return file.stream().anyMatch(e -> e.getName().startsWith("data/"));
        } catch (IOException e) {
            return false;
        }
    }

    /** Folders and zips that hold no data folder, most often because one folder too many was packed. */
    public static List<Problem> misplaced() {
        try (Stream<Path> all = Files.list(root())) {
            return all.filter(p -> candidate(p) && !usable(p)).sorted().map(p -> new Problem(name(p), "no_data_folder", List.of()))
                    .toList();
        } catch (IOException e) {
            return List.of();
        }
    }

    private static Pack.ResourcesSupplier supplier(Path path) {
        return zip(path) ? new FilePackResources.FileResourcesSupplier(path) : new PathPackResources.PathResourcesSupplier(path);
    }

    private static PackLocationInfo info(String id, Path path) {
        return new PackLocationInfo(id, Component.literal(name(path)), PackSource.BUILT_IN, Optional.empty());
    }

    /** Only the designs, for reading them again while the game runs. */
    public static CloseableResourceManager open() {
        List<PackResources> packs = new ArrayList<>();
        for (Path path : collections()) {
            packs.add(supplier(path).openPrimary(info(name(path), path)));
        }
        return new MultiPackResourceManager(PackType.SERVER_DATA, packs);
    }

    /** Adds every collection as a data pack that is always on. */
    public static void addPacks(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) {
            return;
        }
        event.addRepositorySource(add -> {
            for (Path path : collections()) {
                PackLocationInfo info = info(PACKS + name(path), path);
                Pack.Metadata data = new Pack.Metadata(info.title(), PackCompatibility.COMPATIBLE, FeatureFlagSet.of(), List.of(), false);
                add.accept(new Pack(info, supplier(path), data, new PackSelectionConfig(true, Pack.Position.TOP, false)));
            }
        });
    }
}
