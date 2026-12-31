wait:WebModErrorsScreen:400
sleep:3
click:740,641
wait:TitleScreen:60
sleep:5
click:500,285
sleep:8
shot:g-1
click:740,641
sleep:6
shot:g-2
click:500,285
sleep:8
shot:g-3
waitlog:background work drained:240
sleep:3
click:500,27
sleep:3
shot:g-4
click:500,203
sleep:2
type:-896190203255285755
sleep:2
shot:g-seed
click:342,647
sleep:15
shot:g-5
eval:async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const ks=await new Promise(ok=>{const q=db.transaction('files').objectStore('files').getAllKeys();q.onsuccess=()=>ok(q.result)});db.close();return JSON.stringify(ks.map(String).filter(k=>!k.includes('/config/mods/')))}
eval:()=>JSON.stringify(Object.keys(localStorage).map(k=>k+'='+String(localStorage.getItem(k)).slice(0,200)))
eval:async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const v=await new Promise(ok=>{const q=db.transaction('files').objectStore('files').get('\u0001/config/world-mods/New%0020World.json\u00010');q.onsuccess=()=>ok(q.result)});db.close();return new TextDecoder().decode(new Uint8Array(v))}
quit
