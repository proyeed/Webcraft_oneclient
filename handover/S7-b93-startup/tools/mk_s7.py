r"""Write S7's start-up recipes (beta.93) into S7-b93-startup\recipes.
210: honest loading text (loader 'Compiling' phases + elapsed seconds; a note over the game that names each resource-load pass,
     so the second pass, whose bar starts again at 0, is labelled as a second pass and not a restart).
211: keep the Mixin cache when JJ switches between two preview files (main <-> Lithium), instead of deleting it on every switch.
"""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'recipes')
os.makedirs(OUT, exist_ok=True)

# ---------- 210: boot:4 (MinecraftWeb shell: bootStage + console watcher W) ----------
S7_FUNCS = (
    'var __s7s={pass:0,frame:!1,done:!1,el:null,stage:"",hideT:0,passT:0,finT:0,inPass:!1,titleT:0};'
    'function __s7sec(t){return Math.round((performance.now()-(t||0))/1e3)+" s"}'
    'function __s7note(t){try{var d=__s7s.el;if(!d&&document.body){d=__s7s.el=document.createElement("div");d.id="s7-load-note";'
    'd.setAttribute("role","status");d.style.cssText="position:fixed;left:50%;top:8px;transform:translateX(-50%);z-index:2147483000;'
    'pointer-events:none;font:13px/1.35 system-ui,sans-serif;color:#fff;background:rgba(0,0,0,.65);padding:4px 10px;border-radius:6px;'
    'max-width:92vw;text-align:center";document.body.appendChild(d)}d&&(t?(d.textContent=t,d.hidden=!1):d.hidden=!0)}catch(e){}}'
    'function __s7stage(t){__s7s.stage=t;try{C.bootStage(t+" \\u00b7 "+__s7sec(),null)}catch(e){}}'
    'function __s7(e){if(__s7s.done||"string"!=typeof e)return;!__s7s.titleT&&C.titleSeen&&(__s7s.titleT=performance.now());if(__s7s.titleT&&!__s7s.inPass&&8e3<performance.now()-__s7s.titleT){__s7s.done=!0;__s7note("");return}'
    'if(!__s7s.frame){'
    'if(0<=e.indexOf("MILESTONE 4: first client frame")){__s7s.frame=!0;return}'
    'if(0<=e.indexOf("warm-boot mod engine hit"))__s7stage("Compiling: mod engine from cache");'
    'else if(0===e.indexOf("[mods] Applied source compatibility port")&&!__s7s.stage)__s7stage("Compiling: preparing mods (Mixin setup)");'
    'else if(0===e.indexOf("[mods] client mixin timing:")){var m=/reused (\\d+)\\/(\\d+)/.exec(e);'
    '__s7stage("Compiling: "+(m?m[2]+" game classes woven ("+m[1]+" from cache)":"game classes woven")+", starting Minecraft")}'
    '}'
    'if(0<=e.indexOf("Reloading ResourceManager:")){__s7s.inPass=!0;__s7s.pass++;__s7s.passT=performance.now();clearTimeout(__s7s.hideT);'
    '__s7note(1===__s7s.pass?"Loading resources, pass 1 (started "+__s7sec()+" after page open)":'
    '"Loading resources again, pass "+__s7s.pass+": Webcraft reloads once more for the mods\' blocks and items, so the loading bar starts over at 0. This is not a restart. ("+__s7sec()+" after page open)");return}'
    'if(0<=e.indexOf("Resource reload finished")&&0<__s7s.pass){__s7s.finT=performance.now();__s7s.inPass=!1;'
    '__s7note("Resources pass "+__s7s.pass+" done in "+__s7sec(__s7s.passT)+" ("+__s7sec()+" after page open)"+(C.titleSeen||1<__s7s.pass?"":"; building the menu next"));'
    'C.titleSeen&&(__s7s.done=!0,__s7s.hideT=setTimeout(function(){__s7note("")},6e3))}}'
)
r210 = [
    {"id": "S7-210-load-note-funcs", "target": "boot:4",
     "anchor": "function W(e){var t;",
     "replacement": S7_FUNCS + "function W(e){var t;"},
    {"id": "S7-210-load-note-hook", "target": "boot:4",
     "anchor": "e.length<400&&W(e)", "count": 2,
     "replacement": "(__s7(e),e.length<400)&&W(e)"},
]

