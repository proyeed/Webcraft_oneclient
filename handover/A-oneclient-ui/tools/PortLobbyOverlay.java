import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyPlus 2.4.1 lobby.LobbyScene.getOverlayAlpha(): the lobby UI ("chrome") fades in with overlayAlpha, which is only
 * advanced while the 3D backdrop scene renders (publishFrame). In Webcraft the bundled scenes do not load (phase
 * FAILED, no live scene), so the alpha stayed 0 and the whole lobby UI composed but drew nothing.
 * Now: no live scene, or phase FAILED, means alpha 1 (UI fully shown over the flat background); otherwise unchanged.
 * Usage: PortLobbyOverlay in.class out.class
 */
public class PortLobbyOverlay implements Opcodes {
    static final String LS = "org/polyfrost/polyplus/client/lobby/LobbyScene";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        String liveDesc = null, phaseDesc = null;
        for (FieldNode f : node.fields) {
            if (f.name.equals("live") && (f.access & ACC_STATIC) != 0) liveDesc = f.desc;
            if (f.name.equals("phase") && (f.access & ACC_STATIC) != 0) phaseDesc = f.desc;
        }
        if (liveDesc == null || phaseDesc == null) throw new IllegalStateException("live/phase fields not found");
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("getOverlayAlpha") || !m.desc.equals("()F")) continue;
            m.instructions.clear();
            LabelNode full = new LabelNode(), normal = new LabelNode();
            m.instructions.add(new FieldInsnNode(GETSTATIC, LS, "live", liveDesc));
            m.instructions.add(new JumpInsnNode(IFNULL, full));
            m.instructions.add(new FieldInsnNode(GETSTATIC, LS, "phase", phaseDesc));
            m.instructions.add(new FieldInsnNode(GETSTATIC, LS + "$Phase", "FAILED", "L" + LS + "$Phase;"));
            m.instructions.add(new JumpInsnNode(IF_ACMPNE, normal));
            m.instructions.add(full);
            m.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
            m.instructions.add(new InsnNode(FCONST_1));
            m.instructions.add(new InsnNode(FRETURN));
            m.instructions.add(normal);
            m.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
            m.instructions.add(new FieldInsnNode(GETSTATIC, LS, "overlayAlpha", "F"));
            m.instructions.add(new InsnNode(FRETURN));
            m.maxStack = 2;
            changed++;
        }
        if (changed != 1) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok changed=" + changed + " live=" + liveDesc + " phase=" + phaseDesc);
    }
}
