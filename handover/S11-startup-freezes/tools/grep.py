import re,sys,os
x=sys.argv[1]
pats=sys.argv[2:]
for fn in ['jvm/js_translator.js','jvm/js_bridge.js','js_all/js_boot_main.js','boot/slot4.bin','inline/0.js','js_all/runtime.js']:
    s=open(os.path.join(x,fn),encoding='utf-8',errors='replace').read()
    for p in pats:
        idx=[m.start() for m in re.finditer(re.escape(p),s)]
        print('##',fn,repr(p),len(idx))
        for i in idx[:4]:
            print('   @%d: %s'%(i,s[max(0,i-150):i+200].replace('\n',' ')))
