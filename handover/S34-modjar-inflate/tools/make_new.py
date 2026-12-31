# Build src/new/ModJarInspector.java (S34) from the b93 source, and the deliberately broken
# variants used to show the equality test catches a wrong skip.
#   python make_new.py <b93 ModJarInspector.java> <outdir>
# writes <outdir>/new/, brokenAll/, brokenDeep/, brokenCount/ (each ModJarInspector.java)
import os
import sys

src = open(sys.argv[1], encoding="utf-8").read()
outdir = sys.argv[2]


def once(text, anchor, repl):
    n = text.count(anchor)
    if n != 1:
        sys.exit("anchor x%d: %r" % (n, anchor[:90]))
    return text.replace(anchor, repl)


new = src

# 1. imports
new = once(new, "import java.util.Collections;\n", "import java.util.Collections;\nimport java.util.HashMap;\n")
new = once(new, "import java.util.HashSet;\n", "import java.util.HashSet;\nimport java.util.IdentityHashMap;\n")

# 2. inspect(): remember what the blockstate scan would do with each top-level nested jar it inflated
new = once(new,
    "\t\t\t\t\tbyte[] nestedBytes = readLazyEntry(bytes, entry.getValue());\n"
    "\t\t\t\t\tif (nestedBytes != null) {\n"
    "\t\t\t\t\t\tinspectNestedJar(nestedBytes, nestedStats, nestedJarCountRef, 1, false);\n"
    "\t\t\t\t\t}\n",
    "\t\t\t\t\tbyte[] nestedBytes = readLazyEntry(bytes, entry.getValue());\n"
    "\t\t\t\t\tif (nestedBytes != null) {\n"
    "\t\t\t\t\t\tint scanCount = inspectNestedJar(nestedBytes, nestedStats, nestedJarCountRef, 1, false);\n"
    "\t\t\t\t\t\tif (scanCount >= 0) {\n"
    "\t\t\t\t\t\t\trememberBlockstateFreeNestedJar(bytes, entry.getValue(), scanCount);\n"
    "\t\t\t\t\t\t}\n"
    "\t\t\t\t\t}\n")

# 3. inspectNestedJar also works out what extractBlockstatePropertiesRec would do with this jar
new = once(new,
    "\tprivate static void inspectNestedJar(\n"
    "\t\t\tfinal byte[] jarBytes,\n"
    "\t\t\tfinal NestedJarStats stats,\n"
    "\t\t\tfinal int[] nestedCountRef,\n"
    "\t\t\tfinal int depth,\n"
    "\t\t\tfinal boolean parentIsClient) {\n"
    "\t\tif (jarBytes == null || !isZipMagic(jarBytes) || depth > 3) {\n"
    "\t\t\treturn;\n"
    "\t\t}\n"
    "\t\tMap<String, LazyZipEntry> nestedIndex = indexZipSafe(jarBytes);\n"
    "\t\tif (nestedIndex == null || nestedIndex.isEmpty()) {\n"
    "\t\t\treturn;\n"
    "\t\t}\n",
    "\t/**\n"
    "\t * Besides filling {@code stats}, returns what {@link #extractBlockstatePropertiesRec} would do with these\n"
    "\t * same bytes at the same depth (1 or 2): -1 when it might read a blockstate (or, at depth 1, when a nested\n"
    "\t * jar inside could not be checked here); otherwise it reads nothing, and the value is how many nested jars\n"
    "\t * it would count (always 0 at depth 2, where the scan does not look into nested jars).\n"
    "\t */\n"
    "\tprivate static int inspectNestedJar(\n"
    "\t\t\tfinal byte[] jarBytes,\n"
    "\t\t\tfinal NestedJarStats stats,\n"
    "\t\t\tfinal int[] nestedCountRef,\n"
    "\t\t\tfinal int depth,\n"
    "\t\t\tfinal boolean parentIsClient) {\n"
    "\t\tif (jarBytes == null || !isZipMagic(jarBytes) || depth > 3) {\n"
    "\t\t\treturn 0;\n"
    "\t\t}\n"
    "\t\tMap<String, LazyZipEntry> nestedIndex = indexZipSafe(jarBytes);\n"
    "\t\tif (nestedIndex == null || nestedIndex.isEmpty()) {\n"
    "\t\t\treturn 0;\n"
    "\t\t}\n"
    "\t\tboolean scanReadsNothing = true;\n"
    "\t\tint scanNestedJars = 0;\n")
