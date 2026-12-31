"""S33: count the String.replace(CC) intrinsic and other replace intrinsics in the b93-32 dumps."""
import re, sys
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
A = '"replace(CC)Ljava/lang/String;":function(e){return function(e,t,a,n){a=String.fromCharCode(a);return t.indexOf(a)<0?t:t.split(a).join(String.fromCharCode(n))}}'
for p in sys.argv[1:] or [H + r'\B32-b93-32-build\src\b32L\jvm_js_translator.js', H + r'\B32-b93-32-build\src\b32P\jvm_js_translator.js',
          H + r'\B32-b93-32-build\src\b32L\jvm_js_bridge.js', H + r'\B32-b93-32-build\src\b32P\jvm_js_bridge.js']:
    s = open(p, encoding='utf-8').read()
    print(p, 'anchor x%d' % s.count(A), 'replace(CC) x%d' % s.count('replace(CC)'), 'S33 x%d' % s.count('S33'))
    for m in re.finditer(r'replace\(CC\)', s): print('   ', m.start(), repr(s[m.start() - 80:m.start() + 220]))
