P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\kiro-D-run.py'
s = open(P, encoding='utf-8').read()
anchor = "            elif kind == 'mark': state['after'] = []"
assert anchor in s
add = """            elif kind == 'seedx':
                # seedx:<jar path>  - put one extra jar into the profile's mods (opens the seed page, then the caller must goto the build)
                f = Path(arg); page.goto(seed.as_uri())
                page.evaluate('''async f=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', {'name': f.name, 'url': f.resolve().as_uri()})
                print('seeded extra jar', f.name, flush=True)
"""
if "kind == 'seedx'" not in s: s = s.replace(anchor, add + anchor)
open(P, 'w', encoding='utf-8').write(s); print('ok')