new = once(new,
    "\t\tfor (Map.Entry<String, LazyZipEntry> entry : nestedIndex.entrySet()) {\n"
    "\t\t\tString p = entry.getKey();\n"
    "\t\t\tString pLower = p.toLowerCase(Locale.ROOT);\n"
    "\t\t\tif (pLower.endsWith(\".class\") && !isNonExecutableClass(pLower)) {\n"
    "\t\t\t\tstats.classCount++;\n",
    "\t\tfor (Map.Entry<String, LazyZipEntry> entry : nestedIndex.entrySet()) {\n"
    "\t\t\tString p = entry.getKey();\n"
    "\t\t\tString pLower = p.toLowerCase(Locale.ROOT);\n"
    "\t\t\tif (mayBeBlockstateJson(p)) {\n"
    "\t\t\t\tscanReadsNothing = false;\n"
    "\t\t\t}\n"
    "\t\t\tif (isNestedJarPath(pLower)) {\n"
    "\t\t\t\tscanNestedJars++;\n"
    "\t\t\t}\n"
    "\t\t\tif (pLower.endsWith(\".class\") && !isNonExecutableClass(pLower)) {\n"
    "\t\t\t\tstats.classCount++;\n")
new = once(new,
    "\t\t\t\tnestedCountRef[0]++;\n"
    "\t\t\t\tif (nestedCountRef[0] <= MAX_NESTED_JARS) {\n"
    "\t\t\t\t\tbyte[] subJar = readLazyEntry(jarBytes, entry.getValue());\n"
    "\t\t\t\t\tif (subJar != null) {\n"
    "\t\t\t\t\t\tinspectNestedJar(subJar, stats, nestedCountRef, depth + 1, effectiveIsClient);\n"
    "\t\t\t\t\t}\n"
    "\t\t\t\t}\n",
    "\t\t\t\tnestedCountRef[0]++;\n"
    "\t\t\t\tif (nestedCountRef[0] <= MAX_NESTED_JARS) {\n"
    "\t\t\t\t\tbyte[] subJar = readLazyEntry(jarBytes, entry.getValue());\n"
    "\t\t\t\t\tif (subJar != null) {\n"
    "\t\t\t\t\t\tif (inspectNestedJar(subJar, stats, nestedCountRef, depth + 1, effectiveIsClient) < 0) {\n"
    "\t\t\t\t\t\t\tscanReadsNothing = false;\n"
    "\t\t\t\t\t\t}\n"
    "\t\t\t\t\t}\n"
    "\t\t\t\t} else {\n"
    "\t\t\t\t\tscanReadsNothing = false;\n"
    "\t\t\t\t}\n")
new = once(new,
    "\t\t\t\tlocalDataCount += countBuiltinDataPackEntries(nestedIndex, jarBytes, primaryBp);\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\tstats.dataCount += localDataCount;\n"
    "\t}\n",
    "\t\t\t\tlocalDataCount += countBuiltinDataPackEntries(nestedIndex, jarBytes, primaryBp);\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\tstats.dataCount += localDataCount;\n"
    "\t\tif (depth >= 2) {\n"
    "\t\t\t// The scan reads only blockstates at depth 2; what a nested jar holds below it does not matter.\n"
    "\t\t\treturn hasNoBlockstateJson(nestedIndex) ? 0 : -1;\n"
    "\t\t}\n"
    "\t\treturn scanReadsNothing ? scanNestedJars : -1;\n"
    "\t}\n")

