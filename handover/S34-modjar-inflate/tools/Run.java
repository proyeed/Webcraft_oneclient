package net.minecraft.client.web.mods;

import java.io.File;
import java.io.PrintStream;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Desktop harness for S34. Runs the start-up sequence WebMods uses on every stored jar:
 * scanStorage -> ModJarInspector.inspect(name, bytes) for each jar (no clearUnzipCache between jars),
 * then runJavaModsBatch -> WebModDynamicRegistry.recordBlockstatePropertiesFromJar ->
 * ModJarInspector.extractBlockstateProperties(bytes, props) for each jar, then clearUnzipCache.
 *
 * usage: Run dump <jarDir> <out.txt>       full dump of every ModInfo field and every per-jar props map
 *        Run time <jarDir> <rounds>         wall time per round (inspect phase, blockstate phase)
 *        Run count <jarDir> <out.txt>       instrumented build only: per-caller inflate counts
 */
public final class Run {
	public static void main(final String[] args) throws Exception {
		File[] files = new File(args[1]).listFiles((d, n) -> n.toLowerCase().endsWith(".jar"));
		Arrays.sort(files, (a, b) -> a.getName().compareTo(b.getName()));
		List<String> names = new ArrayList<>();
		List<byte[]> jars = new ArrayList<>();
		for (File f : files) {
			names.add(f.getName());
			jars.add(Files.readAllBytes(f.toPath()));
		}
		switch (args[0]) {
			case "dump" -> {
				try (PrintStream out = new PrintStream(args[2], "UTF-8")) {
					oneRound(names, jars, out);
				}
			}
			case "count" -> {
				Class<?> probe = Class.forName("net.minecraft.client.web.mods.Probe");
				try (PrintStream out = new PrintStream(args[2] + ".dump", "UTF-8")) {
					oneRound(names, jars, out);
				}
				String rep = (String) probe.getMethod("report").invoke(null);
				Files.writeString(new File(args[2]).toPath(), rep);
				System.out.print(rep);
			}
			case "time" -> {
				int rounds = Integer.parseInt(args[2]);
				PrintStream sink = new PrintStream(java.io.OutputStream.nullOutputStream());
				for (int r = 0; r < rounds; r++) {
					long[] t = oneRound(names, jars, sink);
					System.out.printf("round %d: inspect %d ms, blockstates %d ms, total %d ms%n",
						r, t[0] / 1_000_000, t[1] / 1_000_000, (t[0] + t[1]) / 1_000_000);
				}
			}
			default -> throw new IllegalArgumentException(args[0]);
		}
	}

	private static void jar(final String n) {
		try {
			Class.forName("net.minecraft.client.web.mods.Probe").getField("jar").set(null, n);
		} catch (ReflectiveOperationException ignored) {
			// uninstrumented build
		}
	}

	private static void phase(final String p) {
		try {
			Class.forName("net.minecraft.client.web.mods.Probe").getField("phase").set(null, p);
		} catch (ReflectiveOperationException ignored) {
			// uninstrumented build
		}
	}

	static long[] oneRound(final List<String> names, final List<byte[]> jars, final PrintStream out) throws Exception {
		phase("inspect");
		long t0 = System.nanoTime();
		List<ModJarInspector.ModInfo> infos = new ArrayList<>();
		for (int i = 0; i < jars.size(); i++) {
			jar(names.get(i));
			infos.add(ModJarInspector.inspect(names.get(i), jars.get(i)));
		}
		long t1 = System.nanoTime();
		phase("blockstates");
		List<Map<String, Map<String, Set<String>>>> props = new ArrayList<>();
		for (int i = 0; i < jars.size(); i++) {
			byte[] jar = jars.get(i);
			jar(names.get(i));
			Map<String, Map<String, Set<String>>> p = new LinkedHashMap<>();
			ModJarInspector.extractBlockstateProperties(jar, p);
			props.add(p);
		}
		long t2 = System.nanoTime();
		ModJarInspector.clearUnzipCache();
		out.println("registry lookups " + WebModDynamicRegistry.calls);
		for (int i = 0; i < jars.size(); i++) {
			out.println("== " + names.get(i));
			dumpInfo(infos.get(i), out);
			out.println("  props " + props.get(i).size() + " " + props.get(i));
		}
		return new long[]{t1 - t0, t2 - t1};
	}

	private static void dumpInfo(final ModJarInspector.ModInfo info, final PrintStream out) throws Exception {
		if (info == null) {
			out.println("  info null");
			return;
		}
		for (Field f : info.getClass().getDeclaredFields()) {
			if (Modifier.isStatic(f.getModifiers())) {
				continue;
			}
			f.setAccessible(true);
			out.println("  " + f.getName() + " = " + f.get(info));
		}
	}
}
