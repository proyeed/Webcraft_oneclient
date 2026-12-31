package net.minecraft.client.web.mods;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.PrintStream;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.zip.CRC32;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * RL2 desktop harness. Runs the start-up order on the stored jars:
 *   fold:    scanStorage(null)       -> per jar: writes reading, fresh copy of the bytes, inspect, then clearUnzipCache
 *   install: scanStorage(preloaded)  -> per jar: writes reading, fresh copy, inspect; then
 *            runJavaModsBatch        -> extractBlockstateProperties on install's arrays; then clearUnzipCache
 * The old build calls inspect (as b93-34s does); the other builds call inspectStored with the
 * StoredModWrites reading, exactly as the patched scanStorage does. Output: install's ModInfo dump and
 * blockstate maps (what WebMods keeps), plus counts when the build is instrumented.
 * usage: Seq real <jarDir> <out.txt>   |   Seq change <out.txt>   |   Seq time <jarDir> <rounds>
 */
public final class Seq {
	static Method inspectStored;
	static Method generation;

	public static void main(final String[] args) throws Exception {
		try {
			inspectStored = ModJarInspector.class.getMethod("inspectStored", String.class, byte[].class, long.class);
			Class<?> w = Class.forName("net.minecraft.client.web.mods.StoredModWrites");
			generation = w.getMethod("generation");
		} catch (ReflectiveOperationException old) {
			inspectStored = null;
		}
		switch (args[0]) {
			case "real" -> real(args[1], args[2]);
			case "change" -> change(args[1]);
			case "time" -> time(args[1], Integer.parseInt(args[2]));
			default -> throw new IllegalArgumentException(args[0]);
		}
	}

	static void watch() throws Exception {
		if (inspectStored != null) Class.forName("net.minecraft.client.web.mods.StoredModWrites").getMethod("startWatching").invoke(null);
	}

	static void touch(final String p) throws Exception {
		if (inspectStored != null) Class.forName("net.minecraft.client.web.mods.StoredModWrites").getMethod("touched", String.class).invoke(null, p);
	}

	static ModJarInspector.ModInfo scanOne(final String name, final byte[] stored) throws Exception {
		if (inspectStored == null) {
			return ModJarInspector.inspect(name, stored.clone());
		}
		long writes = (Long) generation.invoke(null);       // read before the file, as scanStorage does
		byte[] bytes = stored.clone();                       // WebSaves.readFile returns a fresh array
		return (ModJarInspector.ModInfo) inspectStored.invoke(null, name, bytes, writes);
	}

	static void phase(final String p) {
		try { Class.forName("net.minecraft.client.web.mods.Probe").getField("phase").set(null, p); } catch (ReflectiveOperationException ignored) { }
	}

	static String report() {
		try { return (String) Class.forName("net.minecraft.client.web.mods.Probe").getMethod("report").invoke(null); } catch (ReflectiveOperationException e) { return "(uninstrumented)\n"; }
	}

	static List<Object[]> load(final String dir) throws Exception {
		File[] files = new File(dir).listFiles((d, n) -> n.toLowerCase().endsWith(".jar"));
		Arrays.sort(files, (a, b) -> a.getName().compareTo(b.getName()));
		List<Object[]> out = new ArrayList<>();
		for (File f : files) out.add(new Object[]{f.getName(), Files.readAllBytes(f.toPath())});
		return out;
	}

	/** One start: fold scan, then install scan + blockstate scan. Returns {foldNs, installNs, blockNs}. */
	static long[] start(final List<Object[]> jars, final PrintStream out) throws Exception {
		phase("fold");
		long t0 = System.nanoTime();
		for (Object[] j : jars) scanOne((String) j[0], (byte[]) j[1]);
		ModJarInspector.clearUnzipCache();
		long t1 = System.nanoTime();
		phase("install");
		List<ModJarInspector.ModInfo> infos = new ArrayList<>();
		List<byte[]> arrays = new ArrayList<>();
		for (Object[] j : jars) {
			String name = (String) j[0];
			if (inspectStored == null) {
				byte[] b = ((byte[]) j[1]).clone();
				arrays.add(b);
				infos.add(ModJarInspector.inspect(name, b));
			} else {
				long writes = (Long) generation.invoke(null);
				byte[] b = ((byte[]) j[1]).clone();
				arrays.add(b);
				infos.add((ModJarInspector.ModInfo) inspectStored.invoke(null, name, b, writes));
			}
		}
		long t2 = System.nanoTime();
		phase("blockstates");
		List<Map<String, Map<String, Set<String>>>> props = new ArrayList<>();
		for (byte[] b : arrays) {
			Map<String, Map<String, Set<String>>> p = new LinkedHashMap<>();
			ModJarInspector.extractBlockstateProperties(b, p);
			props.add(p);
		}
		long t3 = System.nanoTime();
		ModJarInspector.clearUnzipCache();
		if (out != null) {
			for (int i = 0; i < jars.size(); i++) {
				out.println("== " + jars.get(i)[0]);
				dumpInfo(infos.get(i), out);
				out.println("  props " + props.get(i).size() + " " + props.get(i));
			}
		}
		return new long[]{t1 - t0, t2 - t1, t3 - t2};
	}

