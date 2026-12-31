"""S19 diag 592 (MEASUREMENT ONLY, do not fold in). Same text on the before and the after build.
- translator: at attachEngine, wraps fsOps.kind with counters (all calls, /_modjar calls) and on every 64th /_modjar call
  also asks the engine's x_fsKind and counts differences. [S19q] lines when the counts change (5 s timer).
- 150 s after attach: [S19bench] per-call time of fsOps.kind, engine x_fsKind and the bridge's sg.exists on a real probe
  path (100,000 calls each), and [S19check] lines: engine writes / mkdirs / move into /_modjar and a control under
  /config, with fsOps.kind, engine x_fsKind, sg.exists and the full File.exists answer before and after.
- bridge: exposes globalThis.__s19exists(p) = the same three sources java.io.File.exists asks (after recipe 510).
Writes S19\\diag\\592-S19-diag.json."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S19 = os.path.join(H, 'S19-engine-fskind-modjar')
src = os.path.join(H, 'S18-b93-25-vfs-lookups', 'src', 's17L')
tr = open(os.path.join(src, 'jvm_js_translator.js'), encoding='utf-8').read()
br = open(os.path.join(src, 'jvm_js_bridge.js'), encoding='utf-8').read()
DIAG = r'''(function(g,J,fs){var kind0=g.kind,st={all:0,mj:0,cmp:0,bad:0,paths:[],seen:new Set()};globalThis.__s19st=st;
var isMJ=function(e){return"string"==typeof e&&e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))};
g.kind=function(e){st.all++;var r=kind0.call(g,e);if(isMJ(e)){st.mj++;if(st.paths.length<400&&!st.seen.has(e)){st.seen.add(e);st.paths.push(e)}
if(0===(st.mj&63)){st.cmp++;var q=J.x_fsKind(e);if(q!==r){st.bad++;st.bad<5&&console.warn("[S19diag] differs "+e+" js "+r+" engine "+q)}}}return r};
var la=-1;setInterval(function(){st.all!==la&&(la=st.all,console.info("[S19q] t="+(performance.now()/1e3).toFixed(1)+" kind calls "+st.all+" /_modjar "+st.mj+" compared with engine "+st.cmp+" differ "+st.bad))},5e3);
console.info("[S19] diag 592 on (measurement build)");
setTimeout(function(){try{var X=globalThis.__s19exists,N=1e5,i,a,P=st.paths[0]||"/_modjar/minecraft/none.json";
a=performance.now();for(i=0;i<N;i++)kind0.call(g,P);var tk=(performance.now()-a)*1e3/N;
a=performance.now();for(i=0;i<N;i++)J.x_fsKind(P);var te=(performance.now()-a)*1e3/N;
a=performance.now();for(i=0;i<N;i++)fs.exists(P);var tx=(performance.now()-a)*1e3/N;
console.info("[S19bench] path "+P+" x"+N+": fsOps.kind "+tk.toFixed(3)+" us, engine x_fsKind "+te.toFixed(3)+" us, sg.exists "+tx.toFixed(3)+" us");
var row=function(p){return"fsOps.kind "+kind0.call(g,p)+" engine "+J.x_fsKind(p)+" sg.exists "+fs.exists(p)+" File.exists "+(X?X(p):"n/a")};
var B=new Uint8Array([83,49,57,10]),P1="/_modjar/s19check/new.txt",P2="/config/s19check.txt",P3=null;
console.info("[S19check] before: "+P1+": "+row(P1));
console.info("[S19check] engine into /_modjar: mkdirs /_modjar/s19check -> "+g.mkdirs("/_modjar/s19check")+", write "+P1+" -> "+g.write(P1,B,false)+", append -> "+g.write(P1,B,true));
console.info("[S19check] engine write /config/s19src.txt -> "+g.write("/config/s19src.txt",B,false)+", move it to "+P1+" -> "+g.move("/config/s19src.txt",P1)+", remove "+P1+" -> "+g.remove(P1));
console.info("[S19check] after: "+P1+": "+row(P1)+" | /config/s19src.txt: "+row("/config/s19src.txt")+" | /_modjar/s19check: "+row("/_modjar/s19check"));
console.info("[S19check] remove /config/s19src.txt -> "+g.remove("/config/s19src.txt")+", then "+row("/config/s19src.txt"));
console.info("[S19check] control "+P2+": before "+row(P2)+"; write -> "+g.write(P2,B,false)+"; after "+row(P2)+"; remove -> "+g.remove(P2)+"; after remove "+row(P2));
for(i=0;i<st.paths.length&&!P3;i++)X&&X(st.paths[i])&&(P3=st.paths[i]);
P3&&console.info("[S19check] a mod-jar entry that exists: "+P3+": "+row(P3));
var ed=["/_modjar","/_modjar/","/_modjarx/a","/_modjar//a","/_MODJAR/a"];for(i=0;i<ed.length;i++)console.info("[S19check] edge "+JSON.stringify(ed[i])+": "+row(ed[i]));
console.info("[S19check] counts: kind calls "+st.all+" /_modjar "+st.mj+" compared with engine "+st.cmp+" differ "+st.bad+" distinct paths kept "+st.paths.length)}catch(x){console.warn("[S19check] failed "+x)}},15e4)})(ya,j,e.fs),'''
a = 'e.fs.attachEngine(ya)}'
assert tr.count(a) == 1
R = [dict(id='S19-592a-kind-counters-and-check', target='jvm:js_translator.js', anchor=a,
          replacement='e.fs.attachEngine((' + DIAG.replace('\n', '') + 'ya))}')]
b = 'k.exists=tg(function(){globalThis.__s18once||'
assert b not in br  # only present after recipe 510; anchor taken from 510's replacement
r510 = json.load(open(os.path.join(H, 'S18-b93-25-vfs-lookups', 'recipes', '510-S18-lookup-fast-paths.json'), encoding='utf-8'))
assert sum(x['replacement'].count(b) for x in r510) == 1
R.append(dict(id='S19-592b-file-exists-probe', target='jvm:js_bridge.js', anchor=b,
              replacement='globalThis.__s19exists=function(p){return sg.exists(p)||__s18has(p)||b(p)},' + b))
os.makedirs(os.path.join(S19, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S19, 'diag', '592-S19-diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok', [x['id'] for x in R])