# ---------- 211: boot:6 stamp wipe + translator Mixin-cache prune ----------
OLD_WIPE = ('if($&&$!==y){try{"undefined"!=typeof sessionStorage&&sessionStorage&&sessionStorage.removeItem("minecraft-web.webgpuFailed")}catch(e){}'
            '"undefined"!=typeof indexedDB&&indexedDB&&"function"==typeof indexedDB.deleteDatabase&&["minecraft-web-shader-cache","minecraft_web263_mxcache"].forEach(function(e){try{indexedDB.deleteDatabase(e)}catch(e){}})}'
            '$!==y&&localStorage.setItem("webcraft.offline.build.stamp",y)')
NEW_WIPE = ('var __s7seen=[];try{__s7seen=JSON.parse(localStorage.getItem("webcraft.offline.build.stamps.s7")||"[]")}catch(e){}Array.isArray(__s7seen)||(__s7seen=[]);'
            'if($&&$!==y){try{"undefined"!=typeof sessionStorage&&sessionStorage&&sessionStorage.removeItem("minecraft-web.webgpuFailed")}catch(e){}'
            '"undefined"!=typeof indexedDB&&indexedDB&&"function"==typeof indexedDB.deleteDatabase&&(__s7seen.indexOf(y)<0?["minecraft-web-shader-cache","minecraft_web263_mxcache"]:["minecraft-web-shader-cache"]).forEach(function(e){try{indexedDB.deleteDatabase(e)}catch(e){}}),'
            '0<=__s7seen.indexOf(y)&&console.info("[S7-211] kept the Mixin cache: this build was opened before")}'
            '$!==y&&localStorage.setItem("webcraft.offline.build.stamp",y);'
            'if(__s7seen[0]!==y){__s7seen=[y].concat(__s7seen.filter(function(e){return e!==y})).slice(0,2);try{localStorage.setItem("webcraft.offline.build.stamps.s7",JSON.stringify(__s7seen))}catch(e){}}')
r211 = [
    {"id": "S7-211-keep-mxcache-on-switch", "target": "boot:6", "anchor": OLD_WIPE, "replacement": NEW_WIPE},
    {"id": "S7-211-mxcache-two-builds-a", "target": "jvm:js_translator.js",
     "anchor": "if(!(i.length<=4)){let e=r&&sn.IDBKeyRange",
     "replacement": "if(!(i.length<=8)){let e=r&&sn.IDBKeyRange"},
    {"id": "S7-211-mxcache-two-builds-b", "target": "jvm:js_translator.js",
     "anchor": "for(let e=3;e<a.length;e++)l.delete(a[e].k)",
     "replacement": "for(let e=7;e<a.length;e++)l.delete(a[e].k)"},
]
# ---------- 212: js_bridge: one Console line per drain of the mods' pending block/item registrations ----------
# Evidence for the second resource load: Java WebMods schedules it when a drain finds more blocks/items than before.
DRAIN_A = 'e&&Array.isArray(e._pendingDynRegs)&&0!==e._pendingDynRegs.length?((e=e._pendingDynRegs.splice(0,e._pendingDynRegs.length)).sort('
DRAIN_R = ('e&&Array.isArray(e._pendingDynRegs)&&0!==e._pendingDynRegs.length?((e=e._pendingDynRegs.splice(0,e._pendingDynRegs.length),'
           '(function(a){try{var c={};for(var i=0;i<a.length;i++){var k=a[i]&&(a[i].kind||a[i].type)||"?";c[k]=(c[k]|0)+1}'
           'console.info("[S7-212] mod registrations handed to the game: "+a.length+" "+JSON.stringify(c)+" at "+Math.round(performance.now()/1e3)+" s after page open")}catch(x){}})(e),e).sort(')
r212 = [{"id": "S7-212-log-dynamic-registration-drains", "target": "jvm:js_bridge.js", "anchor": DRAIN_A, "replacement": DRAIN_R}]

for name, rec in (("212-S7-log-mod-registration-drains.json", r212),("210-S7-honest-load-progress.json", r210), ("211-S7-keep-mixin-cache-across-preview-switch.json", r211)):
    p = os.path.join(OUT, name)
    json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('wrote', p, len(rec), 'entries')
