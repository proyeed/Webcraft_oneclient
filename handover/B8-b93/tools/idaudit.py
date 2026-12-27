"""idaudit.py RECIPEDIR: for every recipe replacement, find short identifiers (1-3 chars) used as functions/objects that the
replacement does not define itself, and compare their definition in beta.90 vs beta.93 (same target script).
A name whose beta.90 definition head (`function X(...)...` first 80 chars, or `X=...` first 60) is not found under the same
name in beta.93 is flagged, with the beta.93 name that has that head (if one is unique).
Only names that the anchor does not bind/rename are checked (fuzzy-renamed anchor names are fine)."""
import sys, json, glob, re, os
X90 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90'
X93 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\x93'
TGT = {'jvm:js_translator.js': r'jvm\js_translator.js', 'jvm:js_bridge.js': r'jvm\js_bridge.js', 'js_all:js_modrinth.js': r'js_all\js_modrinth.js',
       'js_all:runtime.js': r'js_all\runtime.js', 'js_all:js_boot_main.js': r'js_all\js_boot_main.js', 'boot:5': r'boot\slot5.bin', 'inline:0': r'inline\0.js'}
cache = {}
def load(root, k):
    p = os.path.join(root, TGT[k]) if k in TGT else None
    if not p or not os.path.exists(p): return None
    key = (root, k)
    if key not in cache: cache[key] = open(p, encoding='latin-1').read()
    return cache[key]
def heads(t, name):
    out = []
    for m in re.finditer(r'function ' + re.escape(name) + r'\(', t): out.append(('f', t[m.start():m.start() + 90]))
    return out
KW = set('do if in of for let new try var case else enum eval null this true void with break catch class const false super throw while yield delete export import public return static switch typeof default extends finally package private continue debugger function arguments interface protected implements instanceof NaN Map Set'.split())
ids_re = re.compile(r'(?<![\w$.])([A-Za-z_$][\w$]{0,2})(?=\s*\()')
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.json'))):
    j = json.load(open(f, encoding='utf-8-sig'))
    for e in (j if isinstance(j, list) else [j]):
        k = e.get('target'); t90 = load(X90, k); t93 = load(X93, k)
        if t90 is None or t93 is None: continue
        rep = e.get('replacement', ''); anc = e.get('anchor', '') or ''
        anc_ids = set(re.findall(r'[A-Za-z_$][\w$]*', anc)) | set((e.get('binds') or {}).keys())
        defined = set(re.findall(r'function\s+([\w$]+)', rep)) | set(re.findall(r'(?:var|let|const)\s+([\w$]+)', rep)) | set(re.findall(r'[,(]\s*([\w$]+)\s*(?:,|\)\s*(?:=>|\{))', rep))
        bad = []
        for name in sorted(set(ids_re.findall(rep)) - KW - anc_ids - defined):
            h90 = heads(t90, name)
            if not h90: continue
            h93 = heads(t93, name)
            sig90 = [h[1][len('function ' + name):][:60] for h in h90]
            sig93 = [h[1][len('function ' + name):][:60] for h in h93]
            for s in sig90:
                if s in sig93: continue
                cand = sorted(set(m.group(1) for m in re.finditer(r'function ([\w$]+)' + re.escape(s), t93)))
                bad.append('%s: b90 head %r -> b93 %s' % (name, s[:45], cand or 'GONE'))
        if bad: print(os.path.basename(f), e['id'], ':', '; '.join(bad))
