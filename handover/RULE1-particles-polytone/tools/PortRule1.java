// RULE1 port writer (ASM). Changes only the injector annotation of particle_core's own handler; the handler code is untouched.
// usage: java -cp mixin-classes-mf.jar;pcls PortRule1 <kind> IN.class OUT.class
//   pg-particle_core : @ModifyConstant(method="<init>", constant={16384}) -> {1024, 256, 16384}
//                      1024 = Webcraft 26.3 port ParticleGroup normal-mode queue size, 256 = its low-memory size
//                      (WEB263_LOW_MEM: minecraft.lowmem or web263.lowmemCull), 16384 = Mojang's (kept so the handler still fits a
//                      restored Mojang <init>). The port <init> has no 16384; each of 1024 and 256 occurs once.
//   mut-no256        : {1024, 16384} (= FB3's entry; low-memory branch not targeted) -> must be caught by check_rule1.py
//   mut-257          : {1024, 257, 16384} (wrong low-memory value) -> must be caught
//   mut-only256      : {256} (normal branch lost) -> must be caught
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class PortRule1 {
	static final String MODIFY_CONSTANT = "Lorg/spongepowered/asm/mixin/injection/ModifyConstant;", CONSTANT = "Lorg/spongepowered/asm/mixin/injection/Constant;";

	public static void main(String[] a) throws Exception {
		String kind = a[0];
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(node, 0);
		int changed = 0;
		for (MethodNode m : node.methods) {
			if (!m.name.equals("particle_core_modifyParticleMaxCount")) continue;
			AnnotationNode mc = find(m, MODIFY_CONSTANT);
			@SuppressWarnings("unchecked") List<Object> cs = (List<Object>) get(mc, "constant");
			if (cs.size() != 1 || !Integer.valueOf(16384).equals(get((AnnotationNode) cs.get(0), "intValue"))) throw new IllegalStateException("not the mod's original constant list: " + cs.size());
			int[] want;
			switch (kind) {
			case "pg-particle_core": want = new int[] {1024, 256, 16384}; break;
			case "mut-no256": want = new int[] {1024, 16384}; break;
			case "mut-257": want = new int[] {1024, 257, 16384}; break;
			case "mut-only256": want = new int[] {256}; break;
			default: throw new IllegalArgumentException(kind);
			}
			cs.clear();
			for (int v : want) { AnnotationNode c = new AnnotationNode(CONSTANT); c.values = new ArrayList<>(List.of("intValue", v)); cs.add(c); }
			changed++;
		}
		if (changed != 1) throw new IllegalStateException("changed " + changed);
		ClassWriter w = new ClassWriter(0);
		node.accept(w);
		Files.write(Paths.get(a[2]), w.toByteArray());
		System.out.println(kind + " changed=" + changed + " -> " + a[2]);
	}

	static AnnotationNode find(MethodNode m, String desc) {
		for (AnnotationNode n : m.visibleAnnotations) if (n.desc.equals(desc)) return n;
		throw new IllegalStateException("no " + desc + " on " + m.name);
	}

	static Object get(AnnotationNode n, String key) {
		for (int i = 0; i < n.values.size(); i += 2) if (n.values.get(i).equals(key)) return n.values.get(i + 1);
		return null;
	}
}
