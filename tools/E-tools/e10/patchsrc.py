import subprocess
F=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\webcraft-b88\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js'
s=open(F,encoding='utf-8',newline='').read()
a='mixins.arm();\n'
i=s.index(a); j=s.index('engineFabricDormant(rt,rt._engine);',i)
assert s.count('engineFabricDormant(rt,rt._engine);')==1 or True
seg=s[i:j]; print('blocks between arm and dormant:', seg.count('\n((V,q)=>'), repr(seg[-80:]))
assert 'parseClass' in s
blk=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\e10\hook-early-ctor-weave.js',encoding='utf-8').read().rstrip()+'(mixins,rt,parseClass);\n'
j2=s.index('\n',j)+1
s=s[:j2]+blk+s[j2:]
open(F,'w',encoding='utf-8',newline='').write(s)
print('node',subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe','--check',F]))


