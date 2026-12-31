package java.text;

import java.util.Locale;

/**
 * Webcraft stand-in: Webcraft's browser JVM has no java.text.BreakIterator, and its soft stub returned 0 from
 * next()/following(), which never advanced and looped PolyCompose's PolyParagraph.layout() until the JVM loop budget
 * stopped it. This is a small rule-based version of the JDK API: character breaks keep surrogate pairs, combining
 * marks, variation selectors and ZWJ sequences together; word breaks split runs of letters/digits from other
 * characters; line breaks fall after spaces, after hyphens and around CJK ideographs.
 * shortcut: no UAX #14/#29 tables (no dictionary breaks for Thai etc.); upgrade if a full ICU port becomes available.
 */
public abstract class BreakIterator implements Cloneable {
    public static final int DONE = -1;

    protected BreakIterator() {}

    public Object clone() {
        try { return super.clone(); } catch (CloneNotSupportedException e) { throw new InternalError(e); }
    }

    public abstract int first();
    public abstract int last();
    public abstract int next(int n);
    public abstract int next();
    public abstract int previous();
    public abstract int following(int offset);
    public int preceding(int offset) {
        int pos = following(offset);
        while (pos >= offset && pos != DONE) pos = previous();
        return pos;
    }
    public boolean isBoundary(int offset) {
        if (offset == 0) return true;
        int b = following(offset - 1);
        if (b == DONE) throw new IllegalArgumentException();
        return b == offset;
    }
    public abstract int current();
    public abstract CharacterIterator getText();
    public void setText(String newText) { setText(new Simple.StringIter(newText)); }
    public abstract void setText(CharacterIterator newText);

    public static BreakIterator getWordInstance() { return new Simple(Simple.WORD); }
    public static BreakIterator getWordInstance(Locale locale) { return getWordInstance(); }
    public static BreakIterator getLineInstance() { return new Simple(Simple.LINE); }
    public static BreakIterator getLineInstance(Locale locale) { return getLineInstance(); }
    public static BreakIterator getCharacterInstance() { return new Simple(Simple.CHAR); }
    public static BreakIterator getCharacterInstance(Locale locale) { return getCharacterInstance(); }
    public static BreakIterator getSentenceInstance() { return new Simple(Simple.LINE); }
    public static BreakIterator getSentenceInstance(Locale locale) { return getSentenceInstance(); }
    public static synchronized Locale[] getAvailableLocales() { return new Locale[]{Locale.ROOT}; }

    static final class Simple extends BreakIterator {
        static final int CHAR = 0, WORD = 1, LINE = 2;
        final int kind;
        CharacterIterator iter = new StringIter("");
        String text = "";
        int[] bounds = {0};
        int index;

        Simple(int kind) { this.kind = kind; }

        public void setText(CharacterIterator it) {
            iter = it;
            StringBuilder sb = new StringBuilder();
            for (char c = it.first(); c != CharacterIterator.DONE; c = it.next()) sb.append(c);
            text = sb.toString();
            compute();
            index = 0;
        }

        public CharacterIterator getText() { return iter; }

        private void compute() {
            int n = text.length();
            int[] out = new int[n + 1];
            int count = 0;
            out[count++] = 0;
            int i = 0;
            while (i < n) {
                int next = clusterEnd(i);
                if (next >= n) break;
                if (kind == CHAR || isBreak(i, next)) out[count++] = next;
                i = next;
            }
            if (n > 0) out[count++] = n;
            bounds = java.util.Arrays.copyOf(out, count);
        }

        private int clusterEnd(int i) {
            int n = text.length();
            int cp = text.codePointAt(i);
            int j = i + Character.charCount(cp);
            if (cp == '\r' && j < n && text.charAt(j) == '\n') return j + 1;
            while (j < n) {
                int c = text.codePointAt(j);
                int t = Character.getType(c);
                boolean extend = t == Character.NON_SPACING_MARK || t == Character.ENCLOSING_MARK || t == Character.COMBINING_SPACING_MARK
                        || (c >= 0xFE00 && c <= 0xFE0F) || (c >= 0xE0100 && c <= 0xE01EF) || (c >= 0x1F3FB && c <= 0x1F3FF) || c == 0x200D
                        || (c >= 0xE0020 && c <= 0xE007F);
                if (!extend && j > 0 && text.codePointBefore(j) == 0x200D) extend = true;
                if (!extend && isRegional(cp) && isRegional(c) && j == i + 2) extend = true;
                if (!extend) break;
                j += Character.charCount(c);
            }
            return j;
        }

