// FB3 port writer (ASM). Mod mixins: changes injector annotations so they fit Webcraft 26.3's port bodies; the only handler
// code changes are (a) fabric-renderer beforeLoopCompile gets web263Compile's leading Results parameter (every local slot >= 1
// moves up by one, instructions otherwise unchanged) and (b) polydium fluidFromState takes the port's BlockState.getFluidState()
// call's shape. Engine: "erd-engine" rewrites the port EntityRenderDispatcher (harness proof of the port263 source patch).
// usage: java -cp mixin-classes-mf.jar;cls PortFb3 <kind> IN.class OUT.class
//   kinds: erd-fabric erd-modernfix sc-fabric sc-modernfix pg-particle_core cl-polydium erd-engine
//          broken-sc-fabric (retargets beforeLoopCompile WITHOUT the Results parameter: must be caught)
//          broken-pg (Constant 1025: must be caught)
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class PortFb3 {
	static final String INJECT = "Lorg/spongepowered/asm/mixin/injection/Inject;", REDIRECT = "Lorg/spongepowered/asm/mixin/injection/Redirect;",
			MODIFY_CONSTANT = "Lorg/spongepowered/asm/mixin/injection/ModifyConstant;", WRAP_OP = "Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;",
			RESULTS = "Lnet/minecraft/client/renderer/chunk/SectionCompiler$Results;";

	public static void main(String[] a) throws Exception {
		String kind = a[0];
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(node, kind.equals("erd-engine") ? ClassReader.EXPAND_FRAMES : 0);
		int changed = 0;
		for (MethodNode m : node.methods) {
			switch (kind) {
			case "erd-fabric":
				if (m.name.equals("createArmorRenderers")) { set(find(m, INJECT), "method", List.of("web263LoadRenderers")); changed++; }
				break;
			case "erd-modernfix":
				if (m.name.equals("setRendererField")) { set(find(m, REDIRECT), "method", List.of("web263LoadRenderers")); changed++; }
				break;
			case "sc-fabric":
			case "broken-sc-fabric":
				if (m.name.equals("beforeLoopCompile")) {
					set(find(m, INJECT), "method", List.of("web263Compile"));
					if (kind.equals("sc-fabric")) addLeadingParam(m, RESULTS, "results");
					changed++;
				}
				if (m.name.equals("tesselateBlockProxy")) { set(find(m, REDIRECT), "method", List.of("web263Compile")); changed++; }
				break;
			case "sc-modernfix":
				if (m.name.equals("fastBetweenClosed")) { set(find(m, REDIRECT), "method", List.of("web263Compile")); changed++; }
				break;
			case "pg-particle_core":
			case "broken-pg":
				if (m.name.equals("particle_core_modifyParticleMaxCount")) {
					AnnotationNode c = (AnnotationNode) ((List<?>) get(find(m, MODIFY_CONSTANT), "constant")).get(0);
					if (!Integer.valueOf(16384).equals(get(c, "intValue"))) throw new IllegalStateException("intValue");
					// 26.3 port <init>: WEB263_LOW_MEM ? 256 : 1024 instead of Mojang's 16384. 1024 is the normal-mode value.
					// Mojang's 16384 is kept as a second @Constant (as INJ1 kept Mojang's selector), so the handler still
					// fits if another mixin ever makes Webcraft restore Mojang's <init>. The port's <init> has no 16384.
					set(c, "intValue", kind.equals("pg-particle_core") ? 1024 : 1025);
					if (kind.equals("pg-particle_core")) {
						AnnotationNode mojang = new AnnotationNode("Lorg/spongepowered/asm/mixin/injection/Constant;");
						mojang.values = new ArrayList<>(List.of("intValue", 16384));
						@SuppressWarnings("unchecked") List<Object> cs = (List<Object>) get(find(m, MODIFY_CONSTANT), "constant");
						cs.add(mojang);
					}
					changed++;
				}
				break;
			case "cl-polydium":
				if (m.name.equals("polydium$fluidFromState")) { portFluidFromState(m); changed++; }
				break;
			case "erd-engine":
				if (m.name.equals("web263LoadRenderers") || m.name.equals("web263GetOrRefreshRenderer")) { keepMutableMap(m); changed++; }
				break;
			default:
				throw new IllegalArgumentException(kind);
			}
		}
		int want = Map.of("sc-fabric", 2, "broken-sc-fabric", 2, "erd-engine", 2).getOrDefault(kind, 1);
		if (changed != want) throw new IllegalStateException("changed " + changed + " want " + want);
		ClassWriter w = new ClassWriter(0);
		node.accept(w);
		Files.write(Paths.get(a[2]), w.toByteArray());
		System.out.println("wrote " + a[2] + " (" + kind + ", " + changed + " methods)");
	}

	// web263Compile(Results, SectionPos, Region, VertexSorting, Pack) has Mojang compile's four args after a leading Results, so a
	// callback that takes the target's args needs that Results first. Shift every local slot >= 1 by one (Results is one slot).
	static void addLeadingParam(MethodNode m, String desc, String name) {
		if ((m.access & Opcodes.ACC_STATIC) != 0) throw new IllegalStateException("static");
		m.desc = "(" + desc + m.desc.substring(1);
		if (m.signature != null) m.signature = "(" + desc + m.signature.substring(1);
		for (AbstractInsnNode i : m.instructions) {
			if (i instanceof VarInsnNode v && v.var >= 1) v.var++;
			if (i instanceof IincInsnNode v && v.var >= 1) v.var++;
		}
		LabelNode start = null, end = null;
		for (LocalVariableNode l : m.localVariables) { if (l.index >= 1) l.index++; if (l.index == 0) { start = l.start; end = l.end; } }
		m.localVariables.add(1, new LocalVariableNode(name, desc, null, start, end, 1));
		m.maxLocals++;
		m.invisibleParameterAnnotations = prepend(m.invisibleParameterAnnotations);
		m.visibleParameterAnnotations = prepend(m.visibleParameterAnnotations);
		if (m.invisibleParameterAnnotations != null) m.invisibleAnnotableParameterCount = m.invisibleParameterAnnotations.length;
		if (m.visibleParameterAnnotations != null) m.visibleAnnotableParameterCount = m.visibleParameterAnnotations.length;
	}

	@SuppressWarnings("unchecked")
	static List<AnnotationNode>[] prepend(List<AnnotationNode>[] p) {
		if (p == null) return null;
		List<AnnotationNode>[] out = new List[p.length + 1];
		System.arraycopy(p, 0, out, 1, p.length);
		return out;
	}

	// Port doAnimateTick reads `state.getFluidState()` (BlockState slot 14) where Mojang reads `level.getFluidState(pos)`.
	// Same handler logic on the port's call: isDebug ? original.call(receiver) : state.getFluidState().
	static void portFluidFromState(MethodNode m) {
		String BS = "Lnet/minecraft/world/level/block/state/BlockState;", FS = "Lnet/minecraft/world/level/material/FluidState;",
				OP = "Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;";
		if (!m.desc.equals("(Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/core/BlockPos;" + OP + BS + ")" + FS)) throw new IllegalStateException(m.desc);
		AnnotationNode wrap = find(m, WRAP_OP);
		AnnotationNode at = (AnnotationNode) ((List<?>) get(wrap, "at")).get(0);
		set(at, "target", "Lnet/minecraft/world/level/block/state/BlockState;getFluidState()Lnet/minecraft/world/level/material/FluidState;");
		m.desc = "(" + BS + OP + BS + ")" + FS;
		m.signature = "(" + BS + "Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation<" + FS + ">;" + BS + ")" + FS;
		// parameter annotations: old [ , , , @Local(ordinal=0)] -> new [ , , @Local(ordinal=0)]
		List<AnnotationNode>[] old = m.invisibleParameterAnnotations;
		@SuppressWarnings("unchecked") List<AnnotationNode>[] p = new List[3];
		p[2] = old[3];
		m.invisibleParameterAnnotations = p;
		m.invisibleAnnotableParameterCount = 3;
		LabelNode start = new LabelNode(), notDebug = new LabelNode(), end = new LabelNode();
		InsnList c = new InsnList();
		c.add(start);
		c.add(new VarInsnNode(Opcodes.ALOAD, 0));
		c.add(new TypeInsnNode(Opcodes.CHECKCAST, "net/minecraft/client/multiplayer/ClientLevel"));
		c.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, "net/minecraft/client/multiplayer/ClientLevel", "isDebug", "()Z", false));
		c.add(new JumpInsnNode(Opcodes.IFEQ, notDebug));
		c.add(new VarInsnNode(Opcodes.ALOAD, 2));
		c.add(new InsnNode(Opcodes.ICONST_1));
		c.add(new TypeInsnNode(Opcodes.ANEWARRAY, "java/lang/Object"));
		c.add(new InsnNode(Opcodes.DUP));
		c.add(new InsnNode(Opcodes.ICONST_0));
		c.add(new VarInsnNode(Opcodes.ALOAD, 1));
		c.add(new InsnNode(Opcodes.AASTORE));
		c.add(new MethodInsnNode(Opcodes.INVOKEINTERFACE, "com/llamalad7/mixinextras/injector/wrapoperation/Operation", "call", "([Ljava/lang/Object;)Ljava/lang/Object;", true));
		c.add(new TypeInsnNode(Opcodes.CHECKCAST, "net/minecraft/world/level/material/FluidState"));
		c.add(new InsnNode(Opcodes.ARETURN));
		c.add(notDebug);
		c.add(new FrameNode(Opcodes.F_SAME, 0, null, 0, null));
		c.add(new VarInsnNode(Opcodes.ALOAD, 3));
		c.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, "net/minecraft/world/level/block/state/BlockState", "getFluidState", "()" + FS, false));
		c.add(new InsnNode(Opcodes.ARETURN));
		c.add(end);
		m.instructions = c;
		m.tryCatchBlocks = new ArrayList<>();
		m.localVariables = new ArrayList<>(List.of(
				new LocalVariableNode("this", "Lorg/polyfrost/polydium/mixin/client/perf/MixinAnimateTickFluid;", null, start, end, 0),
				new LocalVariableNode("receiver", BS, null, start, end, 1),
				new LocalVariableNode("original", OP, "Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation<" + FS + ">;", start, end, 2),
				new LocalVariableNode("state", BS, null, start, end, 3)));
		m.maxLocals = 4;
		m.maxStack = 5;
	}

	// Engine port EntityRenderDispatcher: keep the map createEntityRenderers returns (modernfix's lazy EntityRendererMap) and copy
	// only an ImmutableMap (Mojang's own) into a HashMap so webDynamicEntityRenderersHook can add to it. Same for the late refresh.
	static void keepMutableMap(MethodNode m) {
		AbstractInsnNode newHash = null;
		for (AbstractInsnNode i : m.instructions)
			if (i.getOpcode() == Opcodes.NEW && ((TypeInsnNode) i).desc.equals("java/util/HashMap")) { newHash = i; break; }
		if (newHash == null) throw new IllegalStateException("no new HashMap in " + m.name);
		// pattern: NEW HashMap; DUP; <load source>...; INVOKESPECIAL HashMap.<init>(Map); ASTORE 3
		AbstractInsnNode dup = newHash.getNext();
		AbstractInsnNode init = dup.getNext();
		List<AbstractInsnNode> source = new ArrayList<>();
		while (!(init instanceof MethodInsnNode mi && mi.getOpcode() == Opcodes.INVOKESPECIAL && mi.owner.equals("java/util/HashMap"))) { source.add(init); init = init.getNext(); }
		VarInsnNode store = (VarInsnNode) init.getNext();
		if (dup.getOpcode() != Opcodes.DUP || store.getOpcode() != Opcodes.ASTORE || store.var != 3) throw new IllegalStateException("shape " + m.name);
		m.instructions.remove(newHash);
		m.instructions.remove(dup);
		m.instructions.remove(init);
		// now: <load source>; ASTORE 3   -> append: ALOAD 3; INSTANCEOF ImmutableMap; IFEQ L; NEW HashMap; DUP; ALOAD 3; INVOKESPECIAL; ASTORE 3; L: frame
		LabelNode keep = new LabelNode();
		InsnList c = new InsnList();
		c.add(new VarInsnNode(Opcodes.ALOAD, 3));
		c.add(new TypeInsnNode(Opcodes.INSTANCEOF, "com/google/common/collect/ImmutableMap"));
		c.add(new JumpInsnNode(Opcodes.IFEQ, keep));
		c.add(new TypeInsnNode(Opcodes.NEW, "java/util/HashMap"));
		c.add(new InsnNode(Opcodes.DUP));
		c.add(new VarInsnNode(Opcodes.ALOAD, 3));
		c.add(new MethodInsnNode(Opcodes.INVOKESPECIAL, "java/util/HashMap", "<init>", "(Ljava/util/Map;)V", false));
		c.add(new VarInsnNode(Opcodes.ASTORE, 3));
		c.add(keep);
		Object[] locals = m.name.equals("web263LoadRenderers")
				? new Object[] { "net/minecraft/client/renderer/entity/EntityRenderDispatcher", "net/minecraft/server/packs/resources/ResourceManager", "net/minecraft/client/renderer/entity/EntityRendererProvider$Context", "java/util/Map" }
				: new Object[] { "net/minecraft/client/renderer/entity/EntityRenderDispatcher", "net/minecraft/world/entity/EntityType", "net/minecraft/client/renderer/entity/EntityRenderer", "java/util/Map" };
		c.add(new FrameNode(Opcodes.F_NEW, locals.length, locals, 0, new Object[0]));
		m.instructions.insert(store, c);
		m.maxStack = Math.max(m.maxStack, 3);
	}

	static AnnotationNode find(MethodNode m, String desc) {
		for (AnnotationNode an : m.visibleAnnotations) if (an.desc.equals(desc)) return an;
		throw new IllegalStateException("no " + desc + " on " + m.name);
	}

	static Object get(AnnotationNode an, String key) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) return an.values.get(i + 1);
		throw new IllegalStateException("no " + key);
	}

	static void set(AnnotationNode an, String key, Object value) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) { an.values.set(i + 1, value instanceof List<?> l ? new ArrayList<>(l) : value); return; }
		throw new IllegalStateException("no " + key);
	}
}
