"""Usage-fingerprint check for the free short identifiers of each recipe replacement (not covered by anchor or binds).
For identifier X, take its most frequent right-context in beta.70 (next 8 chars) and find which identifier carries
the same context about as often in beta.84. Prints only identifiers whose beta.84 owner differs.
usage: fpids.py <recipe files...>"""
import sys, os, re, json, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'D-tools'))
from reapply import lex, is_short, KEYWORDS
import freeids2 as F  # reuses ids(), target_file(), text()


def contexts(src, x):
    c = collections.Counter()
    for m in re.finditer(r'(?<![\w$.])' + re.escape(x) + r'(?![\w$])', src):
        c[src[m.end():m.end() + 8]] += 1
    return c


def owner84(src84, ctx, n70):
    c = collections.Counter()
    for m in re.finditer(r'(?<![\w$.])([A-Za-z_$][\w$]?)' + re.escape(ctx), src84): c[m.group(1)] += 1
    return c.most_common(3)


for f in sys.argv[1:]:
    for r in json.load(open(f, encoding='utf-8')):
        if 'anchor' not in r: continue
        rep = re.sub(r'/\*.*?\*/', ' ', r['replacement'], flags=re.S)
        covered = set(F.ids(r['anchor'])) | set((r.get('binds') or {}).keys())
        local = set(re.findall(r'(?:var|let|const)\s+([A-Za-z_$][\w$]?)\b', rep))
        for m in re.finditer(r'function\s*[\w$]*\(([^)]*)\)', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
        for m in re.finditer(r'\(([\w$,\s]*)\)\s*=>', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
        for m in re.finditer(r'(?<![\w$.])([A-Za-z_$][\w$]?)\s*=>', rep): local.add(m.group(1))
        for m in re.finditer(r'catch\s*\(\s*([\w$]+)\s*\)', rep): local.add(m.group(1))
        for m in re.finditer(r'(?:const|let|var)\s*\[([^\]]*)\]', rep): local |= {p.strip() for p in m.group(1).split(',') if p.strip()}
        free = sorted({i for i in F.ids(rep) if i not in covered and i not in local} - KEYWORDS)
        s70, s84 = F.text('x70', r['target']), F.text('x84', r['target'])
        if s70 is None: continue
        bad = []
        for x in free:
            c70 = contexts(s70, x)
            if sum(c70.values()) < 8: continue  # a local or rare name: not a translator-wide global
            ctx, n = c70.most_common(1)[0]
            if n < 5: continue
            own = owner84(s84, ctx, n)
            if own and own[0][0] != x and own[0][1] >= n * 0.6:
                bad.append('%s->%s (ctx %r %d/%d)' % (x, own[0][0], ctx, n, own[0][1]))
        if bad: print('%-36s %s' % (r['id'], '; '.join(bad)))
