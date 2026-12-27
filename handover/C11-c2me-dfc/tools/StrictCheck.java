import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** C11 static check (extends C9's StrictCheck): for every ported C2ME mixin class (class-literal or string targets),
 *  does each @Accessor / @Invoker / @Shadow (field and method) / @Overwrite / @Inject / @WrapOperation (handler args vs
 *  target args, INVOKE target present in the target method) and each field or MC method the bodies use resolve EXACTLY
 *  (name + descriptor) in Webcraft's port class and in Mojang's 26.3 class? Plain C2ME classes: every MC member they
 *  call or read must exist. usage: StrictCheck <engine-classes> <classes-dir> */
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
    static boolean methodAny(String owner, String n, String d, boolean port) throws Exception {
        Deque<String> q = new ArrayDeque<>(List.of(owner)); Set<String> seen = new HashSet<>();
        while (!q.isEmpty()) {
            String o = q.pop(); if (!seen.add(o)) continue; ClassNode k = any(o, port); if (k == null) continue;
            if (method(k, n, d) != null) return true;
            if (k.superName != null) q.add(k.superName); if (k.interfaces != null) q.addAll(k.interfaces);
        }
        return false;
    }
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
            for (AnnotationNode an : anns(mx.visibleAnnotations, mx.invisibleAnnotations)) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;")) {
                Object v = val(an, "value"), t = val(an, "targets");
                if (v instanceof List<?> l && !l.isEmpty()) target = ((Type) l.get(0)).getInternalName();
                else if (t instanceof List<?> l && !l.isEmpty()) target = ((String) l.get(0)).replace('.', '/');
            }
            for (boolean port : new boolean[]{true, false}) {
                ClassNode t = target == null ? null : load(target, port);
                if (target != null && t == null) { if (port) System.out.println("--   " + mx.name + " -> " + target + " [port]: no port class"); else { bad++; System.out.println("FAIL " + mx.name + " -> " + target + " [mojang]: target class missing"); } continue; }
                List<String> ok = new ArrayList<>(), fail = new ArrayList<>();
                if (t != null) for (FieldNode fd : mx.fields) for (AnnotationNode an : anns(fd.visibleAnnotations, fd.invisibleAnnotations)) if (an.desc.endsWith("/Shadow;")) {
                    (field(t, fd.name, fd.desc, port, false) != null ? ok : fail).add("shadow " + fd.name + ":" + fd.desc);
                }
                for (MethodNode m : mx.methods) {
                    if (t != null) for (AnnotationNode an : anns(m.visibleAnnotations, m.invisibleAnnotations)) {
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
                        } else if (s.equals("Shadow")) {
                            (methodAny(t.name, m.name, m.desc, port) ? ok : fail).add("shadow method " + m.name + m.desc);
                        } else if (s.equals("Overwrite")) {
                            (method(t, m.name, m.desc) != null ? ok : fail).add("overwrite " + m.name + m.desc);
                        } else if (s.equals("Inject") || s.equals("WrapOperation")) {
                            String atTarget = null, atValue = null;
                            for (Object ao : (List<?>) val(an, "at")) { AnnotationNode at = (AnnotationNode) ao; atValue = (String) val(at, "value"); atTarget = (String) val(at, "target"); }
                            for (Object so : (List<?>) val(an, "method")) {
                                String sel = (String) so; int p = sel.indexOf('('); String n = p < 0 ? sel : sel.substring(0, p), d = p < 0 ? null : sel.substring(p);
                                int hits = 0;
                                for (MethodNode tm : t.methods) if (tm.name.equals(n) && (d == null || tm.desc.equals(d))) {
                                    Type[] ha = Type.getArgumentTypes(m.desc);
                                    boolean argsOk;
                                    if (s.equals("Inject")) {
                                        Type[] ta = Type.getArgumentTypes(tm.desc);
                                        argsOk = ha.length >= ta.length + 1; for (int k = 0; argsOk && k < ta.length; k++) argsOk = ta[k].equals(ha[k]);
                                        argsOk = argsOk && ha[ta.length].getInternalName().startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo");
                                        Type rt = Type.getReturnType(tm.desc);
                                        if (argsOk && rt.getSort() != Type.VOID) argsOk = ha[ta.length].getInternalName().endsWith("CallbackInfoReturnable");
                                    } else argsOk = true;
                                    boolean siteOk = true;
                                    if ("INVOKE".equals(atValue)) {
                                        int sites = 0;
                                        for (AbstractInsnNode i : tm.instructions) if (i instanceof MethodInsnNode mi && ("L" + mi.owner + ";" + mi.name + mi.desc).equals(atTarget)) sites++;
                                        siteOk = sites > 0;
                                        if (siteOk && s.equals("WrapOperation")) {
                                            String sd = atTarget.substring(atTarget.indexOf('('));
                                            String owner = atTarget.substring(0, atTarget.indexOf(';') + 1);
                                            List<Type> want = new ArrayList<>(); want.add(Type.getType(owner)); want.addAll(Arrays.asList(Type.getArgumentTypes(sd)));
                                            argsOk = ha.length >= want.size() + 1; for (int k = 0; argsOk && k < want.size(); k++) argsOk = want.get(k).equals(ha[k]);
                                            argsOk = argsOk && ha[want.size()].getInternalName().equals("com/llamalad7/mixinextras/injector/wrapoperation/Operation")
                                                && Type.getReturnType(m.desc).equals(Type.getReturnType(sd));
                                            ok.add("     site " + atTarget + " x" + sites);
                                        }
                                    }
                                    if (argsOk && siteOk) hits++;
                                }
                                (hits > 0 ? ok : fail).add(s.toLowerCase() + " " + m.name + " -> " + sel + " @" + atValue + (atTarget != null ? " " + atTarget : "") + " (" + hits + " target(s), handler args match)");
                            }
                        }
                    }
                    if (m.instructions != null) for (AbstractInsnNode i : m.instructions) {
                        if (t != null && i instanceof FieldInsnNode fi && fi.owner.equals(mx.name)) {
                            boolean shadowHere = false; for (FieldNode fd : mx.fields) if (fd.name.equals(fi.name)) shadowHere = true;
                            if (!shadowHere) (field(t, fi.name, fi.desc, port, true) != null ? ok : fail).add("body field " + fi.name + ":" + fi.desc + " (inherited)");
                        }
                        if (i instanceof FieldInsnNode fi && fi.owner.startsWith("net/minecraft/")) {
                            String o = fi.owner.equals(mx.name) ? target : fi.owner;
                            ClassNode oc = any(o, port);
                            (oc != null && field(oc, fi.name, fi.desc, port, true) != null ? ok : fail).add("field " + o + "." + fi.name + ":" + fi.desc);
                        }
                        if (i instanceof MethodInsnNode mi && !mi.owner.equals(mx.name) && mi.owner.startsWith("net/minecraft/")) {
                            (methodAny(mi.owner, mi.name, mi.desc, port) ? ok : fail).add("call " + mi.owner + "." + mi.name + mi.desc);
                        }
                        if (i instanceof TypeInsnNode ti && ti.desc.startsWith("net/minecraft/")) {
                            (any(ti.desc, port) != null ? ok : fail).add("type " + ti.desc);
                        }
                    }
                }
                bad += fail.size();
                System.out.println((fail.isEmpty() ? "OK   " : "FAIL ") + mx.name + " -> " + (target == null ? "(plain class)" : target) + (port ? " [port]" : " [mojang]") + " : " + ok.size() + " resolved" + (fail.isEmpty() ? "" : "; missing " + fail));
                for (String s : new TreeSet<>(ok)) System.out.println("       " + s);
            }
        }
        System.out.println("missing total " + bad); System.exit(bad == 0 ? 0 : 1);
    }
}
