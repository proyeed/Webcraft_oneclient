import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** C9 static check: for every ported C2ME mixin class, does each @Accessor / @Invoker / @Shadow / @Overwrite and each
 *  field or method the mixin body reads on itself resolve EXACTLY (name + descriptor, superclass chain for body refs)
 *  in Webcraft beta.90's port class and in Mojang's 26.3 class? usage: StrictCheck <engine-classes> <classes-dir> */
public class StrictCheck {
    static Path eng;
    static ClassNode load(String t, boolean port) throws Exception {
        Path p = port ? eng.resolve("port/" + t + ".class") : eng.resolve(t + ".class");
        if (!Files.exists(p)) return null;
        ClassNode n = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(n, 0); return n;
    }
    static ClassNode any(String t, boolean port) throws Exception { ClassNode n = port ? load(t, true) : null; return n != null ? n : load(t, false); }
    static FieldNode field(ClassNode c, String n, String d, boolean port, boolean inherit) throws Exception {
        for (ClassNode k = c; k != null; k = inherit && k.superName != null ? any(k.superName, port) : null) {
            for (FieldNode f : k.fields) if (f.name.equals(n) && (d == null || f.desc.equals(d))) return f;
            if (!inherit) break;
        }
        return null;
    }
    static MethodNode method(ClassNode c, String n, String d) { for (MethodNode m : c.methods) if (m.name.equals(n) && m.desc.equals(d)) return m; return null; }
    static Object val(AnnotationNode a, String k) { if (a.values != null) for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(k)) return a.values.get(i + 1); return null; }
    static List<AnnotationNode> anns(List<AnnotationNode> a, List<AnnotationNode> b) { List<AnnotationNode> r = new ArrayList<>(); if (a != null) r.addAll(a); if (b != null) r.addAll(b); return r; }
    static String cap(String s) { return s.isEmpty() ? s : Character.toLowerCase(s.charAt(0)) + s.substring(1); }

    public static void main(String[] a) throws Exception {
        eng = Paths.get(a[0]); int bad = 0;
        List<Path> files = new ArrayList<>(); try (var s = Files.walk(Paths.get(a[1]))) { s.filter(p -> p.toString().endsWith(".class")).forEach(files::add); }
        Collections.sort(files);
        for (Path f : files) {
            ClassNode mx = new ClassNode(); new ClassReader(Files.readAllBytes(f)).accept(mx, 0);
            String target = null;
            for (AnnotationNode an : anns(mx.visibleAnnotations, mx.invisibleAnnotations)) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;"))
                target = ((Type) ((List<?>) val(an, "value")).get(0)).getInternalName();
            if (target == null) { System.out.println("--   " + mx.name + ": not a mixin (plain C2ME class), compile-checked only"); continue; }
            for (boolean port : new boolean[]{true, false}) {
                ClassNode t = load(target, port);
                if (t == null) { if (port) System.out.println("-- " + mx.name + " -> " + target + " [port]: no port class"); continue; }
                List<String> ok = new ArrayList<>(), fail = new ArrayList<>();
                for (FieldNode fd : mx.fields) for (AnnotationNode an : anns(fd.visibleAnnotations, fd.invisibleAnnotations)) if (an.desc.endsWith("/Shadow;")) {
                    (field(t, fd.name, fd.desc, port, false) != null ? ok : fail).add("shadow " + fd.name + ":" + fd.desc);
                }
                for (MethodNode m : mx.methods) {
                    for (AnnotationNode an : anns(m.visibleAnnotations, m.invisibleAnnotations)) {
                        String s = an.desc.substring(an.desc.lastIndexOf('/') + 1, an.desc.length() - 1);
                        Object v = val(an, "value");
                        if (s.equals("Accessor")) {
                            String n = v instanceof String x && !x.isEmpty() ? x : cap(m.name.replaceFirst("^(get|set|is)", ""));
                            Type r = Type.getReturnType(m.desc); boolean getter = r.getSort() != Type.VOID;
                            String d = getter ? r.getDescriptor() : Type.getArgumentTypes(m.desc)[0].getDescriptor();
                            (field(t, n, d, port, false) != null ? ok : fail).add("accessor " + n + ":" + d);
                        } else if (s.equals("Invoker")) {
                            String n = v instanceof String x && !x.isEmpty() ? x : cap(m.name.replaceFirst("^(call|invoke)", ""));
                            (method(t, n, m.desc) != null ? ok : fail).add("invoker " + n + m.desc);
                        } else if (s.equals("Inject")) {
                            for (Object so : (List<?>) val(an, "method")) {
                                String sel = (String) so; int p = sel.indexOf('('); String n = p < 0 ? sel : sel.substring(0, p), d = p < 0 ? null : sel.substring(p);
                                int hits = 0; for (MethodNode tm : t.methods) if (tm.name.equals(n) && (d == null || tm.desc.equals(d))) {
                                    Type[] ta = Type.getArgumentTypes(tm.desc), ha = Type.getArgumentTypes(m.desc);
                                    boolean argsOk = ha.length >= ta.length + 1; for (int k = 0; argsOk && k < ta.length; k++) argsOk = ta[k].equals(ha[k]);
                                    if (argsOk && ha[ta.length].getInternalName().startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo")) hits++;
                                }
                                (hits > 0 ? ok : fail).add("inject " + m.name + " -> " + sel + " (" + hits + " target(s) with matching handler args)");
                            }
                        } else if (s.equals("Overwrite")) {
                            (method(t, m.name, m.desc) != null ? ok : fail).add("overwrite " + m.name + m.desc);
                        }
                    }
                    if (m.instructions != null) for (AbstractInsnNode i : m.instructions) {
                        if (i instanceof FieldInsnNode fi && fi.owner.equals(mx.name)) {
                            boolean shadowHere = false; for (FieldNode fd : mx.fields) if (fd.name.equals(fi.name)) shadowHere = true;
                            if (!shadowHere) (field(t, fi.name, fi.desc, port, true) != null ? ok : fail).add("body field " + fi.name + ":" + fi.desc + " (inherited)");
                        }
                        if (i instanceof MethodInsnNode mi && !mi.owner.equals(mx.name) && mi.owner.startsWith("net/minecraft/")) {
                            ClassNode o = any(mi.owner, port); boolean found = false;
                            for (ClassNode k = o; k != null && !found; k = k.superName != null ? any(k.superName, port) : null) {
                                if (method(k, mi.name, mi.desc) != null) found = true;
                                if (!found && k.interfaces != null) for (String itf : k.interfaces) { ClassNode ic = any(itf, port); if (ic != null && method(ic, mi.name, mi.desc) != null) found = true; }
                            }
                            (found ? ok : fail).add("call " + mi.owner + "." + mi.name + mi.desc);
                        }
                    }
                }
                bad += fail.size();
                System.out.println((fail.isEmpty() ? "OK   " : "FAIL ") + mx.name + " -> " + target + (port ? " [port]" : " [mojang]") + " : " + ok.size() + " resolved" + (fail.isEmpty() ? "" : "; missing " + fail));
                for (String s : ok) System.out.println("       " + s);
            }
        }
        System.out.println("missing total " + bad); System.exit(bad == 0 ? 0 : 1);
    }
}