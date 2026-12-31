import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Task C static fit check: does each Polydium mixin's injector find its targets in Webcraft's port class
 *  (what Webcraft tries first) and in Mojang's 26.3 class (Webcraft's fallback)?
 *  usage: java -cp asm;asm-tree;. FitCheck <mod.jar> <engine-classes dir> <vanilla-26.3.jar> <relocations.json> <class prefix> [only-regex]
 *  prints one line per mixin: STATUS mixin targets | failures */
public class FitCheck {
    static Map<String, String> reloc = new HashMap<>();
    static Path engine; static ZipFile vanilla;
    static Map<String, ClassNode> cache = new HashMap<>();

    static ClassNode read(byte[] b) { ClassNode n = new ClassNode(); new ClassReader(b).accept(n, 0); return n; }
    static ClassNode port(String t) throws IOException {
        String k = "P" + t; if (cache.containsKey(k)) return cache.get(k);
        Path p = engine.resolve("port/" + t + ".class"); if (!Files.exists(p)) p = engine.resolve(t + ".class");
        ClassNode n = Files.exists(p) ? read(Files.readAllBytes(p)) : null; cache.put(k, n); return n;
    }
    static boolean hasPort(String t) { return Files.exists(engine.resolve("port/" + t + ".class")); }
    static ClassNode mojang(String t) throws IOException {
        String k = "M" + t; if (cache.containsKey(k)) return cache.get(k);
        ZipEntry e = vanilla.getEntry(t + ".class"); ClassNode n = null;
        if (e != null) try (InputStream in = vanilla.getInputStream(e)) { n = read(in.readAllBytes()); }
        cache.put(k, n); return n;
    }
    static String rl(String s) {
        if (s == null) return null;
        Matcher m = Pattern.compile("L([\\w/$]+);").matcher(s); StringBuilder sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, Matcher.quoteReplacement("L" + reloc.getOrDefault(m.group(1), m.group(1)) + ";"));
        m.appendTail(sb); String r = sb.toString();
        return reloc.getOrDefault(r, r);
    }
    static Object val(AnnotationNode a, String k) {
        if (a.values == null) return null;
        for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(k)) return a.values.get(i + 1);
        return null;
    }
    @SuppressWarnings("unchecked") static List<Object> list(AnnotationNode a, String k) {
        Object v = val(a, k); if (v == null) return List.of(); if (v instanceof List) return (List<Object>) v; return List.of(v);
    }
    static List<AnnotationNode> anns(List<AnnotationNode> a, List<AnnotationNode> b) {
        List<AnnotationNode> r = new ArrayList<>(); if (a != null) r.addAll(a); if (b != null) r.addAll(b); return r;
    }
    static List<MethodNode> select(ClassNode c, String sel) {
        List<MethodNode> r = new ArrayList<>();
        String name = sel, desc = null; int p = sel.indexOf('(');
        if (p >= 0) { name = sel.substring(0, p); desc = rl(sel.substring(p)); }
        if (name.startsWith("L") && name.contains(";")) name = name.substring(name.indexOf(';') + 1);
        for (MethodNode m : c.methods) {
            boolean nm = name.equals("*") || m.name.equals(name) || (name.endsWith("*") && m.name.startsWith(name.substring(0, name.length() - 1)));
            if (nm && (desc == null || m.desc.equals(desc))) r.add(m);
        }
        return r;
    }
    /** count matches of one @At in a method */
    static int count(MethodNode m, AnnotationNode at) {
        String v = (String) val(at, "value"); String target = rl((String) val(at, "target"));
        Object op = val(at, "opcode");
        List<Object> args = list(at, "args");
        if (v == null) return -1;
        switch (v) {
            case "HEAD": case "TAIL": return 1;
            case "RETURN": { int n = 0; for (AbstractInsnNode i : m.instructions) if (i.getOpcode() >= Opcodes.IRETURN && i.getOpcode() <= Opcodes.RETURN) n++; return n; }
            case "INVOKE": case "INVOKE_ASSIGN": case "INVOKE_STRING": {
                int n = 0; for (AbstractInsnNode i : m.instructions) if (i instanceof MethodInsnNode mi && target != null) {
                    String sig = "L" + mi.owner + ";" + mi.name + mi.desc; String sig2 = mi.name + mi.desc;
                    if (target.equals(sig) || target.equals(sig2) || (!target.contains("(") && (target.endsWith(";" + mi.name) || target.equals(mi.name)))) n++;
                } return n; }
            case "FIELD": {
                int n = 0; for (AbstractInsnNode i : m.instructions) if (i instanceof FieldInsnNode fi && target != null) {
                    String sig = "L" + fi.owner + ";" + fi.name + ":" + fi.desc;
                    if ((target.equals(sig) || target.equals(fi.name + ":" + fi.desc) || target.endsWith(";" + fi.name + ":" + fi.desc)) && (op == null || ((Integer) op) == fi.getOpcode())) n++;
                } return n; }
            case "NEW": {
                String type = target; if (type != null && type.contains(")")) type = type.substring(type.indexOf(')') + 2, type.length() - 1);
                if (type != null && type.startsWith("L") && type.endsWith(";")) type = type.substring(1, type.length() - 1);
                int n = 0; for (AbstractInsnNode i : m.instructions) if (i instanceof TypeInsnNode ti && ti.getOpcode() == Opcodes.NEW && ti.desc.equals(type)) n++; return n; }
            case "CONSTANT": {
                int n = 0; String a = args.isEmpty() ? "" : String.valueOf(args.get(0)); String[] kv = a.split("=", 2);
                for (AbstractInsnNode i : m.instructions) {
                    Object c = null;
                    if (i instanceof LdcInsnNode l) c = l.cst; else if (i instanceof IntInsnNode ii && (ii.getOpcode() == Opcodes.BIPUSH || ii.getOpcode() == Opcodes.SIPUSH)) c = ii.operand;
                    else if (i.getOpcode() >= Opcodes.ICONST_M1 && i.getOpcode() <= Opcodes.ICONST_5) c = i.getOpcode() - Opcodes.ICONST_0;
                    else if (i.getOpcode() >= Opcodes.FCONST_0 && i.getOpcode() <= Opcodes.FCONST_2) c = (float) (i.getOpcode() - Opcodes.FCONST_0);
                    else if (i.getOpcode() == Opcodes.ACONST_NULL) c = "null";
                    if (c == null || kv.length < 2) continue;
                    try {
                        switch (kv[0]) {
                            case "intValue": if (c instanceof Integer x && x == Integer.parseInt(kv[1])) n++; break;
                            case "floatValue": if (c instanceof Number x && x.floatValue() == Float.parseFloat(kv[1]) && (c instanceof Float)) n++; break;
                            case "doubleValue": if (c instanceof Double x && x == Double.parseDouble(kv[1])) n++; break;
                            case "longValue": if (c instanceof Long x && x == Long.parseLong(kv[1])) n++; break;
                            case "stringValue": if (kv[1].equals(c)) n++; break;
                            case "classValue": if (c instanceof Type t && t.getInternalName().equals(kv[1].replace('.', '/'))) n++; break;
                            default: n++;
                        }
                    } catch (Exception e) { }
                } return n; }
            case "JUMP": case "LOAD": case "STORE": return 1;
            default: return -2; // expressions, custom points: not checked
        }
    }
    static final Set<String> INJ = Set.of("Inject", "Redirect", "ModifyArg", "ModifyArgs", "ModifyVariable", "ModifyConstant",
            "WrapOperation", "WrapWithCondition", "ModifyExpressionValue", "ModifyReturnValue", "WrapMethod", "ModifyReceiver");

    /** failures of one mixin class against one target class node */
    static List<String> check(ClassNode mixin, ClassNode t) {
        List<String> f = new ArrayList<>();
        for (FieldNode fd : mixin.fields) for (AnnotationNode a : anns(fd.visibleAnnotations, fd.invisibleAnnotations))
            if (a.desc.endsWith("/Shadow;")) {
                String nm = fd.name.startsWith("shadow$") ? fd.name.substring(7) : fd.name; boolean ok = false;
                for (FieldNode x : t.fields) if (x.name.equals(nm) && x.desc.equals(rl(fd.desc))) ok = true;
                if (!ok) f.add("shadow field " + nm + " " + rl(fd.desc));
            }
        for (MethodNode m : mixin.methods) for (AnnotationNode a : anns(m.visibleAnnotations, m.invisibleAnnotations)) {
            String simple = a.desc.substring(a.desc.lastIndexOf('/') + 1, a.desc.length() - 1);
            if (simple.equals("Shadow") || simple.equals("Overwrite")) {
                String nm = m.name.startsWith("shadow$") ? m.name.substring(7) : m.name; boolean ok = false;
                for (MethodNode x : t.methods) if (x.name.equals(nm) && x.desc.equals(rl(m.desc))) ok = true;
                if (!ok) f.add(simple.toLowerCase() + " method " + nm + rl(m.desc));
                continue;
            }
            if (simple.equals("Accessor") || simple.equals("Invoker")) {
                Object v = val(a, "value"); String nm = v instanceof String s && !s.isEmpty() ? s : m.name.replaceFirst("^(get|set|is|call|invoke)", "");
                nm = nm.isEmpty() ? nm : Character.toLowerCase(nm.charAt(0)) + nm.substring(1);
                boolean ok = false;
                if (simple.equals("Accessor")) { for (FieldNode x : t.fields) if (x.name.equals(nm) || x.name.equalsIgnoreCase(nm)) ok = true; }
                else for (MethodNode x : t.methods) if (x.name.equals(nm) || (v instanceof String s2 && x.name.equals(s2))) ok = true;
                if (!ok) f.add(simple.toLowerCase() + " " + nm);
                continue;
            }
            if (!INJ.contains(simple)) continue;
            List<Object> sels = list(a, "method");
            int total = 0; boolean unchecked = false; List<String> miss = new ArrayList<>();
            for (Object so : sels) {
                List<MethodNode> ms = select(t, (String) so);
                if (ms.isEmpty()) { miss.add("no method " + so); continue; }
                if (simple.equals("WrapMethod") || simple.equals("ModifyReturnValue") && list(a, "at").isEmpty()) { total += ms.size(); continue; }
                List<Object> ats = list(a, "at"); if (ats.isEmpty() && val(a, "constant") != null) { total += 1; unchecked = true; continue; }
                for (MethodNode tm : ms) for (Object ao : ats) {
                    AnnotationNode at = (AnnotationNode) ao; int c = count(tm, at);
                    if (c < 0) { unchecked = true; total++; continue; }
                    Object ord = val(at, "ordinal");
                    if (ord != null) { if (c > (Integer) ord) total++; } else total += c;
                }
            }
            if (total == 0) f.add(simple + " " + m.name + " -> " + sels + (miss.isEmpty() ? " (no target insn)" : " " + miss));
        }
        return f;
    }

    public static void main(String[] a) throws Exception {
        ZipFile jar = new ZipFile(a[0]); engine = Paths.get(a[1]); vanilla = new ZipFile(a[2]);
        String rj = Files.readString(Paths.get(a[3]));
        Matcher rm = Pattern.compile("\"([^\"]+)\"\\s*:\\s*\"([^\"]+)\"").matcher(rj); while (rm.find()) reloc.put(rm.group(1), rm.group(2));
        String prefix = a[4]; Pattern only = a.length > 5 ? Pattern.compile(a[5]) : null;
        List<String> names = new ArrayList<>(); for (Enumeration<? extends ZipEntry> e = jar.entries(); e.hasMoreElements(); ) { String n = e.nextElement().getName(); if (n.startsWith(prefix) && n.endsWith(".class")) names.add(n); }
        Collections.sort(names);
        for (String n : names) {
            if (only != null && !only.matcher(n).find()) continue;
            ClassNode mx; try (InputStream in = jar.getInputStream(jar.getEntry(n))) { mx = read(in.readAllBytes()); }
            AnnotationNode mixin = null; for (AnnotationNode an : anns(mx.visibleAnnotations, mx.invisibleAnnotations)) if (an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;")) mixin = an;
            if (mixin == null) continue;
            List<String> targets = new ArrayList<>();
            for (Object o : list(mixin, "value")) targets.add(rl(((Type) o).getInternalName()));
            for (Object o : list(mixin, "targets")) targets.add(rl(((String) o).replace('.', '/')));
            String mxName = n.substring(prefix.length(), n.length() - 6);
            for (String t : targets) {
                ClassNode p = port(t), mj = mojang(t);
                if (p == null && mj == null) { System.out.println("ABSENT  " + mxName + " " + t); continue; }
                List<String> fp = p == null ? List.of("no class") : check(mx, p);
                List<String> fm = mj == null ? List.of("no class") : check(mx, mj);
                String st = fp.isEmpty() ? "OK" : fm.isEmpty() ? (hasPort(t) ? "MOJANG" : "MOJANG?") : "NEITHER";
                System.out.println(String.format("%-8s %s %s%s | %s", st, mxName, t, hasPort(t) ? " [port]" : "", fp.isEmpty() ? "" : String.join("; ", fp)));
            }
        }
    }
}
