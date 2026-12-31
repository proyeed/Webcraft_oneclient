import java.util.ArrayList;
import java.util.List;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Type;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.FieldInsnNode;
import org.objectweb.asm.tree.FieldNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.TypeInsnNode;

/**
 * S33: runs inside the real Webcraft translator (offline harness). For each class file (latin1 string, one char per
 * byte): ASM read (EXPAND_FRAMES) -> ClassNode -> ClassWriter(COMPUTE_MAXS), the same steps WebMixin.apply runs
 * around Mixin, and String.replace(char,char) over every name and descriptor in it, in several char pairs and in an
 * interleaved order that makes the same string meet different pairs. One line per class: name, hash of the written
 * bytes, hash of all replace results, number of replace calls.
 */
public final class S33Probe {
	static long fnv(long h, byte[] b) {
		for (byte x : b) { h ^= (x & 0xff); h *= 0x100000001b3L; }
		return h;
	}

	static long fnv(long h, String s) {
		for (int i = 0; i < s.length(); i++) { h ^= s.charAt(i); h *= 0x100000001b3L; }
		h ^= 0x1f; h *= 0x100000001b3L;
		return h;
	}

	static final char[][] PAIRS = { { '/', '.' }, { '.', '/' }, { '$', '.' }, { '/', '/' }, { 'L', '\u00e9' }, { ';', '\u0000' },
			{ '\u00e9', 'L' }, { '/', '$' } };
	static long calls;

	static long rep(long h, String s) {
		for (char[] p : PAIRS) {
			String r = s.replace(p[0], p[1]);
			calls++;
			h = fnv(h, r);
			String back = r.replace(p[1], p[0]);
			calls++;
			h = fnv(h, back);
		}
		String dotted = s.replace('/', '.');
		String again = dotted.replace('.', '/');
		calls += 2;
		return fnv(fnv(h, dotted), again);
	}

	public static String run(String[] in, int mode) {
		StringBuilder out = new StringBuilder();
		long total = 0;
		int rounds = mode == 1 ? 3 : 1;
		for (int round = 0; round < rounds; round++) {
			for (String text : in) {
				byte[] bytes = new byte[text.length()];
				for (int i = 0; i < bytes.length; i++) bytes[i] = (byte) text.charAt(i);
				ClassNode node = new ClassNode();
				String line;
				try {
					new ClassReader(bytes).accept(node, mode >= 16 ? mode - 16 : ClassReader.EXPAND_FRAMES);
					ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_MAXS);
					node.accept(writer);
					long hb = fnv(0xcbf29ce484222325L, writer.toByteArray());
					calls = 0;
					long hr = 0xcbf29ce484222325L;
					List<String> names = new ArrayList<>();
					names.add(node.name);
					if (node.superName != null) names.add(node.superName);
					names.addAll(node.interfaces);
					for (FieldNode f : node.fields) { names.add(f.name); names.add(f.desc); }
					for (MethodNode m : node.methods) {
						names.add(m.name + m.desc);
						for (AbstractInsnNode insn : m.instructions) {
							if (insn instanceof MethodInsnNode c) { names.add(c.owner); names.add(c.owner + "." + c.name + c.desc); }
							else if (insn instanceof FieldInsnNode f) { names.add(f.owner + "." + f.name + ":" + f.desc); }
							else if (insn instanceof TypeInsnNode t) { names.add(t.desc); }
						}
					}
					for (String s : names) hr = rep(hr, s);
					// the same strings again, now mostly cache hits in the new version
					for (String s : names) hr = rep(hr, s);
					hr = fnv(hr, Type.getInternalName(S33Probe.class));
					hr = fnv(hr, Type.getInternalName(ClassNode.class));
					hr = fnv(hr, Type.getDescriptor(String.class));
					total += calls;
					int insns = 0;
					for (MethodNode m : node.methods) insns += m.instructions.size();
					line = node.name + " " + Long.toHexString(hb) + " " + Long.toHexString(hr) + " " + calls
							+ (mode == 2 || mode >= 16 ? " m" + node.methods.size() + " f" + node.fields.size() + " i" + insns + " n" + names.size() + " b" + writer.toByteArray().length : "");
				} catch (RuntimeException e) {
					line = "ERR " + node.name + " " + e;
				}
				if (round == 0) out.append(line).append('\n');
			}
		}
		out.append("total replace calls ").append(total).append('\n');
		return out.toString();
	}
}
