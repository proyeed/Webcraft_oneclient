import java.io.*;
import java.util.*;
import org.apache.lucene.analysis.*;
import org.apache.lucene.analysis.core.FlattenGraphFilter;
import org.apache.lucene.analysis.en.EnglishMinimalStemFilter;
import org.apache.lucene.analysis.en.EnglishPossessiveFilter;
import org.apache.lucene.analysis.miscellaneous.ASCIIFoldingFilter;
import org.apache.lucene.analysis.miscellaneous.WordDelimiterGraphFilter;
import org.apache.lucene.analysis.standard.StandardTokenizer;
import org.apache.lucene.analysis.tokenattributes.*;
import org.apache.lucene.util.*;

/** S26 offline probe: SmartSearch's SearchAnalyzer chain (splitCompounds=true, without the Kotlin PartJoinFilter),
 *  run over real mod text; prints every token with its attributes, its murmurhash3 and its BytesRefHash id, and the
 *  UTF-8 bytes hash of each document (BytesRef(CharSequence)). Same output on a PC JVM and in Webcraft. */
public class S29Probe implements Runnable {
    public static String[] IN;
    public static String OUT;
    public static int MODE; // 0 = normal analyzer; 1 = analyzer over a SlowReader (a defined Reader that sleeps in read)

    static final class Ana extends Analyzer {
        protected TokenStreamComponents createComponents(String f) {
            StandardTokenizer src = new StandardTokenizer();
            TokenStream t = new WordDelimiterGraphFilter(src, 227, null);
            t = new FlattenGraphFilter(t);
            t = new LowerCaseFilter(t);
            t = new ASCIIFoldingFilter(t);
            t = new EnglishPossessiveFilter(t);
            t = new EnglishMinimalStemFilter(t);
            return new TokenStreamComponents(src, t);
        }
    }

    /** A defined Reader subclass whose read waits (Thread.sleep) - the 570 rule must keep any caller of Reader.read interpreted. */
    static final class SlowReader extends Reader {
        final String s; int p;
        SlowReader(String s) { this.s = s; }
        public int read(char[] b, int o, int n) throws IOException {
            try { Thread.sleep(1); } catch (InterruptedException e) { throw new IOException(e); }
            if (p >= s.length()) return -1;
            int k = Math.min(n, s.length() - p); s.getChars(p, p + k, b, o); p += k; return k;
        }
        public int read(char[] b) throws IOException { return read(b, 0, b.length); }
        public void close() {}
    }

    /** S28: a defined leaf Reader (no waits): 590 binds zzReader to it, so getNextToken runs compiled over it. */
    static final class FastReader extends Reader {
        final String s; int p;
        FastReader(String s) { this.s = s; }
        public int read(char[] b, int o, int n) throws IOException {
            if (p >= s.length()) return -1;
            int k = Math.min(n, s.length() - p); s.getChars(p, p + k, b, o); p += k; return k;
        }
        public int read() { return p >= s.length() ? -1 : s.charAt(p++); }
        public void close() {}
    }

    /** S28: a defined leaf Reader that fails mid-stream: kind 0 returns 0 chars (zzRefill throws IOException), kind 1 throws its own IOException. */
    static final class BadReader extends Reader {
        final String s; final int kind, after; int p;
        BadReader(String s, int kind, int after) { this.s = s; this.kind = kind; this.after = after; }
        public int read(char[] b, int o, int n) throws IOException {
            if (p >= after) { if (kind == 0) return 0; throw new IOException("bad reader"); }
            if (p >= s.length()) return -1;
            int k = Math.min(Math.min(n, after - p), s.length() - p); s.getChars(p, p + k, b, o); p += k; return k;
        }
        public int read() throws IOException { if (p >= after) throw new IOException("bad reader"); return p >= s.length() ? -1 : s.charAt(p++); }
        public void close() {}
    }

    static String trace(Throwable e) {
        StringBuilder sb = new StringBuilder(e.toString());
        StackTraceElement[] st = e.getStackTrace();
        sb.append(" frames=").append(st.length);
        for (int i = 0; i < st.length && i < 6; i++) sb.append(" @").append(st[i].getClassName()).append('.').append(st[i].getMethodName());
        return sb.toString();
    }

    /** Leaf except for one virtual call on the native class Reader: 570 may compile it only if no loaded Reader subclass can wait. */
    static int readAll(Reader r, char[] b) throws IOException { int n = 0, k; while ((k = r.read(b)) > 0) n += k; return n; }

