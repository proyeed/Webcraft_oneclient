p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
a=s.index('<<<<<<< ours\n'); b=s.index('\n=======\n',a); c=s.index('\n>>>>>>> theirs\n',b)
s=s[:a]+s[a+len('<<<<<<< ours\n'):b]+'\n'+s[b+len('\n=======\n'):c]+'\n'+s[c+len('\n>>>>>>> theirs\n'):]
open(p,'w',encoding='utf-8',newline='').write(s); print(s.count('<<<<<<<'))
