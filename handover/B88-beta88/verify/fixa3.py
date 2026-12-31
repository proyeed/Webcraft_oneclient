import re
p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
a=s.index('{let __S="net/minecraft/client/gui/screens/ConnectScreen"'); b=s.index('{let __G="net/minecraft/client/renderer/GameRenderer"',a)
blk=s[a:b]; n=len(re.findall(r'(?<![\w$.])runMh(?![\w$])',blk))
print('runMh in A3 block:', n)
for m in re.finditer(r'(?<![\w$.])runMh(?![\w$])',blk): print('  ',blk[max(0,m.start()-60):m.end()+20])
blk2=re.sub(r'(?<![\w$.])runMh(?![\w$])','CI',blk)
s=s[:a]+blk2+s[b:]; open(p,'w',encoding='utf-8',newline='').write(s)