    public static String run(String[] docs, int mode) throws IOException {
        if (mode == 6) return runCS(docs);
        StringBuilder sb = new StringBuilder();
        if (mode == 2) { char[] b = new char[64]; long t = 0; for (int d = 0; d < docs.length; d++) { int n = readAll(new SlowReader(docs[d]), b); t = t * 31 + n; sb.append(n).append(d % 20 == 19 ? "\n" : " "); } return sb.append("sum ").append(t).append('\n').toString(); }
        Analyzer a = new Ana();
        BytesRefHash h = new BytesRefHash();
        long all = 0;
        for (int d = 0; d < docs.length; d++) {
            String text = docs[d];
            // mode 3: BadReader (exception mid-stream, both kinds); mode 5: per document cycle String (ReusableStringReader),
            // java.io.StringReader, FastReader, SlowReader, so the bound class changes between calls
            TokenStream ts = mode == 1 ? a.tokenStream("general", new SlowReader(text))
                : mode == 3 ? a.tokenStream("general", new BadReader(text, d % 2, 5 + d % 37))
                : mode == 5 ? (d % 4 == 0 ? a.tokenStream("general", text) : a.tokenStream("general", d % 4 == 1 ? new StringReader(text) : d % 4 == 2 ? new FastReader(text) : new SlowReader(text)))
                : a.tokenStream(d % 2 == 0 ? "general" : "title", text);
            CharTermAttribute term = ts.addAttribute(CharTermAttribute.class);
            PositionIncrementAttribute pi = ts.addAttribute(PositionIncrementAttribute.class);
            PositionLengthAttribute pl = ts.addAttribute(PositionLengthAttribute.class);
            OffsetAttribute off = ts.addAttribute(OffsetAttribute.class);
            TypeAttribute ty = ts.addAttribute(TypeAttribute.class);
            ts.reset();
            sb.append('#').append(d);
            while (true) {
                boolean more;
                try { more = ts.incrementToken(); } catch (IOException e) { sb.append(" EXC ").append(trace(e)); break; }
                if (!more) break;
                BytesRef br = new BytesRef(term);
                int mh = StringHelper.murmurhash3_x86_32(br, 0x9747b28c);
                int id = h.add(br);
                sb.append(' ').append(term.toString()).append('|').append(pi.getPositionIncrement()).append('|').append(pl.getPositionLength())
                  .append('|').append(off.startOffset()).append('-').append(off.endOffset()).append('|').append(ty.type())
                  .append('|').append(Integer.toHexString(mh)).append('|').append(id);
                all = all * 31 + mh;
            }
            try { ts.end(); } catch (Exception e) { sb.append(" ENDEXC ").append(e); }
            ts.close();
            BytesRef whole = new BytesRef(text);
            sb.append(" U").append(Integer.toHexString(StringHelper.murmurhash3_x86_32(whole.bytes, whole.offset, whole.length, 7))).append('\n');
        }
        StringBuilder q = new StringBuilder(); q.append((CharSequence) new CharsRef("probe")); sb.append("appendCS ").append(q).append('\n');
        sb.append("terms ").append(h.size()).append(" all ").append(Long.toHexString(all)).append('\n');
        return sb.toString();
    }

    public static String dbg() {
        StringBuilder sb = new StringBuilder(); String base = "abcdefghijklmnopqrstuvwxyz";
        for (int n = 0; n <= 13; n++) { BytesRef b = new BytesRef(base.substring(0, n)); sb.append(n).append(":").append(b.length).append(":").append(Integer.toHexString(StringHelper.murmurhash3_x86_32(b.bytes, b.offset, b.length, 7))).append(",").append(Integer.toHexString(StringHelper.murmurhash3_x86_32(b, 7))).append(" "); }
        byte[] x = new byte[]{1, 2, 3, 4, (byte) 0xff, (byte) 0x80, 0x7f, 9};
        sb.append(" vh ").append(Integer.toHexString((int) BitUtil.VH_LE_INT.get(x, 0))).append(" ").append(Integer.toHexString((int) BitUtil.VH_LE_INT.get(x, 4)));
        return sb.toString();
    }
    public static String dbg2(String t) { BytesRef b = new BytesRef(t); StringBuilder sb = new StringBuilder(); sb.append(t.length()).append(":").append(b.offset).append(":").append(b.length).append(":").append(b.bytes.length).append(":").append(Integer.toHexString(StringHelper.murmurhash3_x86_32(b.bytes, b.offset, b.length, 7))).append(":"); for (int i = 0; i < b.length; i++) sb.append(Integer.toHexString(b.bytes[i] & 255)).append(","); return sb.toString(); }
    public static void main2(String[] a) { System.out.println(dbg()); }

