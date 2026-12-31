import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyPlus 2.4.1 lobby.MixinMinecraft.polyplus$noteQuickPlay: Webcraft's GameConfig has no launcher
 * quick-play data (quickPlay is null), so config.quickPlay.isEnabled() threw and stopped Minecraft's constructor.
 * The call now goes through a null-safe helper: no quick-play data means quick play is off (false).
 */
public class PortPolyPlusQuickPlay implements Opcodes {
    static final String QPD = "net/minecraft/client/main/GameConfig$QuickPlayData";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("polyplus$noteQuickPlay")) continue;
            for (AbstractInsnNode insn : m.instructions.toArray())
                if (insn instanceof MethodInsnNode mi && mi.owner.equals(QPD) && mi.name.equals("isEnabled") && mi.desc.equals("()Z")) {
                    m.instructions.set(mi, new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$quickPlayEnabled", "(L" + QPD + ";)Z", false));
                    changed++;
                }
        }
        if (changed != 1) throw new IllegalStateException("changed=" + changed);
        MethodNode h = new MethodNode(ASM9, ACC_PRIVATE | ACC_STATIC | ACC_SYNTHETIC, "webcraft$quickPlayEnabled", "(L" + QPD + ";)Z", null, null);
        h.visibleAnnotations = new ArrayList<>(List.of(new AnnotationNode("Lorg/spongepowered/asm/mixin/Unique;")));
        LabelNode nul = new LabelNode();
        h.instructions.add(new VarInsnNode(ALOAD, 0));
        h.instructions.add(new JumpInsnNode(IFNULL, nul));
        h.instructions.add(new VarInsnNode(ALOAD, 0));
        h.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, QPD, "isEnabled", "()Z", false));
        h.instructions.add(new InsnNode(IRETURN));
        h.instructions.add(nul);
        h.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
        h.instructions.add(new InsnNode(ICONST_0));
        h.instructions.add(new InsnNode(IRETURN));
        h.maxStack = 1; h.maxLocals = 1;
        node.methods.add(h);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok changed=" + changed);
    }
}