# 4. the record, its lifetime, and the skip in the blockstate scan
new = once(new,
    "\t/** Release any cached archive directory index after batch inspection/extraction completes. */\n"
    "\tpublic static void clearUnzipCache() {\n"
    "\t\tcachedIndexSource = null;\n"
    "\t\tcachedIndexEntries = null;\n"
    "\t}\n",
    "\t/**\n"
    "\t * S34: per mod archive (by identity, like {@link #cachedIndexSource}), the top-level nested jars that\n"
    "\t * {@link #inspect} already inflated and in which {@link #extractBlockstatePropertiesRec} would read nothing,\n"
    "\t * keyed by the entry's local header offset. Value: {method, compSize, uncompSize, nested jars the scan\n"
    "\t * would count inside}. {@link #extractBlockstateProperties} on the same array adds that count instead of\n"
    "\t * inflating the jar a second time. The scan takes the record out, and {@link #clearUnzipCache} drops what\n"
    "\t * is left. Assumes, like the index cache, that a mod's byte[] is not changed between the two calls.\n"
    "\t */\n"
    "\tprivate static final IdentityHashMap<byte[], Map<Integer, int[]>> blockstateFreeNestedJars =\n"
    "\t\tnew IdentityHashMap<>();\n"
    "\n"
    "\tprivate static void rememberBlockstateFreeNestedJar(final byte[] archive, final LazyZipEntry entry, final int scanCount) {\n"
    "\t\tif (archive != null && entry != null && entry.materialized == null) {\n"
    "\t\t\tblockstateFreeNestedJars.computeIfAbsent(archive, k -> new HashMap<>())\n"
    "\t\t\t\t.put(entry.localHeaderOffset, new int[]{entry.method, entry.compSize, entry.uncompSize, scanCount});\n"
    "\t\t}\n"
    "\t}\n"
    "\n"
    "\t/** The remembered nested-jar count for this entry, or -1 when the scan has to inflate and read it. */\n"
    "\tprivate static int rememberedScanCount(final Map<Integer, int[]> known, final LazyZipEntry entry) {\n"
    "\t\tif (known == null || entry == null || entry.materialized != null) {\n"
    "\t\t\treturn -1;\n"
    "\t\t}\n"
    "\t\tint[] k = known.get(entry.localHeaderOffset);\n"
    "\t\treturn k != null && k[0] == entry.method && k[1] == entry.compSize && k[2] == entry.uncompSize ? k[3] : -1;\n"
    "\t}\n"
    "\n"
    "\t/** Superset of the blockstate path test in {@link #extractBlockstatePropertiesRec}: false means it is never read. */\n"
    "\tprivate static boolean mayBeBlockstateJson(final String p) {\n"
    "\t\treturn p.startsWith(\"assets/\") && p.endsWith(\".json\") && p.indexOf(\"/blockstates/\", 7) >= 0;\n"
    "\t}\n"
    "\n"
    "\tprivate static boolean hasNoBlockstateJson(final Map<String, LazyZipEntry> index) {\n"
    "\t\tfor (String p : index.keySet()) {\n"
    "\t\t\tif (mayBeBlockstateJson(p)) {\n"
    "\t\t\t\treturn false;\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\treturn true;\n"
    "\t}\n"
    "\n"
    "\t/** Release any cached archive directory index after batch inspection/extraction completes. */\n"
    "\tpublic static void clearUnzipCache() {\n"
    "\t\tcachedIndexSource = null;\n"
    "\t\tcachedIndexEntries = null;\n"
    "\t\tblockstateFreeNestedJars.clear();\n"
    "\t}\n")

