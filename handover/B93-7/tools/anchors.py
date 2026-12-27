"""Count candidate anchors in the extracted translators."""
import sys, re
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-7'
files = {'x6': H + r'\x6\jvm\js_translator.js', 'x6L': H + r'\x6L\jvm\js_translator.js',
         'stock93': H + r'\x93stock\jvm\js_translator.js'}
pats = [
    r'startsWith("disabled=")&&_.add(b.trim().slice(9).trim());',
    r'n.has(m)||r.push("disabled="+m);',
    r'engineTitle:function(){var e=',
]
for k, f in files.items():
    s = open(f, encoding='utf-8', errors='replace').read()
    for p in pats:
        i = s.find(p)
        print(k, s.count(p), p[:50])
        if i >= 0 and '-v' in sys.argv:
            print('   ', s[i - 400:i + len(p) + 200])
