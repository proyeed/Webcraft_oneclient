import zipfile,sys,re,os
z=zipfile.ZipFile(sys.argv[1]); out=sys.argv[2]
pats=sys.argv[3:]
for n in z.namelist():
    if any(re.search(p,n) for p in pats):
        print(n)
        if n.endswith('.class') or n.endswith('.json'):
            p=os.path.join(out,n.replace('/','_')); open(p,'wb').write(z.read(n))