        private static boolean isRegional(int c) { return c >= 0x1F1E6 && c <= 0x1F1FF; }
        private static boolean isWordChar(int c) { return Character.isLetterOrDigit(c) || c == '_'; }
        /** Han, kana and CJK compatibility ranges (plain ranges: no Character.UnicodeScript tables needed). */
        private static boolean isCjk(int c) {
            return (c >= 0x2E80 && c <= 0x9FFF) || (c >= 0xF900 && c <= 0xFAFF) || (c >= 0xFF66 && c <= 0xFF9F) || (c >= 0x20000 && c <= 0x3FFFF);
        }

        /** Break between the cluster ending at {@code at} (started at {@code prevStart}) and the next one. */
        private boolean isBreak(int prevStart, int at) {
            int a = text.codePointAt(prevStart), b = text.codePointAt(at);
            if (kind == WORD) {
                boolean wa = isWordChar(a), wb = isWordChar(b);
                if (wa && wb) return isCjk(a) || isCjk(b);
                if (Character.isWhitespace(a) && Character.isWhitespace(b)) return false;
                return true;
            }
            // LINE: break opportunity after spaces / hyphens and around ideographs; never before spaces or closing punctuation.
            if (a == '\n' || a == '\r' || a == 0x2028 || a == 0x2029) return true;
            if (Character.isWhitespace(b) || b == 0x00A0) return false;
            int tb = Character.getType(b);
            if (tb == Character.END_PUNCTUATION || tb == Character.FINAL_QUOTE_PUNCTUATION || b == '!' || b == '?' || b == ',' || b == '.' || b == ';' || b == ':') return false;
            if (a == 0x00A0 || a == 0x2060 || a == 0xFEFF) return false;
            if (Character.isWhitespace(a) || a == 0x200B) return true;
            if ((a == '-' || a == 0x2010 || a == 0x2013 || a == '/') && Character.isLetterOrDigit(b)) return true;
            return isCjk(a) || isCjk(b);
        }

        public int first() { index = 0; return bounds[0]; }
        public int last() { index = bounds.length - 1; return bounds[index]; }
        public int current() { return bounds[index]; }
        public int next() {
            if (index >= bounds.length - 1) return DONE;
            return bounds[++index];
        }
        public int previous() {
            if (index <= 0) return DONE;
            return bounds[--index];
        }
        public int next(int n) {
            int r = current();
            while (n > 0 && r != DONE) { r = next(); n--; }
            while (n < 0 && r != DONE) { r = previous(); n++; }
            return r;
        }
        private void check(int offset) {
            if (offset < 0 || offset > text.length()) throw new IllegalArgumentException("offset out of bounds: " + offset);
        }
        public int following(int offset) {
            check(offset);
            for (int k = 0; k < bounds.length; k++) if (bounds[k] > offset) { index = k; return bounds[k]; }
            index = bounds.length - 1;
            return DONE;
        }
        public int preceding(int offset) {
            check(offset);
            for (int k = bounds.length - 1; k >= 0; k--) if (bounds[k] < offset) { index = k; return bounds[k]; }
            index = 0;
            return DONE;
        }
        public boolean isBoundary(int offset) {
            check(offset);
            for (int k = 0; k < bounds.length; k++) if (bounds[k] == offset) { index = k; return true; }
            following(offset);
            return false;
        }

        static final class StringIter implements CharacterIterator {
            final String s; int pos;
            StringIter(String s) { this.s = s == null ? "" : s; }
            public char first() { pos = 0; return current(); }
            public char last() { pos = s.isEmpty() ? 0 : s.length() - 1; return current(); }
            public char current() { return pos >= 0 && pos < s.length() ? s.charAt(pos) : DONE; }
            public char next() { if (pos < s.length()) pos++; return current(); }
            public char previous() { if (pos <= 0) return DONE; pos--; return current(); }
            public char setIndex(int p) { if (p < 0 || p > s.length()) throw new IllegalArgumentException(); pos = p; return current(); }
            public int getBeginIndex() { return 0; }
            public int getEndIndex() { return s.length(); }
            public int getIndex() { return pos; }
            public Object clone() { StringIter c = new StringIter(s); c.pos = pos; return c; }
        }
    }
}
