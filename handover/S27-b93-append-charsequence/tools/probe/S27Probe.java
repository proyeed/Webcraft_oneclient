import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.regex.*;
import java.util.stream.*;
import org.apache.lucene.util.CharsRef;

/** S27 offline probe: every Java CharSequence path the brief names, run with
 *  a mod-defined CharSequence (Lucene CharsRef), a defined CharSequence whose toString() differs from its chars (Odd),
 *  a subclass of it, an anonymous class, a java.lang.reflect.Proxy, and native ones (String, StringBuilder, StringBuffer,
 *  CharBuffer). One line per (operation, input). Same output expected on a PC JVM and in Webcraft (main and background). */
public class S27Probe implements Runnable {
    public static String OUT;

    /** chars are "xodd9z", toString() is "T<xodd9z>": a path that calls toString() shows the T<...>, a path that reads
     *  length()/charAt() shows the bare chars. subSequence returns a new Odd (so subSequence().toString() is visible too). */
    static class Odd implements CharSequence {
        final String c;
        Odd(String c) { this.c = c; }
        public int length() { return c.length(); }
        public char charAt(int i) { return c.charAt(i); }
        public CharSequence subSequence(int a, int b) { return new Odd(c.substring(a, b)); }
        public String toString() { return "T<" + c + ">"; }
    }
    static final class Odd2 extends Odd { Odd2(String c) { super(c); } public char charAt(int i) { return Character.toUpperCase(c.charAt(i)); } }
    /** a CharSequence that never overrides toString(): Object.toString gives Class@hash on any JVM; hash replaced below. */
    static final class NoTs implements CharSequence {
        final String c = "xodd9z";
        public int length() { return c.length(); }
        public char charAt(int i) { return c.charAt(i); }
        public CharSequence subSequence(int a, int b) { return c.substring(a, b); }
    }

    static List<Object[]> inputs() {
        List<Object[]> l = new ArrayList<>();
        l.add(new Object[]{"String", "xodd9z"});
        l.add(new Object[]{"StringBuilder", new StringBuilder("xodd9z")});
        l.add(new Object[]{"StringBuffer", new StringBuffer("xodd9z")});
        l.add(new Object[]{"CharBuffer", java.nio.CharBuffer.wrap("xodd9z")});
        l.add(new Object[]{"CharsRef", new CharsRef("xodd9z")});
        l.add(new Object[]{"CharsRefOff", new CharsRef("..xodd9z..".toCharArray(), 2, 6)});
        l.add(new Object[]{"Odd", new Odd("xodd9z")});
        l.add(new Object[]{"Odd2", new Odd2("xodd9z")});
        l.add(new Object[]{"NoTs", new NoTs()});
        l.add(new Object[]{"Anon", new CharSequence() {
            public int length() { return 6; }
            public char charAt(int i) { return "xodd9z".charAt(i); }
            public CharSequence subSequence(int a, int b) { return "xodd9z".substring(a, b); }
            public String toString() { return "A<xodd9z>"; }
        }});
        final String pc = "xodd9z";
        l.add(new Object[]{"Proxy", Proxy.newProxyInstance(S27Probe.class.getClassLoader(), new Class<?>[]{CharSequence.class},
            (p, m, a) -> {
                switch (m.getName()) {
                    case "length": return pc.length();
                    case "charAt": return pc.charAt((Integer) a[0]);
                    case "subSequence": return pc.substring((Integer) a[0], (Integer) a[1]);
                    case "toString": return "P<" + pc + ">";
                    case "hashCode": return 7;
                    case "equals": return p == a[0];
                    case "isEmpty": return pc.isEmpty();
                }
                throw new UnsupportedOperationException(m.getName());
            })});
        return l;
    }

    interface Op { Object f(CharSequence x) throws Exception; }

    static String clean(Object r, CharSequence x) {
        String s = String.valueOf(r);
        // Object.toString() hashes differ between JVMs: replace Class@hex by Class@H
        return s.replace("@" + Integer.toHexString(x.hashCode()), "@H").replace("S27Probe$", "");
    }

