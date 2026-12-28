package dev.tmoa.cities.core;

/** Which footprints find a place between the streets of a city type. Follows the way {@link Layout} fills a block. */
public final class Lots {
    private Lots() {
    }

    /** Whether there is any lot at all for a building of this size. */
    public static boolean fits(Library.Building b, Library.Style style) {
        return fits(b, b, style);
    }

    /**
     * Whether a building fits where another one stands. A building that needs a block of its own only counts as fitting
     * for another one of that sort: the few blocks for such buildings are often taken where small ones stand, so the
     * old one would go and the new one would hardly ever be seen.
     */
    static boolean fits(Library.Building fresh, Library.Building old, Library.Style style) {
        if (fresh.isProp()) {
            return true;
        }
        if (!old.role.isEmpty()) {
            // Public buildings get their block first and are turned as needed.
            return Math.max(fresh.w, fresh.d) <= style.largestBlock();
        }
        return inRow(fresh, style) || !inRow(old, style) && landmark(fresh, style);
    }

    private static boolean inRow(Library.Building b, Library.Style style) {
        return b.w <= style.largestBlock() && b.d <= rowDepth(style);
    }

    /** Deepest building of a row; most blocks have two rows back to back. */
    static int rowDepth(Library.Style style) {
        int deepest = 0;
        for (int deep : style.blocks) {
            deepest = Math.max(deepest, (deep < 26 ? deep : deep / 2) - style.setback);
        }
        return deepest;
    }

    private static boolean landmark(Library.Building b, Library.Style style) {
        if (style.landmarks <= 0) {
            return false;
        }
        for (int one : style.blocks) {
            for (int other : style.blocks) {
                int along = Math.max(one, other), deep = Math.min(one, other);
                if (b.d > deep / 2 && Math.max(b.w, b.d) <= along && Math.min(b.w, b.d) <= deep) {
                    return true;
                }
            }
        }
        return false;
    }

    /** The largest building that could take the place of this one there, as width and depth. */
    static int[] room(Library.Building old, Library.Style style) {
        boolean block = !old.role.isEmpty() || !inRow(old, style);
        return new int[] {style.largestBlock(), block ? style.largestBlock() : rowDepth(style)};
    }
}
