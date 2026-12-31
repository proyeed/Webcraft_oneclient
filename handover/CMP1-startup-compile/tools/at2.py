import sys
p = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\jvm_js_translator.js'
d = open(p, 'r', encoding='utf-8').read()
a, n = int(sys.argv[1]), int(sys.argv[2]); print(d[a:a + n])
