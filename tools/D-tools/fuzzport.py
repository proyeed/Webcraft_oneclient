"""Carry token-diff hunks from beta.54 to a newer beta whose minifier renamed short identifiers.
Matches pre+old+post context with short identifiers (<=2 chars) wildcarded, maps the renamed identifiers,
and rewrites the hunk's new text with the mapping. Writes recipes for review.
usage: fuzzport.py hunks.json old54.js target.js out-recipes.json [only=1,2,3]"""
import sys, re, json
import os
TOK = re.compile(r'[A-Za-z_$][\w$]*|\d[\w.]*|\s+|.', re.S) if os.environ.get('NOSTR') else re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|[A-Za-z_$][\w$]*|\d[\w.]*|\s+|.', re.S)


def lex(s):
    out = []; pos = 0
    for m in TOK.finditer(s): out.append((m.group(0), m.start()))
    return out


def short(t): return bool(re.fullmatch(r'[A-Za-z_$][\w$]?', t)) and t not in KEEP
KEEP = {'if', 'in', 'do', 'of'}


def norm(t): return 'ID' if short(t) else t

hunks = json.load(open(sys.argv[1], encoding='utf-8'))
o54 = open(sys.argv[2], encoding='utf-8').read(); tgt = open(sys.argv[3], encoding='utf-8').read()
only = None
if len(sys.argv) > 5: only = {int(x) for x in sys.argv[5].split(',')}
import bisect
O = lex(o54); Opos = [p for _, p in O]
T = lex(tgt); Tn = [norm(t) for t, _ in T]
# index target by normalized token for quick candidate search
from collections import defaultdict
idx = defaultdict(list)
for i, t in enumerate(Tn): idx[t].append(i)
recipes = []
for h in hunks:
    if only and h['n'] not in only: continue
    i0 = bisect.bisect_left(Opos, h['pos']); i1 = bisect.bisect_left(Opos, h['pos'] + len(h['old']))
    if i0 >= len(Opos) or Opos[i0] != h['pos'] or (i1 < len(Opos) and Opos[i1] != h['pos'] + len(h['old'])):
        recipes.append(dict(n=h['n'], status='TOKALIGN')); continue
    pre = O[max(0, i0 - 100):i0]; old = O[i0:i1]; post = O[i1:i1 + 100]
    best = None
    for n in (80, 60, 40, 30, 20, 14, 10, 7):
        P = pre[-n:]; Q = post[:n]
        seq = [norm(t) for t, _ in P + old + Q]
        if not seq: continue
        # anchor on the rarest token
        k = min(range(len(seq)), key=lambda j: len(idx.get(seq[j], ())) if seq[j] != 'ID' else 1e9)
        cands = []
        for i in idx.get(seq[k], ()):
            s = i - k
            if s < 0 or s + len(seq) > len(Tn): continue
            if Tn[s:s + len(seq)] == seq: cands.append(s)
            if len(cands) > 1: break
        if len(cands) == 1:
            best = (n, cands[0], P, Q); break
    if not best:
        recipes.append(dict(n=h['n'], status='NOMATCH', old=h['old'][:200], new=h['new'][:200])); continue
    n, s, P, Q = best
    win = P + old + Q; mp = {}; bad = []
    for (a, _), (b, _) in zip(win, T[s:s + len(win)]):
        if short(a):
            if mp.get(a, b) != b: bad.append((a, mp[a], b))
            mp.setdefault(a, b)
    # rewrite new
    newt = lex(h['new']); unmapped = set(); out = []
    for t, _ in newt:
        if short(t):
            if t in mp: out.append(mp[t])
            else: unmapped.add(t); out.append(t)
        else: out.append(t)
    new = ''.join(out)
    a0 = T[s][1]; a1 = T[s + len(win) - 1][1] + len(T[s + len(win) - 1][0])
    p0 = T[s + len(P)][1] if old else (T[s + len(P)][1] if len(P) < len(win) else a1)
    anchor = tgt[a0:a1]
    # position of hunk within anchor
    cut0 = T[s + len(P)][1] - a0 if len(P) < len(win) else len(anchor)
    cut1 = (T[s + len(P) + len(old)][1] - a0) if len(P) + len(old) < len(win) else len(anchor)
    repl = anchor[:cut0] + new + anchor[cut1:]
    renamed = {k: v for k, v in mp.items() if k != v}
    recipes.append(dict(n=h['n'], status='OK' if not bad else 'CONFLICT', ctx=n, anchor=anchor, replacement=repl,
                        renamed=renamed, unmapped=sorted(unmapped), conflicts=bad[:5], count=tgt.count(anchor)))
json.dump(recipes, open(sys.argv[4], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for r in recipes:
    print(r['n'], r['status'], 'ctx', r.get('ctx'), 'count', r.get('count'), 'renamed', r.get('renamed'), 'unmapped', r.get('unmapped'))


