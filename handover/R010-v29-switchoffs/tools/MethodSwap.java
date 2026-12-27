import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** MethodSwap BASE.class DONOR.class OUT.class name desc [name desc ...]
 *  Writes BASE with each named method's body replaced by DONOR's method of the same name and descriptor. */
public class MethodSwap {
    public static void main(String[] a) throws Exception {
        ClassNode base = read(a[0]), donor = read(a[1]);
        for (int i = 3; i + 1 < a.length; i += 2) {
            String n = a[i], d = a[i + 1];
            MethodNode dm = find(donor, n, d), bm = find(base, n, d);
            if (dm == null || bm == null) throw new IllegalStateException("missing " + n + d);
            base.methods.set(base.methods.indexOf(bm), dm);
        }
        ClassWriter w = new ClassWriter(0);
        base.accept(w);
        Files.write(Paths.get(a[2]), w.toByteArray());
    }
    static ClassNode read(String p) throws Exception {
        ClassNode c = new ClassNode(); new ClassReader(Files.readAllBytes(Paths.get(p))).accept(c, 0); return c;
    }
    static MethodNode find(ClassNode c, String n, String d) {
        for (MethodNode m : c.methods) if (m.name.equals(n) && m.desc.equals(d)) return m;
        return null;
    }
}
