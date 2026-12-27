"""For every recipe, list the short identifiers its replacement uses that neither its anchor nor its binds
cover, and check whether each one still names the same function in beta.84 as in beta.70.
usage: freeids.py <recipe files...>"""
import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'D-tools'))
from reapply import lex, is_short, KEYWORDS

W = os.path.dirname(os.path.abspath(__file__))


def target_file(v, t):
    kind, _, name = t.partition(':')
    if kind == 'jvm': return os.path.join(W, v, 'jvm', name)
    if kind == 'js_all': return os.path.join(W, v, 'js_all', name)
    if kind == 'boot': return os.path.join(W, v, 'boot', 'slot%s.bin' % name)
    return None


cache = {}
def text(v, t):
    p = target_file(v, t)
    if p is None: return None
    if p not in cache: cache[p] = open(p, encoding='utf-8', errors='replace').read()
    return cache[p]


def ids(s):
    toks = [x for x in lex(s) if x[0] != 'ws']; out = []
    for n, (k, t) in enumerate(toks):
        if not is_short(k, t): continue
        prev = toks[n - 1][1] if n else ''
        nxt = toks[n + 1][1] if n + 1 < len(toks) else ''
        if prev == '.': continue                      # property access
        if nxt == ':' and prev in ('{', ','): continue  # object literal key
        out.append(t)
    return out


def norm(s):  # short identifiers to a placeholder, for body comparison
    return ''.join('#' if is_short(k, t) else t for k, t in lex(s))


def defsig(src, name):
    for pat in (r'function %s\(' % re.escape(name), r'(?<![\w$.])%s=function\(' % re.escape(name)):
        m = re.search(pat, src)
        if m: return m.end(), src[m.end():m.end() + 160]
    return None, None


def find84(src84, body70, name):
    n70 = norm(body70)
    hits = set()
    for m in re.finditer(r'function ([A-Za-z_$][\w$]?)\(', src84):
        if norm(src84[m.end():m.end() + 160])[:len(n70) - 8] == n70[:len(n70) - 8]: hits.add(m.group(1))
    return hits


def cnt(s, i): return len(re.findall(r'(?<![\w$.])' + re.escape(i) + r'(?![\w$])', s))

for f in sys.argv[1:]:
    for r in json.load(open(f, encoding='utf-8')):
        if 'anchor' not in r: continue
        covered = set(ids(r['anchor'])) | set((r.get('binds') or {}).keys())
        rep = re.sub(r'/\*.*?\*/', ' ', r['replacement'], flags=re.S)
        rep = re.sub(r'(?m)^\s*//.*$', ' ', rep)
        # names the replacement declares itself (params, var/let/const)
        local = set(re.findall(r'(?:var|let|const)\s+([A-Za-z_$][\w$]?)\b', rep))
        for m in re.finditer(r'function\s*[\w$]*\(([^)]*)\)', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
        for m in re.finditer(r'\(([\w$,\s]*)\)\s*=>', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
        for m in re.finditer(r'(?<![\w$.])([A-Za-z_$][\w$]?)\s*=>', rep): local.add(m.group(1))
        for m in re.finditer(r'catch\s*\(\s*([\w$]+)\s*\)', rep): local.add(m.group(1))
        for m in re.finditer(r'for\s*\(\s*(?:var|let|const)?\s*([\w$]+)\s+of', rep): local.add(m.group(1))
        free = sorted({i for i in ids(rep) if i not in covered and i not in local and i not in ('e', 't')} - KEYWORDS)
        if not free: continue
        s70, s84 = text('x70', r['target']), text('x84', r['target'])
        out = []
        for i in free:
            if s70 is None: out.append(i + ':?'); continue
            c70, c84 = cnt(s70, i), cnt(s84, i)
            if c70 > 20 and (c84 < c70 * 0.5 or c84 > c70 * 2): out.append('%s:USE-COUNT %d->%d' % (i, c70, c84)); continue
            pos, body = defsig(s70, i)
            if body is None: out.append(i + ':not-a-function-in-b70'); continue
            hits = find84(s84, body, i)
            if hits == {i}: out.append(i + ':same')
            elif hits: out.append(i + '->' + '/'.join(sorted(hits)))
            else: out.append(i + ':NOT-FOUND-in-b84')
        bad = [o for o in out if not o.endswith(':same')]
        print('%-40s %-24s %s' % (r['id'], r['target'], ' '.join(out) if bad else 'all same: ' + ' '.join(free)))