new = once(new,
    "\t\tint[] nestedCount = new int[]{0};\n"
    "\t\textractBlockstatePropertiesRec(modArchive, outProps, nestedCount, 0);\n"
    "\t}\n",
    "\t\tint[] nestedCount = new int[]{0};\n"
    "\t\textractBlockstatePropertiesRec(modArchive, outProps, nestedCount, 0,\n"
    "\t\t\tblockstateFreeNestedJars.remove(modArchive));\n"
    "\t}\n")
new = once(new,
    "\t\t\tfinal Map<String, Map<String, Set<String>>> outProps,\n"
    "\t\t\tfinal int[] nestedCountRef,\n"
    "\t\t\tfinal int depth) {\n"
    "\t\tif (jarBytes == null || !isZipMagic(jarBytes) || depth > 2) {\n",
    "\t\t\tfinal Map<String, Map<String, Set<String>>> outProps,\n"
    "\t\t\tfinal int[] nestedCountRef,\n"
    "\t\t\tfinal int depth,\n"
    "\t\t\tfinal Map<Integer, int[]> knownFree) {\n"
    "\t\tif (jarBytes == null || !isZipMagic(jarBytes) || depth > 2) {\n")
new = once(new,
    "\t\t\t\t\tif (nestedCountRef[0] <= MAX_NESTED_JARS) {\n"
    "\t\t\t\t\t\tbyte[] subJar = readLazyEntry(jarBytes, e.getValue());\n"
    "\t\t\t\t\t\tif (subJar != null) {\n"
    "\t\t\t\t\t\t\textractBlockstatePropertiesRec(subJar, outProps, nestedCountRef, depth + 1);\n"
    "\t\t\t\t\t\t}\n"
    "\t\t\t\t\t}\n",
    "\t\t\t\t\tif (nestedCountRef[0] <= MAX_NESTED_JARS) {\n"
    "\t\t\t\t\t\tint known = rememberedScanCount(knownFree, e.getValue());\n"
    "\t\t\t\t\t\tif (known >= 0) {\n"
    "\t\t\t\t\t\t\t// inspect() already found this jar holds no blockstate: the recursion would only count.\n"
    "\t\t\t\t\t\t\tnestedCountRef[0] += known;\n"
    "\t\t\t\t\t\t} else {\n"
    "\t\t\t\t\t\t\tbyte[] subJar = readLazyEntry(jarBytes, e.getValue());\n"
    "\t\t\t\t\t\t\tif (subJar != null) {\n"
    "\t\t\t\t\t\t\t\textractBlockstatePropertiesRec(subJar, outProps, nestedCountRef, depth + 1, null);\n"
    "\t\t\t\t\t\t\t}\n"
    "\t\t\t\t\t\t}\n"
    "\t\t\t\t\t}\n")


def write(name, text):
    d = os.path.join(outdir, name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "ModJarInspector.java"), "w", encoding="utf-8", newline="\n").write(text)
    print("wrote", name)


write("new", new)
# broken 1: no proof at all, every nested jar inspect inflated is skipped
write("brokenAll", once(new,
    "\t\treturn scanReadsNothing ? scanNestedJars : -1;\n",
    "\t\treturn scanNestedJars;\n"))
# broken 2: a depth-1 jar's own deeper jars are not checked (one holding a jar with blockstates is skipped)
write("brokenDeep", once(new,
    "\t\t\t\t\t\tif (inspectNestedJar(subJar, stats, nestedCountRef, depth + 1, effectiveIsClient) < 0) {\n"
    "\t\t\t\t\t\t\tscanReadsNothing = false;\n"
    "\t\t\t\t\t\t}\n",
    "\t\t\t\t\t\tinspectNestedJar(subJar, stats, nestedCountRef, depth + 1, effectiveIsClient);\n"))
# broken 3: the skip forgets the nested jars the scan would have counted (shifts the 128-jar cap)
write("brokenCount", once(new,
    "\t\t\t\t\t\t\tnestedCountRef[0] += known;\n",
    "\t\t\t\t\t\t\tnestedCountRef[0] += 0;\n"))
