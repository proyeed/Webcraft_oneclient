import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Makes named void methods return at once. Usage: PortNoop in.class out.class name1,name2
 * Used for PolyCompose 3.0.10 warmup.Warmup.start(): the warm-up loads classes on a "background" thread (which the
 * browser JVM runs on the game thread), and its GPU step relies on 26.2 GpuDevice.precompilePipeline and on
 * PostChainAccessor, which Webcraft's PostChain does not carry. On v29 the GPU step failed in a loop (31,000 log lines
 * a minute) and slowed the menu to a few frames a second. Everything it warms is still loaded on first use.
 */
public class PortNoop implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        Set<String> names = new HashSet<>(Arrays.asList(args[2].split(",")));
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!names.contains(m.name) || !m.desc.endsWith(")V") || m.instructions.size() == 0) continue;
            m.instructions.clear(); m.tryCatchBlocks.clear();
            if (m.localVariables != null) m.localVariables.clear();
            m.instructions.add(new InsnNode(RETURN));
            m.maxStack = 0;
            changed++;
        }
        if (changed != names.size()) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " noop=" + changed);
    }
}
