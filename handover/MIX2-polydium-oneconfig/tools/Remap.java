import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;

/** MIX2: remap class files with a prefix/exact map (gpu-relocations + MIX2 extras), then list every reference to
 *  com/mojang/* or net/minecraft/* (class, field, method) that is missing in the engine classes (port/ then plain).
 *  usage: Remap <engine-classes> <map.txt> <outdir> <in.class>...   map.txt: "from to" per line; a from ending in '/' is a prefix. */
public class Remap {
    static Path eng; static Map<String, ClassNode> cache = new HashMap<>();
    static ClassNode load(String n) throws Exception {
        if (cache.containsKey(n)) return cache.get(n);
        ClassNode c = null;
        for (Path p : new Path[]{eng.resolve("port/" + n + ".class"), eng.resolve(n + ".class")}) if (Files.exists(p)) {
            ClassNode x = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(x, ClassReader.SKIP_CODE);
            if (c == null) c = x; else { c.methods.addAll(x.methods); c.fields.addAll(x.fields); }
        }
        cache.put(n, c); return c;
    }
    static boolean engineOwned(String o) { return o.startsWith("com/mojang/") || o.startsWith("net/minecraft/"); }
    static boolean hasMember(String owner, String name, String desc, boolean field) throws Exception {
        for (int depth = 0; owner != null && depth < 12; depth++) {
            ClassNode c = load(owner); if (c == null) return false;
            if (field) { for (FieldNode f : c.fields) if (f.name.equals(name) && f.desc.equals(desc)) return true; }
            else for (MethodNode m : c.methods) if (m.name.equals(name) && m.desc.equals(desc)) return true;
            if (!field) for (String i : c.interfaces) if (hasMember(i, name, desc, false)) return true;
            owner = c.superName;
        }
        return false;
    }
    public static void main(String[] a) throws Exception {
        eng = Paths.get(a[0]);
        Map<String, String> exact = new HashMap<>(); List<String[]> pre = new ArrayList<>();
        for (String l : Files.readAllLines(Paths.get(a[1]))) { l = l.trim(); if (l.isEmpty() || l.startsWith("#")) continue; String[] s = l.split("\\s+");
            if (s[0].endsWith("/")) pre.add(s); else exact.put(s[0], s[1]); }
        Remapper rm = new Remapper() { @Override public String map(String n) {
            if (exact.containsKey(n)) return exact.get(n);
            for (String[] p : pre) if (n.startsWith(p[0])) { String r = p[1] + n.substring(p[0].length()); return exact.getOrDefault(r, r); }
            return n; } };
        Path out = Paths.get(a[2]);
        for (int i = 3; i < a.length; i++) {
            ClassReader cr = new ClassReader(Files.readAllBytes(Paths.get(a[i])));
            ClassWriter cw = new ClassWriter(0);
            cr.accept(new ClassRemapper(cw, rm), 0);
            ClassNode n = new ClassNode(); new ClassReader(cw.toByteArray()).accept(n, 0);
            // injector target strings ("Lowner;name(desc)") are plain strings: remap each Lx/y; token
            java.util.function.Consumer<List<AnnotationNode>> fix = new java.util.function.Consumer<List<AnnotationNode>>() { public void accept(List<AnnotationNode> l) {
                if (l != null) for (AnnotationNode an : l) walk(an); }
                private void walk(AnnotationNode an) { if (an.values != null) for (int k = 1; k < an.values.size(); k += 2) an.values.set(k, val(an.values.get(k))); }
                private Object val(Object v) { if (v instanceof String s) { java.util.regex.Matcher mt = java.util.regex.Pattern.compile("L([A-Za-z0-9_/$]+);").matcher(s); StringBuilder sb = new StringBuilder(); while (mt.find()) mt.appendReplacement(sb, java.util.regex.Matcher.quoteReplacement("L" + rm.map(mt.group(1)) + ";")); mt.appendTail(sb); return sb.toString(); }
                    if (v instanceof AnnotationNode x) { walk(x); return x; }
                    if (v instanceof List<?> li) { List<Object> r = new ArrayList<>(); for (Object o : li) r.add(val(o)); return r; } return v; } };
            fix.accept(n.visibleAnnotations); fix.accept(n.invisibleAnnotations);
            for (MethodNode m : n.methods) { fix.accept(m.visibleAnnotations); fix.accept(m.invisibleAnnotations);
                if (m.visibleParameterAnnotations != null) for (List<AnnotationNode> l : m.visibleParameterAnnotations) fix.accept(l);
                if (m.invisibleParameterAnnotations != null) for (List<AnnotationNode> l : m.invisibleParameterAnnotations) fix.accept(l); }
            for (FieldNode f : n.fields) { fix.accept(f.visibleAnnotations); fix.accept(f.invisibleAnnotations); }
            ClassWriter cw2 = new ClassWriter(0); n.accept(cw2); byte[] b = cw2.toByteArray();
            Path o = out.resolve(n.name + ".class"); Files.createDirectories(o.getParent()); Files.write(o, b);
            Set<String> miss = new TreeSet<>();
            // annotation strings that name descriptors (Mixin targets / At targets) are remapped by hand below
            for (MethodNode m : n.methods) if (m.instructions != null) for (AbstractInsnNode x : m.instructions) {
                if (x instanceof MethodInsnNode mi && engineOwned(mi.owner)) { if (load(mi.owner) == null) miss.add("class " + mi.owner); else if (!hasMember(mi.owner, mi.name, mi.desc, false)) miss.add("method " + mi.owner + "." + mi.name + mi.desc); }
                if (x instanceof FieldInsnNode fi && engineOwned(fi.owner)) { if (load(fi.owner) == null) miss.add("class " + fi.owner); else if (!hasMember(fi.owner, fi.name, fi.desc, true)) miss.add("field " + fi.owner + "." + fi.name + " " + fi.desc); }
                if (x instanceof TypeInsnNode ti && engineOwned(ti.desc) && load(ti.desc) == null) miss.add("class " + ti.desc);
            }
            Set<String> types = new TreeSet<>();
            for (MethodNode m : n.methods) { for (Type t : Type.getArgumentTypes(m.desc)) types.add(t.getSort() == Type.OBJECT ? t.getInternalName() : ""); Type r = Type.getReturnType(m.desc); if (r.getSort() == Type.OBJECT) types.add(r.getInternalName()); }
            for (FieldNode f : n.fields) { Type t = Type.getType(f.desc); if (t.getSort() == Type.OBJECT) types.add(t.getInternalName()); }
            for (String t : n.interfaces) types.add(t);
            for (String t : types) if (engineOwned(t) && load(t) == null) miss.add("class " + t);
            System.out.println("== " + n.name + " -> " + o + " : " + (miss.isEmpty() ? "all engine references present" : miss.size() + " missing"));
            for (String s : miss) System.out.println("   MISSING " + s);
        }
    }
}
