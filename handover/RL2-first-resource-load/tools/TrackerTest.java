package net.minecraft.client.web;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import net.minecraft.client.web.mods.StoredModWrites;
import org.teavm.runtime.fs.VirtualFile;
import org.teavm.runtime.fs.VirtualFileAccessor;
import org.teavm.runtime.fs.VirtualFileSystem;
import org.teavm.runtime.fs.memory.InMemoryVirtualFileSystem;

/**
 * RL2 tracker check, on TeaVM's own InMemoryVirtualFileSystem wrapped by the verbatim tracker copy.
 * Property: between two StoredModWrites readings that are equal, every file under /config/mods has the
 * same bytes (read through the raw file system). Random operations over files inside and outside the
 * folder; a variant that misses a write route breaks the property.
 * usage: TrackerTest SEEDS OPS
 */
public final class TrackerTest {
	static final String[] MOD_FILES = {"/config/mods/a.jar", "/config/mods/b.jar", "/config/mods/c.jar"};
	static final String[] OTHER = {"/config/options.txt", "/config/modsx/z.jar", "/saves/w/level.dat", "/resourcepacks/p.zip",
		"/config/mods/state.txt", "/config/mods/modpacks.json", "/config/mods/datapacks/d.zip"};

	public static void main(final String[] args) throws Exception {
		int seeds = Integer.parseInt(args[0]);
		int ops = Integer.parseInt(args[1]);
		noMove = args.length > 2 && args[2].equals("nomove");
		long totalChecks = 0, totalViol = 0, equalPairs = 0;
		for (int seed = 1; seed <= seeds; seed++) {
			InMemoryVirtualFileSystem raw = new InMemoryVirtualFileSystem();
			for (String d : new String[]{"/config", "/config/mods", "/config/mods/datapacks", "/config/modsx", "/saves", "/saves/w", "/resourcepacks", "/tmp"}) {
				mkdirs(raw, d);
			}
			held = null;
			java.lang.reflect.Field uf = StoredModWrites.class.getDeclaredField("unproven");
			uf.setAccessible(true);
			uf.setBoolean(null, false); // test only: a fresh session per seed
			VirtualFileSystem fs = WebSaves.track(raw);
			Random r = new Random(seed);
			long lastGen = StoredModWrites.generation();
			String lastSnap = snap(raw);
			int viol = 0;
			for (int i = 0; i < ops; i++) {
				String p = r.nextInt(2) == 0 ? MOD_FILES[r.nextInt(MOD_FILES.length)] : OTHER[r.nextInt(OTHER.length)];
				op(fs, r, p);
				if (r.nextInt(4) == 0) {
					long g = StoredModWrites.generation();
					String s = snap(raw);
					totalChecks++;
					if (g < 0) unprovenChecks++;
					if (g >= 0 && g == lastGen) {
						equalPairs++;
						if (!s.equals(lastSnap)) {
							viol++;
							if (viol <= 3) System.out.println("  seed " + seed + " op " + i + ": generation " + g + " unchanged but /config/mods changed");
						}
					}
					lastGen = g;
					lastSnap = s;
				}
			}
			totalViol += viol;
			System.out.println("seed " + seed + ": violations " + viol);
		}
		// path predicate table
		String[][] table = {{"/config/mods", "true"}, {"/config/mods/a.jar", "true"}, {"/config", "true"}, {"/", "true"},
			{"/config/modsx/z.jar", "false"}, {"/config/options.txt", "false"}, {"/saves/w/level.dat", "false"},
			{"/config/x/../mods/a.jar", "true"}, {"/config/./mods/a.jar", "true"}, {"config/mods/a.jar", "true"},
			{"/config/mods/state.txt", "false"}, {"/config/mods/modpacks.json", "false"}, {"/config/mods/datapacks/d.zip", "false"},
			{"/config/mods/datapacks", "true"}, {"/config/mods/datapacks/../a.jar", "true"}, {"/config/mods/a.jar/x", "false"}};
		int bad = 0;
		for (String[] t : table) {
			boolean got = StoredModWrites.mayTouch(t[0]);
			if (got != Boolean.parseBoolean(t[1])) { bad++; System.out.println("  mayTouch(" + t[0] + ") = " + got); }
		}
		System.out.println("checks " + totalChecks + ", of them unproven (-1) " + unprovenChecks + ", equal-generation pairs " + equalPairs + ", violations " + totalViol
			+ ", mayTouch table " + (table.length - bad) + "/" + table.length);
		System.out.println(totalViol == 0 && bad == 0 ? "RESULT PASS" : "RESULT FAIL");
	}

