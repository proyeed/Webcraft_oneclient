// FB3: prints, for every method of a woven class, the same-class methods it calls (INVOKE* and invokedynamic handle args),
// one line per method: "<name><desc>\t<callee1> <callee2> ...". Used by count.py to decide whether a merged handler is reached
// from a real (non-handler) method of the target.
import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class Refs {
	public static void main(String[] a) throws Exception {
		ClassNode n = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[0]))).accept(n, ClassReader.SKIP_FRAMES);
		StringBuilder out = new StringBuilder();
		for (MethodNode m : n.methods) {
			out.append(m.name).append(m.desc).append('\t');
			for (AbstractInsnNode i : m.instructions) {
				if (i instanceof MethodInsnNode mi && mi.owner.equals(n.name)) out.append(mi.name).append(mi.desc).append(' ');
				if (i instanceof InvokeDynamicInsnNode d)
					for (Object o : d.bsmArgs) if (o instanceof Handle h && h.getOwner().equals(n.name)) out.append(h.getName()).append(h.getDesc()).append(' ');
			}
			out.append('\n');
		}
		System.out.print(out);
	}
}
