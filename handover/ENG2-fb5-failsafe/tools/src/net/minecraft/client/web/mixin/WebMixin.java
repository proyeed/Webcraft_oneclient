// minecraft-web by chiikabu (https://github.com/chiikabu)
package net.minecraft.client.web.mixin;

import com.llamalad7.mixinextras.MixinExtrasBootstrap;
import com.llamalad7.mixinextras.utils.ClassGenUtils;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.FabricUtil;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.extensibility.IMixinConfig;
import org.spongepowered.asm.mixin.extensibility.IMixinErrorHandler;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;
import org.spongepowered.asm.mixin.transformer.Config;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;
import org.spongepowered.asm.mixin.transformer.throwables.InvalidMixinException;
import org.spongepowered.asm.transformers.MixinClassWriter;

/** Runs the Mixin library on class files: configurations in, transformed classes out. */
public final class WebMixin {
	/** What the page supplies: the class files and resources of the game, its libraries and the mods. */
	public interface Host {
		byte[] classBytes(String internalName);

		/** Stable native FabricLoader mode (0 or 1), or -1 if the loader or callback classes may change. */
		int developmentMode();

		/** Mojang's own class file of a class this port patches; null for any other class. */
		byte[] officialBytes(String internalName);

		/** The methods of such a class that have the port's body in classBytes, as name and descriptor. */
		String[] changed(String internalName);

		byte[] resource(String path);

		Class<?> load(String name, boolean initialize) throws ClassNotFoundException;

		void log(int level, String message, Throwable error);

		/** A mixin that did not fit its target and was left out; target is null when it failed before any was tried. */
		void failed(String target, String mixin, String config, Throwable error);
	}

	static Host host;
	static boolean client;
	static IMixinTransformer transformer;
	private static final Map<String, String> MODS = new HashMap<>();
	private static final Map<String, Integer> COMPATIBILITY = new HashMap<>();
	private static final List<IMixinConfig> CONFIGS = new ArrayList<>();
	private static String[] edits;
	private static byte[] base;
	private static String[] restored;

	private WebMixin() {
	}

	public static void start(Host host, boolean client) {
		WebMixin.host = host;
		WebMixin.client = client;
		System.setProperty("mixin.bootstrapService", WebMixinService.Bootstrap.class.getName());
		System.setProperty("mixin.service", WebMixinService.class.getName());
		MixinBootstrap.init();
		Mixins.registerErrorHandlerClass(Errors.class.getName());
	}

	public static void addConfig(String name, String modId, int compatibility) {
		Mixins.addConfiguration(name);
		MODS.put(name, modId);
		COMPATIBILITY.put(name, compatibility);
	}

	public static void finish() throws ReflectiveOperationException {
		for (Config config : Mixins.getConfigs()) {
			CONFIGS.add(config.getConfig());
			String mod = MODS.get(config.getName());
			if (mod != null) {
				config.getConfig().decorate(FabricUtil.KEY_MOD_ID, mod);
				config.getConfig().decorate(FabricUtil.KEY_COMPATIBILITY, COMPATIBILITY.get(config.getName()));
			}
		}
		Method gotoPhase = MixinEnvironment.class.getDeclaredMethod("gotoPhase", MixinEnvironment.Phase.class);
		gotoPhase.setAccessible(true);
		gotoPhase.invoke(null, MixinEnvironment.Phase.INIT);
		gotoPhase.invoke(null, MixinEnvironment.Phase.DEFAULT);
		MixinExtrasBootstrap.init();
	}

	/** The classes the configurations change; mixins may still add helper classes of their own. */
	public static String[] targets() {
		List<String> result = new ArrayList<>();
		for (IMixinConfig config : CONFIGS) {
			result.addAll(config.getTargets());
		}
		return result.stream().distinct().sorted().toArray(String[]::new);
	}

	/** The packages mixins live in. Classes there get their last touch from Mixin too: bodies for static accessors. */
	public static String[] packages() {
		return CONFIGS.stream().map(IMixinConfig::getMixinPackage).distinct().sorted().toArray(String[]::new);
	}

