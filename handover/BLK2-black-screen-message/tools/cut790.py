# BLK2: compare an extracted b93-34s page (old) with the extracted BLK2 check page (new) member by member, and cut the
# 790 block out of the new vault script. usage: cut790.py <old extract dir> <new extract dir> <cut out.js>
import sys, os, json
from pathlib import Path
old, new, cut = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
D = Path(__file__).resolve().parent.parent
rec = json.loads((D / 'recipes' / '790-BLK2-black-screen-message.json').read_text(encoding='utf-8'))[0]
diff = []
for p in sorted(x for x in old.rglob('*') if x.is_file()):
    q = new / p.relative_to(old)
    if not q.exists() or q.read_bytes() != p.read_bytes(): diff.append(str(p.relative_to(old)))
extra = [str(x.relative_to(new)) for x in new.rglob('*') if x.is_file() and not (old / x.relative_to(new)).exists()]
print('members that differ:', diff, '| only in new:', extra)
o = (old / 'inline' / '0.js').read_text(encoding='utf-8'); n = (new / 'inline' / '0.js').read_text(encoding='utf-8')
print('anchor in old x%d, new == old with the 790 replacement: %s' % (o.count(rec['anchor']), o.replace(rec['anchor'], rec['replacement']) == n))
code = rec['replacement'][:-len(rec['anchor'])]
i = n.find(code); print('790 block in new x%d at %d; before the CR1 block: %s' % (n.count(code), i, i >= 0 and n.find(rec['anchor']) == i + len(code)))
cut.write_text(n[i:i + len(code)], encoding='utf-8')
