import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyCompose 3.0.10 screen.ComposeSupport.probe(): Webcraft's browser JVM has no desktop AWT, so the
 * Class.forName("java.awt.Toolkit") / KeyEvent / PointerIcon probe turned the whole Compose UI off
 * ("AWT is missing from this Java runtime ... the UI has been disabled"). The AWT classes Compose really
 * uses at runtime come from the Webcraft AWT stand-in jar, so the probe now only honours the
 * polycompose.ui.disable / oneconfig.ui.disable flags. recordSceneFailure() is unchanged, so a real AWT
 * LinkageError still turns the UI off and is logged.
 * Usage: PortComposeSupport in.class out.class
 */
public class PortComposeSupport implements Opcodes {
    static final String CS = "org/polyfrost/compose/minecraft/screen/ComposeSupport";
    static final String F = CS + "$Failure";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("probe") || !m.desc.equals("()L" + F + ";")) continue;
            m.instructions.clear(); m.tryCatchBlocks.clear();
            if (m.localVariables != null) m.localVariables.clear();
            LabelNode none = new LabelNode();
            m.instructions.add(new VarInsnNode(ALOAD, 0));
            m.instructions.add(new MethodInsnNode(INVOKESPECIAL, CS, "setDisableProperty", "()Ljava/lang/String;", false));
            m.instructions.add(new JumpInsnNode(IFNULL, none));
            m.instructions.add(new FieldInsnNode(GETSTATIC, F, "Disabled", "L" + F + ";"));
            m.instructions.add(new InsnNode(ARETURN));
            m.instructions.add(none);
            m.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
            m.instructions.add(new InsnNode(ACONST_NULL));
            m.instructions.add(new InsnNode(ARETURN));
            m.maxStack = 1; m.maxLocals = 1;
            changed++;
        }
        if (changed != 1) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok changed=" + changed);
    }
}
