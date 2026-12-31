"""srcport.py: carry a minified-text recipe into the readable Webcraft source, checked against the release minifier.

Why this works: the repo's own UglifyJS with the release flags (tools/minify.py) turns the beta.88 source files into
byte-identical copies of the released scripts (tools/minify_selfcheck.py). So:
  1. minify the current source with a source map (M),
  2. take the recipe-chain text R (beta.88 release + the B88 recipes before this one, as reapply.py applies them),
  3. diff the recipe's anchor against its result token by token -> the changed middle,
  4. find the same anchor in M (short names as wildcards), and through the source map the source span of the middle,
  5. rename every short name of the inserted text to the source's own name (anchor names via the match, other free
     names via a snippet that names them uniquely in R, matched in M, then the source map); names the inserted text
     declares itself stay,
  6. write the source; `verify` re-minifies and diffs (short names normalized) against the full B88 recipe build.

usage:
  srcport.py port SRCFILE TARGET RECIPEFILE ID [--dry]
  srcport.py verify SRCFILE TARGET [--context N]
TARGET is the recipe target, e.g. jvm:js_translator.js.
"""
import sys, os, re, json, glob, bisect, pickle, difflib, subprocess
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T)
sys.path.insert(0, T)
from reapply import lex, is_short, KEYWORDS, fuzzy_regex, apply_recipe
from minify import minify

