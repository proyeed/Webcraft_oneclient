"""B34S: CMP3's tagproof_cmp3.py (S35 weave tag, CMP3 v2) rerun on the COMBINED b93-34s inputs.
  0. mirror: v1 on B33S's inputs reproduces B33S's logged tags; v2 on B34S's inputs reproduces this build's logged tags
  1. CMP3's must-move (kernels) and must-stay sets on the b93-34s recipe list, plus must-move checks for this stage's own
     additions: remove/edit a NET4 740 entry, edit 650a-v2, drop the RULE1 ports dir (port block changes)
  2. CMP3's two v2 mutants (kernels not keyed / no stock kernels hash) must be caught
Reads only; prints. usage: tagproof_b34.py lithium|plain"""
import sys, os, json, importlib.util
T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T); sys.path.insert(1, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
sys.path.append(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP3-cache-gaps\tools')
sys.path.append(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S35-cache-tag\tools')
import reapply, weavetag as v2, inputs33
import inputs as s35in
from wc import Html


def mod(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


v1 = mod('weavetag_s35', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S35-cache-tag\tools\weavetag.py')
kind = sys.argv[1]
H = s35in.H; B = H / 'B34S-b93-34-stage'; I34 = B / 'inputs'
EXPECT_B33S = {'lithium': 'wc-c60a5cc986', 'plain': 'wc-08db05d053'}
EXPECT_B34S = {'lithium': 'wc-e2dffaff55', 'plain': 'wc-c59a2ec6b6'}   # B34S build logs
NEUTRAL = v2.load_neutral(str(B / 'tools' / 'weave-neutral.json'))


def load34(with_rule1=True):  # = tools\split.py b34 (recipe dirs, port order)
    I = s35in.load(kind, extra_after=[I34 / r for r in ('r620', 'r625', 'r633', 'r645', 'r646', 'r650', 'r700', 'r710', 'r720', 'r721', 'r740')])
    B90 = H / 'B90-beta90'; B6 = H / 'B93-3'
    ports = ([str(I34 / 'ports' / 'RULE1')] if with_rule1 else []) + [str(I34 / 'ports' / 'PX1'), str(I34 / 'ports' / 'FB2'), str(H / 'MIX2-polydium-oneconfig' / 'ports')]
    ports += [str(d) for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json')))]
    ports += [str(d) for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir())]
    ports += [str(H / 'P1-pruned-injectors' / 'ports'), str(H / 'NET1-polyplus-connection' / 'ports')]
    ports += [str(I34 / 'ports' / x) for x in ('INJ1', 'FB3', 'FB4')]
    ports += [str(H / 'P90-4-b90-start' / 'ports' / 'P90-4')]
    I['ports'] = ports
    return I


def block_of(I): return reapply.port_block(reapply.load_ports(I['ports']), json.load(open(I['gpu'], encoding='utf-8')))


html = Html(inputs33.load(kind, False)['stock'])
FP1, FP2 = v1.stock_fingerprint(html), v2.stock_fingerprint(html)
I33 = inputs33.load(kind, False)
t1a = v1.weave_tag(FP1, block_of(I33), [r for _, _, r in I33['recipes']], NEUTRAL)[0]
print('== %s' % kind)
print('0a. v1 tag on B33S inputs: %s | B33S build log: %s | %s' % (t1a, EXPECT_B33S[kind], 'REPRODUCED' if t1a == EXPECT_B33S[kind] else 'MISMATCH'))
I = load34(); BLOCK = block_of(I); R = [r for _, _, r in I['recipes']]
BLOCK_NO_RULE1 = block_of(load34(False))
t2, rep2 = v2.weave_tag(FP2, BLOCK, R, NEUTRAL)
print('0b. v2 tag on B34S inputs: %s | B34S build log: %s | %s | keyed %d of %d' % (t2, EXPECT_B34S[kind], 'REPRODUCED' if t2 == EXPECT_B34S[kind] else 'MISMATCH',
      sum(x[2] for x in rep2), len(rep2)))
ids = [r.get('id') for r in R]
print('   recipe ids: NET4-740 x%d, NET3-730 x%d, CMP3-650*-v2 x%d, CMP2-650 x%d' % (sum(str(i).startswith('NET4-740') for i in ids), sum(str(i).startswith('NET3-730') for i in ids),
      sum(str(i).startswith('CMP3-650') for i in ids), sum(str(i).startswith('CMP2-650') for i in ids)))


def edit(rs, rid, suffix='/*x*/'):
    return [dict(r, replacement=r['replacement'] + suffix) if r.get('id') == rid else r for r in rs]


K = 'CMP1-646a-inflate-big-entry-own-memory'; N = 'NET4-740-n-async-gate'; C650 = 'CMP3-650a-v2-inert-plugin-rule'
for k in (K, N, C650): assert ids.count(k) == 1, k
probe = lambda t: {'id': 'B34S-probe-' + t.split(':')[-1], 'target': t, 'anchor': 'x', 'replacement': 'y'}
fp_k = lambda fp: dict(fp, js_all={'js_simd_kernels': '0' * 64}) if 'js_all' in fp else fp
MOVE = [('remove 646a (js_all:js_simd_kernels.js)', lambda fp: (fp, [r for r in R if r.get('id') != K], BLOCK)),
        ('edit 646a replacement', lambda fp: (fp, edit(R, K), BLOCK)),
        ('add a js_all:js_simd_kernels.js recipe', lambda fp: (fp, R + [probe('js_all:js_simd_kernels.js')], BLOCK)),
        ('change stock js_simd_kernels text', lambda fp: (fp_k(fp), R, BLOCK)),
        ('B34S: remove NET4 740-n', lambda fp: (fp, [r for r in R if r.get('id') != N], BLOCK)),
        ('B34S: edit NET4 740-n replacement', lambda fp: (fp, edit(R, N), BLOCK)),
        ('B34S: edit CMP3 650a-v2 replacement', lambda fp: (fp, edit(R, C650), BLOCK)),
        ('B34S: drop RULE1 ports (B4/FB3 entries back)', lambda fp: (fp, R, BLOCK_NO_RULE1))]
STAY = [('add js_all:js_net.js recipe', lambda fp: (fp, R + [probe('js_all:js_net.js')], BLOCK)),
        ('add js_all:js_wgsl.js recipe', lambda fp: (fp, R + [probe('js_all:js_wgsl.js')], BLOCK)),
        ('add boot:4 Console-only recipe', lambda fp: (fp, R + [probe('boot:4')], BLOCK)),
        ('edit 721 vault entry (inline)', lambda fp: (fp, edit(R, next(r['id'] for r in R if r['id'].startswith('PX1-721'))), BLOCK)),
        ('change stock js_net text (not fingerprinted)', lambda fp: (fp, R, BLOCK))]


def run(name, tagf, fp, verbose=True):
    base = tagf(fp, BLOCK, R, NEUTRAL)[0]; bad = []
    for n, mk in MOVE:
        f, r, b = mk(fp); ok = tagf(f, b, r, NEUTRAL)[0] != base
        if verbose: print('  must move  %-48s %s' % (n, 'MOVES (ok)' if ok else 'SAME  (FAIL)'))
        if not ok: bad.append('move: ' + n)
    for n, mk in STAY:
        f, r, b = mk(fp); ok = tagf(f, b, r, NEUTRAL)[0] == base
        if verbose: print('  must stay  %-48s %s' % (n, 'same  (ok)' if ok else 'MOVES (FAIL)'))
        if not ok: bad.append('stay: ' + n)
    print('%s: %d failures %s' % (name, len(bad), bad)); return bad


print('\n1. v2 (CMP3) tag on b93-34s inputs')
b2 = run('v2 tag', v2.weave_tag, FP2)
print('\n   v1 (S35) tag, for comparison (the F11 gap)')
b1 = run('v1 tag', v1.weave_tag, FP1)
print('\n2. mutants of v2: each must be caught')
saved = v2.WEAVE_NONJVM
v2.WEAVE_NONJVM = tuple(x for x in saved if x != 'js_all:js_simd_kernels.js')
m1 = run('mutant: kernels not in WEAVE_NONJVM', v2.weave_tag, FP2, False)
v2.WEAVE_NONJVM = saved
m2 = run('mutant: no stock kernels hash', lambda f, b, r, n: v2.weave_tag({k: v for k, v in f.items() if k != 'js_all'}, b, r, n), FP2)
ok = not b2 and t1a == EXPECT_B33S[kind] and t2 == EXPECT_B34S[kind]
print('\nRESULT %s: v2 %s; v1 failures %d (expected > 0); mutants %s' % (kind, 'PASS' if ok else 'FAIL', len(b1), 'all caught' if m1 and m2 else 'NOT all caught'))
