package net.minecraft.client.web.mods;

import java.util.HashMap;
import java.util.Map;
import java.util.TreeMap;

/** Counting hook for the instrumented ModJarInspector copies (count runs only). */
public final class Probe {
	public static String phase = "?";
	public static String jar = "?";
	public static final java.util.List<String> big = new java.util.ArrayList<>();
	public static boolean on = true;
	// per phase/caller/method: calls, compressed bytes, uncompressed bytes
	public static final Map<String, long[]> byCaller = new TreeMap<>();
	// content key -> times seen (same compressed slice inflated again, in any array)
	public static final Map<String, Integer> seen = new HashMap<>();
	public static long dupCalls, dupBytes, inflCalls, inflBytes, storedCalls, storedBytes;

	public static void hit(final byte[] archive, final int dataOff, final int comp, final int uncomp, final int method) {
		if (!on) {
			return;
		}
		String caller = StackWalker.getInstance().walk(s -> s
			.map(f -> f.getMethodName())
			.filter(m -> !m.equals("hit") && !m.equals("readLazyEntry"))
			.findFirst().orElse("?"));
		String k = phase + " " + caller + " m" + method;
		long[] a = byCaller.computeIfAbsent(k, x -> new long[4]);
		a[0]++;
		a[1] += comp;
		a[2] += uncomp;
		if (method == 8) {
			inflCalls++;
			inflBytes += uncomp;
		} else {
			storedCalls++;
			storedBytes += uncomp;
		}
		if (uncomp >= 1_000_000) {
			big.add(String.format("%12d %12d %-12s %-32s %-45s off=%d archiveLen=%d", uncomp, comp, phase, caller, jar, dataOff, archive.length));
		}
		int h = 1;
		int end = Math.min(archive.length, dataOff + comp);
		for (int i = dataOff; i < end; i++) {
			h = 31 * h + archive[i];
		}
		String key = method + ":" + comp + ":" + uncomp + ":" + h;
		Integer prev = seen.get(key);
		if (prev != null) {
			a[3]++;
			if (method == 8) {
				dupCalls++;
				dupBytes += uncomp;
			}
		}
		seen.put(key, prev == null ? 1 : prev + 1);
	}

	public static void reset() {
		byCaller.clear();
		seen.clear();
		dupCalls = dupBytes = inflCalls = inflBytes = storedCalls = storedBytes = 0;
	}

	public static String report() {
		StringBuilder sb = new StringBuilder();
		sb.append(String.format("%-60s %8s %14s %14s %8s%n", "phase caller method", "calls", "comp bytes", "uncomp bytes", "repeat"));
		for (Map.Entry<String, long[]> e : byCaller.entrySet()) {
			long[] a = e.getValue();
			sb.append(String.format("%-60s %8d %14d %14d %8d%n", e.getKey(), a[0], a[1], a[2], a[3]));
		}
		sb.append(String.format("DEFLATE inflates: %d calls, %d bytes out; repeats of an already-inflated slice: %d calls, %d bytes%n",
			inflCalls, inflBytes, dupCalls, dupBytes));
		for (String b : big) {
			sb.append("big ").append(b).append("\n");
		}
		sb.append(String.format("STORED copies: %d calls, %d bytes%n", storedCalls, storedBytes));
		return sb.toString();
	}
}