	/**
	 * Applies the mixins of one class; the same array comes back when there are none. A mixin that does not fit gets
	 * Mojang's bodies for the methods it names, and when that does not help either it is left out and reported, so it
	 * cannot take those of other mods with it.
	 */
	public static byte[] transform(String name, byte[] bytes) {
		edits = restored = null;
		FRAMES_FROM.put(name, bytes);
		base = null;
		Official official = null;
		byte[] from = bytes;
		for (boolean looked = false;;) {
			try {
				byte[] result = apply(name, from);
				if (result != from && from != bytes) {
					base = from;
					restored = official.bodies();
				}
				return result == from ? bytes : result;
			} catch (Error error) {
				List<List<IMixinInfo>> lists = mixinsFor(name);
				IMixinInfo culprit = culprit(lists, error);
				if (culprit == null) {
					culprit = search(lists, name, from);
				}
				System.out.println("[FB1 culprit] " + name + " <- " + (culprit == null ? null : culprit.getConfig().getName() + ":" + culprit.getName()) + " :: " + String.valueOf(error).replace('\n', ' '));
				for (Throwable c = error.getCause(); c != null; c = c.getCause()) System.out.println("    [FB1 cause] " + String.valueOf(c).replace('\n', ' '));
				if (culprit == null) {
					throw error;
				}
				if (!looked) {
					looked = true;
					official = Official.of(name, bytes);
				}
				byte[] other = official == null ? null : official.with(culprit, error);
				if (other == null) {
					for (List<IMixinInfo> list : lists) {
						list.remove(culprit);
					}
					host.failed(name, culprit.getClassName(), culprit.getConfig().getName(), error);
					other = official == null ? null : official.without(culprit);
				}
				System.out.println("[FB1 step] official=" + (official != null) + " with/without -> " + (other != null) + (official == null ? "" : " now Mojang's: " + official.all()));
				if (other != null) {
					from = other;
				}
			}
		}
	}

	// FB5 (fix C): Mixin keeps one ClassInfo per class, with frame metadata (FrameData) read from the class bytes the
	// first time it was asked for. Locals.getLocalsAt pairs that metadata with the frames of the body being woven, by
	// index. When the retry swaps in Mojang's bodies the metadata still describes the port's bodies, so @Local and
	// LocalCapture could resolve a wrong local with no error. Before each apply, the frame metadata of every method is
	// rebuilt from the bytes about to be woven, read the way ClassInfo.forName reads them (as on Fabric Loader).
	static final boolean C_ON = !"false".equals(System.getProperty("fb5.c", "true"));
	// ENG2: the engine patch's fail-safe framesFrom, verbatim except: the fb5.truth/fb5.broken flag term, the
	// [FB5 frames] print, and ENG2 mutant switches (-Deng2.fail=gather|set|noeffect|second|log) that make one step throw.
	private static final Map<String, byte[]> FRAMES_FROM = new HashMap<>();
	private static final Map<String, Map<org.spongepowered.asm.mixin.transformer.ClassInfo.Method, Object>> FRAMES_FIRST = new HashMap<>();
	private static boolean framesOff;
	private static final String MUTANT = System.getProperty("eng2.fail", "");
	private static final Map<String, Integer> CALLS = new HashMap<>();

