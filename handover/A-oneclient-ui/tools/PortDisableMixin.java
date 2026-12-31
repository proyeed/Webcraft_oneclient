import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Leaves a mixin class out under Webcraft: every injector's method target is pointed at a name that does
 * not exist, so the mixin loader reports "left out" (as it does for any non-fitting mixin) and the target
 * class keeps Webcraft's native code. Used for Polydium's OpenAL device-reuse mixins: the browser has no
 * ALC devices to keep open, and the transformed SoundEngine/Library reload threw AbstractMethodError
 * (Library$ChannelPool.cleanup), which failed the whole resource reload (GUI atlas never applied).
 * Usage: PortDisableMixin in.class out.class
 */
public class PortDisableMixin implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        int changed = 0;
        for (MethodNode m : node.methods) {
            for (List<AnnotationNode> list : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations)) {
                if (list == null) continue;
                for (AnnotationNode a : list) {
                    if (a.values == null) continue;
                    for (int i = 0; i < a.values.size(); i += 2)
                        if ("method".equals(a.values.get(i))) {
                            a.values.set(i + 1, new ArrayList<>(List.of("webcraft$notInBrowser")));
                            changed++;
                        }
                }
            }
        }
        if (changed == 0) throw new IllegalStateException("no injector targets in " + node.name);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " targets=" + changed);
    }
}
