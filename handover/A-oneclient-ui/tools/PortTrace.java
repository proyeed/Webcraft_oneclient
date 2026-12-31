import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Debug-only tracer (not for hand-over). Usage: PortTrace in.class out.class name1,name2,...
 * At the head of each named method prints "[kiro-trace] Owner.method <class of first reference arg>";
 * for int/boolean returns it also prints the returned value. Adds @Unique static helpers.
 */
public class PortTrace implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        Set<String> names = new HashSet<>(Arrays.asList(args[2].split(",")));
        String simple = node.name.substring(node.name.lastIndexOf('/') + 1);
        boolean itf = (node.access & ACC_INTERFACE) != 0;
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!names.contains(m.name) || m.instructions.size() == 0) continue;
            String tag = "[kiro-trace] " + simple + "." + m.name;
            Type[] at = Type.getArgumentTypes(m.desc);
            int slot = (m.access & ACC_STATIC) != 0 ? 0 : 1; int argSlot = -1;
            boolean last = args.length > 4 && args[4].equals("last");
            for (Type t : at) { if (t.getSort() == Type.OBJECT || t.getSort() == Type.ARRAY) { argSlot = slot; if (!last) break; } slot += t.getSize(); }
            InsnList head = new InsnList();
            head.add(new LdcInsnNode(tag));
            if (argSlot >= 0) head.add(new VarInsnNode(ALOAD, argSlot)); else head.add(new InsnNode(ACONST_NULL));
            head.add(new MethodInsnNode(INVOKESTATIC, node.name, "kiro$trace", "(Ljava/lang/String;Ljava/lang/Object;)V", itf));
            m.instructions.insert(head);
            Type rt = Type.getReturnType(m.desc);
            if (rt.getSort() == Type.BOOLEAN || rt.getSort() == Type.INT) {
                for (AbstractInsnNode insn : m.instructions.toArray())
                    if (insn.getOpcode() == IRETURN) {
                        InsnList r = new InsnList();
                        r.add(new InsnNode(DUP)); r.add(new LdcInsnNode(tag + " ->"));
                        r.add(new MethodInsnNode(INVOKESTATIC, node.name, "kiro$traceI", "(ILjava/lang/String;)V", itf));
                        m.instructions.insertBefore(insn, r);
                    }
            }
            if (rt.getSort() == Type.OBJECT) {
                for (AbstractInsnNode insn : m.instructions.toArray())
                    if (insn.getOpcode() == ARETURN) {
                        InsnList r = new InsnList();
                        r.add(new InsnNode(DUP)); r.add(new LdcInsnNode(tag + " ->"));
                        r.add(new InsnNode(SWAP));
                        r.add(new MethodInsnNode(INVOKESTATIC, node.name, "kiro$trace", "(Ljava/lang/String;Ljava/lang/Object;)V", itf));
                        m.instructions.insertBefore(insn, r);
                    }
            }
            m.maxStack += 3; changed++;
        }
        if (changed == 0) throw new IllegalStateException("no methods matched in " + node.name);
        boolean mixin = node.invisibleAnnotations != null && node.invisibleAnnotations.stream().anyMatch(a -> a.desc.contains("spongepowered/asm/mixin/Mixin"))
            || node.visibleAnnotations != null && node.visibleAnnotations.stream().anyMatch(a -> a.desc.contains("spongepowered/asm/mixin/Mixin"));
        int acc = ACC_PRIVATE | ACC_STATIC | ACC_SYNTHETIC;
        if (itf) acc = ACC_PUBLIC | ACC_STATIC | ACC_SYNTHETIC;
        MethodNode h = new MethodNode(ASM9, acc, "kiro$trace", "(Ljava/lang/String;Ljava/lang/Object;)V", null, null);
        LabelNode nul = new LabelNode(), done = new LabelNode();
        h.instructions.add(new FieldInsnNode(GETSTATIC, "java/lang/System", "out", "Ljava/io/PrintStream;"));
        h.instructions.add(new TypeInsnNode(NEW, "java/lang/StringBuilder"));
        h.instructions.add(new InsnNode(DUP));
        h.instructions.add(new VarInsnNode(ALOAD, 0));
        h.instructions.add(new MethodInsnNode(INVOKESPECIAL, "java/lang/StringBuilder", "<init>", "(Ljava/lang/String;)V", false));
        h.instructions.add(new LdcInsnNode(" "));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/StringBuilder", "append", "(Ljava/lang/String;)Ljava/lang/StringBuilder;", false));
        h.instructions.add(new VarInsnNode(ALOAD, 1));
        h.instructions.add(new JumpInsnNode(IFNULL, nul));
        h.instructions.add(new VarInsnNode(ALOAD, 1));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/Object", "getClass", "()Ljava/lang/Class;", false));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/Class", "getName", "()Ljava/lang/String;", false));
        if (args.length > 3 && args[3].equals("str")) {
            // also append String.valueOf(arg) (exception messages)
            h.instructions.add(new LdcInsnNode(" :: "));
            h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "concat", "(Ljava/lang/String;)Ljava/lang/String;", false));
            h.instructions.add(new VarInsnNode(ALOAD, 1));
            h.instructions.add(new MethodInsnNode(INVOKESTATIC, "java/lang/String", "valueOf", "(Ljava/lang/Object;)Ljava/lang/String;", false));
            h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "concat", "(Ljava/lang/String;)Ljava/lang/String;", false));
        }
        h.instructions.add(new JumpInsnNode(GOTO, done));
        h.instructions.add(nul);
        h.instructions.add(new FrameNode(F_FULL, 2, new Object[]{"java/lang/String", "java/lang/Object"}, 2, new Object[]{"java/io/PrintStream", "java/lang/StringBuilder"}));
        h.instructions.add(new LdcInsnNode("null"));
        h.instructions.add(done);
        h.instructions.add(new FrameNode(F_FULL, 2, new Object[]{"java/lang/String", "java/lang/Object"}, 3, new Object[]{"java/io/PrintStream", "java/lang/StringBuilder", "java/lang/String"}));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/StringBuilder", "append", "(Ljava/lang/String;)Ljava/lang/StringBuilder;", false));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/StringBuilder", "toString", "()Ljava/lang/String;", false));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/io/PrintStream", "println", "(Ljava/lang/String;)V", false));
        h.instructions.add(new InsnNode(RETURN));
        h.maxStack = 5; h.maxLocals = 2;
        MethodNode hi = new MethodNode(ASM9, acc, "kiro$traceI", "(ILjava/lang/String;)V", null, null);
        hi.instructions.add(new FieldInsnNode(GETSTATIC, "java/lang/System", "out", "Ljava/io/PrintStream;"));
        hi.instructions.add(new TypeInsnNode(NEW, "java/lang/StringBuilder"));
        hi.instructions.add(new InsnNode(DUP));
        hi.instructions.add(new VarInsnNode(ALOAD, 1));
        hi.instructions.add(new MethodInsnNode(INVOKESPECIAL, "java/lang/StringBuilder", "<init>", "(Ljava/lang/String;)V", false));
        hi.instructions.add(new VarInsnNode(ILOAD, 0));
        hi.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/StringBuilder", "append", "(I)Ljava/lang/StringBuilder;", false));
        hi.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/StringBuilder", "toString", "()Ljava/lang/String;", false));
        hi.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, "java/io/PrintStream", "println", "(Ljava/lang/String;)V", false));
        hi.instructions.add(new InsnNode(RETURN));
        hi.maxStack = 4; hi.maxLocals = 2;
        if (mixin) for (MethodNode x : List.of(h, hi)) x.visibleAnnotations = new ArrayList<>(List.of(new AnnotationNode("Lorg/spongepowered/asm/mixin/Unique;")));
        node.methods.add(h); node.methods.add(hi);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " traced=" + changed + (mixin ? " (mixin)" : ""));
    }
}
