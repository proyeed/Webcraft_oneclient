import json, re
HO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
r250 = json.load(open(HO + r'\P1-pruned-injectors\recipes\250-P1-pruner-names-designed-drops.json', encoding='utf-8'))
for k in ('x11', 'x11L'):
    s = open(HO + r'\B93-11\%s\jvm\js_translator.js' % k, encoding='utf-8', errors='replace').read()
    print(k, 'P1-250 replacement x%d' % sum(s.count(r['replacement']) for r in r250),
          '| 094 handler list "PolyPlus polyplus$hideLobbyHand (HEAD, cancellable)" x%d' % s.count('PolyPlus polyplus$hideLobbyHand (HEAD, cancellable)'),
          '| __cp(...MixinGameRenderer,["polyplus$hideLobbyHand"]) x%d' % s.count('__cp("org/polyfrost/polyplus/mixin/client/lobby/MixinGameRenderer",["polyplus$hideLobbyHand"])'),
          '| Polydium P1 port name x%d' % len(re.findall(r'"name":"Polydium P1: MixinQuadParticleBatchWrite', s)),
          '| B93-10 standins x%d' % s.count('webcraft-awt-standins.jar'))
    m = re.search(r'"name":"(Polydium P1: MixinQuadParticleBatchWrite[^"]*)"', s)
    if m: print('   port line text:', m.group(1)[:300])
for r in r250:
    print('250 replacement text (P1 lines):', re.findall(r'\[mods\] P1:[^"]*', r['replacement'])[:4])
