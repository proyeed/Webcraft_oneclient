"""rebind.py [--write]: for every recipe (apply order), find the short names its replacement uses that its anchor and binds
do not cover ("free" names), and resolve what each one names on beta.88. Method: apply the recipes in order to beta.70
(where they were written) and beta.88 side by side; for each free name X take the occurrences of X in the beta.70 text
nearest the anchor, grow a snippet around one until it fuzzy-matches exactly one distinct X in beta.70, then match the
same snippet on beta.88. A name whose beta.88 owner differs gets a bind (reapply.py then renames it); --write saves them."""
import sys, os, re, json, glob
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T)
sys.path.insert(0, T)
WRITE = '--write' in sys.argv; sys.argv = sys.argv[:1]  # freeids2 runs over argv on import
from reapply import lex, is_short, KEYWORDS, fuzzy_regex, apply_recipe, resolve_binds
import freeids2 as F

def load(v, t):
    kind, _, name = t.partition(':')
    if kind == 'jvm': p = os.path.join(T, v, 'jvm', name)
    elif kind == 'js_all': p = os.path.join(T, v, 'js_all', name)
    elif kind == 'boot': p = os.path.join(T, v, 'boot', 'slot%s.bin' % name)
    else:
        for f in glob.glob(os.path.join(T, v, 'inline', '*.js')):
            s = open(f, encoding='utf-8', errors='replace').read()
            if name in s: return s
        return None
    return open(p, encoding='utf-8', errors='replace').read()

def free_names(r):
    covered = set(F.ids(r['anchor'])) | set((r.get('binds') or {}).keys())
    rep = re.sub(r'/\*.*?\*/', ' ', r['replacement'], flags=re.S)
    local = set(re.findall(r'(?:var|let|const)\s+([A-Za-z_$][\w$]?)\b', rep))
    for m in re.finditer(r'function\s*[\w$]*\(([^)]*)\)', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
    for m in re.finditer(r'\(([\w$,\s]*)\)\s*=>', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
    for m in re.finditer(r'(?<![\w$.])([A-Za-z_$][\w$]?)\s*=>', rep): local.add(m.group(1))
    for m in re.finditer(r'catch\s*\(\s*([\w$]+)\s*\)', rep): local.add(m.group(1))
    for m in re.finditer(r'(?:const|let|var)\s*\[([^\]]*)\]', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
    for m in re.finditer(r'for\s*\(\s*(?:var|let|const)?\s*([\w$]+)\s+(?:of|in)\b', rep): local.add(m.group(1))
    return sorted({i for i in F.ids(rep) if i not in covered and i not in local} - KEYWORDS)

def anchor_pos(s, r):
    i = s.find(r['anchor'])
    if i >= 0: return i, i + len(r['anchor'])
    rx, _ = fuzzy_regex(r['anchor']); m = rx.search(s)
    return (m.start(), m.end()) if m else (None, None)

TOK = re.compile(r'[\w$]+|.', re.S)
def snippet(s, p, x, L):
    a, b = max(0, p - L), min(len(s), p + len(x) + L)
    while a > 0 and re.match(r'[\w$]', s[a - 1]) and re.match(r'[\w$]', s[a]): a -= 1
    while b < len(s) and re.match(r'[\w$]', s[b - 1]) and re.match(r'[\w$]', s[b]): b += 1
    return s[a:b], p - a

def resolve(s70, s88, x, a0, a1):
    occ = [m.start() for m in re.finditer(r'(?<![\w$.])' + re.escape(x) + r'(?![\w$])', s70)]
    if not occ: return None, None, 'no-occurrence-in-b70'
    occ.sort(key=lambda p: 0 if a0 is None else (abs(p - a0) if p < a0 else abs(p - a1)))
    for p in occ[:12]:
        for L in (16, 24, 32, 48, 64, 96, 140):
            snip, off = snippet(s70, p, x, L)
            # the target occurrence must be the name to capture: put a unique marker group on it
            rx, names = fuzzy_regex(snip)
            if x not in names: break
            f70 = {m.group(names[x]) for m in rx.finditer(s70)}
            if f70 != {x}: continue
            f88 = {m.group(names[x]) for m in rx.finditer(s88)}
            if len(f88) == 1: return f88.pop(), snip, 'ok'
            if len(f88) > 1: continue
            break  # 0 matches on b88 at this length: longer is no better; try the next occurrence
    return None, None, 'unresolved'

write = WRITE
files = sorted(glob.glob(os.path.join(os.environ.get('RECIPES_DIR', os.path.join(B, 'recipes')), '*.json')))
t70, t88, t84 = {}, {}, {}
subst = {'@@PORT_BLOCK@@': '[]', '@@CACHE_TAG@@': 'X'}
report = []
for f in files:
    d = json.load(open(f, encoding='utf-8')); changed = False
    for r in d:
        t = r['target']
        if t not in t70: t70[t] = load('x70', t); t88[t] = load('x88', t); t84[t] = load('x84', t)
        s70, s88 = (t84[t] if os.path.basename(f).startswith('40__U1-') else t70[t]), t88[t]
        if 'anchor' in r and not any(os.path.basename(f).startswith(x) for x in os.environ.get('REBIND_NATIVE', '').split(',') if x):
            a0, a1 = anchor_pos(s70, r)
            for x in free_names(r):
                if x in ('@', ): continue
                nm, snip, why = resolve(s70, s88, x, a0, a1)
                if nm is None: report.append((r['id'], x, why, '')); continue
                if nm != x:
                    report.append((r['id'], x, '->' + nm, snip))
                    r.setdefault('binds', {})[x] = snip; changed = True
                else: report.append((r['id'], x, 'same', ''))
        else:
            report.append((r['id'], '-', 'regex recipe: check by hand', ''))
        try:
            if os.path.basename(f).startswith('40__U1-'): t84[t], _ = apply_recipe(s70, r, subst)
            else: t70[t], _ = apply_recipe(s70, r, subst)
        except Exception as e: report.append((r['id'], '-', 'b70 apply: %s' % e, ''))
        try: t88[t], _ = apply_recipe(s88, r, subst)
        except Exception as e: report.append((r['id'], '-', 'b88 apply: %s' % e, ''))
    if write and changed: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for row in report:
    if row[2] != 'same': print('%-40s %-4s %s %s' % (row[0], row[1], row[2], json.dumps(row[3])[:120]))
print('rows', len(report), 'changed', sum(1 for r in report if r[2].startswith('->')), 'unresolved', sum(1 for r in report if r[2] in ('unresolved', 'no-occurrence-in-b70')))

