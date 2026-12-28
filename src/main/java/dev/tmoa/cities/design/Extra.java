package dev.tmoa.cities.design;

/**
 * What a building gets when it is laid out.
 *
 * @param basement one more storey below the street
 * @param shop     one more ground floor to choose from
 */
public record Extra(boolean basement, boolean shop) {
    static final Extra NONE = new Extra(false, false);
}