	static void real(final String dir, final String outFile) throws Exception {
		List<Object[]> jars = load(dir);
		watch();
		try (PrintStream out = new PrintStream(outFile, "UTF-8")) {
			start(jars, out);
		}
		System.out.print(report());
	}

	static void time(final String dir, final int rounds) throws Exception {
		List<Object[]> jars = load(dir);
		watch();
		for (int r = 0; r < rounds; r++) {
			long[] t = start(jars, null);
			System.out.printf("round %d: fold %d ms, install inspect %d ms, blockstates %d ms%n", r, t[0] / 1_000_000, t[1] / 1_000_000, t[2] / 1_000_000);
		}
	}

	/** Same-length jars that differ in content: a write between the scans must give the new file's result. */
	static void change(final String outFile) throws Exception {
		byte[] a = jar("aaaa"), b = jar("bbbb");
		if (a.length != b.length || Arrays.equals(a, b)) throw new IllegalStateException("synthetic jars");
		StringBuilder log = new StringBuilder();
		int fails = 0;
		String expectB = dump(ModJarInspector.inspect("m.jar", b.clone()));
		String expectA = dump(ModJarInspector.inspect("m.jar", a.clone()));
		// 1. before the tracker is installed (-1): never reused
		ModJarInspector.ModInfo u1 = scanOne("u.jar", a), u2 = scanOne("u.jar", a);
		boolean unwatchedReuse = u1 == u2;
		log.append("unwatched: same object ").append(unwatchedReuse).append('\n');
		if (unwatchedReuse && inspectStored != null) fails++;
		watch();
		// 2. fold sees A; a write to the file; install sees B (same length)
		scanOne("m.jar", a);
		touch("/config/mods/m.jar");
		String got = dump(scanOne("m.jar", b));
		boolean ok2 = got.equals(expectB);
		log.append("write between scans, same length: result equals inspect(new bytes) ").append(ok2).append('\n');
		if (!ok2) fails++;
		// 3. a write elsewhere does not end the proof: reuse happens, result still equals inspect(B)
		ModJarInspector.ModInfo r1 = scanOne("m.jar", b);
		touch("/config/options.txt");
		ModJarInspector.ModInfo r2 = scanOne("m.jar", b);
		boolean reused = r1 == r2;
		boolean ok3 = dump(r2).equals(expectB);
		log.append("no write to the folder: reused ").append(reused).append(", equals inspect ").append(ok3).append('\n');
		if (!ok3 || (inspectStored != null && !reused)) fails++;
		// 4. the stored entry is per file name: another name never takes it
		String got4 = dump(scanOne("n.jar", a));
		boolean ok4 = got4.equals(dump(ModJarInspector.inspect("n.jar", a.clone())));
		log.append("other name: equals inspect ").append(ok4).append('\n');
		if (!ok4) fails++;
		// 5. same name, back to A after a write: A's result
		touch("/config/mods/m.jar");
		boolean ok5 = dump(scanOne("m.jar", a)).equals(expectA);
		log.append("write, back to old bytes: equals inspect ").append(ok5).append('\n');
		if (!ok5) fails++;
		log.append(fails == 0 ? "RESULT PASS\n" : "RESULT FAIL (" + fails + ")\n");
		Files.writeString(new File(outFile).toPath(), log.toString());
		System.out.print(log);
	}

	static byte[] jar(final String id) throws Exception {
		ByteArrayOutputStream bo = new ByteArrayOutputStream();
		try (ZipOutputStream z = new ZipOutputStream(bo)) {
			stored(z, "fabric.mod.json", ("{\"schemaVersion\":1,\"id\":\"" + id + "\",\"version\":\"1.0\",\"name\":\"" + id + "\"}").getBytes(StandardCharsets.UTF_8));
			stored(z, id.equals("aaaa") ? "assets/x/a.png" : "data/xy/b.json", new byte[]{1, 2, 3});
		}
		return bo.toByteArray();
	}

	static void stored(final ZipOutputStream z, final String n, final byte[] d) throws Exception {
		ZipEntry e = new ZipEntry(n);
		e.setMethod(ZipEntry.STORED);
		e.setSize(d.length);
		CRC32 c = new CRC32();
		c.update(d);
		e.setCrc(c.getValue());
		e.setTime(0);
		z.putNextEntry(e);
		z.write(d);
		z.closeEntry();
	}

	static String dump(final ModJarInspector.ModInfo info) throws Exception {
		ByteArrayOutputStream bo = new ByteArrayOutputStream();
		PrintStream p = new PrintStream(bo, true, "UTF-8");
		dumpInfo(info, p);
		return bo.toString(StandardCharsets.UTF_8);
	}

	static void dumpInfo(final ModJarInspector.ModInfo info, final PrintStream out) throws Exception {
		if (info == null) { out.println("  info null"); return; }
		for (Field f : info.getClass().getDeclaredFields()) {
			if (Modifier.isStatic(f.getModifiers())) continue;
			f.setAccessible(true);
			out.println("  " + f.getName() + " = " + f.get(info));
		}
	}
}
