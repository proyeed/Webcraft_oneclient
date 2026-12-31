async()=>{try{
// T27: snapshot of saved data (localStorage mc:* and every IndexedDB store of minecraft_web263, values hashed).
// First call in a tab stores it in sessionStorage 't27snap'; a later call (after F5, same tab) returns the diff.
const h=s=>{let x=0;for(let i=0;i<s.length;i++)x=(x*31+s.charCodeAt(i))|0;return x>>>0};
const hb=b=>{let x=0;const u=b instanceof Uint8Array?b:new Uint8Array(b.buffer||b);for(let i=0;i<u.length;i+=1)x=(x*31+u[i])|0;return (x>>>0)+':'+u.length};
const snap={};
for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.startsWith('mc:')){const v=localStorage.getItem(k)||'';snap['ls '+k]=h(v)+':'+v.length}}
const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
for(const n of [...db.objectStoreNames]){
 const rows=await new Promise((ok,bad)=>{const out=[];const tx=db.transaction(n,'readonly');const c=tx.objectStore(n).openCursor();c.onsuccess=()=>{const cur=c.result;if(!cur){ok(out);return}let v=cur.value,s;try{s=String(cur.key).includes('/config/mods/')?('len:'+(v&&(v.byteLength??v.length??v.size))):(v instanceof Uint8Array||v instanceof ArrayBuffer||ArrayBuffer.isView(v))?hb(v):(typeof v==='string'?h(v)+':'+v.length:h(JSON.stringify(v))+':j')}catch(e){s='?'}out.push([String(cur.key),s]);cur.continue()};c.onerror=()=>bad(c.error)});
 for(const [k,s] of rows)snap['idb '+n+' '+k]=s}
db.close();
const keys=Object.keys(snap);const sum={entries:keys.length,ls:keys.filter(k=>k.startsWith('ls ')).length,idb:keys.filter(k=>k.startsWith('idb ')).length,jars:keys.filter(k=>k.includes('/config/mods/')).length};
const old=sessionStorage.getItem('t27snap');
if(!old){sessionStorage.setItem('t27snap',JSON.stringify(snap));const R={mode:'saved',...sum};console.info('[T27snap] '+JSON.stringify(R));return R}
const o=JSON.parse(old);const added=[],removed=[],changed=[];
for(const k of keys){if(!(k in o))added.push(k);else if(o[k]!==snap[k])changed.push(k)}
for(const k of Object.keys(o))if(!(k in snap))removed.push(k);
const R={mode:'diff',...sum,before:Object.keys(o).length,added:added.length,removed:removed.length,changed:changed.length,addedList:added.slice(0,40),removedList:removed.slice(0,40),changedList:changed.slice(0,60)};console.info('[T27snap] '+JSON.stringify(R));return {mode:R.mode,entries:R.entries,before:R.before,added:R.added,removed:R.removed,changed:R.changed}
}catch(e){return {err:String(e&&(e.message||e)).slice(0,200)}}}
