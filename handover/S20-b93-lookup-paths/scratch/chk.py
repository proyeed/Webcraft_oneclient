import json,subprocess,os
b=open(r'src\s19L\jvm_js_bridge.js',encoding='utf-8').read()
for f in [r'recipes\530-S20-path-chain.json',r'diag\593-S20-diag.json']:
    for x in json.load(open(f,encoding='utf-8')):
        assert b.count(x['anchor'])==1,x['id']; b2=b.replace(x['anchor'],x['replacement'])
        open(r'scratch\chk.js','w',encoding='utf-8').write(b2)
        env=dict(os.environ,ELECTRON_RUN_AS_NODE='1')
        r=subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe','--check',r'scratch\chk.js'],env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
        print(x['id'],r.returncode, r.stderr[-300:].replace('\n',' | ') if r.returncode else ''); b=b2
