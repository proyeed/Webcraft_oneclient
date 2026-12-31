import zipfile, os, sys, io, struct, json
D=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
hits=json.load(open(sys.argv[1]))
OWN={'java/util/zip/ZipFile','java/util/jar/JarFile','java/util/zip/ZipEntry','java/util/jar/JarEntry'}
def cp_refs(b):
    n=struct.unpack('>H',b[8:10])[0]; i=1; p=10; cp=[None]*n
    while i<n:
        t=b[p]
        if t==1:
            l=struct.unpack('>H',b[p+1:p+3])[0]; cp[i]=('u',b[p+3:p+3+l].decode('utf8','replace')); p+=3+l
        elif t in(7,8,16,19,20): cp[i]=(t,struct.unpack('>H',b[p+1:p+3])[0]); p+=3
        elif t==15: p+=4
        elif t in(3,4): p+=5
        elif t in(5,6): p+=9; i+=1
        elif t in(9,10,11,12,17,18): cp[i]=(t,)+struct.unpack('>HH',b[p+1:p+5]); p+=5
        else: raise Exception('tag %d'%t)
        i+=1
    out=set()
    for e in cp:
        if e and e[0] in(10,11):
            c=cp[cp[e[1]][1]][1]; nt=cp[e[2]]; nm=cp[nt[1]][1]; ds=cp[nt[2]][1]
            if c in OWN: out.add('%s.%s%s'%(c,nm,ds))
    return out
def openjar(path):
    parts=path.split('!'); z=zipfile.ZipFile(os.path.join(D,parts[0]))
    for q in parts[1:]: z=zipfile.ZipFile(io.BytesIO(z.read(q)))
    return z
allm={}
for jar,classes in hits.items():
    z=openjar(jar)
    for c in classes:
        for m in sorted(cp_refs(z.read(c))):
            allm.setdefault(m,[]).append(jar+' :: '+c)
            print(jar,'::',c,'->',m)
json.dump(allm,open(sys.argv[2],'w'),indent=1)
