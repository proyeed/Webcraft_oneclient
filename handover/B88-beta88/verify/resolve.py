p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
a=s.index('<<<<<<< HEAD\n'); b=s.index('\n=======\n',a); c=s.index('\n>>>>>>> ',b); e=s.index('\n',c+1)
ours=s[a+len('<<<<<<< HEAD\n'):b]; theirs=s[b+len('\n=======\n'):c]
T='const MC_C="net/minecraft/client/Minecraft",MC_RT="runTick(Z)V";'
assert ours.endswith(T) and theirs.endswith(T), (ours[-80:], theirs[-80:])
# A3 (092) first, then A6 (094), then the declaration, as the recipe chain has them
merged=ours[:-len(T)]+theirs
s=s[:a]+merged+s[e:]
open(p,'w',encoding='utf-8',newline='').write(s); print('resolved', s.count('<<<<<<<'))
