import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Task C: edit a mixin class at the bytecode level from a small spec, keeping the mod's own code.
 *  usage: java PortEdit in.class out.class spec.txt
 *  spec lines ('#' comments):
 *    ann <handler|*> <old> <new>      every annotation string equal to <old> on that handler (or on all members / the class with *) becomes <new>
 *                                     (method selectors, @At targets, @At values, args); <new> = '-' is not allowed (no deletions)
 *    annint <handler> <key> <old> <new>  integer annotation value <key> (e.g. ordinal) equal to <old> becomes <new>
 *    call <owner> <name> <desc> <owner2> <name2> <desc2> <opcode: virtual|interface|static>
 *                                     rewrite a call made by the mod's code (26.2 member -> 26.3 member)
 *  Every line must change something, or the tool fails (so a spec cannot silently stop applying). */
public class PortEdit {
    static int hits;
    static Object edit(Object v, String old, String nu) {
        if (v instanceof String s) { if (s.equals(old)) { hits++; return nu; } return s; }
        if (v instanceof Type t && t.getSort() == Type.OBJECT && t.getInternalName().equals(old)) { hits++; return Type.getObjectType(nu); }
        if (v instanceof List<?> l) { List<Object> r = new ArrayList<>(); for (Object o : l) r.add(edit(o, old, nu)); return r; }
        if (v instanceof AnnotationNode a) { editAnn(a, old, nu); return a; }
        return v;
    }
    static void editAnn(AnnotationNode a, String old, String nu) {
        if (a.values == null) return;
        for (int i = 1; i < a.values.size(); i += 2) a.values.set(i, edit(a.values.get(i), old, nu));
    }
    static void editInt(AnnotationNode a, String key, int old, int nu) {
        if (a.values == null) return;
        for (int i = 0; i < a.values.size(); i += 2) {
            Object v = a.values.get(i + 1);
            if (a.values.get(i).equals(key) && v instanceof Integer x && x == old) { a.values.set(i + 1, nu); hits++; }
            else if (v instanceof AnnotationNode n) editInt(n, key, old, nu);
            else if (v instanceof List<?> l) for (Object o : l) if (o instanceof AnnotationNode n) editInt(n, key, old, nu);
        }
    }
    static List<AnnotationNode> all(List<AnnotationNode> a, List<AnnotationNode> b) {
        List<AnnotationNode> r = new ArrayList<>(); if (a != null) r.addAll(a); if (b != null) r.addAll(b); return r;
    }
    public static void main(String[] args) throws Exception {
        ClassNode c = new ClassNode(); new ClassReader(Files.readAllBytes(Paths.get(args[0]))).accept(c, 0);
        for (String line : Files.readAllLines(Paths.get(args[2]))) {
            line = line.strip(); if (line.isEmpty() || line.startsWith("#")) continue;
            String[] p = line.split("\\s+"); hits = 0;
            switch (p[0]) {
                case "ann" -> {
                    for (MethodNode m : c.methods) if (p[1].equals("*") || m.name.equals(p[1])) for (AnnotationNode a : all(m.visibleAnnotations, m.invisibleAnnotations)) editAnn(a, p[2], p[3]);
                    if (p[1].equals("*")) {
                        for (FieldNode f : c.fields) for (AnnotationNode a : all(f.visibleAnnotations, f.invisibleAnnotations)) editAnn(a, p[2], p[3]);
                        for (AnnotationNode a : all(c.visibleAnnotations, c.invisibleAnnotations)) editAnn(a, p[2], p[3]);
                    }
                }
                case "annint" -> {
                    for (MethodNode m : c.methods) if (m.name.equals(p[1])) for (AnnotationNode a : all(m.visibleAnnotations, m.invisibleAnnotations)) editInt(a, p[2], Integer.parseInt(p[3]), Integer.parseInt(p[4]));
                }
                case "call" -> {
                    int op = switch (p[7]) { case "static" -> Opcodes.INVOKESTATIC; case "interface" -> Opcodes.INVOKEINTERFACE; default -> Opcodes.INVOKEVIRTUAL; };
                    for (MethodNode m : c.methods) for (AbstractInsnNode i : m.instructions) if (i instanceof MethodInsnNode mi && mi.owner.equals(p[1]) && mi.name.equals(p[2]) && mi.desc.equals(p[3])) {
                        mi.owner = p[4]; mi.name = p[5]; mi.desc = p[6]; mi.setOpcode(op); mi.itf = op == Opcodes.INVOKEINTERFACE; hits++;
                    }
                }
                case "remap" -> {
                    // rename a class in every descriptor, type instruction, field/method signature and annotation Type
                    String before = dump(c);
                    ClassNode out = new ClassNode();
                    c.accept(new org.objectweb.asm.commons.ClassRemapper(out, new org.objectweb.asm.commons.SimpleRemapper(p[1], p[2])));
                    String after = dump(out);
                    hits = before.equals(after) ? 0 : 1; c = out;
                }
                default -> throw new IllegalArgumentException("bad spec line: " + line);
            }
            if (hits == 0) throw new IllegalStateException("spec line changed nothing: " + line);
            System.out.println(hits + "x " + line);
        }
        ClassWriter w = new ClassWriter(0); c.accept(w); Files.write(Paths.get(args[1]), w.toByteArray());
    }

    static String dump(ClassNode c) {
        ClassWriter w = new ClassWriter(0); c.accept(w); return java.util.Base64.getEncoder().encodeToString(w.toByteArray());
    }
}
