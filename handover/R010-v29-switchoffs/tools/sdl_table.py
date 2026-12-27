r"""Write R010\work\sdl-table.txt: methods of Webcraft's engine-table LWJGL SDL classes (what Mixin sees for
org/lwjgl/sdl/*), from webcraft-X\tools\table-classes.txt (v30/beta.70 engine table, X-audit's dump)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
src = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-X\tools\table-classes.txt')
out = open(R / 'work' / 'sdl-table.txt', 'w', encoding='utf-8'); cur = None
for line in open(src, encoding='utf-8'):
    if line.startswith('C '):
        cur = line.split()[1] if line.split()[1].startswith('org/lwjgl/sdl/SDL') and '_' not in line.split()[1].rsplit('/', 1)[1][:4] else None
    elif cur and line.startswith('M '):
        _, n, d = line.split()
        out.write('%s.%s%s\n' % (cur, n, d))
out.close()
print(sum(1 for _ in open(R / 'work' / 'sdl-table.txt')))
