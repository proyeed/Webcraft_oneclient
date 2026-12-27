"""Write u1/recipe-table.md (every recipe: file, id, target, beta.84 result, source patch) and u1/port-table.md."""
import os, json, glob, re, collections, base64
W = os.path.dirname(os.path.abspath(__file__))
changes = {(f, i): n for f, i, n in json.load(open(os.path.join(W, 'u1', 'recipe-changes.json')))}
raw = open(os.path.join(W, 'logs', 'build-all.log'), 'rb').read()
log = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')
how = {}
for m in re.finditer(r'^\s+(ok|FAIL|skip)\s+(\S+)\s+(\S+)\s+(.*)$', log, re.M): how[m.group(2)] = m.group(1) + ' ' + m.group(4)[:60]
src = {}
for f in glob.glob(os.path.join(W, 'u1', 'source-patches', '[ABCD].json')):
    for r in json.load(open(f, encoding='utf-8')): src[r['id']] = (r['status'], r.get('source_file', ''))
rows = ['| file | recipe id | target | beta.84 (reapply) | U1 change | source patch |', '|---|---|---|---|---|---|']
for f in sorted(glob.glob(os.path.join(W, 'in', 'recipes', '*.json'))):
    name = os.path.basename(f)
    for r in json.load(open(f, encoding='utf-8')):
        rid = r['id']
        ch = changes.get((name, rid)) or changes.get((name, '*')) or 'applies as is'
        st = how.get(rid, 'not in build')
        sp = src.get(rid)
        sp = ('%s (%s)' % (sp[0], os.path.basename(sp[1]))) if sp else '-'
        rows.append('| %s | %s | %s | %s | %s | %s |' % (name, rid, r['target'], st.replace('|', '/'), ch.replace('|', '/'), sp))
open(os.path.join(W, 'u1', 'recipe-table.md'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
# ports
first = {}; per = collections.Counter(); kept = collections.Counter(); shadow = collections.Counter()
for f in sorted(glob.glob(os.path.join(W, 'in', 'ports', '**', '*.json'), recursive=True)):
    s = os.path.relpath(f, os.path.join(W, 'in', 'ports')).split(os.sep)[0].split('.')[0]
    d = json.load(open(f, encoding='utf-8'))
    for e in (d if isinstance(d, list) else [d]):
        per[s] += 1
        if e['original'] in first:
            if first[e['original']] != e['ported']: shadow[s] += 1
        else: first[e['original']] = e['ported']; kept[s] += 1
srcs = dict(l.split('\t') for l in open(os.path.join(W, 'in', 'ports-sources.tsv'), encoding='utf-8').read().splitlines() if '\t' in l)
prow = ['| order | from | entries | kept | shadowed by an earlier folder (different port) |', '|---|---|---|---|---|']
for s in sorted(per):
    key = next((k for k in srcs if k.split('.')[0].rstrip('/') == s), s)
    prow.append('| %s | %s | %d | %d | %d |' % (s, srcs.get(key, ''), per[s], kept[s], shadow[s]))
prow.append('| total | | %d | %d | |' % (sum(per.values()), len(first)))
open(os.path.join(W, 'u1', 'port-table.md'), 'w', encoding='utf-8').write('\n'.join(prow) + '\n')
print(len(rows) - 2, 'recipe rows;', len(first), 'ports kept')
