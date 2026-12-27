"""ctxmap.py RECIPEDIR [WINDOW]: for every recipe entry, locate its anchor site in stock beta.90 and stock beta.93 (via reapply's own
fuzzy matcher), tokenize WINDOW chars before and after the site in both, align the two token streams, and derive a local rename
map beta.90 name -> beta.93 name for short identifiers. Then list identifiers that the REPLACEMENT uses but does not define and
that the anchor does not cover, whose name changed in that local map. Output: JSON {recipe id: {old: new}} on stdout + a report."""
import sys, json, glob, os, re, difflib, importlib.util
spec = importlib.util.spec_from_file_location('ra', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\reapply.py')
ra = importlib.util.module_from_spec(spec); spec.loader.exec_module(ra)
X90 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90'
X93 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\x93'
TGT = {'jvm:js_translator.js': r'jvm\js_translator.js', 'jvm:js_bridge.js': r'jvm\js_bridge.js', 'js_all:js_modrinth.js': r'js_all\js_modrinth.js',
       'js_all:runtime.js': r'js_all\runtime.js', 'js_all:js_boot_main.js': r'js_all\js_boot_main.js', 'boot:5': r'boot\slot5.bin', 'inline:0': r'inline\0.js'}
W = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
cache = {}
def load(root, k):
    p = os.path.join(root, TGT[k]); key = (root, k)
    if key not in cache: cache[key] = open(p, encoding='utf-8', errors='surrogateescape').read()
    return cache[key]
TOK = re.compile(r'[A-Za-z_$][\w$]*|\d+|"(?:[^"\\]|\\.)*"|\S')
def site(src, a):
    i = src.find(a)
    if i >= 0 and src.count(a) == 1: return i
    rx, names = ra.fuzzy_regex(a); ms = list(re.finditer(rx, src))
    return ms[0].start() if len(ms) == 1 else -1
def toks(s): return TOK.findall(s)
out = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.json'))):
    j = json.load(open(f, encoding='utf-8-sig'))
    for e in (j if isinstance(j, list) else [j]):
        k = e.get('target')
        if k not in TGT or not e.get('anchor'): continue
        t90, t93 = load(X90, k), load(X93, k)
        a = e['anchor']; i90, i93 = site(t90, a), site(t93, a)
        if i90 < 0 or i93 < 0: continue
        A = toks(t90[max(0, i90 - W):i90 + len(a) + W]); B = toks(t93[max(0, i93 - W):i93 + len(a) + W])
        mp = {}
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        for tag, a1, a2, b1, b2 in sm.get_opcodes():
            if tag == 'replace' and a2 - a1 == b2 - b1:
                for x, y in zip(A[a1:a2], B[b1:b2]):
                    if re.fullmatch(r'[A-Za-z_$][\w$]{0,2}', x) and re.fullmatch(r'[A-Za-z_$][\w$]{0,2}', y) and x != y:
                        mp.setdefault(x, set()).add(y)
        rep = e.get('replacement', '')
        anc_ids = set(re.findall(r'[A-Za-z_$][\w$]*', a)) | set((e.get('binds') or {}).keys())
        used = set(re.findall(r'(?<![\w$.])([A-Za-z_$][\w$]{0,2})(?![\w$])', re.sub(r'"(?:[^"\\]|\\.)*"', '""', rep)))
        local = set(re.findall(r'(?:function|var|let|const)\s+([\w$]+)', rep)) | set(re.findall(r'[(,]\s*([\w$]{1,3})\s*(?=[,)])', rep))
        hits = {x: sorted(mp[x]) for x in sorted(used - anc_ids - local) if x in mp}
        if hits:
            out[e['id']] = hits; print(os.path.basename(f), e['id'], hits, file=sys.stderr)
print(json.dumps(out, indent=1))
