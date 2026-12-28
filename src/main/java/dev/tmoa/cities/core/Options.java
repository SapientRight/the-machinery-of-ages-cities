package dev.tmoa.cities.core;

import java.util.Map;
import java.util.Set;

/**
 * What the owner of a world may change about all settlements at once. With {@link #DEFAULT} a seed gives exactly
 * the world of the data files; every factor is therefore written as "times one".
 *
 * @param spacing       blocks from one settlement cell to the next, at least {@link Planner#CELL}
 * @param spawnDistance blocks around the centre of the world that stay free of settlements
 * @param roads         whether country roads join the settlements
 * @param hills         how strongly streets and parks rise and fall
 * @param ruin          how likely buildings are damaged
 * @param overgrowth    how far plants have come
 * @param cars          how many vehicles stand around
 * @param clutter       how many lamps, trees and other things line the streets
 * @param basements     how many buildings have their basement; 0 for none at all
 * @param alone         how often lone places stand between the settlements; 0 for none at all
 * @param largePlaces   side of the squares that hold one large lone place each, such as a prison; 0 for none
 * @param airports      the same for airports
 * @param shares        factor for the number of settlements of each size; sizes left out count as 1
 * @param disabled      city types that never appear
 */
public record Options(int spacing, int spawnDistance, boolean roads, float hills, float ruin, float overgrowth, float cars, float clutter,
        float basements, float alone, int largePlaces, int airports, Map<String, Float> shares, Set<String> disabled) {
    /** The same with another distance between the cells. */
    public Options spaced(int blocks) {
        return new Options(blocks, spawnDistance, roads, hills, ruin, overgrowth, cars, clutter, basements, alone, largePlaces, airports, shares, disabled);
    }

    public static final Options DEFAULT = new Options(Planner.CELL, 0, true, 1, 1, 1, 1, 1, 1, 1, 6144, 16384, Map.of(), Set.of());
}
