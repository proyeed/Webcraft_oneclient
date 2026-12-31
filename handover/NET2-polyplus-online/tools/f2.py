import re
s=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32L\jvm_js_translator.js',encoding='utf-8').read()
for pat in [r'function na\(', r'[,;\s]na=', r'function aa\(', r'[,;\s]aa=function', r'function lu\(', r'[,;\s]lu=',r'function iu\(',r'[,;\s]H=function|function H\(', r'function Y\(|[,;\s]Y=']:
    for m in re.finditer(pat,s[13200000:13420000]):
        i=13200000+m.start(); print(pat,i,repr(s[i:i+260])); 
