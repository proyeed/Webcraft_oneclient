package java.text;

/**
 * Webcraft stand-in: Webcraft's browser JVM has no java.text.Bidi (PolyCompose's PolyParagraph uses it).
 * Runs are split by strong direction only (Hebrew/Arabic and other R/AL characters are level 1, everything else
 * takes the paragraph level), which covers left-to-right text exactly and simple right-to-left text.
 * shortcut: no full UAX #9 (numbers, weak/neutral resolution, embeddings); upgrade if RTL UI text matters.
 */
public final class Bidi {
    public static final int DIRECTION_LEFT_TO_RIGHT = 0;
    public static final int DIRECTION_RIGHT_TO_LEFT = 1;
    public static final int DIRECTION_DEFAULT_LEFT_TO_RIGHT = -2;
    public static final int DIRECTION_DEFAULT_RIGHT_TO_LEFT = -1;

    private final int base;
    private final int length;
    private final int[] runStart, runLimit, runLevel;

    public Bidi(String paragraph, int flags) {
        this(paragraph == null ? new char[0] : paragraph.toCharArray(), 0, null, 0, paragraph == null ? 0 : paragraph.length(), flags);
    }

    public Bidi(char[] text, int textStart, byte[] embeddings, int embStart, int paragraphLength, int flags) {
        length = paragraphLength;
        int firstStrong = -1;
        for (int i = 0; i < paragraphLength && firstStrong < 0; i++) {
            byte d = Character.getDirectionality(text[textStart + i]);
            if (d == Character.DIRECTIONALITY_LEFT_TO_RIGHT) firstStrong = 0;
            else if (isRtl(d)) firstStrong = 1;
        }
        if (flags == DIRECTION_RIGHT_TO_LEFT) base = 1;
        else if (flags == DIRECTION_LEFT_TO_RIGHT) base = 0;
        else if (firstStrong >= 0) base = firstStrong;
        else base = flags == DIRECTION_DEFAULT_RIGHT_TO_LEFT ? 1 : 0;
        int[] s = new int[Math.max(1, paragraphLength)], l = new int[s.length], v = new int[s.length];
        int n = 0, cur = -1, start = 0;
        for (int i = 0; i < paragraphLength; i++) {
            byte d = Character.getDirectionality(text[textStart + i]);
            int lvl = isRtl(d) ? 1 : d == Character.DIRECTIONALITY_LEFT_TO_RIGHT ? (base == 1 ? 2 : 0) : base;
            if (cur < 0) cur = lvl;
            else if (lvl != cur) { s[n] = start; l[n] = i; v[n] = cur; n++; start = i; cur = lvl; }
        }
        if (paragraphLength == 0 || cur < 0) { s[0] = 0; l[0] = paragraphLength; v[0] = base; n = 1; }
        else { s[n] = start; l[n] = paragraphLength; v[n] = cur; n++; }
        runStart = java.util.Arrays.copyOf(s, n); runLimit = java.util.Arrays.copyOf(l, n); runLevel = java.util.Arrays.copyOf(v, n);
    }

    private Bidi(int base, int length, int[] s, int[] l, int[] v) { this.base = base; this.length = length; runStart = s; runLimit = l; runLevel = v; }

    private static boolean isRtl(byte d) {
        return d == Character.DIRECTIONALITY_RIGHT_TO_LEFT || d == Character.DIRECTIONALITY_RIGHT_TO_LEFT_ARABIC
                || d == Character.DIRECTIONALITY_RIGHT_TO_LEFT_EMBEDDING || d == Character.DIRECTIONALITY_RIGHT_TO_LEFT_OVERRIDE
                || d == Character.DIRECTIONALITY_RIGHT_TO_LEFT_ISOLATE;
    }

    public Bidi createLineBidi(int lineStart, int lineLimit) {
        int[] s = new int[runStart.length], l = new int[s.length], v = new int[s.length];
        int n = 0;
        for (int k = 0; k < runStart.length; k++) {
            int a = Math.max(runStart[k], lineStart), b = Math.min(runLimit[k], lineLimit);
            if (a < b) { s[n] = a - lineStart; l[n] = b - lineStart; v[n] = runLevel[k]; n++; }
        }
        if (n == 0) { s[0] = 0; l[0] = lineLimit - lineStart; v[0] = base; n = 1; }
        return new Bidi(base, lineLimit - lineStart, java.util.Arrays.copyOf(s, n), java.util.Arrays.copyOf(l, n), java.util.Arrays.copyOf(v, n));
    }

    public boolean isMixed() { return !isLeftToRight() && !isRightToLeft(); }
    public boolean isLeftToRight() { return runLevel.length == 1 && runLevel[0] == 0; }
    public boolean isRightToLeft() { return runLevel.length == 1 && runLevel[0] == 1; }
    public int getLength() { return length; }
    public boolean baseIsLeftToRight() { return base == 0; }
    public int getBaseLevel() { return base; }
    public int getLevelAt(int offset) {
        for (int k = 0; k < runStart.length; k++) if (offset >= runStart[k] && offset < runLimit[k]) return runLevel[k];
        return base;
    }
    public int getRunCount() { return runStart.length; }
    public int getRunLevel(int run) { return runLevel[run]; }
    public int getRunStart(int run) { return runStart[run]; }
    public int getRunLimit(int run) { return runLimit[run]; }

    public static boolean requiresBidi(char[] text, int start, int limit) {
        for (int i = start; i < limit; i++) {
            byte d = Character.getDirectionality(text[i]);
            if (isRtl(d) || d == Character.DIRECTIONALITY_ARABIC_NUMBER) return true;
        }
        return false;
    }

    /** Standard reordering (reverse every maximal sequence at or above each level, highest first). */
    public static void reorderVisually(byte[] levels, int levelStart, Object[] objects, int objectStart, int count) {
        int max = 0, minOdd = Integer.MAX_VALUE;
        for (int i = 0; i < count; i++) {
            int lv = levels[levelStart + i];
            max = Math.max(max, lv);
            if ((lv & 1) != 0) minOdd = Math.min(minOdd, lv);
        }
        for (int lv = max; lv >= minOdd && lv > 0; lv--) {
            int i = 0;
            while (i < count) {
                if (levels[levelStart + i] >= lv) {
                    int j = i;
                    while (j + 1 < count && levels[levelStart + j + 1] >= lv) j++;
                    for (int a = i, b = j; a < b; a++, b--) {
                        Object t = objects[objectStart + a]; objects[objectStart + a] = objects[objectStart + b]; objects[objectStart + b] = t;
                    }
                    i = j + 1;
                } else i++;
            }
        }
    }

    public String toString() { return getClass().getName() + "[base=" + base + ", runs=" + runStart.length + "]"; }
}