	static void mkdirs(final VirtualFileSystem fs, final String path) {
		String[] parts = path.substring(1).split("/");
		String cur = "";
		for (String part : parts) {
			VirtualFile dir = fs.getFile(cur.isEmpty() ? "/" : cur);
			if (!fs.getFile(cur + "/" + part).isDirectory()) dir.createDirectory(part);
			cur = cur + "/" + part;
		}
	}

	static VirtualFileAccessor held;
	static long unprovenChecks;
	static boolean noMove;

	static void op(final VirtualFileSystem fs, final Random r, final String p) throws Exception {
		String parent = p.substring(0, p.lastIndexOf('/'));
		String name = p.substring(p.lastIndexOf('/') + 1);
		VirtualFile f = fs.getFile(p);
		byte[] data = new byte[1 + r.nextInt(8)];
		r.nextBytes(data);
		switch (r.nextInt(9)) {
			case 7 -> { // open an accessor and keep it (a stream a mod keeps open)
				if (f.isFile()) { if (held != null) held.close(); held = fs.getFile(p).createAccessor(true, true, true); }
			}
			case 8 -> { // write later through the kept accessor
				if (held != null) {
					held.seek(held.size()); held.write(data, 0, data.length);
					if (r.nextBoolean()) held.resize(Math.max(0, held.size() - 1));
				}
			}
			case 0 -> fs.getFile(parent).createFile(name);
			case 1 -> { // overwrite
				if (!f.isFile()) fs.getFile(parent).createFile(name);
				VirtualFileAccessor a = fs.getFile(p).createAccessor(true, true, false);
				if (a != null) { a.resize(0); a.write(data, 0, data.length); a.close(); }
			}
			case 2 -> { // append
				if (!f.isFile()) fs.getFile(parent).createFile(name);
				VirtualFileAccessor a = fs.getFile(p).createAccessor(true, true, true);
				if (a != null) { a.seek(a.size()); a.write(data, 0, data.length); a.close(); }
			}
			case 3 -> { // write in the middle through an accessor opened earlier
				if (f.isFile()) {
					VirtualFileAccessor a = fs.getFile(p).createAccessor(true, true, true);
					if (a != null) { int sz = a.size(); a.seek(sz > 0 ? r.nextInt(sz) : 0); a.write(data, 0, 1); a.close(); }
				}
			}
			case 4 -> { if (f.isFile()) f.delete(); }
			case 5 -> { // move this file to /tmp and back under another name in the same folder
				if (f.isFile() && !noMove) {
					fs.getFile("/tmp").adopt(f, "t");
					VirtualFile t = fs.getFile("/tmp/t");
					String back = r.nextBoolean() ? name : (r.nextBoolean() ? MOD_FILES[0] : OTHER[0]);
					String bp = back.startsWith("/") ? back.substring(0, back.lastIndexOf('/')) : parent;
					String bn = back.startsWith("/") ? back.substring(back.lastIndexOf('/') + 1) : back;
					if (!fs.getFile(bp + "/" + bn).isFile()) fs.getFile(bp).adopt(t, bn); else t.delete();
				}
			}
			default -> { // read only
				VirtualFileAccessor a = f.isFile() ? f.createAccessor(true, false, false) : null;
				if (a != null) { byte[] b = new byte[a.size()]; a.read(b, 0, b.length); a.close(); }
			}
		}
	}

	static String snap(final VirtualFileSystem raw) throws Exception {
		StringBuilder sb = new StringBuilder();
		for (String p : MOD_FILES) {
			VirtualFile f = raw.getFile(p);
			if (!f.isFile()) { sb.append(p).append(" -\n"); continue; }
			VirtualFileAccessor a = f.createAccessor(true, false, false);
			byte[] b = new byte[a.size()];
			int off = 0;
			while (off < b.length) { int n = a.read(b, off, b.length - off); if (n <= 0) break; off += n; }
			a.close();
			sb.append(p).append(' ').append(Arrays.toString(b)).append('\n');
		}
		return sb.toString();
	}
}
