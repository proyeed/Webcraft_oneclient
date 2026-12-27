"""Generate B93-7\\recipes\\240-B93-7-auto-disabled-mods-retry-on-new-build.json"""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-7'

A_ANCHOR = 'startsWith("disabled=")&&_.add(b.trim().slice(9).trim());'
# Runs right after beta.93 has read /config/mods/state.txt into the Set `_` of jars that stay off.
# Main thread only (no document/localStorage in a worker: nothing happens there).
A_CODE = r'''(function(S){try{var g=globalThis,ls=g.localStorage,doc=g.document;if(!ls||!doc)return;
var mk=doc.querySelector('meta[name="minecraft-cache-key"]'),st=mk&&mk.content||"?",K="minecraft.webmods.b937.autoOff",M="minecraft.webmods.b937.migrated",auto={};
try{auto=JSON.parse(ls.getItem(K)||"{}")||{}}catch(e){auto={}}
var all=Array.from(S),back=[],kept=[],i,f;
if(!ls.getItem(M)){for(i=0;i<all.length;i++)auto[all[i]]||(auto[all[i]]="before-b93-7");ls.setItem(M,st)}
var pg=g.__b937Back||(g.__b937Back=new Set);
for(i=0;i<all.length;i++){f=all[i];if(pg.has(f)||auto[f]&&auto[f]!==st){S.delete(f);pg.has(f)||back.push(f);pg.add(f)}else kept.push(f)}
ls.setItem(K,JSON.stringify(auto));g.__b937Off=kept.slice();
if(g.__b937Said)return;g.__b937Said=1;
console.info("[B93-7] state.txt turns off "+all.length+" jar(s)"+(all.length?": "+all.join(", "):"")+(back.length?" | loaded again on this build ("+st+"), because Webcraft turned them off itself after a failed start on an earlier build: "+back.map(function(x){return x+" (off since "+auto[x]+")"}).join(", "):"")+(kept.length?" | still off (turned off in the mod list, or by a failed start on this same build): "+kept.join(", "):""));
if(back.length&&g.indexedDB){var rq=g.indexedDB.open("minecraft_web263");rq.onupgradeneeded=function(){try{rq.transaction.abort()}catch(e){}};
rq.onsuccess=function(){var db=rq.result,did=!1;try{var tx=db.transaction("files","readwrite"),os=tx.objectStore("files"),key="/config/mods/state.txt",q=os.get(key);
q.onsuccess=function(){var raw=q.result;if(raw==null)return;var u=raw instanceof ArrayBuffer?new Uint8Array(raw):new Uint8Array(raw.buffer,raw.byteOffset||0,raw.byteLength||raw.length||0),t=new TextDecoder().decode(u);
var out=t.split(/\r?\n/).filter(function(l){var x=l.trim();return!(x.startsWith("disabled=")&&back.indexOf(x.slice(9).trim())>=0)}),b=new TextEncoder().encode(out.join("\n"));
os.put(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),key);did=!0};
tx.oncomplete=function(){try{db.close()}catch(e){}if(!did)return;try{var a=JSON.parse(ls.getItem(K)||"{}")||{};back.forEach(function(x){delete a[x]});ls.setItem(K,JSON.stringify(a))}catch(e){}console.info("[B93-7] state.txt: switched "+back.join(", ")+" back on (mod list shows them on again)")};
tx.onabort=tx.onerror=function(){try{db.close()}catch(e){}}}catch(e){try{db.close()}catch(_e){}}}}
}catch(e){"undefined"!=typeof console&&console.warn&&console.warn("[B93-7] state.txt check failed: "+e)}})(_);'''

B_ANCHOR = 'n.has(m)||r.push("disabled="+m);'
# beta.93's persistDisabledModInStore: it is about to write disabled=<m>. Remember that Webcraft did this,
# and on which build, so a later build gives the jar one more start (part A).
B_CODE = r'''(function(f){try{var g=globalThis,ls=g.localStorage,mk=g.document&&g.document.querySelector('meta[name="minecraft-cache-key"]'),K="minecraft.webmods.b937.autoOff",a={};try{a=JSON.parse(ls.getItem(K)||"{}")||{}}catch(e){a={}}a[f]=mk&&mk.content||"?";ls.setItem(K,JSON.stringify(a));console.warn("[B93-7] Webcraft writes disabled="+f+" to state.txt after a failed start; this build keeps it off, the next new build loads it again once")}catch(e){}})(m);'''