	private static void framesFrom(String name, byte[] bytes) {
		if (framesOff || FRAMES_FROM.get(name) == bytes) {
			return;
		}
		FRAMES_FROM.put(name, bytes);
		int call = CALLS.merge(name, 1, Integer::sum);
		java.util.List<org.spongepowered.asm.mixin.transformer.ClassInfo.Method> methods = new ArrayList<>();
		java.util.List<Object> fresh = new ArrayList<>();
		java.lang.reflect.Field frames;
		try {
			org.spongepowered.asm.mixin.transformer.ClassInfo info = org.spongepowered.asm.mixin.transformer.ClassInfo.forName(name);
			if (info == null) {
				return;
			}
			int flags = MixinEnvironment.getCurrentEnvironment().getOption(MixinEnvironment.Option.CLASSREADER_EXPAND_FRAMES) || Boolean.getBoolean("fb5.truth") || Boolean.getBoolean("fb5.broken") /* harness oracle / deliberately broken variant only */ ? ClassReader.EXPAND_FRAMES : 0;
			ClassNode node = new ClassNode();
			new ClassReader(bytes).accept(node, flags);
			java.lang.reflect.Method gather = org.spongepowered.asm.mixin.transformer.ClassInfo.Method.class.getDeclaredMethod("gatherFrames", org.objectweb.asm.tree.MethodNode.class);
			frames = org.spongepowered.asm.mixin.transformer.ClassInfo.Method.class.getDeclaredField("frames");
			gather.setAccessible(true);
			frames.setAccessible(true);
			for (org.objectweb.asm.tree.MethodNode m : node.methods) {
				org.spongepowered.asm.mixin.transformer.ClassInfo.Method method = info.findMethod(m.name, m.desc, org.spongepowered.asm.mixin.transformer.ClassInfo.INCLUDE_ALL);
				if (method != null && method.getOwner() == info) {
					if (MUTANT.equals("gather") || MUTANT.equals("log")) {
						throw new java.lang.reflect.InaccessibleObjectException("ENG2 mutant: gatherFrames refused");
					}
					methods.add(method);
					fresh.add(gather.invoke(method, m));
				}
			}
		} catch (Exception | LinkageError e) {
			framesFailed(name, e);
			return;
		}
		Map<org.spongepowered.asm.mixin.transformer.ClassInfo.Method, Object> first = FRAMES_FIRST.computeIfAbsent(name, k -> new HashMap<>());
		int n = 0;
		try {
			for (int i = 0; i < methods.size(); i++) {
				org.spongepowered.asm.mixin.transformer.ClassInfo.Method method = methods.get(i);
				if (!first.containsKey(method)) {
					first.put(method, frames.get(method));
				}
				if (MUTANT.equals("set") && i == methods.size() / 2) {
					throw new IllegalAccessException("ENG2 mutant: final field write refused half way");
				}
				if (MUTANT.equals("second") && call >= 2 && i == methods.size() / 2) {
					throw new IllegalAccessException("ENG2 mutant: final field write refused on a later retry");
				}
				if (!MUTANT.equals("noeffect")) {
					frames.set(method, fresh.get(i));
				}
				if (method.getFrames() != fresh.get(i)) {
					throw new IllegalStateException("ClassInfo.Method.frames kept its old value");
				}
				n++;
			}
		} catch (Exception | LinkageError e) {
			framesFailed(name, e);
			return;
		}
		if (Boolean.getBoolean("fb5.verbose") && n > 0) {
			System.out.println("[FB5 frames] " + name + ": frame metadata of " + n + " method(s) rebuilt from the bytes being woven");
		}
	}

	private static void framesFailed(String name, Throwable error) {
		framesOff = true;
		int back = 0;
		Map<org.spongepowered.asm.mixin.transformer.ClassInfo.Method, Object> first = FRAMES_FIRST.getOrDefault(name, Map.of());
		try {
			java.lang.reflect.Field frames = org.spongepowered.asm.mixin.transformer.ClassInfo.Method.class.getDeclaredField("frames");
			frames.setAccessible(true);
			for (Map.Entry<org.spongepowered.asm.mixin.transformer.ClassInfo.Method, Object> entry : first.entrySet()) {
				try {
					frames.set(entry.getKey(), entry.getValue());
					back++;
				} catch (Exception | LinkageError e) {
					// counted in the line below: it says how many methods kept rebuilt metadata
				}
			}
		} catch (Exception | LinkageError e) {
			// nothing can be put back; the line below says so
		}
		try {
			if (MUTANT.equals("log")) {
				throw new RuntimeException("ENG2 mutant: host log throws");
			}
			host.log(1, "Mixin frame metadata could not be rebuilt for " + name + " (" + error + "); " + back + " of "
					+ first.size() + " method(s) put back, and every class now keeps the frame metadata Mixin read first", null);
		} catch (RuntimeException e) {
			// a log line is never worth failing a transform for (level 1: the page prints levels 0-1, and 2 only with an error)
		}
	}

