// FB4: prints, for one method of a woven class, (1) every fabric-model-loading handler call in order with the call it
// wraps (the invoke right before it for @ModifyExpressionValue, the invoke right after it for @ModifyArg, ARETURN for
// @ModifyReturnValue, method start for @Inject HEAD) and what feeds its arguments, and (2) the whole body as
// normalised text (handler unique-ids, lambda owner names and labels renamed) for a diff.
// usage: java -cp mixin-classes-mf.jar;cls Seq CLASS.class methodNameAndDesc OUT_PREFIX
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.*;

public class Seq {
	public static void main(String[] a) throws Exception {
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[0]))).accept(node, ClassReader.SKIP_FRAMES);
		MethodNode m = null;
		for (MethodNode x : node.methods) if ((x.name + x.desc).equals(a[1])) m = x;
		if (m == null) throw new IllegalStateException("no " + a[1]);
		List<String> seq = new ArrayList<>();
		AbstractInsnNode[] in = m.instructions.toArray();
		int real = 0;
		for (int i = 0; i < in.length; i++) {
			if (in[i].getOpcode() < 0) continue;
			real++;
			if (!(in[i] instanceof MethodInsnNode mi) || !mi.name.contains("$fabric-model-loading-api-v1$")) continue;
			String h = mi.name.replaceAll("^([a-zA-Z]+)\\$[a-z0-9]+\\$", "$1\\$ID\\$");
			String before = describe(prevReal(in, i)), after = describe(nextReal(in, i));
			String ctx = "after " + before;
			if (h.startsWith("modifyExpressionValue")) ctx = "wraps result of " + before;
			else if (h.startsWith("modifyReturnValue")) ctx = "wraps returned value, then " + after;
			else if (h.startsWith("modify$")) ctx = "@ModifyArg on " + describe(prevReal(in, i)) + ", result feeds " + after;
			else if (h.startsWith("handler$")) ctx = "@Inject at insn #" + real + " (args loaded: " + loads(in, i) + ")";
			seq.add(h + "  <- " + ctx);
		}
		Textifier t = new Textifier();
		m.accept(new TraceMethodVisitor(t));
		StringWriter w = new StringWriter();
		t.print(new PrintWriter(w));
		String body = w.toString()
				.replaceAll("([a-zA-Z]+)\\$[a-z0-9]{3,}\\$fabric-model-loading-api-v1\\$", "$1\\$ID\\$fabric-model-loading-api-v1\\$")
				.replaceAll("lambda\\$(reload|web263Reload)\\$(\\d+)", "lambda\\$BODY\\$$2");
		Files.write(Paths.get(a[2] + ".seq.txt"), seq);
		Files.writeString(Paths.get(a[2] + ".body.txt"), body);
		System.out.println("== " + a[0].replaceAll(".*[\\\\/]", "") + " " + m.name + ": " + seq.size() + " fabric-model-loading handler calls");
		for (String s : seq) System.out.println("  " + s);
	}

	static boolean shuffle(AbstractInsnNode n) { int o = n.getOpcode(); return n instanceof VarInsnNode || o == Opcodes.SWAP || (o >= Opcodes.POP && o <= Opcodes.DUP2_X2); }
	static AbstractInsnNode prevReal(AbstractInsnNode[] in, int i) { for (int j = i - 1; j >= 0; j--) if (in[j].getOpcode() >= 0 && !shuffle(in[j])) return in[j]; return null; }
	static AbstractInsnNode nextReal(AbstractInsnNode[] in, int i) { for (int j = i + 1; j < in.length; j++) if (in[j].getOpcode() >= 0 && !(in[j] instanceof VarInsnNode)) return in[j]; return null; }

	static String loads(AbstractInsnNode[] in, int i) {
		List<String> l = new ArrayList<>();
		for (int j = i - 1; j >= 0 && l.size() < 8; j--) {
			if (in[j].getOpcode() < 0) continue;
			if (in[j] instanceof VarInsnNode v) l.add(0, "slot" + v.var);
			else if (in[j] instanceof TypeInsnNode || in[j].getOpcode() == Opcodes.DUP || in[j] instanceof LdcInsnNode || in[j] instanceof InsnNode || in[j] instanceof MethodInsnNode && ((MethodInsnNode) in[j]).name.equals("<init>")) l.add(0, Printer.OPCODES[in[j].getOpcode()].toLowerCase());
			else break;
		}
		return String.join(",", l);
	}

	static String describe(AbstractInsnNode n) {
		if (n == null) return "?";
		if (n instanceof MethodInsnNode mi) return mi.owner.replaceAll(".*/", "") + "." + mi.name + "#" + Printer.OPCODES[n.getOpcode()].toLowerCase();
		if (n instanceof InvokeDynamicInsnNode d) return "invokedynamic " + d.name + " -> " + (d.bsmArgs.length > 1 ? String.valueOf(d.bsmArgs[1]).replaceAll("lambda\\$(reload|web263Reload)\\$", "lambda\\$BODY\\$").replaceAll(" \\(.*", "") : "");
		return Printer.OPCODES[n.getOpcode()].toLowerCase();
	}
}
