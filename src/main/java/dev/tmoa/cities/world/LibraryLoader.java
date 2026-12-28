package dev.tmoa.cities.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.tmoa.cities.CitiesMod;
import dev.tmoa.cities.core.DesignException;
import dev.tmoa.cities.core.Library;
import dev.tmoa.cities.core.Problem;
import dev.tmoa.cities.core.Template;
import dev.tmoa.cities.design.DesignFolder;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.CloseableResourceManager;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

import java.io.IOException;
import java.io.InputStream;
import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Reads data/&lt;namespace&gt;/cities/... and the structure files it names. The design folder is read last, by ourselves:
 * so what a player made always wins over the mod and over other data packs, and a new file counts without /reload.
 */
final class LibraryLoader extends SimplePreparableReloadListener<Library> {
    private static final FileToIdConverter FILES = FileToIdConverter.json("cities");
    /** Most memory a structure file from the design folder may take, as it may come from a stranger. */
    private static final long LIMIT = 256L << 20;

    @Override
    protected Library prepare(ResourceManager resources, ProfilerFiller profiler) {
        return read(resources);
    }

    @Override
    protected void apply(Library library, ResourceManager resources, ProfilerFiller profiler) {
        CitiesMod.LOGGER.info("Loaded {} settlement sizes, {} styles and {} buildings", library.tiers.size(), library.styles.size(),
                library.designs.size());
        Planners.use(library);
    }

    static Library read(ResourceManager resources) {
        Map<String, JsonObject> files = new HashMap<>();
        Map<String, String> origins = new HashMap<>();
        List<Problem> problems = new ArrayList<>(DesignFolder.misplaced());
        try (CloseableResourceManager designs = DesignFolder.open()) {
            FILES.listMatchingResourceStacks(resources).forEach((file, stack) -> {
                Resource top = foreign(stack);
                if (top != null) {
                    parse(file, top, files, problems);
                }
            });
            Map<String, JsonObject> shipped = Map.copyOf(files);
            FILES.listMatchingResourceStacks(designs).forEach((file, stack) -> {
                Resource last = stack.get(stack.size() - 1);
                String name = parse(file, last, files, problems);
                if (name == null) {
                    return;
                }
                origins.put(name, last.sourcePackId());
                if (stack.size() > 1) {
                    problems.add(new Problem(name, "name_taken", List.of(stack.get(stack.size() - 2).sourcePackId(), last.sourcePackId())));
                }
            });
            files.replaceAll((name, json) -> !name.startsWith("building/") || origins.containsKey(name) ? json
                    : Library.Building.keepGround(json, id -> designs.getResource(structure(ResourceLocation.parse(id))).isPresent()));
            Map<String, Template> templates = new HashMap<>();
            Library library = Library.read(files, id -> templates.computeIfAbsent(id,
                    k -> load(designs, resources, ResourceLocation.parse(k))));
            library.shipped.putAll(shipped);
            library.origins.putAll(origins);
            library.problems.addAll(0, problems);
            library.problems.forEach(p -> CitiesMod.LOGGER.error("City data: {}", p));
            return library;
        }
    }

    /** The winning file outside the design folder, whose collections are data packs of the game as well. */
    private static Resource foreign(List<Resource> stack) {
        for (int i = stack.size() - 1; i >= 0; i--) {
            if (!stack.get(i).sourcePackId().startsWith(DesignFolder.PACKS)) {
                return stack.get(i);
            }
        }
        return null;
    }

    /** Puts one file under "kind/name" and returns that name, or null when it is no file of ours or cannot be read. */
    private static String parse(ResourceLocation file, Resource resource, Map<String, JsonObject> files, List<Problem> problems) {
        ResourceLocation id = FILES.fileToId(file);
        int slash = id.getPath().indexOf('/');
        if (slash < 0) {
            return null;
        }
        String name = id.getNamespace().equals(CitiesMod.ID) ? id.getPath()
                : id.getPath().substring(0, slash + 1) + id.getNamespace() + "/" + id.getPath().substring(slash + 1);
        try (Reader reader = resource.openAsReader()) {
            files.put(name, JsonParser.parseReader(reader).getAsJsonObject());
            return name;
        } catch (IOException | RuntimeException e) {
            // The file of the pack below stays in use.
            problems.add(new Problem(name, "unreadable", List.of(String.valueOf(e.getMessage()))));
            return null;
        }
    }

    private static ResourceLocation structure(ResourceLocation id) {
        return id.withPath(p -> "structure/" + p + ".nbt");
    }

    private static Template load(ResourceManager designs, ResourceManager resources, ResourceLocation id) {
        ResourceLocation file = structure(id);
        Resource own = designs.getResource(file).orElse(null);
        Resource resource = own != null ? own : foreign(resources.getResourceStack(file));
        if (resource == null) {
            throw new DesignException("missing_part", id.toString());
        }
        try (InputStream in = resource.open()) {
            return own != null ? Templates.checked(NbtIo.readCompressed(in, NbtAccounter.create(LIMIT)))
                    : Templates.read(NbtIo.readCompressed(in, NbtAccounter.unlimitedHeap()));
        } catch (IOException e) {
            throw new DesignException("unreadable", id + ": " + e.getMessage());
        }
    }
}
