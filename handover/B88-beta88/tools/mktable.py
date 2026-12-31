"""mktable.py: recipe table for HANDOVER.md from P1's recipe files, B88's recipe files and the B88 build log."""
import json, glob, os, re
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(os.path.dirname(B), 'P1-preview')
raw = open(os.path.join(B, 'build', 'build-b88.log'), 'rb').read(); log = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')
how = {m.group(1): m.group(2) for m in re.finditer(r'^\s+ok\s+(\S+)\s+\S+\s+(.*)$', log, re.M)}
REANCHOR = {'boot-asset-snapshot': 'U1 b84 re-anchor (snapshot kept; the deferred load is upstream now), checked on b88',
            'c2-ctor-wrapop-4': 'anchor without `return ` (upstream #123/#113), same replacement',
            'A2-plugin-accessors-hold-keptmesh': 'U1 b84 unique anchor (4th config loop from #128) + binds, plus 071\'s BufferBuilderAccessor exclusion'}
rows = []
for f in sorted(glob.glob(os.path.join(P, 'recipes', '*.json'))):
    fn = os.path.basename(f)
    old = {r['id']: r for r in json.load(open(f, encoding='utf-8'))}
    nf = os.path.join(B, 'recipes', fn)
    new = {r['id']: r for r in json.load(open(nf, encoding='utf-8'))}
    for i, r in old.items():
        if i not in new:
            rows.append((fn, i, 'done upstream', '6e790a5 (#104, beta.71): TeaVM.wasmGC.load runs after the asset globals are set (b88 js_boot_main: index at 58656, load at 59267)')); continue
        n = new[i]; h = how.get(i, 'NOT IN LOG')
        added = sorted(set((n.get('binds') or {})) - set((r.get('binds') or {})))
        if i in REANCHOR: rows.append((fn, i, 're-ported', REANCHOR[i] + '; ' + h))
        elif added: rows.append((fn, i, 're-ported (binds)', 'stale free names bound: ' + ', '.join('%s->%s' % (a, re.search(r"'%s': '([^']+)'" % re.escape(a), h).group(1) if re.search(r"'%s': '([^']+)'" % re.escape(a), h) else '?') for a in added) + '; ' + h))
        else: rows.append((fn, i, 'applies as-is', h))
for f in sorted(glob.glob(os.path.join(B, 'recipes', '38__*.json'))):
    for r in json.load(open(f, encoding='utf-8')): rows.append((os.path.basename(f), r['id'], 'new for b88', how.get(r['id'], 'NOT IN LOG')))
out = ['| # | file | recipe | beta.88 result | detail (reapply.py result on beta.88) |', '|---|---|---|---|---|']
for k, (fn, i, res, d) in enumerate(rows, 1): out.append('| %d | %s | `%s` | %s | %s |' % (k, fn, i, res, d.replace('|', '\\|')))
open(os.path.join(B, 'recipe-table.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
from collections import Counter
print(len(rows), Counter(r[2] for r in rows))

