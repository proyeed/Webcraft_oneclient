// INJ1 port writer: changes only injector annotations of two mod mixins so they fit Webcraft 26.3's port bodies
// (and still Mojang's, if another mixin ever makes Webcraft restore those). Handler code is copied unchanged.
// usage: java -cp mixin-classes-mf.jar;cls PortInj1 protocol|architectury IN.class OUT.class
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class PortInj1 {
	public static void main(String[] a) throws Exception {
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(node, 0);
		int changed = 0;
		for (MethodNode m : node.methods) {
			if (a[0].equals("protocol") && m.name.equals("markAsIncompatibleIfModsAreWrong")) {
				AnnotationNode an = find(m.visibleAnnotations, "Lorg/spongepowered/asm/mixin/injection/ModifyArg;");
				// 26.3 port: Mojang's lambda$extractContent$2()V (setState(SUCCESSFUL|INCOMPATIBLE)) is the port's
				// lambda$extractContent$3()V; Mojang's name is kept as a second selector for a restored body.
				set(an, "method", new ArrayList<>(List.of("lambda$extractContent$3()V", "lambda$extractContent$2()V")));
				changed++;
			}
			if (a[0].equals("architectury") && m.name.equals("onBreak")) {
				AnnotationNode an = find(m.visibleAnnotations, "Lorg/spongepowered/asm/mixin/injection/Inject;");
				// 26.3 port: destroyBlock keeps BlockState in slot 2 and BlockEntity in slot 3 (Mojang: 5 and 2), so
				// CAPTURE_FAILHARD's slot order no longer fits. Capture the same two locals by type with MixinExtras
				// @Local instead: one of each is live at getBlock() ordinal 0 in both bodies.
				remove(an, "locals");
				Type[] args = Type.getArgumentTypes(m.desc);
				if (!args[2].getDescriptor().equals("Lnet/minecraft/world/level/block/entity/BlockEntity;")
						|| !args[3].getDescriptor().equals("Lnet/minecraft/world/level/block/state/BlockState;")) throw new IllegalStateException(m.desc);
				@SuppressWarnings("unchecked") List<AnnotationNode>[] p = new List[args.length];
				if (m.invisibleParameterAnnotations != null) System.arraycopy(m.invisibleParameterAnnotations, 0, p, 0, args.length);
				for (int i = 2; i <= 3; i++) {
					if (p[i] == null) p[i] = new ArrayList<>();
					p[i].add(new AnnotationNode("Lcom/llamalad7/mixinextras/sugar/Local;"));
				}
				m.invisibleParameterAnnotations = p; // CLASS retention, as Fabric API writes @Local
				m.invisibleAnnotableParameterCount = args.length;
				changed++;
			}
		}
		if (changed != 1) throw new IllegalStateException("changed " + changed);
		ClassWriter w = new ClassWriter(0);
		node.accept(w);
		Files.write(Paths.get(a[2]), w.toByteArray());
		System.out.println("wrote " + a[2]);
	}

	static AnnotationNode find(List<AnnotationNode> list, String desc) {
		for (AnnotationNode an : list) if (an.desc.equals(desc)) return an;
		throw new IllegalStateException("no " + desc);
	}

	static void set(AnnotationNode an, String key, Object value) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) { an.values.set(i + 1, value); return; }
		throw new IllegalStateException("no " + key);
	}

	static void remove(AnnotationNode an, String key) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) { an.values.remove(i); an.values.remove(i); return; }
		throw new IllegalStateException("no " + key);
	}
}
