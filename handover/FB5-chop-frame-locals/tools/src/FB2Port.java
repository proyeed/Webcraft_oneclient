// FB2: builds the FB2 class files with ASM (from INJ1's mixin-classes-mf.jar).
//   mod-side (annotation only, handler bytecode untouched):
//     lithium    <in> <out>  Lithium no_air_counting ServerLevelMixin.runDelayedExplosionWithoutCountingBlocks: @At("RETURN") -> @At("TAIL")
//     debugify   <in> <out>  debugify mc224729 ChunkMapMixin.alwaysAccessibleChunkSave: method "saveChunkIfNeeded" -> [4-arg port overload, 2-arg]
//     zfastnoise <in> <out>  zfastnoise NoiseChunkGeneratorMixin.cancelLocking/cancelSetAdd: method += web263BuildTerrain(...)V
//   port-side (engine port class, mirrors FB2's port263 source edits):
//     living     <in> <out>  port LivingEntity.hurtServer: float originalDamage = damage (after the clamp), passed to both CriteriaTriggers
//     chunkmap   <in> <out>  port ChunkMap.lambda$scheduleUnload$0: budget check first, then remove, setLoaded(false), save(chunk) (Mojang's order)
//   deliberately broken variants (for the harness's negative checks):
//     lithium-broken (RETURN ordinal=0 = the hook's early return), living-broken (local named "originalDmg")
// usage: java -cp mixin-classes-mf.jar;cls FB2Port <mode> <in.class> <out.class> [engine-classes.zip]
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class FB2Port {
	static final String ENGINE = "C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-b93src\\build\\mod-engine\\engine-classes.zip";
	static ZipFile engine;

	public static void main(String[] a) throws Exception {
		String mode = a[0];
		byte[] in = Files.readAllBytes(Paths.get(a[1]));
		engine = new ZipFile(a.length > 3 ? a[3] : ENGINE);
		byte[] out;
		switch (mode) {
			case "lithium": out = ann(in, FB2Port::lithium); break;
			case "lithium-broken": out = ann(in, FB2Port::lithiumBroken); break;
			case "lithium-ord1": out = ann(in, n -> set(onlyAt(annotation(method(n, "runDelayedExplosionWithoutCountingBlocks"), INJECT)), "ordinal", 1)); break;
			case "debugify": out = ann(in, FB2Port::debugify); break;
			case "zfastnoise": out = ann(in, FB2Port::zfastnoise); break;
			case "living": out = living(in, "originalDamage"); break;
			case "living-broken": out = living(in, "originalDmg"); break;
			case "chunkmap": out = chunkmap(in); break;
			case "serverlevel": out = serverLevel(in); break;
			case "transplant": { // <engine port class> <out> <engine zip> <javac class> <method name>...
				ClassNode base = new ClassNode(), jc = new ClassNode();
				new ClassReader(in).accept(base, 0);
				new ClassReader(Files.readAllBytes(Paths.get(a[4]))).accept(jc, 0);
				Set<String> names = new HashSet<>(Arrays.asList(a).subList(5, a.length));
				int k = 0;
				for (int i = 0; i < base.methods.size(); i++) {
					MethodNode bm = base.methods.get(i);
					if (!names.contains(bm.name)) continue;
					for (MethodNode jm : jc.methods) if (jm.name.equals(bm.name) && jm.desc.equals(bm.desc)) { base.methods.set(i, jm); k++; }
				}
				System.out.println("transplanted " + k + " method(s)");
				ClassWriter w = new ClassWriter(0);
				base.accept(w);
				out = w.toByteArray();
				break;
			}
			case "fullframes": out = fullFrames(in, a.length > 4 ? a[4] : "explode"); break;
			default: throw new IllegalArgumentException(mode);
		}
		Files.write(Paths.get(a[2]), out);
		System.out.println(mode + ": " + in.length + " -> " + out.length + " bytes");
	}

	interface Edit { void apply(ClassNode n); }

	static byte[] ann(byte[] in, Edit e) {
		ClassNode n = new ClassNode();
		new ClassReader(in).accept(n, 0);
		e.apply(n);
		ClassWriter w = new ClassWriter(0);
		n.accept(w);
		return w.toByteArray();
	}

	static MethodNode method(ClassNode n, String name) {
		for (MethodNode m : n.methods) if (m.name.equals(name)) return m;
		throw new IllegalStateException("no method " + name + " in " + n.name);
	}

	static AnnotationNode annotation(MethodNode m, String desc) {
		for (List<AnnotationNode> l : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations))
			if (l != null) for (AnnotationNode x : l) if (x.desc.equals(desc)) return x;
		throw new IllegalStateException("no " + desc + " on " + m.name);
	}

	@SuppressWarnings("unchecked")
	static <T> T value(AnnotationNode a, String key) {
		for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(key)) return (T) a.values.get(i + 1);
		return null;
	}

	static void set(AnnotationNode a, String key, Object v) {
		for (int i = 0; i < a.values.size(); i += 2) if (a.values.get(i).equals(key)) { a.values.set(i + 1, v); return; }
		a.values.add(key); a.values.add(v);
	}

	static final String INJECT = "Lorg/spongepowered/asm/mixin/injection/Inject;", REDIRECT = "Lorg/spongepowered/asm/mixin/injection/Redirect;",
			MEV = "Lcom/llamalad7/mixinextras/injector/ModifyExpressionValue;";

	static AnnotationNode onlyAt(AnnotationNode inj) {
		List<AnnotationNode> at = value(inj, "at");
		if (at.size() != 1) throw new IllegalStateException("at count " + at.size());
		return at.get(0);
	}

	static void lithium(ClassNode n) {
		AnnotationNode at = onlyAt(annotation(method(n, "runDelayedExplosionWithoutCountingBlocks"), INJECT));
		if (!"RETURN".equals(value(at, "value"))) throw new IllegalStateException("at=" + value(at, "value"));
		set(at, "value", "TAIL");
	}

	static void lithiumBroken(ClassNode n) {
		AnnotationNode at = onlyAt(annotation(method(n, "runDelayedExplosionWithoutCountingBlocks"), INJECT));
		set(at, "ordinal", 0);
	}

	static void debugify(ClassNode n) {
		AnnotationNode a = annotation(method(n, "alwaysAccessibleChunkSave"), MEV);
		List<String> m = value(a, "method");
		if (!m.equals(List.of("saveChunkIfNeeded"))) throw new IllegalStateException("method=" + m);
		set(a, "method", new ArrayList<>(List.of(
				"saveChunkIfNeeded(Lnet/minecraft/server/level/ChunkHolder;JLjava/util/function/BooleanSupplier;)Z",
				"saveChunkIfNeeded(Lnet/minecraft/server/level/ChunkHolder;J)Z")));
	}

	static final String WEB263_BUILD_TERRAIN = "web263BuildTerrain(Lnet/minecraft/world/level/chunk/ChunkAccess;Lnet/minecraft/world/level/levelgen/Beardifier;"
			+ "Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/biome/BiomeManager;Ljava/util/Set;Lit/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap;)V";

	static void zfastnoise(ClassNode n) {
		for (String h : new String[] {"zenxarch$cancelLocking", "zenxarch$cancelSetAdd"}) {
			AnnotationNode a = annotation(method(n, h), REDIRECT);
			List<String> m = value(a, "method");
			if (m.size() != 1 || !m.get(0).startsWith("lambda$buildTerrain$0(")) throw new IllegalStateException(h + " method=" + m);
			List<String> nm = new ArrayList<>(m);
			nm.add(WEB263_BUILD_TERRAIN);
			set(a, "method", nm);
		}
	}

	// ---- port-side ----

	static byte[] living(byte[] in, String localName) throws Exception {
		ClassNode n = new ClassNode();
		new ClassReader(in).accept(n, 0);
		MethodNode m = null;
		for (MethodNode x : n.methods) if (x.name.equals("hurtServer") && x.desc.equals("(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/damagesource/DamageSource;F)Z")) m = x;
		// the clamp: FLOAD 3; FCONST_0; FCMPG; IFGE Lx; FCONST_0; FSTORE 3; Lx
		AbstractInsnNode clampEnd = null;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext()) {
			if (isVar(i, Opcodes.FLOAD, 3) && op(next(i)) == Opcodes.FCONST_0 && op(next(next(i))) == Opcodes.FCMPG && op(next(next(next(i)))) == Opcodes.IFGE) {
				JumpInsnNode j = (JumpInsnNode) next(next(next(i)));
				AbstractInsnNode s0 = next(j), s1 = next(s0);
				if (op(s0) == Opcodes.FCONST_0 && isVar(s1, Opcodes.FSTORE, 3) && nextReal(s1) == nextReal(j.label)) {
					if (clampEnd != null) throw new IllegalStateException("two clamps");
					clampEnd = j.label;
				}
			}
		}
		if (clampEnd == null) throw new IllegalStateException("clamp not found");
		int slot = m.maxLocals;
		LabelNode start = new LabelNode(), end = null;
		InsnList ins = new InsnList();
		ins.add(new VarInsnNode(Opcodes.FLOAD, 3));
		ins.add(new VarInsnNode(Opcodes.FSTORE, slot));
		ins.add(start);
		m.instructions.insert(clampEnd, ins);
		for (LocalVariableNode v : m.localVariables) if (v.name.equals("this")) end = v.end;
		m.localVariables.add(new LocalVariableNode(localName, "F", null, start, end, slot));
		m.maxLocals = slot + 1;
		// the two triggers: FLOAD 3; FLOAD 3; ILOAD 6; INVOKEVIRTUAL ...Trigger.trigger(...FFZ)V -> first FLOAD 3 = FLOAD slot
		int fixed = 0;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext()) {
			if (i instanceof MethodInsnNode mi && mi.name.equals("trigger") && mi.owner.startsWith("net/minecraft/advancements/triggers/") && mi.desc.endsWith("FFZ)V")) {
				AbstractInsnNode z = prev(mi), f2 = prev(z), f1 = prev(f2);
				if (op(z) != Opcodes.ILOAD || !isVar(f2, Opcodes.FLOAD, 3) || !isVar(f1, Opcodes.FLOAD, 3)) throw new IllegalStateException("trigger args at " + mi.owner);
				((VarInsnNode) f1).var = slot;
				fixed++;
			}
		}
		if (fixed != 2) throw new IllegalStateException("triggers fixed " + fixed);
		return writeWithFrames(n, in, m);
	}

	static byte[] chunkmap(byte[] in) throws Exception {
		ClassNode n = new ClassNode();
		new ClassReader(in).accept(n, 0);
		MethodNode m = method(n, "lambda$scheduleUnload$0");
		String CM = "net/minecraft/server/level/ChunkMap";
		// find: ALOAD 0; ALOAD chunk; ALOAD haveTime; ICONST_1; INVOKEVIRTUAL saveIfTime; ISTORE s
		MethodInsnNode call = null;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext())
			if (i instanceof MethodInsnNode mi && mi.owner.equals(CM) && mi.name.equals("saveIfTime")) { if (call != null) throw new IllegalStateException("two saveIfTime"); call = mi; }
		AbstractInsnNode c1 = prev(call), h = prev(c1), ch = prev(h), self = prev(ch), store = next(call);
		if (op(c1) != Opcodes.ICONST_1 || op(h) != Opcodes.ALOAD || op(ch) != Opcodes.ALOAD || !isVar(self, Opcodes.ALOAD, 0) || op(store) != Opcodes.ISTORE)
			throw new IllegalStateException("saveIfTime call shape");
		int haveTime = ((VarInsnNode) h).var, chunk = ((VarInsnNode) ch).var, status = ((VarInsnNode) store).var;
		// the deferral: (label) ILOAD s; IFGE Lok; <defer block> RETURN; Lok
		AbstractInsnNode lab = next(store);
		AbstractInsnNode ld = nextReal(store);
		JumpInsnNode ifge = (JumpInsnNode) next(ld);
		if (!isVar(ld, Opcodes.ILOAD, status) || ifge.getOpcode() != Opcodes.IFGE) throw new IllegalStateException("deferral shape");
		// replace "ALOAD0 ALOAD chunk ALOAD h ICONST_1 INVOKE ISTORE s ... ILOAD s IFGE Lok" by
		// "ALOAD h IFNULL Lok; ALOAD chunk INVOKEVIRTUAL ChunkAccess.isUnsaved()Z IFEQ Lok; ALOAD h INVOKEINTERFACE getAsBoolean IFNE Lok"
		InsnList pre = new InsnList();
		pre.add(new VarInsnNode(Opcodes.ALOAD, haveTime));
		pre.add(new JumpInsnNode(Opcodes.IFNULL, ifge.label));
		pre.add(new VarInsnNode(Opcodes.ALOAD, chunk));
		pre.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, "net/minecraft/world/level/chunk/ChunkAccess", "isUnsaved", "()Z", false));
		pre.add(new JumpInsnNode(Opcodes.IFEQ, ifge.label));
		pre.add(new VarInsnNode(Opcodes.ALOAD, haveTime));
		pre.add(new MethodInsnNode(Opcodes.INVOKEINTERFACE, "java/util/function/BooleanSupplier", "getAsBoolean", "()Z", true));
		pre.add(new JumpInsnNode(Opcodes.IFNE, ifge.label));
		m.instructions.insertBefore(self, pre);
		for (AbstractInsnNode x : new AbstractInsnNode[] {self, ch, h, c1, call, store, ld, ifge}) m.instructions.remove(x);
		// after the setLoaded(false) block, before "ILOAD s; IFLE": ALOAD 0; ALOAD chunk; INVOKEVIRTUAL save(ChunkAccess)Z; ISTORE s
		VarInsnNode use = null;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext())
			if (isVar(i, Opcodes.ILOAD, status)) { if (use != null) throw new IllegalStateException("two status uses"); use = (VarInsnNode) i; }
		if (op(next(use)) != Opcodes.IFLE) throw new IllegalStateException("status use shape");
		MethodInsnNode setLoaded = null;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null && i != use; i = i.getNext())
			if (i instanceof MethodInsnNode mi && mi.name.equals("setLoaded")) setLoaded = mi;
		if (setLoaded == null) throw new IllegalStateException("setLoaded before status use not found");
		LabelNode saveStart = new LabelNode();
		InsnList sv = new InsnList();
		sv.add(new VarInsnNode(Opcodes.ALOAD, 0));
		sv.add(new VarInsnNode(Opcodes.ALOAD, chunk));
		sv.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, CM, "save", "(Lnet/minecraft/world/level/chunk/ChunkAccess;)Z", false));
		sv.add(new VarInsnNode(Opcodes.ISTORE, status));
		sv.add(saveStart);
		m.instructions.insertBefore(use, sv);
		for (LocalVariableNode v : m.localVariables) if (v.index == status && v.desc.equals("I")) { v.name = "saved"; v.desc = "Z"; v.start = saveStart; }
		return writeWithFrames(n, in, m);
	}

	// port ServerLevel.explode: move the webExplosionHook block (GETSTATIC hook; IFNULL L; ...onExplosion; IFEQ L; RETURN; L)
	// from after the blockInteraction switch to the start of the method. The hook reads only parameters and the switch only
	// computes a value, so the order of effects is unchanged; the early RETURN then leaves no frame between the switch and
	// the explosion code (see HANDOVER: Mixin's Locals lost slots 17-21 at the final RETURN with the frame there).
	static byte[] serverLevel(byte[] in) throws Exception {
		ClassNode n = new ClassNode();
		new ClassReader(in).accept(n, 0);
		MethodNode m = null;
		for (MethodNode x : n.methods) if (x.name.equals("explode") && x.desc.endsWith("Lnet/minecraft/core/Holder;)V")) m = x;
		AbstractInsnNode first = null;
		for (AbstractInsnNode i = m.instructions.getFirst(); i != null; i = i.getNext())
			if (i instanceof FieldInsnNode f && f.name.equals("webExplosionHook")) { first = i; break; }
		JumpInsnNode ifnull = (JumpInsnNode) next(first);
		if (ifnull.getOpcode() != Opcodes.IFNULL) throw new IllegalStateException("hook shape");
		LabelNode after = ifnull.label;
		List<AbstractInsnNode> block = new ArrayList<>();
		for (AbstractInsnNode i = first; i != after; i = i.getNext()) block.add(i);
		AbstractInsnNode ret = prev(after);
		if (ret.getOpcode() != Opcodes.RETURN) throw new IllegalStateException("hook end " + ret.getOpcode());
		// the label before the block (start of LVT ranges) stays; drop frames/line numbers inside the block
		LabelNode start = (LabelNode) m.instructions.getFirst();
		InsnList moved = new InsnList();
		for (AbstractInsnNode i : block) { m.instructions.remove(i); if (!(i instanceof FrameNode) && !(i instanceof LineNumberNode)) moved.add(i); }
		LabelNode resume = new LabelNode();
		// re-point the two jumps to a label right after the moved block
		for (AbstractInsnNode i = moved.getFirst(); i != null; i = i.getNext()) if (i instanceof JumpInsnNode j && j.label == after) j.label = resume;
		moved.add(resume);
		m.instructions.insert(start, moved);
		return writeWithFrames(n, in, m);
	}

	// experiment: re-encode every CHOP frame of one method as a FULL frame (same locals), nothing else changed.
	static byte[] fullFrames(byte[] in, String name) {
		ClassNode exp = new ClassNode();
		new ClassReader(in).accept(exp, ClassReader.EXPAND_FRAMES);
		ClassNode n = new ClassNode();
		new ClassReader(in).accept(n, 0);
		MethodNode m = method(n, name), me = method(exp, name);
		List<FrameNode> ef = new ArrayList<>(), cf = new ArrayList<>();
		for (AbstractInsnNode i : me.instructions) if (i instanceof FrameNode f) ef.add(f);
		for (AbstractInsnNode i : m.instructions) if (i instanceof FrameNode f) cf.add(f);
		int changed = 0;
		for (int k = 0; k < cf.size(); k++) {
			FrameNode c = cf.get(k), e = ef.get(k);
			if (c.type == Opcodes.F_CHOP) {
				List<Object> loc = new ArrayList<>();
				for (Object o : e.local) loc.add(o instanceof LabelNode ? o : o); // expanded entries (labels map within me; none expected)
				FrameNode f = new FrameNode(Opcodes.F_FULL, loc.size(), loc.toArray(), e.stack.size(), e.stack.toArray());
				m.instructions.set(c, f);
				changed++;
			}
		}
		System.out.println("chop frames re-encoded as full: " + changed);
		ClassWriter w = new ClassWriter(0);
		n.accept(w);
		return w.toByteArray();
	}

	// Frames: compute them for the whole class with a hierarchy read from engine-classes.zip, then keep only the changed
	// method's frames and write every other method as it was read (so only the edited method differs).
	static byte[] writeWithFrames(ClassNode n, byte[] original, MethodNode changed) throws Exception {
		ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_FRAMES) {
			@Override protected String getCommonSuperClass(String t1, String t2) { return common(t1, t2); }
		};
		n.accept(cw);
		ClassNode framed = new ClassNode();
		new ClassReader(cw.toByteArray()).accept(framed, 0);
		MethodNode fm = null;
		for (MethodNode x : framed.methods) if (x.name.equals(changed.name) && x.desc.equals(changed.desc)) fm = x;
		ClassNode base = new ClassNode();
		new ClassReader(original).accept(base, 0);
		for (int i = 0; i < base.methods.size(); i++) {
			MethodNode x = base.methods.get(i);
			if (x.name.equals(changed.name) && x.desc.equals(changed.desc)) base.methods.set(i, fm);
		}
		ClassWriter w = new ClassWriter(0);
		base.accept(w);
		return w.toByteArray();
	}

	static final Map<String, String[]> INFO = new HashMap<>(); // name -> {super, isInterface}

	static String[] info(String name) {
		return INFO.computeIfAbsent(name, k -> {
			try {
				byte[] b = null;
				ZipEntry e = engine.getEntry("port/" + k + ".class");
				if (e == null) e = engine.getEntry(k + ".class");
				if (e != null) b = engine.getInputStream(e).readAllBytes();
				else try (InputStream s = ClassLoader.getSystemResourceAsStream(k + ".class")) { if (s != null) b = s.readAllBytes(); }
				if (b == null) return new String[] {"java/lang/Object", "false"};
				ClassReader r = new ClassReader(b);
				return new String[] {r.getSuperName(), String.valueOf((r.getAccess() & Opcodes.ACC_INTERFACE) != 0)};
			} catch (IOException x) { throw new UncheckedIOException(x); }
		});
	}

	static String common(String a, String b) {
		if (a.equals(b)) return a;
		if ("true".equals(info(a)[1]) || "true".equals(info(b)[1])) return "java/lang/Object";
		Set<String> up = new HashSet<>();
		for (String x = a; x != null; x = info(x)[0]) up.add(x);
		for (String x = b; x != null; x = info(x)[0]) if (up.contains(x)) return x;
		return "java/lang/Object";
	}

	static int op(AbstractInsnNode i) { return i == null ? -1 : i.getOpcode(); }
	static boolean isVar(AbstractInsnNode i, int opc, int var) { return i instanceof VarInsnNode v && v.getOpcode() == opc && v.var == var; }
	static AbstractInsnNode next(AbstractInsnNode i) { do i = i.getNext(); while (i != null && i.getOpcode() < 0 && !(i instanceof LabelNode)); return i; }
	static AbstractInsnNode prev(AbstractInsnNode i) { do i = i.getPrevious(); while (i != null && i.getOpcode() < 0); return i; }
	static AbstractInsnNode nextReal(AbstractInsnNode i) { do i = i.getNext(); while (i != null && i.getOpcode() < 0); return i; }
}

