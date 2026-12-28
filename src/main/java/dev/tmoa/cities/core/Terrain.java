package dev.tmoa.cities.core;

/** What the planner needs to know about land that has not been generated yet. */
public interface Terrain {
    /** Height of the highest solid block, below water where there is water. */
    int ground(int x, int z);

    /** temperate, desert, badlands, taiga, snow, savanna, jungle, swamp, mountain or ocean. */
    String climate(int x, int z);

    int seaLevel();

    /** "beach" on a natural sandy beach, "sea" in the sea, and an empty text everywhere else, rivers and other shores included. */
    default String shore(int x, int z) {
        return "";
    }

    /** Whether trees stand close together here. */
    default boolean wooded(int x, int z) {
        return false;
    }
}
