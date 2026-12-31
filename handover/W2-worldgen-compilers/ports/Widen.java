import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Compile-time helper for task W: apply the mods' own access wideners / class tweakers (zfastnoise.ct, zmatcomp.ct,
 * zfastsurface.ct; Webcraft's translator applies the same files at load time) to copies of Webcraft's 26.3 classes,
 * so javac accepts the mods' accesses. Output classes are used on the javac classpath only, never shipped.
 * Usage: Widen <engine-classes dir> <out dir> <ct file>...
 */
public class Widen implements Opcodes {
    public static void main(String[] a) throws Exception {
        Path eng = Path.of(a[0]), out = Path.of(a[1]);
        Map<String, List<String[]>> byClass = new TreeMap<>();
        for (int i = 2; i < a.length; i++)
            for (String line : Files.readAllLines(Path.of(a[i]))) {
                String[] f = line.split("\\s+");
                if (f.length < 3 || !(f[0].endsWith("accessible") || f[0].endsWith("mutable") || f[0].endsWith("extendable"))) continue;
                byClass.computeIfAbsent(f[2], k -> new ArrayList<>()).add(f);
            }
        int n = 0;
        for (var e : byClass.entrySet()) {
            Path src = eng.resolve("port").resolve(e.getKey() + ".class");
            if (!Files.exists(src)) src = eng.resolve(e.getKey() + ".class");
            if (!Files.exists(src)) { System.out.println("missing class " + e.getKey()); continue; }
            ClassNode cn = new ClassNode();
            new ClassReader(Files.readAllBytes(src)).accept(cn, 0);
            for (String[] f : e.getValue()) {
                switch (f[1]) {
                    case "class" -> { cn.access = pub(cn.access) & ~ACC_FINAL;
                        for (InnerClassNode ic : cn.innerClasses) if (ic.name.equals(cn.name)) ic.access = pub(ic.access) & ~ACC_FINAL; }
                    case "field" -> { boolean hit = false; for (FieldNode fn : cn.fields) if (fn.name.equals(f[3])) { fn.access = pub(fn.access) & (f[0].endsWith("mutable") ? ~ACC_FINAL : ~0); hit = true; }
                        if (!hit) System.out.println("missing field " + e.getKey() + "." + f[3]); }
                    case "method" -> { boolean hit = false; for (MethodNode m : cn.methods) if (m.name.equals(f[3])) { m.access = pub(m.access); hit = true; }
                        if (!hit) System.out.println("missing method " + e.getKey() + "." + f[3]); }
                }
            }
            cn.access = pub(cn.access);
            // W2: javac reads a nested class's access from the OUTER class's InnerClasses entry too
            // (PalettedContainer's entry for PalettedContainer$Data), so widen that entry as well.
            for (InnerClassNode ic : cn.innerClasses)
                if (!ic.name.equals(cn.name) && byClass.getOrDefault(ic.name, List.of()).stream().anyMatch(f -> f[1].equals("class")))
                    ic.access = pub(ic.access) & ~ACC_FINAL;
            ClassWriter cw = new ClassWriter(0); cn.accept(cw);
            Path o = out.resolve(e.getKey() + ".class"); Files.createDirectories(o.getParent()); Files.write(o, cw.toByteArray()); n++;
        }
        System.out.println("widened " + n + " classes");
    }
    static int pub(int acc) { return (acc & ~(ACC_PRIVATE | ACC_PROTECTED)) | ACC_PUBLIC; }
}
