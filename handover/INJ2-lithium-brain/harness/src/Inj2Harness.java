import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipFile;
import net.minecraft.client.web.mixin.WebMixin;

/**
 * INJ2: runs Webcraft beta.93's own Mixin runner (WebMixin.transform, from build/mod-engine/mixin-classes.zip) offline on
 * the class files the page gives mixins (engine-classes.zip: port/ = the port's view + port/classes.json changed lists,
 * top level = Mojang's 26.3 class files) with Lithium 0.25.3's Brain and SimpleBitStorage mixins.
 * usage: Inj2Harness <engine-classes.zip> <lithium.jar> <config dir> <out dir> <client|server> <config.json> <dotted class>...
 */
public final class Inj2Harness implements WebMixin.Host {
	private final ZipFile engine, lithium;
	private final Path configs;
	private final Map<String, List<String>> changed = new HashMap<>();
	static final List<String> LOG = new ArrayList<>();

	Inj2Harness(ZipFile engine, ZipFile lithium, Path configs) throws Exception {
		this.engine = engine;
		this.lithium = lithium;
		this.configs = configs;
		String json = new String(engine.getInputStream(engine.getEntry("port/classes.json")).readAllBytes(), "UTF-8");
		// shortcut: only the two classes this item needs are parsed from classes.json (full JSON parsing not needed here).
		for (String cls : new String[] {"net/minecraft/world/entity/ai/Brain", "net/minecraft/util/SimpleBitStorage"}) {
			int at = json.indexOf("\"" + cls + "\":");
			int open = json.indexOf("[[", at) + 2, close = json.indexOf("]", open);
			List<String> list = new ArrayList<>();
			for (String part : json.substring(open, close).split("\",\\s*\"")) {
				list.add(part.replace("\"", "").trim());
			}
			changed.put(cls, list);
		}
	}

	private static byte[] read(ZipFile zip, String name) {
		try {
			var entry = zip.getEntry(name);
			if (entry == null) return null;
			try (InputStream in = zip.getInputStream(entry)) {
				return in.readAllBytes();
			}
		} catch (Exception e) {
			throw new RuntimeException(e);
		}
	}

	@Override
	public byte[] classBytes(String n) {
		byte[] b = changed.containsKey(n) || isPort(n) ? read(engine, "port/" + n + ".class") : null;
		if (b == null) b = read(engine, n + ".class");
		if (b == null) b = read(lithium, n + ".class");
		if (b == null) {
			try (InputStream in = ClassLoader.getSystemResourceAsStream(n + ".class")) {
				b = in == null ? null : in.readAllBytes();
			} catch (Exception e) {
				b = null;
			}
		}
		return b;
	}

	private boolean isPort(String n) {
		return engine.getEntry("port/" + n + ".class") != null;
	}

	@Override
	public int developmentMode() {
		return 0;
	}

	@Override
	public byte[] officialBytes(String n) {
		return changed.containsKey(n) ? read(engine, n + ".class") : null;
	}

	@Override
	public String[] changed(String n) {
		List<String> c = changed.get(n);
		return c == null ? null : c.toArray(String[]::new);
	}

	@Override
	public byte[] resource(String path) {
		try {
			Path p = configs.resolve(path);
			if (Files.exists(p)) return Files.readAllBytes(p);
		} catch (Exception e) {
			return null;
		}
		return read(lithium, path);
	}

	@Override
	public Class<?> load(String name, boolean initialize) throws ClassNotFoundException {
		return Class.forName(name, initialize, Inj2Harness.class.getClassLoader());
	}

	@Override
	public void log(int level, String message, Throwable error) {
		String line = "[mixin log L" + level + "] " + message + (error == null ? "" : " :: " + error);
		LOG.add(line);
		System.out.println(line);
	}

	@Override
	public void failed(String target, String mixin, String config, Throwable error) {
		String line = "[LEFT OUT] target=" + target + " mixin=" + mixin + " config=" + config + " :: " + error;
		LOG.add(line);
		System.out.println(line);
	}

	public static void main(String[] a) throws Exception {
		ZipFile engine = new ZipFile(a[0]), lithium = new ZipFile(a[1]);
		Inj2Harness host = new Inj2Harness(engine, lithium, Path.of(a[2]));
		Path out = Path.of(a[3]);
		Files.createDirectories(out);
		WebMixin.start(host, a[4].equals("client"));
		WebMixin.addConfig(a[5], "lithium", org.spongepowered.asm.mixin.FabricUtil.COMPATIBILITY_LATEST);
		WebMixin.finish();
		for (int i = 6; i < a.length; i++) {
			String dotted = a[i], internal = dotted.replace('.', '/');
			byte[] in = host.classBytes(internal);
			System.out.println("== transform " + dotted + " (port view " + in.length + " bytes)");
			byte[] result = WebMixin.transform(dotted, in);
			String simple = internal.substring(internal.lastIndexOf('/') + 1);
			Files.write(out.resolve(simple + "-in.class"), in);
			Files.write(out.resolve(simple + "-out.class"), result);
			String[] restored = WebMixin.restored();
			System.out.println("   changed: " + (result != in));
			System.out.println("   restored (Mojang's bodies): " + (restored == null ? "none" : String.join(", ", restored)));
			if (restored != null) {
				// the same text the translator prints when restored() is set (see jvm_js_translator.js "fit Mojang's bodies")
				List<String> names = new ArrayList<>();
				for (String r : restored) names.add(r.indexOf(' ') < 0 ? r : r.substring(0, r.indexOf(' ')));
				System.out.println("   console equivalent: [mods] Mixins into " + internal + " fit Mojang's bodies, not the port's, for " + String.join(", ", names));
			}
		}
	}
}
