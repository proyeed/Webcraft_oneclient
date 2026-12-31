p = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\repack.py'
s = open(p).read()
a = "source=root/'webcraft-26.3.3-beta.54.html'"
b = "source=root.parent/'webcraft-upstream'/'webcraft-26.3.3-beta.54.html'"
if a in s:
    s = s.replace(a, b)
    open(p, 'w').write(s)
print(b in s)
