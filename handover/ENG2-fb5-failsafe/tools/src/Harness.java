// FB1 copy of INJ1's offline harness (changed() reads port/classes.json[n][0] like the page; configs from a file; prints culprits via the FB1 WebMixin copy). Original: INJ1 offline harness: runs Webcraft's own WebMixin (b93 mixin-classes.zip, byte-equal to the b93-32 page's
// p-engine-mixins) on one target class, with the b93 engine's port/official class bytes (engine-classes.zip,
// byte-equal to the page's p-engine-classes) and the mod files of modcp.zip (ports already applied).
// usage: java -cp mixin-classes.zip;tools Harness client|server <target> <modcp.zip> <out.class> config=modid ...
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import net.minecraft.client.web.mixin.WebMixin;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.*;

public class Harness implements WebMixin.Host {
	static final String ENGINE = "C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-b93src\\build\\mod-engine\\engine-classes.zip";
	final Map<String, byte[]> engine = new HashMap<>(), mods = new HashMap<>();
	final URLClassLoaderLike loader;
	int failures;

	Harness(String modcp) throws IOException {
		read(ENGINE, engine);
		read(modcp, mods);
		// FB2: -Dfb2.engine / -Dfb2.mods = "zip/entry/path=C:\file.class;..." replace single entries (FB2 port classes)
		for (String[] o : new String[][] {{"fb2.engine", "e"}, {"fb2.mods", "m"}}) {
			String v = System.getProperty(o[0], "");
			for (String kv : v.split(";")) {
				if (kv.isEmpty()) continue;
				int i = kv.indexOf('=');
				byte[] b = Files.readAllBytes(Paths.get(kv.substring(i + 1)));
				(o[1].equals("e") ? engine : mods).put(kv.substring(0, i), b);
				System.out.println("[FB2 overlay] " + o[0] + " " + kv.substring(0, i) + " <- " + kv.substring(i + 1) + " (" + b.length + " bytes)");
			}
		}
		loader = new URLClassLoaderLike(mods, Harness.class.getClassLoader());
	}

	static void read(String zip, Map<String, byte[]> into) throws IOException {
		try (ZipFile z = new ZipFile(zip)) {
			for (Enumeration<? extends ZipEntry> e = z.entries(); e.hasMoreElements();) {
				ZipEntry entry = e.nextElement();
				if (!entry.isDirectory()) into.putIfAbsent(entry.getName(), z.getInputStream(entry).readAllBytes());
			}
		}
	}

	public byte[] classBytes(String name) {
		byte[] b = Boolean.getBoolean("inj1.official") ? null : engine.get("port/" + name + ".class");
		if (b == null) b = engine.get(name + ".class");
		if (b == null) b = mods.get(name + ".class");
		if (b == null) {
			try (InputStream in = ClassLoader.getSystemResourceAsStream(name + ".class")) {
				if (in != null) b = in.readAllBytes();
			} catch (IOException e) {
			}
		}
		return b;
	}

	public int developmentMode() { return 0; }

	public byte[] officialBytes(String name) {
		return engine.containsKey("port/" + name + ".class") ? engine.get(name + ".class") : null;
	}

	// shortcut: the page reads this list from engine-table.json; here a method counts as changed when the port's
	// code differs from Mojang's (Textifier text without line numbers), which is what the list records.
	static final Map<String, List<String>> CHANGED = new HashMap<>();
	public String[] changed(String name) {
		if (!engine.containsKey("port/" + name + ".class")) return null;
		List<String> l = CHANGED.get(name);
		return l == null ? new String[0] : l.toArray(String[]::new);
	}

	static Map<String, String> bodies(byte[] bytes) {
		ClassNode node = new ClassNode();
		new ClassReader(bytes).accept(node, ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES);
		Map<String, String> out = new LinkedHashMap<>();
		for (MethodNode m : node.methods) {
			Textifier t = new Textifier();
			m.accept(new TraceMethodVisitor(t));
			StringWriter w = new StringWriter();
			t.print(new PrintWriter(w));
			out.put(m.name + m.desc, w.toString());
		}
		return out;
	}

	public byte[] resource(String path) {
		String ov = System.getProperty("fb1.overlay");
		if (ov != null && Files.exists(Paths.get(ov, path))) {
			try { return Files.readAllBytes(Paths.get(ov, path)); } catch (IOException e) { throw new UncheckedIOException(e); }
		}
		byte[] b = mods.get(path);
		return b != null ? b : engine.get(path);
	}

	public Class<?> load(String name, boolean initialize) throws ClassNotFoundException {
		return Class.forName(name, initialize, loader);
	}

