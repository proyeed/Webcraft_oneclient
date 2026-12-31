# SPL1 copy of S35\tools\tagproof.py for b93-33s: reapply/weavetag/guard from S35\tools (same sha256 as B33S\tools copies), inputs from SPL1 inputs.py (B33S line), neutral list B33S\tools\weave-neutral.json (same sha256 as S35's).
"""S35 offline proof for the weave-cache tag.
  A. per recipe file of b93-32: does taking it out move the weave tag (and the old B93-15 "jvm" tag)? with the class reason.
  B. must-move / must-stay perturbations (633 added, a bridge recipe edited, a neutral recipe edited, a port changed,
     stock translator changed, engine chunk changed, version changed, runtime.js recipe added, boot:4 log recipe added...).
  C. deliberately broken tag functions: each must fail at least one check in B.
usage: tagproof.py lithium|plain"""
import sys, os, json, hashlib, copy, collections
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S35-cache-tag\tools')
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
import reapply, weavetag
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inputs import load, H
from wc import Html

kind = sys.argv[1]
I = load(kind)
S35 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S35-cache-tag'
NEUTRAL = weavetag.load_neutral(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\tools\weave-neutral.json')
entries = reapply.load_ports(I['ports']); gpu = json.load(open(I['gpu'], encoding='utf-8'))
BLOCK = reapply.port_block(entries, gpu)
STOCK = weavetag.stock_fingerprint(Html(I['stock']))
REC = [(d.split('handover\\')[-1], fn, r) for d, fn, r in I['recipes']]
R = [r for _, _, r in REC]


def jvm_tag(stock, block, recipes, neutral):  # B93-15 mode, as in reapply.py today
    jr = [r for r in recipes if str(r.get('target', '')).startswith('jvm:')]
    return 'wc-' + hashlib.sha256((block + json.dumps(jr, sort_keys=True)).encode()).hexdigest()[:10]


def weave(stock, block, recipes, neutral): return weavetag.weave_tag(stock, block, recipes, neutral)[0]


base_w = weave(STOCK, BLOCK, R, NEUTRAL); base_j = jvm_tag(STOCK, BLOCK, R, NEUTRAL)
print('== %s: %d recipes, %d port entries' % (kind, len(R), len(entries)))
print('B93-15 jvm-mode tag (what b93-32 shipped):', base_j)
print('S35 weave tag:', base_w)
_, rep = weavetag.weave_tag(STOCK, BLOCK, R, NEUTRAL)
print('recipes in the weave key:', sum(1 for x in rep if x[2]), 'of', len(rep), '| why counts:',
      dict(collections.Counter(x[3].split(' ')[0].rstrip(':') if not x[3].startswith('neutral:') else x[3] for x in rep)))

# ---- A. per file
print('\n== A. take one recipe file out: does the tag move?  (file | targets | weave tag moves | jvm tag moves | reason)')
files = collections.OrderedDict()
for d, fn, r in REC: files.setdefault((d, fn), []).append(r)
moved_cnt = collections.Counter()
for (d, fn), rs in files.items():
    ids = set(id(r) for r in rs)
    rest = [r for r in R if id(r) not in ids]
    mw = weave(STOCK, BLOCK, rest, NEUTRAL) != base_w; mj = jvm_tag(STOCK, BLOCK, rest, NEUTRAL) != base_j
    whys = sorted(set(weavetag.classify(r, NEUTRAL)[1] for r in rs))
    tg = sorted(set(str(r.get('target')) for r in rs))
    moved_cnt[(mw, mj)] += 1
    print('%-34s %-42s %-44s weave %-5s jvm %-5s %s' % (d[:34], fn[:42], ','.join(tg)[:44], 'MOVES' if mw else 'same', 'MOVES' if mj else 'same', '; '.join(whys)[:90]))
print('summary (weave moves, jvm moves) -> files:', {('weave ' + ('moves' if a else 'same') + ' / jvm ' + ('moves' if b else 'same')): n for (a, b), n in moved_cnt.items()})

# ---- B. perturbations
r633 = json.load(open(H / 'S33-mixin-setup' / 'recipes' / '633-S33-string-replace-cc-memo.json', encoding='utf-8'))


def edit(rs, rid, field='replacement', suffix='/*x*/'):
    out = []
    for r in rs:
        if r.get('id') == rid: r = dict(r); r[field] = (r.get(field) or '') + suffix
        out.append(r)
    return out


def first(pred): return next(r for r in R if pred(r))


bridge_id = first(lambda r: r.get('target') == 'jvm:js_bridge.js' and r['id'].startswith('S27-580'))['id']
neutral_id = sorted(NEUTRAL)[0]
mod_ports = copy.deepcopy(entries); mod_ports[0]['ported'] = mod_ports[0]['ported'][:-4] + ('AAAA' if mod_ports[0]['ported'][-4:] != 'AAAA' else 'AAAB')
st_tr = dict(STOCK, translator='0' * 64); st_br = dict(STOCK, bridge='0' * 64); st_ver = dict(STOCK, version='26.3.3-beta.94')
st_ch = dict(STOCK, chunks=dict(STOCK['chunks'], **{'p-engine-intermediary': 'f' * 64}))
st_mix = dict(STOCK, chunks=dict(STOCK['chunks'], **{'p-engine-mixins': 'e' * 64}))
gpu2 = dict(gpu); k0 = sorted(gpu2)[0]; gpu2[k0] = 'S35-changed'
rt_rec = {'id': 'S35-probe-runtime', 'target': 'js_all:runtime.js', 'anchor': 'x', 'replacement': 'y'}
bm_rec = {'id': 'S35-probe-bootmain', 'target': 'js_all:js_boot_main.js', 'anchor': 'x', 'replacement': 'y'}
b6_rec = {'id': 'S35-probe-boot6', 'target': 'boot:6', 'anchor': 'x', 'replacement': 'y'}
b4_rec = {'id': 'S35-probe-log', 'target': 'boot:4', 'anchor': 'x', 'replacement': 'console.info("[S35] probe")'}
inl_rec = {'id': 'S35-probe-inline', 'target': 'inline:webcraft-auth-vault-v1', 'anchor': 'x', 'replacement': 'y'}
net_rec = {'id': 'S35-probe-net', 'target': 'js_all:js_net.js', 'anchor': 'x', 'replacement': 'y'}
fake_neutral = {'id': 'S35-probe-unlisted-log', 'target': 'jvm:js_translator.js', 'anchor': 'x', 'replacement': 'console.info(1)'}
listed_guard = {'id': 'S35-probe-guard', 'target': 'jvm:js_translator.js', 'anchor': 'x', 'replacement': 'q._resolveClassNoInit(e)'}
neutral_guard = dict(NEUTRAL, **{'S35-probe-guard': {'id': 'S35-probe-guard', 'sha256': weavetag.rhash(listed_guard), 'class': 'log'}})
i600 = next(i for i, r in enumerate(R) if r['id'] == 'S30-600b-a-fns')
swapped = R[:i600] + [R[i600 + 1], R[i600]] + R[i600 + 2:]
neutral_rids = [r for r in R if r.get('id') in NEUTRAL]

MUST_MOVE = [
    ('add recipe 633 (jvm:js_translator.js, String.replace(CC) memo)', lambda: (STOCK, BLOCK, R + r633, NEUTRAL)),
    ('edit 600b-a replacement (jvm:js_translator.js)', lambda: (STOCK, BLOCK, edit(R, 'S30-600b-a-fns'), NEUTRAL)),
    ('edit %s (jvm:js_bridge.js)' % bridge_id, lambda: (STOCK, BLOCK, edit(R, bridge_id), NEUTRAL)),
    ('edit 600b-a anchor only', lambda: (STOCK, BLOCK, edit(R, 'S30-600b-a-fns', 'anchor', ' '), NEUTRAL)),
    ('swap order of 600b-a and 600b-b', lambda: (STOCK, BLOCK, swapped, NEUTRAL)),
    ('edit listed-neutral %s (sha256 no longer matches)' % neutral_id, lambda: (STOCK, BLOCK, edit(R, neutral_id), NEUTRAL)),
    ('add unlisted jvm recipe that only logs', lambda: (STOCK, BLOCK, R + [fake_neutral], NEUTRAL)),
    ('listed-neutral jvm recipe that touches _resolveClassNoInit (guard)', lambda: (STOCK, BLOCK, R + [listed_guard], neutral_guard)),
    ('change one source-port class (ported bytes)', lambda: (STOCK, reapply.port_block(mod_ports, gpu), R, NEUTRAL)),
    ('change one gpu relocation', lambda: (STOCK, reapply.port_block(entries, gpu2), R, NEUTRAL)),
    ('change stock translator (same version, same recipes)', lambda: (st_tr, BLOCK, R, NEUTRAL)),
    ('change stock bridge', lambda: (st_br, BLOCK, R, NEUTRAL)),
    ('change stock p-engine-intermediary chunk', lambda: (st_ch, BLOCK, R, NEUTRAL)),
    ('change stock p-engine-mixins chunk', lambda: (st_mix, BLOCK, R, NEUTRAL)),
    ('change webcraft version', lambda: (st_ver, BLOCK, R, NEUTRAL)),
    ('add js_all:runtime.js recipe', lambda: (STOCK, BLOCK, R + [rt_rec], NEUTRAL)),
    ('add js_all:js_boot_main.js recipe', lambda: (STOCK, BLOCK, R + [bm_rec], NEUTRAL)),
    ('add boot:6 (engine loader) recipe', lambda: (STOCK, BLOCK, R + [b6_rec], NEUTRAL)),
]
MUST_STAY = [
    ('add boot:4 Console-only recipe', lambda: (STOCK, BLOCK, R + [b4_rec], NEUTRAL)),
    ('add inline: (auth vault) recipe', lambda: (STOCK, BLOCK, R + [inl_rec], NEUTRAL)),
    ('add js_all:js_net.js recipe', lambda: (STOCK, BLOCK, R + [net_rec], NEUTRAL)),
    ('remove all %d listed-neutral jvm entries' % len(neutral_rids), lambda: (STOCK, BLOCK, [r for r in R if r.get('id') not in NEUTRAL], NEUTRAL)),
    ('remove 361-PP2 (network) only', lambda: (STOCK, BLOCK, [r for r in R if not r['id'].startswith('PP2-361')], NEUTRAL)),
    ('remove every boot:/inline:/other js_all recipe', lambda: (STOCK, BLOCK, [r for r in R if str(r.get('target')).startswith('jvm:') or r.get('target') in weavetag.WEAVE_NONJVM], NEUTRAL)),
]


def check(fn, verbose):
    b = fn(STOCK, BLOCK, R, NEUTRAL); bad = []
    for name, mk in MUST_MOVE:
        ok = fn(*mk()) != b
        if verbose: print('  must move  %-70s %s' % (name, 'MOVES (ok)' if ok else 'SAME  (FAIL)'))
        if not ok: bad.append('move: ' + name)
    for name, mk in MUST_STAY:
        ok = fn(*mk()) == b
        if verbose: print('  must stay  %-70s %s' % (name, 'same  (ok)' if ok else 'MOVES (FAIL)'))
        if not ok: bad.append('stay: ' + name)
    return bad


print('\n== B. the S35 weave tag against the checks')
bad = check(weave, True)
print('weave tag: %d failures' % len(bad), bad)
print('\n== B2. the same checks on the B93-15 jvm-mode tag (today), for comparison')
badj = check(jvm_tag, False)
print('jvm-mode tag: %d failures' % len(badj)); [print('  ', x) for x in badj]


# ---- C. broken tags
def broken_no_ports(s, b, r, n): return weave(s, '', r, n)
def broken_no_stock(s, b, r, n): return weave({}, b, r, n)
def broken_no_bridge(s, b, r, n): return weave(s, b, [x for x in r if x.get('target') != 'jvm:js_bridge.js'], n)
def broken_no_sha(s, b, r, n):  # trusts the neutral list by id only
    return weave(s, b, [x for x in r if x.get('id') not in n], {})
def broken_no_guard(s, b, r, n):
    keep = [x for x in r if not (x.get('id') in n and n[x['id']].get('sha256') == weavetag.rhash(x))]
    return weave(s, b, keep, {})
def broken_ids_only(s, b, r, n):
    return 'wc-' + hashlib.sha256((weavetag.SCHEMA + json.dumps(s, sort_keys=True) + b + json.dumps([x.get('id') for x in r])).encode()).hexdigest()[:10]
def broken_no_engine_nonjvm(s, b, r, n): return weave(s, b, [x for x in r if str(x.get('target')).startswith('jvm:')], n)
def broken_only_translator_recipes(s, b, r, n): return weave(s, b, [x for x in r if x.get('target') == 'jvm:js_translator.js'], n)
def broken_no_engine_chunks(s, b, r, n): return weave(dict(s, chunks={}), b, r, n)


print('\n== C. deliberately broken tags: each must be caught (>= 1 failure)')
allc = True
for f in (broken_no_ports, broken_no_stock, broken_no_bridge, broken_no_sha, broken_no_guard, broken_ids_only,
          broken_no_engine_nonjvm, broken_only_translator_recipes, broken_no_engine_chunks):
    bb = check(f, False); allc &= bool(bb)
    print('  %-34s %s  %s' % (f.__name__, 'CAUGHT' if bb else 'NOT CAUGHT', bb[:3]))
print('\nRESULT %s: weave tag %s, broken tags %s' % (kind, 'PASS' if not bad else 'FAIL', 'all caught' if allc else 'NOT all caught'))
