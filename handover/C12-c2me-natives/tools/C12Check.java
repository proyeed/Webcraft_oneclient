import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** C12 static check of the ported natives-math mixins against one Webcraft engine-classes tree (port classes first,
 *  then Mojang's): for each mixin target (value or targets), every @Shadow field (exact name + descriptor), @Overwrite
 *  method (exact), @Inject / @WrapOperation method selector (name, plus handler arguments vs target arguments for
 *  @Inject), each @WrapOperation INVOKE target (counted inside each selected method: the target count), @Accessor
 *  fields, and every net/minecraft field / method the mixin bodies use (resolved through the superclass chain).
 *  usage: C12Check <engine-classes> <mixin.class>... */
public class C12Check {
    static Path eng;
    static ClassNode load(String t) throws Exception {
        for (String pre : new String[]{"port/", ""}) {
            Path p = eng.resolve(pre + t + ".class");
            if (Files.exists(p)) { ClassNode n = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(n, 0); n.sourceDebug = pre.isEmpty() ? "mojang" : "port"; return n; }
        }
        return null;
    }
    static Object val(AnnotationNode a, String k) { if (a.values != null) for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(k)) return a.values.get(i + 1); return null; }
    static List<AnnotationNode> anns(List<AnnotationNode> a, List<AnnotationNode> b) { List<AnnotationNode> r = new ArrayList<>(); if (a != null) r.addAll(a); if (b != null) r.addAll(b); return r; }
    static boolean hasField(String owner, String n, String d) throws Exception {
        for (ClassNode k = load(owner); k != null; k = k.superName != null ? load(k.superName) : null)
            for (FieldNode f : k.fields) if (f.name.equals(n) && f.desc.equals(d)) return true;
        return false;
    }
    static boolean hasMethod(String owner, String n, String d) throws Exception {
        Deque<String> q = new ArrayDeque<>(List.of(owner));
        while (!q.isEmpty()) {
            ClassNode k = load(q.poll()); if (k == null) continue;
            for (MethodNode m : k.methods) if (m.name.equals(n) && m.desc.equals(d)) return true;
            if (k.superName != null) q.add(k.superName); q.addAll(k.interfaces);
        }
        return false;
    }
    static List<MethodNode> select(ClassNode t, String sel) {
        int p = sel.indexOf('('); String n = p < 0 ? sel : sel.substring(0, p), d = p < 0 ? null : sel.substring(p);
        List<MethodNode> r = new ArrayList<>();
        for (MethodNode m : t.methods) if (m.name.equals(n) && (d == null || m.desc.equals(d))) r.add(m);
        return r;
    }

    public static void main(String[] a) throws Exception {
        eng = Paths.get(a[0]); int bad = 0;
        for (int fi = 1; fi < a.length; fi++) {
            ClassNode mx = new ClassNode(); new ClassReader(Files.readAllBytes(Paths.get(a[fi]))).accept(mx, 0);
            List<String> targets = new ArrayList<>();
            for (AnnotationNode an : anns(mx.visibleAnnotations, mx.invisibleAnnotations)) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;")) {
                Object v = val(an, "value"); if (v != null) for (Object o : (List<?>) v) targets.add(((Type) o).getInternalName());
                Object ts = val(an, "targets"); if (ts != null) for (Object o : (List<?>) ts) targets.add(((String) o).replace('.', '/'));
            }
            if (targets.isEmpty()) { System.out.println("--   " + mx.name + ": not a mixin, compile-checked only"); continue; }
            for (String target : targets) {
                ClassNode t = load(target);
                if (t == null) { System.out.println("MISS " + mx.name + " -> " + target + ": target class absent"); bad++; continue; }
                List<String> ok = new ArrayList<>(), fail = new ArrayList<>();
                for (FieldNode fd : mx.fields) for (AnnotationNode an : anns(fd.visibleAnnotations, fd.invisibleAnnotations)) if (an.desc.endsWith("/Shadow;")) {
                    boolean found = false; for (FieldNode f : t.fields) if (f.name.equals(fd.name) && f.desc.equals(fd.desc)) found = true;
                    (found ? ok : fail).add("shadow " + fd.name + ":" + fd.desc);
                }
                for (MethodNode m : mx.methods) for (AnnotationNode an : anns(m.visibleAnnotations, m.invisibleAnnotations)) {
                    String s = an.desc.substring(an.desc.lastIndexOf('/') + 1, an.desc.length() - 1);
                    if (s.equals("Overwrite")) {
                        boolean found = false; for (MethodNode tm : t.methods) if (tm.name.equals(m.name) && tm.desc.equals(m.desc)) found = true;
                        (found ? ok : fail).add("overwrite " + m.name + m.desc);
                    } else if (s.equals("Accessor")) {
                        String n = (String) val(an, "value"); Type r = Type.getReturnType(m.desc);
                        boolean found = false; for (FieldNode f : t.fields) if (f.name.equals(n) && f.desc.equals(r.getDescriptor())) found = true;
                        (found ? ok : fail).add("accessor " + n + ":" + r.getDescriptor());
                    } else if (s.equals("Inject") || s.equals("WrapOperation")) {
                        for (Object so : (List<?>) val(an, "method")) {
                            List<MethodNode> sel = select(t, (String) so);
                            if (sel.isEmpty()) { fail.add(s + " method " + so); continue; }
                            for (MethodNode tm : sel) {
                                if (s.equals("Inject")) {
                                    Type[] ta = Type.getArgumentTypes(tm.desc), ha = Type.getArgumentTypes(m.desc);
                                    boolean args = ha.length == 1 || (ha.length == ta.length + 1 && Arrays.equals(Arrays.copyOf(ha, ta.length), ta));
                                    (args ? ok : fail).add("inject " + tm.name + tm.desc + (args ? "" : " handler args " + m.desc));
                                } else {
                                    List<?> at = (List<?>) val(an, "at"); AnnotationNode atn = (AnnotationNode) at.get(0);
                                    String tg = (String) val(atn, "target");
                                    int sc = tg.indexOf(';'), par = tg.indexOf('(');
                                    String owner = tg.substring(1, sc), name = tg.substring(sc + 1, par), desc = tg.substring(par);
                                    int count = 0;
                                    for (AbstractInsnNode n = tm.instructions.getFirst(); n != null; n = n.getNext())
                                        if (n instanceof MethodInsnNode mi && mi.owner.equals(owner) && mi.name.equals(name) && mi.desc.equals(desc)) count++;
                                    (count >= 1 ? ok : fail).add("wrap " + tm.name + " -> " + name + " x" + count);
                                }
                            }
                        }
                    }
                }
                // body references to Minecraft members
                Set<String> refs = new TreeSet<>();
                for (MethodNode m : mx.methods) if (!m.name.equals("<init>")) for (AbstractInsnNode n = m.instructions.getFirst(); n != null; n = n.getNext()) { // the mixin's own constructor is discarded by Mixin
                    if (n instanceof FieldInsnNode f && f.owner.equals(mx.name) && mx.fields.stream().noneMatch(x -> x.name.equals(f.name))) refs.add("F " + target + "." + f.name + ":" + f.desc);
                    if (n instanceof FieldInsnNode f && f.owner.startsWith("net/minecraft/")) refs.add("F " + f.owner + "." + f.name + ":" + f.desc);
                    if (n instanceof MethodInsnNode mi && mi.owner.startsWith("net/minecraft/")) refs.add("M " + mi.owner + "." + mi.name + mi.desc);
                }
                for (String r : refs) {
                    String k = r.substring(2); int dot = k.indexOf('.'); String owner = k.substring(0, dot), rest = k.substring(dot + 1);
                    boolean found;
                    if (r.startsWith("F ")) { int c = rest.indexOf(':'); found = hasField(owner, rest.substring(0, c), rest.substring(c + 1)); }
                    else { int p = rest.indexOf('('); found = hasMethod(owner, rest.substring(0, p), rest.substring(p)); }
                    (found ? ok : fail).add("body " + k);
                }
                System.out.println((fail.isEmpty() ? "OK   " : "MISS ") + mx.name + " -> " + target + " [" + t.sourceDebug + "] " + ok.size() + " resolve");
                for (String s : ok) System.out.println("      ok   " + s);
                for (String s : fail) System.out.println("      MISS " + s);
                bad += fail.size();
            }
        }
        System.out.println("missing total " + bad);
    }
}
