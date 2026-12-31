import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyPlus 2.4.1 lobby.LobbySky.adjust(EnvironmentAttribute, Object): in 26.2 the SKY_LIGHT_COLOR, SKY_COLOR and
 * FOG_COLOR attribute values were packed ARGB Integers; 26.3 stores them as org.joml.Vector3f, so the lobby's sky
 * tinting threw ClassCastException (Vector3f -> Integer) and the 3D scene was dropped on its first frame.
 * The original method is kept as adjust$webcraft262; the new adjust() packs a Vector3f into ARGB, runs the original
 * tint, and unpacks the result into a new Vector3f. Other values pass straight through.
 * Usage: PortLobbySky in.class out.class
 */
public class PortLobbySky implements Opcodes {
    static final String V = "org/joml/Vector3f";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        String desc = "(Lnet/minecraft/world/attribute/EnvironmentAttribute;Ljava/lang/Object;)Ljava/lang/Object;";
        MethodNode orig = null;
        for (MethodNode m : node.methods) if (m.name.equals("adjust") && m.desc.equals(desc)) orig = m;
        if (orig == null) throw new IllegalStateException("adjust not found");
        orig.name = "adjust$webcraft262";
        orig.access = (orig.access & ~ACC_PUBLIC) | ACC_PRIVATE | ACC_SYNTHETIC;
        orig.visibleAnnotations = null; orig.invisibleAnnotations = null;
        MethodNode m = new MethodNode(ASM9, ACC_PUBLIC | ACC_STATIC | ACC_FINAL, "adjust", desc, null, null);
        InsnList i = m.instructions;
        LabelNode plain = new LabelNode(), notInt = new LabelNode();
        // if (!(value instanceof Vector3f)) return adjust$webcraft262(attribute, value);
        i.add(new VarInsnNode(ALOAD, 1)); i.add(new TypeInsnNode(INSTANCEOF, V)); i.add(new JumpInsnNode(IFEQ, plain));
        // int argb = 0xFF000000 | ch(v.x) << 16 | ch(v.y) << 8 | ch(v.z)
        i.add(new VarInsnNode(ALOAD, 0));
        i.add(new LdcInsnNode(0xFF000000));
        for (String f : new String[]{"x", "y", "z"}) {
            i.add(new VarInsnNode(ALOAD, 1)); i.add(new TypeInsnNode(CHECKCAST, V)); i.add(new FieldInsnNode(GETFIELD, V, f, "F"));
            i.add(new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$channel", "(F)I", false));
            if (f.equals("x")) { i.add(new IntInsnNode(BIPUSH, 16)); i.add(new InsnNode(ISHL)); }
            if (f.equals("y")) { i.add(new IntInsnNode(BIPUSH, 8)); i.add(new InsnNode(ISHL)); }
            i.add(new InsnNode(IOR));
        }
        i.add(new MethodInsnNode(INVOKESTATIC, "java/lang/Integer", "valueOf", "(I)Ljava/lang/Integer;", false));
        i.add(new MethodInsnNode(INVOKESTATIC, node.name, "adjust$webcraft262", desc, false));
        i.add(new VarInsnNode(ASTORE, 2));
        i.add(new VarInsnNode(ALOAD, 2)); i.add(new TypeInsnNode(INSTANCEOF, "java/lang/Integer")); i.add(new JumpInsnNode(IFEQ, notInt));
        i.add(new VarInsnNode(ALOAD, 2)); i.add(new TypeInsnNode(CHECKCAST, "java/lang/Integer"));
        i.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/Integer", "intValue", "()I", false));
        i.add(new VarInsnNode(ISTORE, 3));
        i.add(new TypeInsnNode(NEW, V)); i.add(new InsnNode(DUP));
        for (int shift : new int[]{16, 8, 0}) {
            i.add(new VarInsnNode(ILOAD, 3));
            if (shift > 0) { i.add(new IntInsnNode(BIPUSH, shift)); i.add(new InsnNode(ISHR)); }
            i.add(new IntInsnNode(SIPUSH, 255)); i.add(new InsnNode(IAND)); i.add(new InsnNode(I2F));
            i.add(new LdcInsnNode(255f)); i.add(new InsnNode(FDIV));
        }
        i.add(new MethodInsnNode(INVOKESPECIAL, V, "<init>", "(FFF)V", false));
        i.add(new InsnNode(ARETURN));
        i.add(notInt);
        i.add(new FrameNode(F_APPEND, 1, new Object[]{"java/lang/Object"}, 0, null));
        i.add(new VarInsnNode(ALOAD, 2)); i.add(new InsnNode(ARETURN));
        i.add(plain);
        i.add(new FrameNode(F_CHOP, 1, null, 0, null));
        i.add(new VarInsnNode(ALOAD, 0)); i.add(new VarInsnNode(ALOAD, 1));
        i.add(new MethodInsnNode(INVOKESTATIC, node.name, "adjust$webcraft262", desc, false));
        i.add(new InsnNode(ARETURN));
        m.maxStack = 8; m.maxLocals = 4;
        m.visibleAnnotations = new java.util.ArrayList<>(java.util.List.of(new AnnotationNode("Lkotlin/jvm/JvmStatic;")));
        node.methods.add(m);
        MethodNode ch = new MethodNode(ASM9, ACC_PRIVATE | ACC_STATIC | ACC_SYNTHETIC, "webcraft$channel", "(F)I", null, null);
        LabelNode lo = new LabelNode(), hi = new LabelNode(), go = new LabelNode();
        ch.instructions.add(new VarInsnNode(FLOAD, 0)); ch.instructions.add(new InsnNode(FCONST_0)); ch.instructions.add(new InsnNode(FCMPG));
        ch.instructions.add(new JumpInsnNode(IFGE, lo)); ch.instructions.add(new InsnNode(ICONST_0)); ch.instructions.add(new InsnNode(IRETURN));
        ch.instructions.add(lo); ch.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
        ch.instructions.add(new VarInsnNode(FLOAD, 0)); ch.instructions.add(new InsnNode(FCONST_1)); ch.instructions.add(new InsnNode(FCMPL));
        ch.instructions.add(new JumpInsnNode(IFLE, hi)); ch.instructions.add(new IntInsnNode(SIPUSH, 255)); ch.instructions.add(new InsnNode(IRETURN));
        ch.instructions.add(hi); ch.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
        ch.instructions.add(new VarInsnNode(FLOAD, 0)); ch.instructions.add(new LdcInsnNode(255f)); ch.instructions.add(new InsnNode(FMUL));
        ch.instructions.add(new LdcInsnNode(0.5f)); ch.instructions.add(new InsnNode(FADD)); ch.instructions.add(new InsnNode(F2I)); ch.instructions.add(new InsnNode(IRETURN));
        ch.maxStack = 2; ch.maxLocals = 1;
        node.methods.add(ch);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok LobbySky.adjust wrapped");
    }
}
