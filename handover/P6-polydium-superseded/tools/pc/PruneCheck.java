import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** sa-vk2: the checks of Webcraft's pruneCompatMixinBytes (b90-translator.js) on a mixin class, against the merged
 *  port\ + plain 26.3 target (inspectTargetClass), plus @Shadow presence. usage: PruneCheck <engine-classes> <class>... */
public class PruneCheck {
    static Path eng;
    static final Set<String> INJ = Set.of("Inject", "Redirect", "ModifyArg", "ModifyArgs", "ModifyVariable", "ModifyConstant",
            "WrapOperation", "WrapWithCondition", "ModifyExpressionValue", "ModifyReturnValue", "WrapMethod");
    static ClassNode read(Path p) throws Exception { ClassNode n = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(n, 0); return n; }
    static List<ClassNode> target(String t) throws Exception {
        List<ClassNode> r = new ArrayList<>(); Path p = eng.resolve("port/" + t + ".class"), o = eng.resolve(t + ".class");
        if (Files.exists(p)) r.add(read(p)); if (Files.exists(o)) r.add(read(o)); return r;
    }
    static Object val(AnnotationNode a, String k) { if (a.values != null) for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(k)) return a.values.get(i + 1); return null; }
    @SuppressWarnings("unchecked") static List<Object> list(AnnotationNode a, String k) { Object v = val(a, k); return v == null ? List.of() : v instanceof List ? (List<Object>) v : List.of(v); }
    static List<AnnotationNode> anns(List<AnnotationNode> a, List<AnnotationNode> b) { List<AnnotationNode> r = new ArrayList<>(); if (a != null) r.addAll(a); if (b != null) r.addAll(b); return r; }
    public static void main(String[] args) throws Exception {
        eng = Paths.get(args[0]);
        for (int ai = 1; ai < args.length; ai++) {
            ClassNode mx = read(Paths.get(args[ai]));
            List<String> tn = new ArrayList<>();
            for (AnnotationNode an : anns(mx.visibleAnnotations, mx.invisibleAnnotations)) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;"))
                { for (Object o : list(an, "value")) tn.add(((Type) o).getInternalName()); for (Object o : list(an, "targets")) tn.add(((String) o).replace('.', '/')); }
            List<MethodNode> tms = new ArrayList<>(); List<FieldNode> tfs = new ArrayList<>();
            for (String t : tn) for (ClassNode c : target(t)) { tms.addAll(c.methods); tfs.addAll(c.fields); }
            String sn = mx.name.substring(mx.name.lastIndexOf('/') + 1);
            System.out.println("== " + sn + " -> " + tn + " (" + tms.size() + " target methods, port+plain)");
            for (FieldNode f : mx.fields) for (AnnotationNode a : anns(f.visibleAnnotations, f.invisibleAnnotations)) if (a.desc.endsWith("/Shadow;")) {
                boolean ok = tfs.stream().anyMatch(x -> x.name.equals(f.name) && x.desc.equals(f.desc));
                System.out.println("  " + (ok ? "OK    " : "MISSING") + " @Shadow field " + f.name + " " + f.desc);
            }
            for (MethodNode m : mx.methods) for (AnnotationNode a : anns(m.visibleAnnotations, m.invisibleAnnotations)) {
                String s = a.desc.substring(a.desc.lastIndexOf('/') + 1, a.desc.length() - 1);
                if (s.equals("Shadow")) { boolean ok = tms.stream().anyMatch(x -> x.name.equals(m.name) && x.desc.equals(m.desc)); System.out.println("  " + (ok ? "OK    " : "MISSING") + " @Shadow method " + m.name + m.desc); continue; }
                if (!INJ.contains(s)) continue;
                List<MethodNode> hit = new ArrayList<>();
                for (Object so : list(a, "method")) { String sel = (String) so; int p = sel.indexOf('('); String nm = p < 0 ? sel : sel.substring(0, p), ds = p < 0 ? null : sel.substring(p);
                    for (MethodNode x : tms) if (x.name.equals(nm) && (ds == null || x.desc.equals(ds))) hit.add(x); }
                boolean keep = !hit.isEmpty(); String why = keep ? "" : "no target method";
                int sites = 0;
                for (Object ao : list(a, "at")) { AnnotationNode at = (AnnotationNode) ao; String v = String.valueOf(val(at, "value")); Object tg = val(at, "target");
                    if ((v.equals("INVOKE") || v.equals("INVOKE_ASSIGN")) && tg instanceof String t) {
                        String r = t.substring(t.indexOf(';') + 1);
                        for (MethodNode x : hit) for (AbstractInsnNode i : x.instructions) if (i instanceof MethodInsnNode mi && (mi.name + mi.desc).equals(r) && t.startsWith("L" + mi.owner + ";")) sites++;
                        if (sites == 0 && keep) { keep = false; why = "no INVOKE " + t; }
                    } else sites = hit.size(); }
                if (keep && s.equals("Inject")) {
                    Type[] hp = Type.getArgumentTypes(m.desc); int ci = -1;
                    for (int i = 0; i < hp.length; i++) if (hp[i].getDescriptor().startsWith("Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo")) { ci = i; break; }
                    boolean fits = ci == 0;
                    for (MethodNode x : hit) { Type[] tp = Type.getArgumentTypes(x.desc); if (ci == tp.length) { boolean eq = true; for (int i = 0; i < ci; i++) if (!hp[i].equals(tp[i])) eq = false; if (eq) fits = true; } }
                    if (!fits) { keep = false; why = "handler args != target args"; }
                }
                if (keep && (s.equals("ModifyArg") || s.equals("WrapOperation"))) {
                    // the handler's own arguments vs the call it names (what Mixin/MixinExtras check)
                    for (Object ao : list(a, "at")) { String t = (String) val((AnnotationNode) ao, "target"); String r = t.substring(t.indexOf(';') + 1); Type[] cp = Type.getArgumentTypes(r.substring(r.indexOf('(')));
                        String owner = t.substring(1, t.indexOf(';')); Type[] hp = Type.getArgumentTypes(m.desc); List<Type> exp = new ArrayList<>();
                        boolean isStatic = false; for (MethodNode x : hit) for (AbstractInsnNode i : x.instructions) if (i instanceof MethodInsnNode mi && (mi.name + mi.desc).equals(r)) isStatic = mi.getOpcode() == Opcodes.INVOKESTATIC || mi.name.equals("<init>");
                        if (s.equals("WrapOperation")) { if (!isStatic) exp.add(Type.getObjectType(owner)); exp.addAll(Arrays.asList(cp)); exp.add(Type.getObjectType("com/llamalad7/mixinextras/injector/wrapoperation/Operation")); }
                        else exp.addAll(Arrays.asList(cp));
                        boolean eq = exp.size() <= hp.length; for (int i = 0; eq && i < exp.size(); i++) if (!exp.get(i).equals(hp[i])) eq = false;
                        if (!eq) { keep = false; why = "handler " + m.desc + " vs expected " + exp; } }
                }
                System.out.println("  " + (keep ? "KEEP  " : "PRUNE ") + "@" + s + " " + m.name + " -> " + list(a, "method") + " sites=" + sites + (keep ? "" : " (" + why + ")"));
            }
        }
    }
}
