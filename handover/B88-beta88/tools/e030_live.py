"""e030_live.py: carry E's live 030 (webcraft-E\\recipes\\030-accessor-ifaces.json, with the E9 edits; rebuilt from the
JSON as E asks, not from hook-accessor-ifaces.js) into the source, as the difference from the pinned E4-1838 030 that U3's
patch carries. Each changed piece is found by its unchanged text on both sides in the source; Qa -> parseClass as in the
rest of U3's copy of the installer."""
import json, os, re, difflib, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(B, os.environ.get('B88_WT', 'src-b88'))
p = os.path.join(W, 'target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js')
old = json.load(open(os.path.join(B, 'recipes', '06__030-accessor-ifaces.E4-1838.json'), encoding='utf-8'))[0]['replacement']
new = json.load(open(os.path.join(B, 'source', 'incoming', '030-accessor-ifaces.E-live.json'), encoding='utf-8'))[0]['replacement']
ren = lambda t: re.sub(r'(?<![\w$.])Qa(?![\w$])', 'parseClass', t)
s = open(p, encoding='utf-8', newline='').read()
ops = [o for o in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if o[0] != 'equal']
for k in range(len(ops) - 1, -1, -1):
    op, i1, i2, j1, j2 = ops[k]
    lo = ops[k - 1][2] if k else 0; hi = ops[k + 1][1] if k + 1 < len(ops) else len(old)
    for L in (40, 80, 160, 320):
        lc, rc = ren(old[max(lo, i1 - L):i1]), ren(old[i2:min(hi, i2 + L)])
        pat = re.escape(lc) + '(' + re.escape(ren(old[i1:i2])) + ')' + re.escape(rc)
        ms = list(re.finditer(pat, s))
        if len(ms) == 1: break
    assert len(ms) == 1, (op, i1, len(ms), lc[-60:], rc[:60])
    m = ms[0]; s = s[:m.start(1)] + ren(new[j1:j2]) + s[m.end(1):]
    print(op, i1, i2, '->', j2 - j1, 'chars')
open(p, 'w', encoding='utf-8', newline='').write(s)
