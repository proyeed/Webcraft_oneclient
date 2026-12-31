import json, os, re, collections
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave'
T = json.load(open(os.path.join(D, 'logs', 'targets.json')))
V = json.load(open(os.path.join(D, 'logs', 'verdicts-org_polyfrost_polydium_mixin_PolydiumMixinPlugin-ffalse.json')))
V1 = json.load(open(os.path.join(D, 'logs', 'verdicts-org_polyfrost_polydium_mixin_PolydiumMixinPlugin-ftrue.json')))
pk = {}
for c in V:
    for M in V[c]: pk[(c, M.rsplit('.', 1)[-1])] = M
before = set(); after0 = set(); after1 = set(); per = collections.Counter()
for c, mixins in T.items():
    for mn, tg in mixins.items():
        M = [m for m in V[c] if m.endswith('.' + mn)][0]
        for t in tg:
            before.add(t)
            if V[c][M] != 'inert': after0.add(t)
            if V1[c][M] != 'inert': after1.add(t)
print('targets forced by these 11 configs today:', len(before))
print('still forced with the rules (Polydium flag false):', len(after0), ' (flag true):', len(after1))
print('freed:', len(before - after0))
# which configs keep targets forced
keep = collections.Counter()
for c, mixins in T.items():
    for mn, tg in mixins.items():
        M = [m for m in V[c] if m.endswith('.' + mn)][0]
        if V[c][M] != 'inert':
            for t in tg: keep[c] += 1
print(dict(keep))
json.dump({'before': sorted(before), 'after_flag_false': sorted(after0), 'after_flag_true': sorted(after1)}, open(os.path.join(D, 'logs', 'forced-targets.json'), 'w'), indent=0)
