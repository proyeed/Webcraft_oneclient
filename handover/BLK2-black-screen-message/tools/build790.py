# BLK2 check build: the base page's own builder (read-only, a patched copy is run from BLK2\tools) with BLK2's recipes
# dir appended as the LAST recipe dir and the output sent to BLK2\build. Nothing in B34S or INT1 is written.
#   base b34: B34S\tools\split.py b34   -> BLK2\build\blk2-check-b93-34s[-lithium].html
#   base b35: INT1\tools\split-int1.py b34 (= b93-35s) -> BLK2\build\blk2-check-b93-35s[-lithium].html
# usage: python build790.py b34|b35 lithium|plain
import sys, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
D = H / 'BLK2-black-screen-message'
base, kind = sys.argv[1], sys.argv[2]
f = {'b34': H / 'B34S-b93-34-stage' / 'tools' / 'split.py', 'b35': H / 'INT1-b93-35-stage' / 'tools' / 'split-int1.py'}[base]
src = f.read_text(encoding='utf-8')
old_extra = "+ [I / r for r in SPLITS['rec']]"
old_out = "out = str(H / 'INT1-b93-35-stage' / 'build' / " if base == 'b35' else "out = str(D / 'build' / "
assert src.count(old_extra) == 1 and src.count(old_out) == 1 and src.count("'webcraft-v31-preview-b93-%s%s.html'") == 1
src = src.replace(old_extra, old_extra + " + [H / 'BLK2-black-screen-message' / 'recipes'][:0]", 1)
# append BLK2 recipes after everything the base builder adds (r740 for b34; r780 for b35)
line = [l for l in src.split('\n') if l.startswith('extra = [')][0]
src = src.replace(line, line.replace(" + [H / 'BLK2-black-screen-message' / 'recipes'][:0]", '') + " + [H / 'BLK2-black-screen-message' / 'recipes']")
src = src.replace(old_out, "out = str(H / 'BLK2-black-screen-message' / 'build' / ")
src = src.replace("'webcraft-v31-preview-b93-%s%s.html'", "'blk2-check-b93-%s%s.html'")
(D / 'build').mkdir(exist_ok=True)
tmp = D / 'tools' / ('_build_blk2_%s_%s.py' % (base, kind))
tmp.write_text(src, encoding='utf-8')
sys.exit(subprocess.run([sys.executable, str(tmp), 'b34', kind]).returncode)