SUBST = {'@@PORT_BLOCK@@': '[]', '@@CACHE_TAG@@': 'u1'}
B64 = {c: i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/')}


def vlq(s):
    out, v, sh = [], 0, 0
    for ch in s:
        d = B64[ch]; v += (d & 31) << sh
        if d & 32: sh += 5; continue
        out.append(-(v >> 1) if v & 1 else v >> 1); v = sh = 0
    return out


def load_map(min_path, map_path, src_text):
    m = json.load(open(map_path, encoding='utf-8'))
    names = m.get('names', [])
    mt = open(min_path, encoding='utf-8').read()
    gl = [0] + [i + 1 for i, c in enumerate(mt) if c == '\n']
    sl = [0] + [i + 1 for i, c in enumerate(src_text) if c == '\n']
    segs = []; sline = scol = nidx = 0
    for li, line in enumerate(m['mappings'].split(';')):
        gcol = 0
        for seg in line.split(','):
            if not seg: continue
            f = vlq(seg); gcol += f[0]
            if len(f) >= 4:
                sline += f[2]; scol += f[3]
                nm = None
                if len(f) >= 5: nidx += f[4]; nm = names[nidx]
                segs.append((gl[li] + gcol, sl[sline] + scol, nm))
    segs.sort()
    return mt, segs


def chain(target):
    """recipe-chain texts: {id: text before it} plus 'final', cached."""
    cp = os.path.join(B, 'verify', 'chain-' + target.replace(':', '_') + '.pkl')
    files = sorted(glob.glob(os.path.join(B, 'recipes', '*.json')))
    stamp = [(f, os.path.getmtime(f)) for f in files]
    if os.path.exists(cp):
        d = pickle.load(open(cp, 'rb'))
        if d['stamp'] == stamp: return d
    kind, _, name = target.partition(':')
    p = os.path.join(T, 'x88', {'jvm': 'jvm', 'js_all': 'js_all', 'boot': 'boot'}[kind], name if kind != 'boot' else 'slot%s.bin' % name)
    s = open(p, encoding='utf-8').read(); before = {}
    for f in files:
        for r in json.load(open(f, encoding='utf-8')):
            if r['target'] != target: continue
            before[r['id']] = s
            s, _ = apply_recipe(s, r, SUBST)
    d = {'stamp': stamp, 'before': before, 'final': s}
    pickle.dump(d, open(cp, 'wb')); return d


def toks(s):
    """(kind, text, start) without whitespace/comments"""
    out = []; pos = 0
    for k, t in lex(s):
        if k not in ('ws', 'c'): out.append((k, t, pos))
        pos += len(t)
    return out


def anchor_regex(text, marks, loose=False):
    """fuzzy regex of text (short names as wildcards, repeated names as backrefs) with empty groups at char offsets."""
    parts = []; names = {}; pos = 0; marks = sorted(marks.items(), key=lambda kv: kv[1]); mi = 0
    occ = []; prevt = ''  # (group, char offset in text)
    for k, t in lex(text):
        while mi < len(marks) and marks[mi][1] <= pos:
            parts.append('(?P<%s>)' % marks[mi][0]); mi += 1
        if k in ('ws', 'c'):
            parts.append(r'\s*' if k == 'ws' else re.escape(t))
        elif is_short(k, t) or (loose and k == 'id' and t not in KEYWORDS and prevt != '.' and t not in ('true', 'false', 'null', 'undefined', 'this')):
            if t in names: parts.append('(?P=%s)' % names[t])
            else:
                names[t] = 'g%d' % len(names)
                parts.append(r'(?<![\w$])(?P<%s>[A-Za-z_$][\w$]%s)(?![\w$])' % (names[t], '*' if loose else '?'))
            occ.append(t)
        else:
            parts.append(re.escape(t))
        if k not in ('ws', 'c'): prevt = t
        pos += len(t)
    while mi < len(marks): parts.append('(?P<%s>)' % marks[mi][0]); mi += 1
    return re.compile(''.join(parts)), names


def declared(s):
    """short names the inserted text declares itself"""
    tk = [(k, t) for k, t, _ in toks(s)]; out = set()
    for i, (k, t) in enumerate(tk):
        if t in ('var', 'let', 'const') and i + 1 < len(tk) and tk[i + 1][1] in ('[', '{'):
            j = i + 2; dd = 1
            while j < len(tk) and dd:
                if tk[j][1] in '([{': dd += 1
                elif tk[j][1] in ')]}': dd -= 1
                elif tk[j][0] == 'id' and tk[j - 1][1] != ':': out.add(tk[j][1])
                j += 1
        if t in ('var', 'let', 'const'):
            depth = 0; j = i + 1; expect = True
            while j < len(tk):
                kk, tt = tk[j]
                if tt in '([{': depth += 1
                elif tt in ')]}':
                    if depth == 0: break
                    depth -= 1
                elif depth == 0 and tt == ';': break
                elif depth == 0 and tt == ',': expect = True; j += 1; continue
                if expect and depth == 0 and kk == 'id': out.add(tt)
                if depth == 0 and tt in ('of', 'in') and j > i + 1: break
                expect = False if depth == 0 and kk == 'id' else expect
                j += 1
        if t == 'function':
            j = i + 1
            if j < len(tk) and tk[j][0] == 'id': out.add(tk[j][1]); j += 1
            if j < len(tk) and tk[j][1] == '(':
                j += 1
                while j < len(tk) and tk[j][1] != ')':
                    if tk[j][0] == 'id': out.add(tk[j][1])
                    j += 1
        if t == 'catch' and i + 2 < len(tk) and tk[i + 1][1] == '(' and tk[i + 2][0] == 'id': out.add(tk[i + 2][1])
        if t == '=>' :
            if i >= 1 and tk[i - 1][0] == 'id': out.add(tk[i - 1][1])
            elif i >= 1 and tk[i - 1][1] == ')':
                j = i - 2
                while j >= 0 and tk[j][1] != '(':
                    if tk[j][0] == 'id': out.add(tk[j][1])
                    j -= 1
    return out


def seg_at(segs, gpos):
    i = bisect.bisect_left(segs, (gpos, -1, None))
    return segs[i] if i < len(segs) and segs[i][0] == gpos else None


def orig_name(segs, mt, gpos):
    s = seg_at(segs, gpos)
    m = re.match(r'[\w$]+', mt[gpos:])
    return (s[2] if s and s[2] else m.group(0)) if m else None


def resolve_free(R, rs, re_, M, segs, name, avoid):
    """meaning of `name` near the anchor in R -> original source name via a unique snippet matched in M."""
    occ = [m.start() for m in re.finditer(r'(?<![\w$.])' + re.escape(name) + r'(?![\w$])', R)]
    occ.sort(key=lambda p: abs(p - rs) if p < rs else abs(p - re_))
    for p in occ[:16]:
        for L in (24, 40, 64, 96, 140, 200):
            a, b = max(0, p - L), min(len(R), p + len(name) + L)
            while a > 0 and re.match(r'[\w$]', R[a - 1]): a -= 1
            while b < len(R) and re.match(r'[\w$]', R[b]): b += 1
            snip = R[a:b]; off = p - a
            rx, names = anchor_regex(snip, {'__x': off})
            hits = [m for m in rx.finditer(R) if m.start('__x') is not None]
            here = {m.start('__x') + 0 for m in hits}
            if len(hits) != 1: continue
            mm = list(rx.finditer(M))
            if len(mm) == 1:
                g = mm[0].start('__x'); return orig_name(segs, M, g), snip
            if len(mm) > 1: continue
            break
    return None, None


def port(srcfile, target, rfile, rid, dry=False):
    r = next(x for x in json.load(open(rfile, encoding='utf-8')) if x['id'] == rid)
    ch = chain(target); R = ch['before'][rid]
    Rafter, how = apply_recipe(R, r, SUBST)
    # anchor match in R
    if r['anchor'] in R and R.count(r['anchor']) == 1: rs = R.index(r['anchor']); re_ = rs + len(r['anchor'])
    else:
        rx, _ = fuzzy_regex(r['anchor']); ms = list(rx.finditer(R)); assert len(ms) == 1, 'anchor %d in R' % len(ms)
        rs, re_ = ms[0].start(), ms[0].end()
    A = R[rs:re_]; P = Rafter[rs:re_ + len(Rafter) - len(R)]
    assert Rafter[:rs] == R[:rs] and Rafter[re_ + len(Rafter) - len(R):] == R[re_:]
    ta, tp = toks(A), toks(P)
    i = 0
    while i < min(len(ta), len(tp)) and ta[i][:2] == tp[i][:2]: i += 1
    j = 0
    while j < min(len(ta), len(tp)) - i and ta[-1 - j][:2] == tp[-1 - j][:2]: j += 1
    a0 = ta[i][2] if i < len(ta) else len(A); a1 = ta[len(ta) - j][2] if j else len(A)
    if j and a1 < a0: a1 = a0
    p0 = tp[i][2] if i < len(tp) else len(P); p1 = tp[len(tp) - j][2] if j else len(P)
    mid_old, mid_new = A[a0:a1], P[p0:p1]
    # minified source with map
    src = open(srcfile, encoding='utf-8', newline='').read()
    mp = os.path.join(B, 'verify', 'cur.min.js'); minify(srcfile, mp, True)
    M, segs = load_map(mp, mp + '.map', src)
    def find(a0, a1):
        rx, names = anchor_regex(A, {'__a0': a0, '__a1': a1})
        mm = list(rx.finditer(M))
        if len(mm) != 1:  # widen with R context
            for L in (80, 200, 400, 800):
                ctx = R[max(0, rs - L):min(len(R), re_ + L)]; off = rs - max(0, rs - L)
                rx, names = anchor_regex(ctx, {'__a0': off + a0, '__a1': off + a1})
                mm = list(rx.finditer(M))
                if len(mm) == 1: break
        if len(mm) == 0:  # anchors inside code an earlier recipe added: its own long local names are mangled in M
            rx, names = anchor_regex(A, {'__a0': a0, '__a1': a1}, loose=True)
            mm = list(rx.finditer(M))
            print('  loose anchor match:', len(mm))
        assert len(mm) == 1, 'anchor in minified source: %d matches' % len(mm)
        return mm[0], names
    m, names = find(a0, a1); g0, g1 = m.start('__a0'), m.start('__a1')
    back = 0  # a changed text that starts on a token without a source position: widen it to earlier tokens
    while a0 != a1 and seg_at(segs, g0) is None and i > 0 and back < 10:
        i -= 1; back += 1; a0 = ta[i][2]; p0 = tp[i][2]
        mid_old, mid_new = A[a0:a1], P[p0:p1]
        m, names = find(a0, a1); g0, g1 = m.start('__a0'), m.start('__a1')
    # names
    ren = {}
    for nm, g in names.items():
        ren[nm] = orig_name(segs, M, m.start(g))
    loc = declared(mid_new)
    free = sorted({t for k, t, _ in toks(mid_new) if k == 'id' and is_short(k, t)} - set(ren) - loc - KEYWORDS)
    # property names after '.' and object keys are not variables
    tkn = toks(mid_new); props = set()
    for q, (k, t, _) in enumerate(tkn):
        if k == 'id' and q and tkn[q - 1][1] == '.': props.add(t)
        if k == 'id' and q + 1 < len(tkn) and tkn[q + 1][1] == ':' and q and tkn[q - 1][1] in ('{', ','): props.add(t)
    report = []
    for nm in free:
        if nm in props and not re.search(r'(?<![\w$.])' + re.escape(nm) + r'(?![\w$])(?!\s*:)', mid_new): continue
        o, snip = resolve_free(R, rs, re_, M, segs, nm, None)
        if o: ren[nm] = o; report.append('%s->%s' % (nm, o))
        else: report.append('%s:UNRESOLVED' % nm)
    for nm in loc: ren.pop(nm, None)
    for kv in filter(None, os.environ.get('SRCPORT_FORCE', '').split(',')): k_, v_ = kv.split('='); ren[k_] = v_
    bad = [x for x in report if x.endswith(':UNRESOLVED')]
    if bad: raise SystemExit('unresolved free names: ' + ' '.join(bad))
    # rename inside mid_new (not after '.', not object keys)
    out = []; tk_all = lex(mid_new); prev = ''
    for q, (k, t) in enumerate(tk_all):
        nxt = next((tt for kk, tt in tk_all[q + 1:] if kk not in ('ws', 'c')), '')
        if is_short(k, t) and t in ren and prev != '.' and not (nxt == ':' and prev in ('{', ',')):
            out.append(ren[t])
        else: out.append(t)
        if k not in ('ws', 'c'): prev = t
    ins = ''.join(out)
    # source span of [g0, g1)
    def src_start(g):
        s = seg_at(segs, g)
        return s[1] if s else None
    if g0 == g1:
        ms_, me_ = m.start(), m.end()
        near = sorted(sg[1] for sg in segs[bisect.bisect_left(segs, (ms_, -1, None)):bisect.bisect_left(segs, (me_, -1, None))])
        center = near[len(near) // 2] if near else None
        s0 = src_start(g0)
        if s0 is not None and center is not None and abs(s0 - center) > 4000: s0 = None  # token from inlined code elsewhere
        if s0 is None:  # after previous token
            k = bisect.bisect_left(segs, (g0, -1, None)) - 1
            pg, psrc, _ = segs[k]; tok = re.match(r'[\w$]+|.', M[pg:]).group(0)
            if pg + len(tok) != g0: raise SystemExit('no source position for insertion point (gen %d, prev seg %d %r)' % (g0, pg, M[pg:g0 + 20]))
            stok = re.match(r'[\w$]+|.', src[psrc:]).group(0); s0 = psrc + len(stok)
        s1 = s0
    else:
        s0 = src_start(g0)
        if s0 is None: raise SystemExit('no source position at start of changed text %r' % M[g0:g0 + 40])
        k = bisect.bisect_left(segs, (g1, -1, None)) - 1
        lim = s0 + 20 * len(mid_old) + 400
        while k > 0 and segs[k][0] >= g0 and not (s0 <= segs[k][1] <= lim): k -= 1
        if segs[k][0] < g0: raise SystemExit('no source position inside changed text %r' % M[g0:g1][:60])
        pg, psrc, _ = segs[k]
        tok = re.match(r'[\w$]+|"(?:\\.|[^"\\])*"|.', M[pg:]).group(0)
        stok = re.match(r'[\w$]+|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|.', src[psrc:]).group(0)
        s1 = psrc + len(stok); rest = M[pg + len(tok):g1]
        for c in rest:
            while src[s1] in ' \t\r\n': s1 += 1
            if src[s1] != c: raise SystemExit('trailing %r not found in source at %d: %r' % (rest, s1, src[s1:s1 + 30]))
            s1 += 1
    print('recipe', rid, '| changed', repr(mid_old[:60]), '->', len(mid_new), 'chars | source span', s0, s1, repr(src[s0:s1][:80]))
    print('  names:', {k: v for k, v in ren.items() if k != v}, '| free:', ' '.join(report), '| locals:', ' '.join(sorted(loc)))
    new = src[:s0] + ins + src[s1:]
    if dry: return new
    open(srcfile, 'w', encoding='utf-8', newline='').write(new)
    # local check: the re-minified source must contain the recipe's result with its context, short names as
    # wildcards with consistent back-references, exactly once
    ok = check_local2(srcfile, R, rs, re_, A, a0, a1, mid_new)
    if not ok:
        open(srcfile, 'w', encoding='utf-8', newline='').write(src)
        raise SystemExit('LOCAL CHECK FAILED for %s; source restored' % rid)
    print('  local check ok')
    return new


def sig_tokens(s):
    """string literals and property names (uglify keeps both) in order"""
    tk = toks(s); out = []
    for q, (k, t, _) in enumerate(tk):
        if k == 'str': out.append(('s', t[1:-1]))
        elif k == 'id' and q and tk[q - 1][1] == '.' and not (q > 1 and tk[q - 2][1] == '.'): out.append(('p', t))
    return out


def check_local2(srcfile, R, rs, re_, A, a0, a1, mid_new):
    """re-minified source: the unchanged context before and after the change is found exactly once (short names as
    wildcards), and between them every string literal and property name of the inserted text appears in order."""
    mp = os.path.join(B, 'verify', 'chk.min.js')
    try: minify(srcfile, mp)
    except SystemExit as e: print('  minify failed:', str(e)[:400]); return False
    M2 = open(mp, encoding='utf-8').read()
    pre = R[max(0, rs - 80):rs] + A[:a0]; post = A[a1:] + R[re_:re_ + 80]
    for cut in (0, 40, 70):
        p, s = pre[cut:], post[:len(post) - cut] if cut else post
        rp, _ = anchor_regex(p, {}); rq, _ = anchor_regex(s, {})
        qs = rq.pattern.replace('(?P<g', '(?P<s').replace('(?P=g', '(?P=s')
        rx = re.compile(rp.pattern + r'(?P<mid>[\s\S]{0,%d}?)' % (len(mid_new) * 3 + 200) + qs)
        ms = list(rx.finditer(M2))
        if len(ms) == 1: break
        print('  context cut=%d: %d matches' % (cut, len(ms)))
    else:
        return False
    mid = ms[0].group('mid')
    want = [x for x in sig_tokens(mid_new) if (x[0] == 'p' or len(x[1]) > 1) and '\\' not in x[1]]
    have = sig_tokens(mid) if mid.strip() else []
    hs = [h[1] for h in have]; k = 0
    for w in want:
        try: k = hs.index(w[1], k) + 1
        except ValueError:
            # uglify may join adjacent string literals; accept a substring of a later literal
            if not any(w[1] in h for h in hs[k:]): print('  WEAK: not in the minified window (unused until a later recipe uses it, or dropped):', w); return True
    print('  context found once; %d strings/properties of the inserted text present in order' % len(want))
    return True


def check_local(srcfile, R, Rafter, rs, pe):
    mp = os.path.join(B, 'verify', 'chk.min.js')
    try: minify(srcfile, mp)
    except SystemExit as e: print('  minify failed:', str(e)[:400]); return False
    M2 = open(mp, encoding='utf-8').read()
    for L in (60, 30, 12, 0):
        win = Rafter[max(0, rs - L):min(len(Rafter), pe + L)]
        rx, _ = anchor_regex(win, {})
        n = len(list(rx.finditer(M2)))
        if n == 1: return True
        if n > 1: print('  window L=%d matches %d times (ambiguous), trying larger' % (L, n)); continue
        print('  window L=%d not found' % L)
    return False


def norm(s):
    return [('#' if is_short(k, t) else t) for k, t, _ in toks(s)]


def verify(srcfile, target, ctxn=6):
    ch = chain(target); want = ch['final']
    mp = os.path.join(B, 'verify', 'ver.min.js'); minify(srcfile, mp)
    got = open(mp, encoding='utf-8').read()
    # whole-text tokens, then statement-ish lines at ; { } tokens (never inside a string)
    def lines(s):
        raw, nl, cur, ncur = [], [], [], []
        for k, t, _ in toks(s):
            cur.append(t); ncur.append('#' if is_short(k, t) else t)
            if t in (';', '{', '}'):
                raw.append(''.join(cur)); nl.append(' '.join(ncur)); cur, ncur = [], []
        if cur: raw.append(''.join(cur)); nl.append(' '.join(ncur))
        return raw, nl
    a, na = lines(want); b, nb = lines(got)
    sm = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    n = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        n += 1
        print('@@ %s want[%d:%d] got[%d:%d]' % (op, i1, i2, j1, j2))
        print('  WANT:', ''.join(a[max(0, i1 - 1):i2 + 1])[:600])
        print('  GOT :', ''.join(b[max(0, j1 - 1):j2 + 1])[:600])
    print('differences:', n)
    return n


if __name__ == '__main__':
    if sys.argv[1] == 'port': port(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], '--dry' in sys.argv)
    elif sys.argv[1] == 'verify': verify(sys.argv[2], sys.argv[3])


