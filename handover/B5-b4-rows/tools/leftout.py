"""Count every left-out mixin and every pruned injector per mod in a Webcraft test log (B4 version).

Changed in task B4: B/B2/B3's version read only the per-mod summary line ('[mods] <id>: Mixin ... left out: ...'),
which names one left-out mixin per mod. This version also reads every VERBOSE line
  '[mods] <mod> Applying Mixin: Mixin <config>:<class> [into <target>] left out: <reason>'
and every
  '[mods] Pruned N incompatible 26.3 injector(s) from compat mixin <class/path>: a, b'
(the log must come from kiro-D-run.py with VERBOSE=1 to have them). Pruned lines are attributed to a mod by the jar that
holds the mixin class (class-name index of the 140 jars, built once into tools/class-index.json).

Usage: python leftout.py <log> [out.txt|-] [mod ids...]
Output: per mod the left-out mixins (one line each, de-duplicated over client and server) and the pruned injectors,
then TOTAL left-out / pruned, then the mod records that are not active."""
import re, sys, json, collections, os, zipfile, io
HERE = os.path.dirname(os.path.abspath(__file__))
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'


def class_index():
    p = os.path.join(HERE, 'class-index.json')
    if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
    idx = {}
    def walk(z, jar):
        for n in z.namelist():
            if n.endswith('.class'): idx.setdefault(n[:-6], jar)
            elif n.endswith('.jar'):
                try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), jar)
                except Exception: pass
    for j in sorted(os.listdir(MODS)):
        if j.endswith('.jar'): walk(zipfile.ZipFile(os.path.join(MODS, j)), j)
    json.dump(idx, open(p, 'w', encoding='utf-8')); return idx


t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
only = set(a.lower() for a in sys.argv[3:])
left = collections.defaultdict(dict)      # mod -> mixin class -> (config, target, reason)
pruned = collections.defaultdict(dict)    # mod -> mixin class -> (count, injectors)
for l in t.splitlines():
    m = re.search(r'\[mods\] ([A-Za-z0-9_.\-]+) Applying Mixin: Mixin (\S+?):(\S+)(?: into (\S+))? left out: (.*)', l)
    if m:
        left[m.group(1)][m.group(3)] = (m.group(2), m.group(4) or '', m.group(5)); continue
    m = re.search(r'\[mods\] ([A-Za-z0-9_.\-]+): (Mixin .* left out: .*)', l)
    if m:
        for part in m.group(2).split(' | Mixin '):
            part = part if part.startswith('Mixin ') else 'Mixin ' + part
            p = re.match(r'Mixin (\S+?):(\S+)(?: into (\S+))? left out: (.*)', part)
            if p: left[m.group(1)].setdefault(p.group(2), (p.group(1), p.group(3) or '', p.group(4)))
        continue
    m = re.search(r'\[mods\] Pruned (\d+) incompatible 26\.3 injector\(s\) from compat mixin (\S+?): (.*)', l)
    if m:
        cls = m.group(2)
        jar = class_index().get(cls, '?')
        mod = re.sub(r'[-_+](fabric|mc)?[\d.].*$', '', jar.replace('.jar', ''), flags=re.I).lower().removesuffix('-fabric') or '?'
        pruned[mod][cls.replace('/', '.')] = (int(m.group(1)), m.group(3).strip())
out = open(sys.argv[2], 'w', encoding='utf-8') if len(sys.argv) > 2 and sys.argv[2] != '-' else sys.stdout
nl = npr = 0
for mod in sorted(set(left) | set(pruned), key=str.lower):
    if only and not any(mod.lower().startswith(o) for o in only): continue
    if left.get(mod):
        out.write('## %s left out (%d)\n' % (mod, len(left[mod])))
        for mx, (cfg, tgt, r) in sorted(left[mod].items()):
            out.write('- %s | %s | %s | %s\n' % (mx, cfg, tgt, r[:400])); nl += 1
    if pruned.get(mod):
        n = sum(c for c, _ in pruned[mod].values())
        out.write('## %s pruned injectors (%d in %d mixins)\n' % (mod, n, len(pruned[mod])))
        for mx, (c, inj) in sorted(pruned[mod].items()):
            out.write('- %s | %d | %s\n' % (mx, c, inj)); npr += c
out.write('TOTAL left out %d, pruned injectors %d\n' % (nl, npr))
rec = re.search(r'MOD RECORDS (\[.*\])', t)
records = json.loads(rec.group(1)) if rec else []
out.write('RECORDS (not active):\n')
for r in records:
    if r['status'] != 'active' and (not only or r['id'].lower() in only):
        out.write('  %s | %s | %s\n' % (r['id'], r['filename'], r['status']))
