// INJ1 offline harness: runs Webcraft's own WebMixin (b93 mixin-classes.zip, byte-equal to the b93-32 page's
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
	public String[] changed(String name) {
		byte[] port = engine.get("port/" + name + ".class"), off = engine.get(name + ".class");
		if (port == null || off == null) return null;
		Map<String, String> a = bodies(port), b = bodies(off);
		List<String> out = new ArrayList<>();
		for (Map.Entry<String, String> e : a.entrySet()) {
			if (b.containsKey(e.getKey()) && !b.get(e.getKey()).equals(e.getValue())) out.add(e.getKey());
		}
		return out.toArray(String[]::new);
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

	public static void main(String[] args) throws Exception {
		Harness h = new Harness(args[2]);
		WebMixin.start(h, args[0].equals("client"));
		for (int i = 4; i < args.length; i++) {
			String[] kv = args[i].split("=");
			WebMixin.addConfig(kv[0], kv[1], org.spongepowered.asm.mixin.FabricUtil.COMPATIBILITY_LATEST);
		}
		WebMixin.finish();
		for (String s : WebMixin.targets()) if (s.contains("OnlineServer") || s.contains("ServerPlayerGameMode")) System.out.println("[target] " + s);
		String target = args[1];
		byte[] in = h.classBytes(target.replace('.', '/'));
		byte[] out = WebMixin.transform(target, in);
		System.out.println("[result] transformed=" + (out != in) + " failures=" + h.failures + " restored=" + Arrays.toString(WebMixin.restored()));
		Files.write(Paths.get(args[3]), out);
	}
}
