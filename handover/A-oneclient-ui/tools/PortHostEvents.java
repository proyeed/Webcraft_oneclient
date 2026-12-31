import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyCompose 3.0.10 platform.HostEvents.postFrameEnd(): due delayed frame tasks were dropped with
 * Iterator.remove() on a ConcurrentLinkedQueue. In Webcraft's browser JVM that iterator's remove() does not remove the
 * entry, so every task queued with afterFrames() ran again on every later frame (seen as GpuWarmup stepping its index
 * to 31,000+ and logging an exception per frame). The entry is now removed with ConcurrentLinkedQueue.remove(Object)
 * instead, which has the same effect on the JDK.
 * Usage: PortHostEvents in.class out.class
 */
public class PortHostEvents implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        String delayedT = node.name + "$Delayed";
        int changed = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("postFrameEnd")) continue;
            int entryLocal = -1;
            for (AbstractInsnNode insn : m.instructions.toArray()) {
                if (insn instanceof TypeInsnNode t && t.getOpcode() == CHECKCAST && t.desc.equals(delayedT)) {
                    AbstractInsnNode n = t.getNext();
                    while (n != null && n.getOpcode() < 0) n = n.getNext();
                    if (n instanceof VarInsnNode v && v.getOpcode() == ASTORE) entryLocal = v.var;
                }
                if (insn instanceof MethodInsnNode mi && mi.owner.equals("java/util/Iterator") && mi.name.equals("remove") && mi.desc.equals("()V")) {
                    if (entryLocal < 0) throw new IllegalStateException("entry local not found");
                    InsnList r = new InsnList();
                    r.add(new InsnNode(POP));
                    r.add(new FieldInsnNode(GETSTATIC, node.name, "delayed", "Ljava/util/concurrent/ConcurrentLinkedQueue;"));
                    r.add(new VarInsnNode(ALOAD, entryLocal));
                    r.add(new MethodInsnNode(INVOKEVIRTUAL, "java/util/concurrent/ConcurrentLinkedQueue", "remove", "(Ljava/lang/Object;)Z", false));
                    r.add(new InsnNode(POP));
                    m.instructions.insertBefore(mi, r);
                    m.instructions.remove(mi);
                    m.maxStack = Math.max(m.maxStack, 2);
                    changed++;
                }
            }
        }
        if (changed != 1) throw new IllegalStateException("changed=" + changed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok HostEvents.postFrameEnd removes with ConcurrentLinkedQueue.remove(Object)");
    }
}
