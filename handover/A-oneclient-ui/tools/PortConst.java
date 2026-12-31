import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Makes one boolean method return a constant. Usage: PortConst in.class out.class methodName methodDesc true|false
 *
 * Used for polycompose-core 3.0.10 text.McFonts.isMinecraft(String): PolyCompose rasterizes its TrueType UI fonts
 * (Inter etc.) with LWJGL's native STBTruetype, which Webcraft's browser runtime does not have (the class is
 * soft-stubbed, so every glyph page came out empty and all UI text was invisible). Answering true routes every font
 * through PolyCompose's own Minecraft-font path (McFonts/McFontQueue -> GuiGraphics text), which Webcraft draws.
 * shortcut: text uses the Minecraft font instead of OneClient's TrueType faces; a pure-Java STBTruetype stand-in
 * would restore the exact typography.
 */
public class PortConst implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.equals(args[2]) || !m.desc.equals(args[3])) continue;
            m.instructions.clear(); m.tryCatchBlocks.clear();
            if (m.localVariables != null) m.localVariables.clear();
            m.instructions.add(new InsnNode(Boolean.parseBoolean(args[4]) ? ICONST_1 : ICONST_0));
            m.instructions.add(new InsnNode(IRETURN));
            m.maxStack = 1;
            changed++;
        }
        if (changed != 1) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + "." + args[2] + " -> " + args[4]);
    }
}
