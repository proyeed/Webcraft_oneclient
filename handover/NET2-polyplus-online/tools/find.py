import sys,re
s=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32L\jvm_js_translator.js',encoding='utf-8').read()
pat=sys.argv[1]; w=int(sys.argv[2]) if len(sys.argv)>2 else 150
for m in re.finditer(pat,s):
    print(m.start(), repr(s[max(0,m.start()-w):m.start()+w])); print('--')
