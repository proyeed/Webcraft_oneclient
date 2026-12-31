// FB2 debug: what Mixin's Locals.getLocalsAt sees at each RETURN of a method. usage: LocTest <class> <method name>
import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.spongepowered.asm.util.Locals;

public class LocTest {
	public static void main(String[] a) throws Exception {
		net.minecraft.client.web.mixin.WebMixin.start(new Harness(System.getProperty("np")), false);
		if (Boolean.getBoolean("expand")) org.spongepowered.asm.mixin.MixinEnvironment.getCurrentEnvironment().setOption(org.spongepowered.asm.mixin.MixinEnvironment.Option.CLASSREADER_EXPAND_FRAMES, true);
		ClassNode n = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[0]))).accept(n, ClassReader.EXPAND_FRAMES);
		for (MethodNode m : n.methods) {
			if (!m.name.equals(a[1])) continue;
			int idx = 0;
			for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext(), idx++) {
				if (Boolean.getBoolean("all") && i.getOpcode() >= 0 || i.getOpcode() >= Opcodes.IRETURN && i.getOpcode() <= Opcodes.RETURN || (a.length > 2 && i instanceof MethodInsnNode mi && mi.name.equals(a[2]))) {
					StringBuilder b = new StringBuilder("insn " + idx + " op " + i.getOpcode() + ":");
					try {
						LocalVariableNode[] l = Locals.getLocalsAt(n, m, i, org.spongepowered.asm.mixin.FabricUtil.COMPATIBILITY_LATEST);
						for (int k = Integer.getInteger("from", 0); k < l.length; k++) b.append(' ').append(k).append('=').append(l[k] == null ? "-" : l[k].name);
					} catch (Throwable t) { b.append(" ERROR ").append(t); }
					System.out.println(b);
				}
			}
		}
	}
}
