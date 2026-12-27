"""clash.py: (1) same-original entries across all B93-2 port folders + B90 p1 ports + P90-4; (2) for the C2ME world-gen sets (C9, C11, C12):
decode each ported mixin class, read its @Mixin target(s) and every injector/overwrite/accessor (annotation + member/method selector) with ASM-free
constant-pool parsing via javap -v, and report two mixins that touch the same (target class, target member) with an overwrite, or with
injectors at the same method (listed for review; several injectors on one method are legal in Mixin)."""
import json, base64, glob, os, re, subprocess, hashlib, collections, tempfile
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
B = H + r'\B93-2'
JP = r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot\bin\javap.exe'
def ents(d):
    for f in sorted(glob.glob(d + r'\**\*.json', recursive=True)):
        j = json.load(open(f, encoding='utf-8-sig'))
        for e in (j if isinstance(j, list) else [j]): yield f, e
order = sorted(glob.glob(B + r'\ports\*')) + sorted(glob.glob(H + r'\B90-beta90\p1\ports\*')) + [H + r'\P90-4-b90-start\ports\P90-4']
seen = collections.OrderedDict()
for d in order:
    for f, e in ents(d): seen.setdefault(hashlib.sha1(base64.b64decode(e['original'])).hexdigest(), []).append(os.path.relpath(f, H))
print('== same original class (first listed wins)')
for k, v in seen.items():
    if len(v) > 1 and any(('03b-c12' in x or '05-c11' in x or '04-c9' in x) for x in v): print('  ', v)
print('== mixin targets/members of C9, C11, C12')
tmp = tempfile.mkdtemp()
rows = []
for sub in ('03b-c12', '04-c9', '05-c11'):
    for f, e in ents(B + r'\ports\\' + sub):
        p = os.path.join(tmp, 'X.class'); open(p, 'wb').write(base64.b64decode(e['ported']))
        out = subprocess.run([JP, '-v', '-p', p], capture_output=True, text=True, errors='replace').stdout
        tg = re.findall(r'org\.spongepowered\.asm\.mixin\.Mixin\(\s*(?:value|targets)=\[(.*?)\]', out, re.S)
        targets = re.findall(r'L([\w/$]+);|"([\w./$]+)"', ' '.join(tg))
        targets = sorted(set((a or b).replace('.', '/') for a, b in targets))
        cls = re.search(r'this_class: #\d+\s+// (\S+)', out).group(1)
        # per method: annotation kind + method selector
        for m in re.finditer(r'\n  ([^\n]*\);)\n(.*?)(?=\n  [^\n ]|\Z)', out, re.S):
            sig, body = m.group(1), m.group(2)
            for ann in re.findall(r'(org\.spongepowered\.asm\.mixin\.(?:Overwrite|injection\.\w+|gen\.\w+)|com\.llamalad7\.mixinextras\.injector\.[\w.]+)\(([^)]*)', body):
                kind = ann[0].split('.')[-1]
                meths = re.findall(r'method=\["([^"]+)"', ann[1]) or re.findall(r'value="([^"]+)"', ann[1])
                name = re.search(r'(\w+)\(', sig).group(1)
                rows.append((sub, os.path.basename(f), cls, tuple(targets), kind, name, tuple(meths)))
            if 'Overwrite' in body and not re.search(r'org\.spongepowered\.asm\.mixin\.Overwrite', body) is None: pass
by = collections.defaultdict(list)
for r in rows:
    for t in r[3]:
        key = (t, r[5]) if r[4] in ('Overwrite', 'Accessor', 'Invoker') else (t, r[6])
        by[(r[4] in ('Overwrite',), ) + key].append(r)
for k, v in sorted(by.items(), key=lambda x: str(x[0])):
    mods = sorted(set(x[2] for x in v))
    if len(mods) > 1: print('  ', k, '->', [(x[0], x[2].split('/')[-1], x[4], x[5]) for x in v])
print('rows', len(rows))