	public void log(int level, String message, Throwable error) {
		if (level <= 3 || Boolean.getBoolean("inj1.all") || message.contains("Critical") || message.contains("injection"))
			System.out.println("[log " + level + "] " + message + (error == null ? "" : " :: " + error));
	}

	public void failed(String target, String mixin, String config, Throwable error) {
		failures++;
		System.out.println("[FAILED] target=" + target + " mixin=" + mixin + " config=" + config + " :: " + error);
		for (Throwable c = error == null ? null : error.getCause(); c != null; c = c.getCause()) System.out.println("    cause " + c);
	}

	static final class URLClassLoaderLike extends ClassLoader {
		final Map<String, byte[]> files;
		URLClassLoaderLike(Map<String, byte[]> files, ClassLoader parent) { super(parent); this.files = files; }
		@Override protected Class<?> findClass(String name) throws ClassNotFoundException {
			byte[] b = files.get(name.replace('.', '/') + ".class");
			if (b == null) throw new ClassNotFoundException(name);
			return defineClass(name, b, 0, b.length);
		}
	}

	// FB5: print the ClassInfo frame metadata Mixin holds for the target's methods named in -Dfb5.methods
	static void fb5Frames(String when, String target) {
		String ms = System.getProperty("fb5.methods");
		if (ms == null) return;
		try {
			java.lang.reflect.Field f = org.spongepowered.asm.mixin.transformer.ClassInfo.class.getDeclaredField("cache");
			f.setAccessible(true);
			Map<?, ?> cache = (Map<?, ?>) f.get(null);
			String n = target.replace('.', '/');
			Object ci = cache.get(n);
			System.out.println("[FB5 frames] " + when + ": ClassInfo cached=" + (ci != null));
			if (ci == null) return;
			for (Object m : ((org.spongepowered.asm.mixin.transformer.ClassInfo) ci).getMethods()) {
				org.spongepowered.asm.mixin.transformer.ClassInfo.Method mm = (org.spongepowered.asm.mixin.transformer.ClassInfo.Method) m;
				if (!Arrays.asList(ms.split(",")).contains(mm.getName())) continue;
				System.out.println("[FB5 frames]   " + mm.getName() + mm.getDesc() + " " + mm.getFrames());
			}
		} catch (Throwable t) { System.out.println("[FB5 frames] " + t); }
	}

	public static void main(String[] args) throws Exception {
		// args: side target modcp outPrefix configsFile
		for (String l : Files.readAllLines(Paths.get(System.getProperty("fb1.changed")))) {
			String[] p = l.split("\t");
			CHANGED.computeIfAbsent(p[0], k -> new ArrayList<>()).add(p[1]);
		}
		Harness h = new Harness(args[2]);
		WebMixin.start(h, args[0].equals("client"));
		// FB2 experiment (-Dfb2.expand=true): Mixin reads class metadata with expanded frames (Option.CLASSREADER_EXPAND_FRAMES)
		if (Boolean.getBoolean("fb2.expand")) { org.spongepowered.asm.mixin.MixinEnvironment.getCurrentEnvironment().setOption(org.spongepowered.asm.mixin.MixinEnvironment.Option.CLASSREADER_EXPAND_FRAMES, true); System.out.println("[FB2 expand] CLASSREADER_EXPAND_FRAMES=true"); }
		for (String l : Files.readAllLines(Paths.get(args[4]))) {
			String[] kv = l.trim().split("=");
			if (kv.length == 2) WebMixin.addConfig(kv[0], kv[1], org.spongepowered.asm.mixin.FabricUtil.COMPATIBILITY_LATEST);
		}
		WebMixin.finish();
		String target = args[1];
		byte[] in = h.classBytes(target.replace('.', '/'));
		if (Boolean.getBoolean("fb5.truth")) { // FB5 oracle only: class metadata from expanded frames (correct CHOP arithmetic)
			ClassNode tn = new ClassNode(); new ClassReader(in).accept(tn, ClassReader.EXPAND_FRAMES);
			java.lang.reflect.Method fcn = org.spongepowered.asm.mixin.transformer.ClassInfo.class.getDeclaredMethod("fromClassNode", ClassNode.class); fcn.setAccessible(true); fcn.invoke(null, tn);
			System.out.println("[FB5 truth] ClassInfo from expanded frames");
		}
		fb5Frames("before transform", target);
		byte[] out = WebMixin.transform(target, in);
		fb5Frames("after transform", target);
		System.out.println("[result] transformed=" + (out != in) + " failures=" + h.failures + " restored=" + Arrays.toString(WebMixin.restored()));
		Files.write(Paths.get(args[3] + "-in.class"), in);
		Files.write(Paths.get(args[3] + "-out.class"), out);
		if (WebMixin.base() != null) Files.write(Paths.get(args[3] + "-base.class"), WebMixin.base());
	}
}