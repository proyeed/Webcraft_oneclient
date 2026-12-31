p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
lines=s.split('\n'); out=[]; i=0; s2=s3=None
while i<len(lines):
    if lines[i].startswith('// S2-060-interp-leaf-def:'): s2=lines[i:i+2]; i+=2; continue
    if lines[i].startswith('// S3-100-cha-safe-def:'): s3=lines[i:i+2]; i+=2; continue
    out.append(lines[i]); i+=1
k=next(j for j,l in enumerate(out) if l.startswith('function stepBgFiber(rt,fiber,maxOps,deadlineMs){'))
out[k:k]=s2+s3
s='\n'.join(out); open(p,'w',encoding='utf-8',newline='').write(s)
for k in ['function __s2Leaf(','function __s3V(','function __s3Run(','__fi=0','__s2ModData=']: print(s.count(k),k)