    // ---- S29: receivers of CharSequence calls in UnicodeUtil.UTF16toUTF8(CharSequence,...) and BytesRef(CharSequence) ----
    public static CharSequence JS1, JS2, JS3; // set by the harness: JS objects (interface __cls, no __cls, defined class + own function props)
    public static MyCS MY;
    /** A functional sub-interface of CharSequence: lambdas of it are CharSequence objects with __samMethodMap. */
    interface LCS extends CharSequence { int length(); default char charAt(int i) { return (char) ('a' + i % 26); } default CharSequence subSequence(int a, int b) { return "x"; } }
    /** A defined CharSequence (plain leaf). */
    static final class MyCS implements CharSequence {
        final String s; MyCS(String s) { this.s = s; }
        public int length() { return s.length(); } public char charAt(int i) { return s.charAt(i); }
        public CharSequence subSequence(int a, int b) { return s.substring(a, b); } public String toString() { return s; }
    }
    /** A defined CharSequence whose charAt waits (Thread.sleep) every 16th char: 600 must keep it interpreted. */
    static final class SlowCS implements CharSequence {
        final String s; SlowCS(String s) { this.s = s; }
        public int length() { return s.length(); }
        public char charAt(int i) { if ((i & 15) == 0) { try { Thread.sleep(1); } catch (InterruptedException e) { throw new RuntimeException(e); } } return s.charAt(i); }
        public CharSequence subSequence(int a, int b) { return s.substring(a, b); } public String toString() { return s; }
    }
    /** A defined CharSequence whose charAt throws at index k: exception class, message and trace must be the same. */
    static final class BadCS implements CharSequence {
        final String s; final int k; BadCS(String s, int k) { this.s = s; this.k = k; }
        public int length() { return s.length(); }
        public char charAt(int i) { if (i == k) throw new IllegalStateException("bad cs " + i); return s.charAt(i); }
        public CharSequence subSequence(int a, int b) { return s.substring(a, b); } public String toString() { return s; }
    }
    public static void mk() { MY = new MyCS("defined class with own function properties"); }
    static CharSequence kind(int k, String t, int d) {
        switch (k) {
            case 0: { CharsRef r = new CharsRef(t); return r; }
            case 1: return t;
            case 2: return new MyCS(t);
            case 3: { final int n = 3 + d % 20; LCS l = () -> n; return l; }
            case 4: return (CharSequence) java.lang.reflect.Proxy.newProxyInstance(S29Probe.class.getClassLoader(), new Class<?>[]{CharSequence.class},
                        (p, m, a) -> "length".equals(m.getName()) ? (Object) Integer.valueOf(4 + d % 9) : "charAt".equals(m.getName()) ? (Object) Character.valueOf((char) ('p' + (Integer) a[0])) : (Object) "proxy");
            case 5: return new SlowCS(t);
            case 6: return new BadCS(t, d % 7);
            case 7: return JS1;
            case 8: return JS2;
            case 9: return JS3 != null ? JS3 : MY;
            default: { StringBuilder sb = new StringBuilder(t); return sb; }
        }
    }
    public static String runCS(String[] docs) {
        StringBuilder sb = new StringBuilder(); byte[] buf = new byte[1 << 16];
        for (int d = 0; d < docs.length; d++) {
            int k = d % 11; String t = docs[d].length() > 300 ? docs[d].substring(0, 300) : docs[d];
            sb.append('#').append(d).append(" k").append(k);
            try {
                CharSequence cs = kind(k, t, d);
                if (cs == null) { sb.append(" null\n"); continue; }
                BytesRef br = new BytesRef(cs);
                sb.append(" br ").append(br.length).append(' ').append(Integer.toHexString(StringHelper.murmurhash3_x86_32(br.bytes, br.offset, br.length, 7)));
                int n = UnicodeUtil.UTF16toUTF8(cs, 0, cs.length(), buf);
                sb.append(" u ").append(n).append(' ').append(Integer.toHexString(StringHelper.murmurhash3_x86_32(buf, 0, n, 7)));
            } catch (Throwable e) { sb.append(" EXC ").append(trace(e)); }
            sb.append('\n');
        }
        return sb.toString();
    }

    public static void startBg() { OUT = null; new Thread(new S29Probe(), "s29-bg").start(); }

    public void run() {
        try { OUT = run(IN, MODE); } catch (Throwable t) { OUT = "EXC " + t; }
    }

    public static void main(String[] args) throws Exception {
        List<String> docs = new ArrayList<>();
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(args[0]), "UTF-8"))) {
            String l; while ((l = r.readLine()) != null) docs.add(l.replace("\\n", "\n"));
        }
        System.out.print(run(docs.toArray(new String[0]), args.length > 1 ? Integer.parseInt(args[1]) : 0));
    }
}

