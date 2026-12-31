import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.*;

/** MIX2: the two checks PruneCheck/FitCheck do not make.
 *  (1) every @Local(argsOnly=true) handler parameter has a same-typed argument in each selected target method
 *      (the failure behind SkipFirstMainClear's boolean advanceGameTime and LegacyDevice's Set<String> extensions);
 *  (2) ASM CheckClassAdapter data-flow verification of every method of the class (SimpleVerifier over the classpath).
 *  usage: LocalCheck <engine-classes> <classpath-for-verify> <class>... */
public class LocalCheck {
    static Path eng;
    static List<MethodNode> targets(String owner) throws Exception {
        List<MethodNode> r = new ArrayList<>();
        for (Path p : new Path[]{eng.resolve("port/" + owner + ".class"), eng.resolve(owner + ".class")}) if (Files.exists(p)) {
            ClassNode c = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(c, ClassReader.SKIP_CODE); r.addAll(c.methods); }
        return r;
    }
    static Object val(AnnotationNode a, String k) { if (a.values != null) for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(k)) return a.values.get(i + 1); return null; }
    public static void main(String[] a) throws Exception {
        eng = Paths.get(a[0]);
        List<URL> urls = new ArrayList<>(); for (String s : a[1].split(";")) urls.add(Paths.get(s).toUri().toURL());
        ClassLoader cl = new URLClassLoader(urls.toArray(new URL[0]), null);
        for (int i = 2; i < a.length; i++) {
            byte[] bytes = Files.readAllBytes(Paths.get(a[i]));
            ClassNode c = new ClassNode(); new ClassReader(bytes).accept(c, 0);
            List<String> tgt = new ArrayList<>();
            List<AnnotationNode> ca = new ArrayList<>(); if (c.visibleAnnotations != null) ca.addAll(c.visibleAnnotations); if (c.invisibleAnnotations != null) ca.addAll(c.invisibleAnnotations);
            for (AnnotationNode an : ca) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;")) { Object v = val(an, "value"); if (v instanceof List<?> l) for (Object o : l) tgt.add(((Type) o).getInternalName()); }
            System.out.println("== " + c.name.substring(c.name.lastIndexOf('/') + 1) + " -> " + tgt);
            List<MethodNode> tms = new ArrayList<>(); for (String t : tgt) tms.addAll(targets(t));
            int locals = 0;
            for (MethodNode m : c.methods) {
                List<String> sel = new ArrayList<>();
                if (m.visibleAnnotations != null) for (AnnotationNode an : m.visibleAnnotations) { Object v = val(an, "method"); if (v instanceof List<?> l) for (Object o : l) sel.add((String) o); }
                List<AnnotationNode>[] pa = m.invisibleParameterAnnotations; if (pa == null || sel.isEmpty()) continue;
                Type[] args = Type.getArgumentTypes(m.desc);
                for (int p = 0; p < pa.length; p++) if (pa[p] != null) for (AnnotationNode an : pa[p]) if (an.desc.endsWith("sugar/Local;") && Boolean.TRUE.equals(val(an, "argsOnly"))) {
                    locals++;
                    for (String s : sel) { int q = s.indexOf('('); String nm = q < 0 ? s : s.substring(0, q), ds = q < 0 ? null : s.substring(q);
                        for (MethodNode t : tms) if (t.name.equals(nm) && (ds == null || ds.equals(t.desc))) {
                            boolean ok = Arrays.asList(Type.getArgumentTypes(t.desc)).contains(args[p]);
                            System.out.println("  " + (ok ? "OK     " : "MISSING") + " @Local(argsOnly) " + args[p].getDescriptor() + " of " + m.name + " in target " + t.name + t.desc);
                        } }
                }
            }
            if (locals == 0) System.out.println("  (no @Local(argsOnly) parameters)");
            StringWriter sw = new StringWriter();
            CheckClassAdapter.verify(new ClassReader(bytes), cl, false, new PrintWriter(sw));
            String v = sw.toString().trim();
            System.out.println("  verify: " + (v.isEmpty() ? "ok (CheckClassAdapter, all " + c.methods.size() + " methods)" : "\n" + v));
        }
    }
}
