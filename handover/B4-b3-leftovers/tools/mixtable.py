"""Per-config mixin table for task B4's mods from a run log.
declared = the config's own lists ("mixins" + "client", tools/mixdecl.py); taken = declared mixins that Webcraft's mod
loader holds against a target (tools/mixcount.js: targetNames); dropped = the loader's dropped list for that config
(with reasons); pruned = injectors pruned from a mixin. A config is complete when taken == declared and nothing is
dropped or pruned. Usage: python mixtable.py <log> [out.md] [mod ...]"""
import sys, os, re, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
decl_path = os.path.join(HERE, '..', 'logs', 'mixdecl.json')
if not os.path.exists(decl_path):
    subprocess.run([sys.executable, os.path.join(HERE, 'mixdecl.py'), decl_path], check=True, capture_output=True)
decl = json.load(open(decl_path))
MINE = set(sys.argv[3:]) or {'overflowanimations', 'polytone', 'debugify', 'entity_texture_features', 'cwb', 'ukulib',
                             'betterscreens', 'smoothskies', 'quick-pack', 'asynclogger', 'modernfix'}
text = open(sys.argv[1], encoding='utf-8', errors='replace').read()
counts = None
for line in text.splitlines():
    if line.startswith('EVAL {"errors"'):
        try:
            counts = json.loads(line[5:])
        except ValueError:
            pass
counts = counts or {}
taken = set(counts.get('targetNames') or [])
dropped = {}
for d in counts.get('dropped') or []:
    if isinstance(d, dict):
        dropped.setdefault(d.get('config'), []).append((d.get('mixin'), (d.get('reason') or '')[:160]))
pruned = {}
for p in counts.get('prunedCompat') or []:
    s = json.dumps(p)
    m = re.search(r'([a-z][\w$]*(?:\.[\w$]+){2,})', s)
    if m:
        pruned[m.group(1)] = s[:200]
loaded = set(counts.get('configs') or [])
rows = ['| mod | config | declared | taken | dropped | pruned | gap |', '|---|---|---|---|---|---|---|']
gaps = []
for c in decl:
    if c['mod'] not in MINE or c['declared'] == 0:
        continue
    if loaded and c['config'] not in loaded:
        rows.append(f"| {c['id']} | {c['config']} | {c['declared']} | - | - | - | config not loaded in this run |")
        continue
    names = c.get('mixins') or []
    t = [n for n in names if n in taken]
    dr = dropped.get(c['config'], [])
    pr = [n for n in names if n in pruned]
    miss = [n for n in names if n not in taken and n not in {x for x, _ in dr}]
    gap = 'none' if len(t) == c['declared'] and not dr and not pr else f'{len(miss)} not taken, {len(dr)} dropped, {len(pr)} pruned'
    rows.append(f"| {c['id']} | {c['config']} | {c['declared']} | {len(t) if taken else '?'} | {len(dr)} | {len(pr)} | {gap} |")
    for n in miss:
        gaps.append(f'- {c["config"]}: {n} not held against any target')
    for n, r in dr:
        gaps.append(f'- {c["config"]}: {n} dropped: {r}')
    for n in pr:
        gaps.append(f'- {c["config"]}: {n} pruned: {pruned[n]}')
out = '\n'.join(rows)
if not taken:
    out += '\n\n(no targetNames in this log: the run used the older mixcount.js, so "taken" is unknown)'
out += f"\n\nloader total applied: {counts.get('applied')}; count errors: {counts.get('errors')}"
if gaps:
    out += '\n\nGaps:\n' + '\n'.join(gaps)
print(out)
if len(sys.argv) > 2 and sys.argv[2] != '-':
    open(sys.argv[2], 'w', encoding='utf-8').write(out + '\n')
