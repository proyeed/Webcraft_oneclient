import subprocess,re,difflib,sys,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def jp(f):
    t=subprocess.run(['javap','-v','-p',f],capture_output=True,text=True).stdout
    t=t.split('\n{',1)[1] if '\n{' in t else t   # drop header + constant pool
    return [re.sub(r'\s+',' ',re.sub(r'#\d+(,\s*\d+)?','#',l)).rstrip() for l in t.splitlines()]
a=jp(os.path.join(D,'classes','fabric-ModelManagerMixin-original.class'))
for m in sys.argv[1:]:
    b=jp(os.path.join(D,'classes','fabric-ModelManagerMixin-%s.class'%m))
    d=[l for l in difflib.unified_diff(a,b,'original','port-'+m,n=0,lineterm='')]
    print('=== original vs',m,':',sum(1 for l in d if l[:1] in '+-' and not l.startswith(('+++','---'))),'changed lines')
    print('\n'.join(d))