C_ANCHOR = 'engineTitle:function(){var e='
# One summary line when Webcraft reports the title screen, plus a screen-change log, for JJ's Console.
C_CODE = r'''engineTitle:function(){try{(function(){var g=globalThis;if(g.__b937T)return;g.__b937T=1;
var P="org/polyfrost/polyplus/client/",MM=P+"gui/MainMenuReplacement",M="net/minecraft/client/Minecraft",last=null,n=0;
function rt(){var s=g.__minecraftEngineSite;return s&&s.engine&&s.engine.runtime||null}
function scr(r){var mc=r.invokeStatic(M,"getInstance","()L"+M+";",[]),s=r.getField(mc,M,"screen","Lnet/minecraft/client/gui/screens/Screen;"),o=null;try{o=r.invokeVirtual(mc,"getOverlay","()Lnet/minecraft/client/gui/screens/Overlay;",[])}catch(e){}return(s?String(s.__cls||"?"):"null")+(o?" (overlay "+(o.__cls||"yes")+")":"")}
function v(f){try{var x=f();return x===1||x===!0?"true":x===0||x===!1?"false":String(x)}catch(e){return"n/a ("+String(e&&(e.message||e.detailMessage||e.__cls)||e).slice(0,60)+")"}}
function sum(){var r=rt();if(!r)return;var s=g.__minecraftEngineSite,recs=s.engine.records||[],bad=[],pp="missing",oc="missing";
recs.forEach(function(x){var id=String(x.id||x.filename||"?");if(id==="polyplus")pp=x.runtimeStatus||x.status||"?";if(id==="oneconfig")oc=x.runtimeStatus||x.status||"?";if(x.runtimeStatus!=="active"){var why=x.impossible||x.setAside||(x.errors&&x.errors[0])||(x.needs&&"needs "+x.needs.join("/"))||"";bad.push(id+":"+x.runtimeStatus+(why?" ("+String(why).slice(0,90)+")":""))}});
var choice=v(function(){var c=r.invokeStatic(P+"PolyPlusMainMenuConfig","getMainMenu","()L"+P+"MainMenuChoice;",[]);return c?r.asJsString(r.invokeVirtual(c,"name","()Ljava/lang/String;",[])):"null"});
console.info("[B93-7] lobby check: screen="+v(function(){return scr(r)})+" | polyplus="+pp+" oneconfig="+oc+" | MainMenuReplacement replacesTitleScreen="+v(function(){return r.invokeStatic(MM,"replacesTitleScreen","()Z",[])})+" enabled="+v(function(){return r.invokeStatic(MM,"enabled","()Z",[])})+" lobbyFailed="+v(function(){return r.getStatic(MM,"lobbyFailed","Z")})+" mainMenu="+choice+" | not active: "+(bad.join("; ")||"none")+" | state.txt off: "+((g.__b937Off||[]).join(", ")||"none"))}
setTimeout(sum,4000);setTimeout(sum,60000);
var t=setInterval(function(){try{var r=rt();if(!r)return;var c=scr(r);if(c!==last){last=c;console.info("[B93-7] screen -> "+c)}}catch(e){}if(++n>600)clearInterval(t)},1000)})()}catch(_b937){}var e='''

recipes = [
    {"id": "B93-7-retry-auto-disabled-on-new-build", "target": "jvm:js_translator.js",
     "anchor": A_ANCHOR, "replacement": A_ANCHOR + A_CODE.replace('\n', ''), "count": 1},
    {"id": "B93-7-mark-auto-disabled-with-build", "target": "jvm:js_translator.js",
     "anchor": B_ANCHOR, "replacement": B_ANCHOR + B_CODE.replace('\n', ''), "count": 1},
    {"id": "B93-7-lobby-check-log", "target": "jvm:js_translator.js",
     "anchor": C_ANCHOR, "replacement": C_CODE.replace('\n', ''), "count": 1},
]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\240-B93-7-auto-disabled-mods-retry-on-new-build.json'
json.dump(recipes, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', p, os.path.getsize(p))
for r in recipes:
    open(H + r'\tools\_' + r['id'] + '.js', 'w', encoding='utf-8').write(r['replacement'])
