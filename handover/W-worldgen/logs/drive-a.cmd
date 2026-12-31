wait:TitleScreen:300
shot:a-title
click:500,285
sleep:6
shot:a-1
click:657,595
sleep:5
shot:a-2
sleep:8
shot:a-3
eval:()=>JSON.stringify({t:document.title,st:document.getElementById('stage')?.textContent})
shot:a-4
sleep:30
shot:a-5
eval:()=>{const c=document.querySelectorAll('canvas');return [...c].map(x=>[x.id,x.width,x.height,getComputedStyle(x).display,getComputedStyle(x).visibility,x.style.zIndex]).join('|')}
eval:()=>[...document.body.children].map(e=>e.tagName+'#'+e.id+':'+getComputedStyle(e).display).join(' ')
key:Escape
sleep:4
shot:a-6
sleep:60
shot:a-7
sleep:3
shot:a-8
key:Escape
sleep:5
shot:a-9
click:342,645
sleep:20
shot:a-10
keys
key:Escape
sleep:5
keys
eval:async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const st=db.transaction('files').objectStore('files');const ks=await new Promise(ok=>{const q=st.getAllKeys();q.onsuccess=()=>ok(q.result)});const k=ks.find(x=>String(x).includes('region/r.0.0.mca'));const v=await new Promise(ok=>{const q=db.transaction('files').objectStore('files').get(k);q.onsuccess=()=>ok(q.result)});db.close();return JSON.stringify({n:ks.length,k:String(k),type:Object.prototype.toString.call(v),len:v&&(v.byteLength||v.length||v.size),keys:ks.map(String).filter(x=>!x.includes('region')&&!x.includes('/config/mods/')).slice(0,80)})}
quit