    public static String probe() {
        Map<String, Op> ops = new LinkedHashMap<>();
        ops.put("sb.append(CS)", x -> new StringBuilder("<").append(x).append('>'));
        ops.put("sb.append(Object)", x -> new StringBuilder("<").append((Object) x).append('>'));
        ops.put("sb.append(CS,1,4)", x -> new StringBuilder("<").append(x, 1, 4).append('>'));
        ops.put("sb.append(CS,0,0)", x -> new StringBuilder("<").append(x, 0, 0).append('>'));
        ops.put("sb.append(CS,bad)", x -> new StringBuilder("<").append(x, 2, 9));
        ops.put("sb.insert(1,CS)", x -> new StringBuilder("ab").insert(1, x));
        ops.put("sb.insert(1,Object)", x -> new StringBuilder("ab").insert(1, (Object) x));
        ops.put("sb.insert(1,CS,2,5)", x -> new StringBuilder("ab").insert(1, x, 2, 5));
        ops.put("new SB(CS)", x -> new StringBuilder(x));
        ops.put("new SB(CS).length", x -> new StringBuilder(x).length());
        ops.put("sbuf.append(CS)", x -> new StringBuffer("<").append(x).append('>'));
        ops.put("sbuf.append(Object)", x -> new StringBuffer("<").append((Object) x).append('>'));
        ops.put("sbuf.append(CS,1,4)", x -> new StringBuffer("<").append(x, 1, 4).append('>'));
        ops.put("sbuf.insert(1,CS)", x -> new StringBuffer("ab").insert(1, x));
        ops.put("sbuf.insert(1,CS,2,5)", x -> new StringBuffer("ab").insert(1, x, 2, 5));
        ops.put("new SBuf(CS)", x -> new StringBuffer(x));
        ops.put("contentEquals chars", x -> "xodd9z".contentEquals(x));
        ops.put("contentEquals toString", x -> x.toString().contentEquals(x));
        ops.put("contentEquals other", x -> "xodd9Z".contentEquals(x));
        ops.put("String.join(-,CS,CS)", x -> String.join("-", x, x));
        ops.put("String.join(CS,list)", x -> String.join(x, List.of("a", "b")));
        ops.put("String.join(-,iter)", x -> String.join("-", List.of(x, "q")));
        ops.put("String.valueOf", x -> String.valueOf(x));
        ops.put("valueOf(Object)", x -> String.valueOf((Object) x));
        ops.put("concat indy", x -> "[" + x + "]");
        ops.put("toString()", x -> x.toString());
        ops.put("Objects.toString", x -> Objects.toString(x));
        ops.put("String.format %s", x -> String.format("%s|%5.3s", x, x));
        ops.put("length", x -> x.length());
        ops.put("charAt(1)", x -> x.charAt(1));
        ops.put("subSequence(1,4)", x -> x.subSequence(1, 4));
        ops.put("isEmpty", x -> x.isEmpty());
        ops.put("chars().sum", x -> x.chars().sum());
        ops.put("codePoints().count", x -> x.codePoints().count());
        ops.put("CharSequence.compare", x -> CharSequence.compare(x, "xodd9z") + "," + CharSequence.compare("xodd", x));
        ops.put("String.contains", x -> "axodd9zb".contains(x) + "," + "aT<xodd9z>b".contains(x));
        ops.put("String.replace(CS,CS)", x -> "1xodd9z2T<xodd9z>3".replace(x, "Z") + "," + "ab".replace("b", x));
        ops.put("Character.codePointAt", x -> Character.codePointAt(x, 1) + "," + Character.codePointBefore(x, 2) + "," + Character.codePointCount(x, 0, 6) + "," + Character.offsetByCodePoints(x, 0, 3));
        ops.put("Pattern.matcher.find", x -> { Matcher m = Pattern.compile("o(d+)").matcher(x); if (!m.find()) return "nomatch"; return m.group() + ":" + m.group(1) + ":" + m.start() + "-" + m.end() + ":" + m.start(1); });
        ops.put("Matcher named group", x -> { Matcher m = Pattern.compile("(?<n>d+)9").matcher(x); if (!m.find()) return "nomatch"; return m.group("n") + ":" + m.start("n") + "-" + m.end("n"); });
        ops.put("Matcher.replaceFirst", x -> Pattern.compile("d").matcher(x).replaceFirst("D") + "," + Pattern.compile("Q").matcher(x).replaceFirst("D"));
        ops.put("Pattern.splitAsStream", x -> Pattern.compile("d").splitAsStream(x).collect(Collectors.toList()).toString());
        ops.put("Pattern.split limit", x -> Arrays.toString(Pattern.compile("d").split(x, 2)) + Arrays.toString(Pattern.compile("d").split(x, 1)) + Arrays.toString(Pattern.compile("Q").split(x)));
        ops.put("Integer.parseInt(CS,b,e,r)", x -> Integer.parseInt(x, 4, 5, 10) + "," + Long.parseLong(x, 4, 5, 10));
        ops.put("Pattern.matches", x -> Pattern.matches("xodd9z", x) + "," + Pattern.matches("T<.*", x));
        ops.put("Matcher.matches", x -> Pattern.compile("x(o)dd\\dz").matcher(x).matches());
        ops.put("Matcher.lookingAt", x -> Pattern.compile("xo").matcher(x).lookingAt());
        ops.put("Matcher.replaceAll", x -> Pattern.compile("d").matcher(x).replaceAll("D"));
        ops.put("Matcher.reset", x -> { Matcher m = Pattern.compile("\\d").matcher("aa"); m.reset(x); return m.find() + ":" + m.start(); });
        ops.put("Pattern.split", x -> Arrays.toString(Pattern.compile("d").split(x)));
        ops.put("Matcher.appendRepl", x -> { Matcher m = Pattern.compile("d").matcher(x); StringBuilder b = new StringBuilder(); while (m.find()) m.appendReplacement(b, "_"); m.appendTail(b); return b; });
        ops.put("Appendable(SB).append", x -> { Appendable a = new StringBuilder("<"); a.append(x); a.append(x, 1, 3); return a; });
        ops.put("StringWriter.append", x -> { StringWriter w = new StringWriter(); w.append(x).append(x, 1, 3); return w; });
        ops.put("Writer(PrintWriter).append", x -> { StringWriter s = new StringWriter(); PrintWriter p = new PrintWriter(s); p.append(x).append(x, 1, 3); p.print(x); p.flush(); return s; });
        ops.put("PrintStream.append", x -> { ByteArrayOutputStream o = new ByteArrayOutputStream(); PrintStream p = new PrintStream(o, true, "UTF-8"); p.append(x).append(x, 1, 3); p.print(x); p.flush(); return o.toString("UTF-8"); });
        ops.put("StringJoiner", x -> new StringJoiner(x, "[", "]").add("a").add(x).add("b"));
        ops.put("Collectors.joining()", x -> Stream.of(x, x).collect(Collectors.joining()));
        ops.put("Collectors.joining(CS)", x -> Stream.<CharSequence>of(x, "q").collect(Collectors.joining(x)));
        ops.put("CharBuffer.wrap(CS)", x -> java.nio.CharBuffer.wrap(x).toString() + "," + java.nio.CharBuffer.wrap(x, 1, 3).toString());
        ops.put("CharBuffer slice/get/chars", x -> { java.nio.CharBuffer b = java.nio.CharBuffer.wrap(x, 1, 5); b.get(); java.nio.CharBuffer s = b.slice(); return s.toString() + "," + s.get(1) + "," + s.chars().sum() + "," + s.length() + "," + b.subSequence(0, 2); });
        ops.put("Matcher.results/toMatchResult", x -> { Matcher m = Pattern.compile("d").matcher(x); String r = m.results().map(MatchResult::group).collect(Collectors.joining("|")); m.reset(); return r + (m.find() ? ":" + m.toMatchResult().group() + ":" + m.toMatchResult().start() : ":none"); });
        ops.put("String.contentEquals SB", x -> "xodd9z".contentEquals(new StringBuilder(x)));
        ops.put("sb.compareTo", x -> new StringBuilder(x).compareTo(new StringBuilder("xodd9z")));
        ops.put("sb.append(CS) twice", x -> { StringBuilder b = new StringBuilder(); for (int i = 0; i < 3; i++) b.append(x).append(','); return b; });
        ops.put("sb.append(null CS)", x -> new StringBuilder().append((CharSequence) null).append((CharSequence) null, 1, 3).insert(0, (CharSequence) null));
        StringBuilder out = new StringBuilder();
        int n = 0;
        for (Map.Entry<String, Op> e : ops.entrySet()) {
            for (Object[] in : inputs()) {
                CharSequence x = (CharSequence) in[1];
                String r;
                try { r = clean(e.getValue().f(x), x); } catch (Throwable t) { r = "EXC " + t.getClass().getName(); }
                out.append(e.getKey()).append(" | ").append(in[0]).append(" | ").append(r).append('\n');
                n++;
            }
        }
        out.append("lines ").append(n).append('\n');
        return out.toString();
    }

    public static void startBg() { OUT = null; new Thread(new S27Probe(), "s27-bg").start(); }
    public void run() { try { OUT = probe(); } catch (Throwable t) { OUT = "EXC " + t; } }
    public static void main(String[] a) { System.out.print(probe()); }
}
