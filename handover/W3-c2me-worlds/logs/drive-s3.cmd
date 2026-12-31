wait:WebModErrorsScreen:900
sleep:8
records
shot:s3-moderrors
eval:JSON.stringify(Object.keys(localStorage).filter(k=>/toml|config/i.test(k)).slice(0,80))
eval:(async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const tx=db.transaction('files','readonly');const keys=await new Promise(ok=>{const r=tx.objectStore('files').getAllKeys();r.onsuccess=()=>ok(r.result)});db.close();return JSON.stringify(keys.map(String).filter(k=>!/\.jar$/.test(k)).slice(0,120))})()
quit
