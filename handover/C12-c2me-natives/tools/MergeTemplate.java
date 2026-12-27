// C12: append the members of BindingsTemplate263 (compiled helper) to C2ME's original BindingsTemplate class.
// The original class bytes keep every existing field, method and static-initializer instruction; the helper's
// fields and static methods are added, and the helper's <clinit> code runs after the original <clinit> code
// (the original's final RETURN is replaced by the helper's instructions). All references to BindingsTemplate263 are
// renamed to BindingsTemplate. usage: MergeTemplate <original.class> <helper.class> <out.class>
import org.objectweb.asm.*;
import org.objectweb.asm.commons.ClassRemapper;
import org.objectweb.asm.commons.SimpleRemapper;
import org.objectweb.asm.tree.*;
import java.nio.file.*;
import java.util.*;

public class MergeTemplate {
    static final String T = "com/ishland/c2me/opts/natives_math/common/BindingsTemplate";

    public static void main(String[] a) throws Exception {
        ClassNode orig = new ClassNode();
        new ClassReader(Files.readAllBytes(Paths.get(a[0]))).accept(orig, 0);
        ClassNode helper = new ClassNode();
        new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(
            new ClassRemapper(helper, new SimpleRemapper(Map.of(T + "263", T))), 0);
        Set<String> names = new HashSet<>();
        for (FieldNode f : orig.fields) names.add(f.name);
        for (MethodNode m : orig.methods) names.add(m.name + m.desc);
        MethodNode oclinit = null, hclinit = null;
        for (MethodNode m : orig.methods) if (m.name.equals("<clinit>")) oclinit = m;
        for (FieldNode f : helper.fields) {
            if (!names.add(f.name)) throw new IllegalStateException("field clash " + f.name);
            orig.fields.add(f);
        }
        int added = 0;
        for (MethodNode m : helper.methods) {
            if (m.name.equals("<init>")) continue;
            if (m.name.equals("<clinit>")) { hclinit = m; continue; }
            if (!names.add(m.name + m.desc)) throw new IllegalStateException("method clash " + m.name + m.desc);
            orig.methods.add(m); added++;
        }
        // drop the original's trailing RETURN, append the helper's static initializer
        AbstractInsnNode last = oclinit.instructions.getLast();
        while (last != null && last.getOpcode() == -1) last = last.getPrevious();
        if (last == null || last.getOpcode() != Opcodes.RETURN) throw new IllegalStateException("clinit does not end in RETURN");
        for (AbstractInsnNode n = oclinit.instructions.getFirst(); n != null; n = n.getNext())
            if (n.getOpcode() == Opcodes.RETURN && n != last) throw new IllegalStateException("early RETURN in original clinit");
        oclinit.instructions.remove(last);
        int base = oclinit.maxLocals;
        for (AbstractInsnNode n = hclinit.instructions.getFirst(); n != null; n = n.getNext()) {
            if (n instanceof VarInsnNode v) v.var += base;
            if (n instanceof IincInsnNode i) i.var += base;
        }
        int hcount = hclinit.instructions.size();
        oclinit.instructions.add(hclinit.instructions);
        oclinit.tryCatchBlocks.addAll(hclinit.tryCatchBlocks);
        oclinit.maxLocals = base + hclinit.maxLocals;
        oclinit.maxStack = Math.max(oclinit.maxStack, hclinit.maxStack);
        // inner-class attributes the helper refers to (e.g. Linker$Option, MemoryLayout$PathElement)
        Set<String> inner = new HashSet<>();
        for (InnerClassNode ic : orig.innerClasses) inner.add(ic.name);
        for (InnerClassNode ic : helper.innerClasses) if (inner.add(ic.name)) orig.innerClasses.add(ic);
        ClassWriter w = new ClassWriter(ClassWriter.COMPUTE_FRAMES | ClassWriter.COMPUTE_MAXS) {
            @Override protected String getCommonSuperClass(String x, String y) { return "java/lang/Object"; }
        };
        orig.accept(w);
        Files.createDirectories(Paths.get(a[2]).getParent());
        Files.write(Paths.get(a[2]), w.toByteArray());
        System.out.println("merged: +" + helper.fields.size() + " fields, +" + added + " methods, clinit +" + hcount + " insns -> " + a[2]);
    }
}
