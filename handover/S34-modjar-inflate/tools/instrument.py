# Make a counting copy of ModJarInspector.java: one Probe call per readLazyEntry DEFLATE inflate
# and one per STORED copy. Used only for the count runs; the equality and timing runs use the
# uninstrumented sources.  usage: python instrument.py <in.java> <out.java>
import sys

src = open(sys.argv[1], encoding="utf-8").read()

def once(text, anchor, repl):
    n = text.count(anchor)
    if n != 1:
        sys.exit("anchor x%d: %r" % (n, anchor[:80]))
    return text.replace(anchor, repl)

src = once(src,
    "\t\tif (entry.method == 0) {\n\t\t\tif (entry.compSize > MAX_ENTRY_BYTES) {\n\t\t\t\treturn null;\n\t\t\t}\n",
    "\t\tif (entry.method == 0) {\n\t\t\tProbe.hit(archive, dataOff, entry.compSize, entry.uncompSize, 0);\n"
    "\t\t\tif (entry.compSize > MAX_ENTRY_BYTES) {\n\t\t\t\treturn null;\n\t\t\t}\n")
src = once(src,
    "\t\tInflater inf = pooledRawInflater;\n\t\tpooledRawInflater = null;\n",
    "\t\tProbe.hit(archive, dataOff, entry.compSize, entry.uncompSize, 8);\n"
    "\t\tInflater inf = pooledRawInflater;\n\t\tpooledRawInflater = null;\n")
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(src)
print("instrumented", sys.argv[2])
