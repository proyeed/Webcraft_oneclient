import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyCompose 3.0.10 render.GpuBackend: its GpuDeviceAccessor / GlDeviceAccessor mixins cannot fit Webcraft's
 * RenderPearl GpuDevice (no "backend" field, no com.mojang.blaze3d.opengl.GlDevice), so backendObject() was null
 * and detect() answered OPENGL. That sent PolyCompose down raw-OpenGL paths that Webcraft does not have
 * (OffscreenTarget's FBO-id check, GpuWarmup's glGetInteger, GlGpuTimer queries).
 * Now getKind() answers OTHER and isVulkan() answers true ("structural" device API, no raw GL ids), so the
 * render/blaze paths (RenderPearl command encoders only) are used. isVulkanMod() is unchanged.
 * Usage: PortGpuBackend in.class out.class
 */
public class PortGpuBackend implements Opcodes {
    static final String GB = "org/polyfrost/compose/minecraft/render/GpuBackend";
    static final String K = GB + "$Kind";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        int changed = 0;
        for (MethodNode m : node.methods) {
            boolean kind = m.name.equals("getKind") && m.desc.equals("()L" + K + ";");
            boolean vk = m.name.equals("isVulkan") && m.desc.equals("()Z");
            if (!kind && !vk) continue;
            m.instructions.clear(); m.tryCatchBlocks.clear();
            if (m.localVariables != null) m.localVariables.clear();
            if (kind) { m.instructions.add(new FieldInsnNode(GETSTATIC, K, "OTHER", "L" + K + ";")); m.instructions.add(new InsnNode(ARETURN)); }
            else { m.instructions.add(new InsnNode(ICONST_1)); m.instructions.add(new InsnNode(IRETURN)); }
            m.maxStack = 1; m.maxLocals = 0;
            changed++;
        }
        if (changed != 2) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok changed=" + changed);
    }
}
