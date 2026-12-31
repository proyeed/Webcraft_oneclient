# Print every occurrence (with context) of the given needles in both b93-32 translators.
import sys
B = r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src"
needles = sys.argv[1:]
for page in ("b32L", "b32P"):
    s = open(B + "\\" + page + r"\jvm_js_translator.js", encoding="utf-8").read()
    for n in needles:
        i = s.find(n); k = 0
        while i >= 0:
            k += 1
            print(page, repr(n[:60]), "at", i, "::", s[max(0, i - 200):i + len(n) + 300].replace("\n", "\\n"))
            i = s.find(n, i + 1)
        print(page, repr(n[:60]), "count", k)
