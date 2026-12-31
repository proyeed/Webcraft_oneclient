import re, sys
p = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\jvm_js_translator.js'
d = open(p, 'r', encoding='utf-8').read()
rx = re.compile(sys.argv[1]); w = int(sys.argv[2]) if len(sys.argv) > 2 else 150; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 30
ms = list(rx.finditer(d)); print('matches', len(ms))
for m in ms[:mx]: print(m.start(), repr(d[max(0, m.start() - w):m.end() + w]))