	private static byte[] apply(String name, byte[] bytes) {
		MixinEnvironment environment = MixinEnvironment.getCurrentEnvironment();
		if (!transformer.couldTransformClass(environment, name)) {
			return bytes;
		}
		if (C_ON) {
			framesFrom(name, bytes);
		}
		ClassNode node = new ClassNode();
		new ClassReader(bytes).accept(node, ClassReader.EXPAND_FRAMES);
		Edits before = new Edits(node);
		if (!transformer.transformClass(environment, name, node)) {
			return bytes;
		}
		edits = before.of(node);
		ClassWriter writer = new MixinClassWriter(ClassWriter.COMPUTE_MAXS);
		node.accept(writer);
		return writer.toByteArray();
	}

	/** What the last transform did to the methods of the class, see Edits. */
	public static String[] edits() {
		return edits;
	}

	/** What edits() compares with when it is not the class file transform was given: one with bodies of Mojang's. */
	public static byte[] base() {
		return base;
	}

	/** The methods that have Mojang's body in base(), and their lambdas: those with the method they belong to after a space. */
	public static String[] restored() {
		return restored;
	}

	/** Mixin's own lists of what applies to a class, one for each configuration. */
	@SuppressWarnings("unchecked")
	private static List<List<IMixinInfo>> mixinsFor(String name) {
		List<List<IMixinInfo>> result = new ArrayList<>();
		for (IMixinConfig config : CONFIGS) {
			if (!config.getTargets().contains(name)) {
				continue;
			}
			try {
				Method method = config.getClass().getMethod("getMixinsFor", String.class);
				method.setAccessible(true);
				result.add((List<IMixinInfo>) method.invoke(config, name));
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException(e);
			}
		}
		return result;
	}

	private static IMixinInfo culprit(List<List<IMixinInfo>> lists, Throwable error) {
		for (Throwable cause = error; cause != null; cause = cause.getCause()) {
			IMixinInfo named = cause instanceof InvalidMixinException invalid ? invalid.getMixin() : null;
			int length = 0;
			String message = String.valueOf(cause.getMessage());
			IMixinInfo found = null;
			for (List<IMixinInfo> list : lists) {
				for (IMixinInfo mixin : list) {
					if (mixin == named) {
						return mixin;
					}
					String text = mixin.getConfig().getName() + ":" + mixin.getName();
					if (text.length() > length && message.contains(text)) {
						length = text.length();
						found = mixin;
					}
				}
			}
			if (found != null) {
				return found;
			}
		}
		return null;
	}

	/** When an error does not say which mixin it is about: the first one the others do without. */
	private static IMixinInfo search(List<List<IMixinInfo>> lists, String name, byte[] bytes) {
		for (List<IMixinInfo> list : lists) {
			for (IMixinInfo mixin : new ArrayList<>(list)) {
				int index = list.indexOf(mixin);
				list.remove(index);
				try {
					apply(name, bytes);
					return mixin;
				} catch (Error e) {
					continue;
				} finally {
					list.add(index, mixin);
				}
			}
		}
		return null;
	}

	/** The classes MixinExtras wrote while transforming, by name. */
	public static Map<String, byte[]> extras() {
		return ClassGenUtils.getDefinitions();
	}

	/** A class the mixins made up themselves, such as an @Args holder; null when it is not one of those. */
	public static byte[] generate(String name) {
		return transformer.generateClass(MixinEnvironment.getCurrentEnvironment(), name);
	}

	static Collection<String> mods() {
		return MODS.values();
	}

	/** Lets Mixin go on without a mixin it cannot prepare; what goes wrong when applying is for transform to sort out. */
	public static final class Errors implements IMixinErrorHandler {
		@Override
		public ErrorAction onPrepareError(IMixinConfig config, Throwable error, IMixinInfo mixin, ErrorAction action) {
			host.failed(null, mixin == null ? null : mixin.getClassName(), config.getName(), error);
			return ErrorAction.WARN;
		}

		@Override
		public ErrorAction onApplyError(String target, Throwable error, IMixinInfo mixin, ErrorAction action) {
			return ErrorAction.ERROR;
		}
	}
}
