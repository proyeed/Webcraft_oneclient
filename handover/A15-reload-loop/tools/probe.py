import re
paths = {
    'x90': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90\jvm\js_translator.js',
    'p1': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\p1\x-out\jvm\js_translator.js',
    'b88p4': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\p4\x-out\jvm\js_translator.js',
}
pats = ['6e4<=Date.now()-', '{action:"reload",isolated:!0', 'minecraft.webmods.engineTries', ' times in a row, so the game started without them']
for k, p in paths.items():
    s = open(p, encoding='utf-8').read()
    print(k, len(s))
    for pat in pats:
        idx = [m.start() for m in re.finditer(re.escape(pat), s)]
        print('  ', pat, len(idx), 'line', [s.count('\n', 0, i) + 1 for i in idx[:3]])
        for i in idx[:1]:
            print('     ', s[max(0, i - 260):i + 160].replace('\n', ' '))
