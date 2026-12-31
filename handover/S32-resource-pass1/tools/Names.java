// S32: name wasm functions of the linked (unoptimized) module through its .teadbg line table.
// usage: java -cp <teavm-core.jar>;<hppc.jar> Names.java LINKED.wasm IDX_FILE OUT_FILE
// IDX_FILE: one IN function index (import-inclusive) per line. OUT: "idx<TAB>class.method" (first offset in the body that resolves).
import java.nio.file.*;
import java.util.*;
import org.teavm.backend.wasm.debug.ExternalDebugFile;
import org.teavm.backend.wasm.debug.info.LineInfo;
import org.teavm.backend.wasm.debug.parser.LinesDeobfuscationParser;

public final class Names {
    static byte[] B; static int p;
    static long leb() { long r = 0; int s = 0; for (;;) { int b = B[p++] & 0xff; r |= (long) (b & 0x7f) << s; s += 7; if (b < 0x80) return r; } }
    public static void main(String[] a) throws Exception {
        Path link = Path.of(a[0]); B = Files.readAllBytes(link);
        var parser = new LinesDeobfuscationParser();
        var data = Files.readAllBytes(Path.of(a[0] + ".teadbg"));
        ExternalDebugFile.read(data, section -> !parser.canHandleSection(section) ? null :
            (bytes, s, e) -> parser.applySection(section, Arrays.copyOfRange(bytes, s, e)));
        LineInfo li = parser.getLineInfo();
        // sections
        p = 8; int nimp = 0; int code = -1;
        while (p < B.length) {
            int id = B[p++] & 0xff; long sz = leb(); int q = p; // p is read after leb() here

            if (id == 2) {
                long cnt = leb();
                for (long i = 0; i < cnt; i++) {
                    { int n1 = (int) leb(); p += n1; int n2 = (int) leb(); p += n2; } int k = B[p++] & 0xff;
                    if (k == 0) { leb(); nimp++; }
                    else if (k == 3) { p += 2; }
                    else if (k == 4) { p++; leb(); }
                    else { if (k == 1) p++; long fl = leb(); leb(); if ((fl & 1) != 0) leb(); }
                }
            }
            if (id == 10) code = q;
            p = q + (int) sz;
        }
        p = code; long cnt = leb(); int[] st = new int[(int) cnt]; int[] en = new int[(int) cnt];
        for (int i = 0; i < cnt; i++) { long sz = leb(); st[i] = p; en[i] = p + (int) sz; p = en[i]; }
        System.out.println("imports " + nimp + " defined " + cnt);
        var out = new StringBuilder();
        for (String line : Files.readAllLines(Path.of(a[1]))) {
            if (line.isBlank()) continue;
            int idx = Integer.parseInt(line.trim()); int d = idx - nimp; String nm = "?";
            if (d >= 0 && d < cnt) {
                Map<String, Integer> seen = new LinkedHashMap<>();
                for (int off = st[d]; off < en[d]; off++) {
                    var locs = li.deobfuscateSingle(off);
                    if (locs != null && locs.length > 0) {
                        var l = locs[locs.length - 1]; // outermost (the function itself)
                        String k = l.method.cls().fullName() + "." + l.method.name();
                        seen.merge(k, 1, Integer::sum);
                        if (seen.size() >= 1 && off - st[d] > 64) break;
                    }
                }
                if (!seen.isEmpty()) nm = String.join(" | ", seen.keySet());
            }
            out.append(idx).append('\t').append(nm).append('\n');
        }
        Files.writeString(Path.of(a[2]), out);
    }
}
