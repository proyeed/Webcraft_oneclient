// FB4: offline copy of the b93-32 translator's dormant check (minified Ga/Ka = scanFabricBytecode/solelyFabricMixin,
// regexes Fa/Va/Ba = DORMANT_HANDLER_RE / DORMANT_ANY_MIXIN_RE / DORMANT_SAFE_OWNER_RE, copied from
// handover\HOOK1-dormant-hooks\out\dormant-source-b88.js.txt, same logic in b32L). Prints for each named method of a
// woven class whether it would count as "solely fabric-model-loading-api-v1" (parkable if a DORMANT_RULES key names it).
// shortcut: md._callSites (split call sites) are not modelled; ModelManager.reload / web263Reload have none in the harness.
// usage: java -cp mixin-classes-mf.jar;cls Dormant CLASS.class nameAndDesc...
import java.nio.file.*;
import java.util.regex.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class Dormant {
	static final Pattern HANDLER = Pattern.compile("^(?:handler|redirect|wrapOperation|wrapMethod|modify|modifyExpressionValue|modifyArg|modifyArgs|modifyVariable|modifyConstant|modifyReturnValue|modifyReceiver|wrapWithCondition|localvar|constant|args)\\$[a-z0-9]+\\$([^$]+)\\$");
	static final Pattern ANY_MIXIN = Pattern.compile("^(?!lambda\\$|access\\$|web\\$)[a-zA-Z0-9_]+\\$[a-z0-9]{4,}\\$");
	static final Pattern SAFE_OWNER = Pattern.compile("^(?:net/minecraft/|com/mojang/|java/|javax/|it/unimi/|org/joml/|com/google/|org/slf4j/|org/apache/|io/netty/|org/lwjgl/|org/jspecify/|com/ibm/|org/spongepowered/asm/mixin/|com/llamalad7/mixinextras/|net/fabricmc/fabric/|net/fabricmc/loader/)");

	public static void main(String[] a) throws Exception {
		ClassNode c = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[0]))).accept(c, 0);
		for (int k = 1; k < a.length; k++) {
			MethodNode m = null;
			for (MethodNode x : c.methods) if ((x.name + x.desc).equals(a[k])) m = x;
			int found = 0; String why = null;
			for (AbstractInsnNode n : m.instructions) {
				int op = n.getOpcode();
				if (op < 0xB6 || op > 0xB9) continue;
				MethodInsnNode mi = (MethodInsnNode) n;
				Matcher h = HANDLER.matcher(mi.name);
				if (h.find()) { if (!h.group(1).equals("fabric-model-loading-api-v1")) { why = "handler of " + h.group(1); break; } found++; continue; }
				if (ANY_MIXIN.matcher(mi.name).find()) { why = "other mixin member " + mi.name; break; }
				if (!mi.owner.equals(c.name) && !SAFE_OWNER.matcher(mi.owner).find()) { why = "unsafe owner " + mi.owner; break; }
			}
			boolean solely = why == null && found > 0;
			System.out.println(m.name + ": fabric-model-loading handler calls=" + found + " solelyFabric=" + solely + (why == null ? "" : " (" + why + ")"));
		}
	}
}
