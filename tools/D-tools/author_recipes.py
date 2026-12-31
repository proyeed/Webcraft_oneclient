"""Write the v30 hook recipes (v29's beta.54 hooks re-expressed against beta.70's code).
Long inserted texts are taken verbatim from the beta.54 -> v29 token diffs (tr/bm/rt/s5-hunks.json).
usage: author_recipes.py <tools dir> <out dir>"""
import json, sys, os
T = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
L = lambda f: json.load(open(os.path.join(T, f), encoding='utf-8'))
tr = L('tr-hunks.json'); bm = L('bm-hunks.json'); rt = L('rt-hunks.json')
H = lambda n: tr[n - 1]['new']


def ren(s, mp):
    sys.path.insert(0, T)
    from reapply import rename
    return rename(s, mp)

R = []
TR = 'jvm:js_translator.js'
add = lambda **k: R.append(k)

# 1: blaze3d DeviceInfo.. classes are relocated to renderpearl device package too
add(id='tr-blaze3d-device-classes', target=TR,
    anchor='|GpuFence|GpuQuery|GpuQueryPool|GpuDevice))',
    replacement='|GpuFence|GpuQuery|GpuQueryPool|GpuDevice|DeviceInfo|DeviceLimits|DeviceFeatures|DeviceType|HintsAndWorkarounds))')
# 2+3: legacy input map, RedstoneWireBlock rename, DynamicUniforms/ProfileResult renames
add(id='tr-legacy-input-and-renames', target=TR,
    anchor='r=l+1}O=0<Mt.size||0<Tt.size}return O}function Et(e,t,a){let n=e;return 0<=n.indexOf("class_")',
    replacement='r=l+1}O=0<Mt.size||0<Tt.size}return O}' + H(2) + 'function Et(e,t,a){' + H(3) + 'return 0<=n.indexOf("class_")')
# 4: keep GuiGraphics for wWaypoints' own wrapper class
add(id='tr-guigraphics-guard', target=TR,
    anchor=':n?"net"+t+"minecraft"+t+"client"+t+"gui"+t+"GuiGraphicsExtractor":r?',
    replacement=':n?(globalThis.__webcraftKeepGuiGraphics?e:"net"+t+"minecraft"+t+"client"+t+"gui"+t+"GuiGraphicsExtractor"):r?')
# 5,6,7,8: gpu relocations, device package, port table, class-load hook at the start of the class remapper
add(id='tr-gpu-ports-classload', target=TR,
    anchor='.indexOf("blaze3d")?n.replace(u,function(e,t,a,n,r,i,l){var s="com"+t+"mojang"+t+"renderpearl"+t+"api"+t;return a?s+"pipeline"+t+a:n?"TextureFormat"===n||"GpuFormat"===n?s+"GpuFormat":s+"textures"+t+n:r?s+"buffers"+t+r:i?s+"vertex"+t+i:l?"GpuDevice"===l?s+"device"+t+"GpuDevice":s+"commands"+t+l:e}):n}function Ie(t,a,e){',
    replacement='.indexOf("blaze3d")?n.replace(' + H(5) + 'u,function(e,t,a,n,r,i,l){var s="com"+t+"mojang"+t+"renderpearl"+t+"api"+t;return a?s+"pipeline"+t+a:n?"TextureFormat"===n||"GpuFormat"===n?s+"GpuFormat":s+"textures"+t+n:r?s+"buffers"+t+r:i?s+"vertex"+t+i:l?["GpuDevice","DeviceInfo","DeviceLimits","DeviceFeatures","DeviceType","HintsAndWorkarounds"].includes(l)?s+"device"+t+l:s+"commands"+t+l:e}):n}@@PORT_BLOCK@@function Ie(t,a,e){t=webcraftSourcePort(t);globalThis.__webcraftKeepGuiGraphics=!!t&&(cr(t,"com/wwaypoints/")||cr(t,"guiRenderStateField"));',
    binds={'cr': 'return t;var n=cr(t,"com/mojang/blaze3d/")||cr(t,"com.mojang.blaze3d.")'})
# 9,10: classes naming RedStoneWireBlock / DynamicUniforms go through the remapper
add(id='tr-remap-trigger-1', target=TR, anchor='e=cr(t,"class_")||',
    replacement='e=cr(t,"RedStoneWireBlock")||cr(t,"DynamicUniforms")||cr(t,"class_")||')
add(id='tr-remap-trigger-2', target=TR, anchor='(0<=g.indexOf("blaze3d")||0<=g.indexOf("class_")||',
    replacement='(0<=g.indexOf("RedStoneWireBlock")||0<=g.indexOf("DynamicUniforms")||0<=g.indexOf("blaze3d")||0<=g.indexOf("class_")||')
# 11,12: source ports for jar entries
add(id='tr-sourceport-jar-entry', target=TR,
    anchor='function xt(e){if(!e)return null;if(e instanceof Uint8Array)return e;if(e._remapped)return e._remapped;var t=e.classPack?Vo(e.classPack,e.meta,!1):0===e.method?e.comp:ko(e.comp,e.uncompSize);',
    replacement='function xt(e){if(!e)return null;if(e instanceof Uint8Array)return webcraftSourcePort(e);if(e._remapped)return e._remapped;var t=e.classPack?Vo(e.classPack,e.meta,!1):0===e.method?e.comp:ko(e.comp,e.uncompSize);var ported=webcraftSourcePort(t);if(ported!==t){t=ported;e._remapped=ported}')
# 13,14: arraylength NPE names class.method and pc
add(id='tr-arraylength-message', target=TR, count=2, raw_rename=True, anchor="'arraylength on null')",
    replacement='"+JSON.stringify("arraylength on null at "+Ft.name+"."+Vt.name+" pc "+s)+")',
    binds={'Ft': 'function nn(Dt,Ft,Vt){if(Vt._unsplit)return Dt._engine.compileSplit(Ft,Vt)',
           'Vt': 'function nn(Dt,Ft,Vt){if(Vt._unsplit)return Dt._engine.compileSplit(Ft,Vt)',
           's': 'case 190:i&&ct("epc = "+s+";")'})
# 15,16: System.setProperty("webcraft.rsls.sources") sizes the OpenAL source pool
add(id='tr-rsls-sources-property', target=TR,
    anchor='var e=b(e),a=mc.call(c,e)?c[e]:null;return c[e]=null==t?"null":b(t),a}',
    replacement='var e=b(e),a=mc.call(c,e)?c[e]:null;c[e]=null==t?"null":b(t);if(e==="webcraft.rsls.sources"&&globalThis.WebcraftOpenAL)globalThis.WebcraftOpenAL.configureSources(Number(c[e]));return a}')
# 17,18: interfaces are not peer classes
add(id='tr-peer-not-interface-1', target=TR, anchor='if(void 0===e){if(!t.isNative)return na(t);',
    replacement='if(void 0===e){if(!t.isNative&&!t.isInterface)return na(t);')
add(id='tr-peer-not-interface-2', target=TR, anchor='._getClassName(e)):null)||t.isNative||void 0===Qt(t)?',
    replacement='._getClassName(e)):null)||t.isNative||t.isInterface||void 0===Qt(t)?')
# 19: bootstrap redirect trace
add(id='tr-bootstrap-redirect-log', target=TR, anchor='._invalidateCaches(!1),a}function Za(m,e){',
    replacement='._invalidateCaches(!1),a}function Za(m,e){' + H(19))
# 20-29: BindGroupLayout.withSampler, Window.isFullscreen, legacy key codes (two copies: client and server)
mp20 = {'J': 'q', '$a': 'Ka', 'wo': 'yo', 'Y': 'ne', 'q': 'ae', 'uc': '_c'}
B20 = {k: 'A.methodDefs["getKey"+e]&&q(M).has("getKey"+n)&&(A.methodDefs["getKey"+e]={name:"getKey",descriptor:e,accessFlags:Ka|yo,code:null},ne.set(A.name+".getKey"+e,ae(function(e,t,a){' for k in ('q', 'Ka', 'yo', 'ne', 'ae')}
add(id='tr-bindgroup-window-shims', target=TR, count=2,
    anchor='if("com/mojang/blaze3d/platform/InputConstants"===A.name){let e="(II)Lcom/mojang/blaze3d/platform/InputConstants$Key;"',
    replacement='if(' + ren(H(20), mp20) + '"com/mojang/blaze3d/platform/InputConstants"===A.name){let e="(II)Lcom/mojang/blaze3d/platform/InputConstants$Key;"', binds=B20)
add(id='tr-legacy-getkey', target=TR, count=2,
    anchor='t=e.newInstance("net/minecraft/client/input/KeyEvent","(III)V",[0|t,0|a,0]);return e.invokeStatic(A.name,"getKey",n,[t])',
    replacement='t=e.newInstance("net/minecraft/client/input/KeyEvent","(III)V",[webcraftLegacyScancode(t),0,0]);return e.invokeStatic(A.name,"getKey",n,[t])')
add(id='tr-legacy-iskeydown', target=TR, count=2,
    anchor='return e.invokeStatic(A.name,"isKeyDown","(I)Z",[0|a])?1:0})))}',
    replacement='return webcraftLegacyKeyDown(e,A.name,a)})))' + ren(H(24), mp20) + '}', binds=B20)
add(id='tr-legacy-keyevent-ctor', target=TR,
    anchor='"KEYBOARD","Lcom/mojang/blaze3d/platform/InputConstants$Type;");return e.invokeSpecial(t,A.name,"<init>",s,[a,n,r,',
    replacement='"KEYBOARD","Lcom/mojang/blaze3d/platform/InputConstants$Type;");return e.invokeSpecial(t,A.name,"<init>",s,[a,n,n===e.getStatic("com/mojang/blaze3d/platform/InputConstants$Type","KEYBOARD","Lcom/mojang/blaze3d/platform/InputConstants$Type;")?webcraftLegacyScancode(r):r,')
# 31,32,33: mixin config filter (lenient JSON, Ixeris/Polydium/RSLS/ImmediatelyFast mixins left out)
h33 = H(33)
assert h33.startswith('var n=t[e];') and h33.endswith('var r=(')
h33 = ren(h33, {'o': 's'})  # the mixin config file name is "s" in beta.70 (was "o")
add(id='tr-mixin-config-filter', target=TR,
    anchor='((s,a,o)=>{try{let e=JSON.parse(Hc(a)),i=String(e.package||"").replace(/\\./g,"/"),l=!1,t=function(t){if(!Pu(t))return t;var a=[];for(let e=0;e<t.length;e++){var n=t[e],r=(',
    replacement='((s,a,o)=>{try{let e=At(Hc(a)),i=String(e.package||"").replace(/\\./g,"/"),l=!1;if(s==="ixeris.core.mixins.json"&&i==="me/decce/ixeris/core/mixins"){delete e.plugin;e.client=[];e.mixins=[];console.info("[mods] Ixeris browser port uses SDL cursor-queue cleanup; desktop raw-input and OS polling threads are unavailable");return Bo(JSON.stringify(e))}let t=function(t){if(!Pu(t))return t;var a=[];for(let e=0;e<t.length;e++){' + h33,
    binds={'At': 'function At(e){if(!e)return null;let i=String(e);65279===i.charCodeAt(0)',
           'Bo': 'function Bo(t){if(i)return i.encode(t);'})
# 34,35,40,41: access wideners get the RedstoneWireBlock rename
add(id='tr-aw-rename-1', target=TR, anchor='if(l)for(i of Hc(Vo(n.dir,l,!1)).split(',
    replacement='if(l)for(i of webcraftRenameRedstone(Hc(Vo(n.dir,l,!1))).split(')
add(id='tr-aw-rename-2', target=TR, anchor='K=t.dir.entries.get($);if(K){let e=Hc(Vo(t.dir,K,!1));',
    replacement='K=t.dir.entries.get($);if(K){let e=webcraftRenameRedstone(Hc(Vo(t.dir,K,!1)));')
# 36: Ixeris is no longer refused
add(id='tr-ixeris-allowed', target=TR,
    anchor='["ixeris","Ixeris requires native OS-thread GLFW polling hooks that cannot run inside a browser"],', replacement='')
# 37,38,43: integrated server receives only the jars its own plan needs
add(id='tr-server-roots-def', target=TR, anchor='||zl.has(e))}function Gl(a){',
    replacement='||zl.has(e))}' + ren(H(37), {'Hl': 'Xl'}) + 'function Gl(a){', binds={'Xl': 'var n=Xl(null);n.plan(a,{side:"server"})'})
add(id='tr-server-roots-remember', target=TR, anchor='var n=Xl(null);n.plan(a,{side:"server"});for(let e=0;e<n.mods.length;e++)',
    replacement='var n=Xl(null);n.plan(a,{side:"server"});webcraftRememberServerRoots(a,n);for(let e=0;e<n.mods.length;e++)')
add(id='tr-server-jars', target=TR, anchor='intermediary:v?T.intermediary:null,jars:o,configs:e[3],',
    replacement='intermediary:v?T.intermediary:null,jars:webcraftServerJars(u,o),configs:e[3],',
    binds={'u': '})(L,S,e[0],e[1],e[2],u,e[5]||null));'})
# 39: Kotlin adapter with a static "Class::method" entrypoint is invoked directly
add(id='tr-kotlin-static-entry', target=TR,
    anchor='+e.modId+"!)");if(n&&"net/fabricmc/loader/impl/util/DefaultLanguageAdapter"!==n.__cls)',
    replacement='+e.modId+"!)");if(' + ren(H(39), {'wo': 'yo'}) + 'n&&"net/fabricmc/loader/impl/util/DefaultLanguageAdapter"!==n.__cls)',
    binds={'yo': 'let Ka=1,yo=8,he=256,'})
# 42: mixin cache keys change with every port/recipe set
add(id='tr-mixin-cache-keys', target=TR,
    regex=r'var (\w+)="v(\d+):"\+(\w+)\+":"\+(\w+),(\w+)="v(\d+):"\+',
    replacement=r'var \1="@@CACHE_TAG@@-v\2:"+\3+":"+\4,\5="@@CACHE_TAG@@-v\6:"+')

# js_boot_main (asset snapshot for modded boots, staged integrated server, stale asset-recovery cleanup)
bmh = {h['n']: h for h in bm}
add(id='boot-stage-server-and-repair', target='js_all:js_boot_main.js',
    anchor='"use strict";window.__minecraftBootMain=async function(e){',
    replacement='"use strict";window.__minecraftBootMain=async function(e){' + bmh[1]['new'][:-len(bmh[1]['old'])] + bmh[2]['new'])
assert bmh[1]['new'].endswith(bmh[1]['old'])
add(id='boot-defer-teavm-load', target='js_all:js_boot_main.js',
    anchor='Ln=(await Promise.all([TeaVM.wasmGC.load(Sn),Tn]))[0],fn=!1,',
    replacement='Ln=x?null:(await Promise.all([TeaVM.wasmGC.load(Sn),Tn]))[0],fn=!1,', binds={'x': 'fn=!!x,x?(window.__minecraftEngineChosen=!0'})
snap = bmh[4]['new'].replace('y&&(', 'x&&(', 1); assert bmh[4]['new'].startswith('y&&(')
add(id='boot-asset-snapshot', target='js_all:js_boot_main.js',
    anchor='window.__minecraftWorkerExtraAssetsIndex=R),R=L=f=null,"function"!=typeof Ln.exports.main)',
    replacement='window.__minecraftWorkerExtraAssetsIndex=R),' + snap + 'R=L=f=null,Ln||(fn=!!x,Ln=(await Promise.all([TeaVM.wasmGC.load(Sn),Tn]))[0],fn=!1),"function"!=typeof Ln.exports.main)', binds={'x': 'fn=!!x,x?(window.__minecraftEngineChosen=!0', 'Sn': '(await Promise.all([TeaVM.wasmGC.load(Sn),Tn]))[0],fn=!1,', 'Tn': '(await Promise.all([TeaVM.wasmGC.load(Sn),Tn]))[0],fn=!1,'})

# runtime.js: TeaVM JSBody bodies read the asset snapshot when the globals were already released (assets_index fix)
rth = {h['n']: h for h in rt}
fn = rth[1]['new'].replace('function repairOfflineAssetBody(body){', 'function repairOfflineAssetBody0(body){', 1)
fn += 'function repairOfflineAssetBody(body){const r=repairOfflineAssetBody0(body);if(r!==body)globalThis.__webcraftAssetBodyRepairs=(globalThis.__webcraftAssetBodyRepairs||0)+1;return r}'
add(id='runtime-asset-body-repair-fn', target='js_all:runtime.js', anchor='var TeaVM=TeaVM||{};TeaVM.wasmGC=TeaVM.wasmGC||(()=>{',
    replacement='var TeaVM=TeaVM||{};TeaVM.wasmGC=TeaVM.wasmGC||(()=>{' + fn)
add(id='runtime-asset-body-repair-call', target='js_all:runtime.js',
    anchor='new Function("wrapCallFromJavaToJs",...x,"body",`return new Function(\'wrapCallFromJavaToJs\', ${J}).bind(this, wrapCallFromJavaToJs);`).bind(null,g)',
    replacement='new Function("wrapCallFromJavaToJs","repairOfflineAssetBody",...x,"body",`body=repairOfflineAssetBody(body);return new Function(\'wrapCallFromJavaToJs\', ${J}).bind(this, wrapCallFromJavaToJs);`).bind(null,g,repairOfflineAssetBody)')

# js_modrinth: 1 GB mod/pack size limits, Ixeris allowed
add(id='modrinth-size-limits', target='js_all:js_modrinth.js', regex=r'(\w)=12582912,(\w)=536870912,(\w)=536870912,',
    replacement=r'\1=1073741824,\2=1073741824,\3=1073741824,', count=1)
add(id='modrinth-ixeris-allowed', target='js_all:js_modrinth.js',
    anchor='ixeris:"Ixeris requires native OS-thread GLFW polling hooks that cannot run inside a browser",', replacement='')

# boot slot 5 (OpenAL): source pool capacity set by RSLS
add(id='openal-mono-sources-attr', target='boot:5', anchor='q.ALC_MONO_SOURCES,96,q.ALC_STEREO_SOURCES,12,',
    replacement='q.ALC_MONO_SOURCES,O_.WebcraftOpenAL.sourceCapacity?O_.WebcraftOpenAL.sourceCapacity-12:96,q.ALC_STEREO_SOURCES,12,', binds={'O_': 'O_.WebcraftOpenAL={'})
add(id='openal-mono-sources-query', target='boot:5', anchor='case q.ALC_MONO_SOURCES:return[96];',
    replacement='case q.ALC_MONO_SOURCES:return[O_.WebcraftOpenAL.sourceCapacity?O_.WebcraftOpenAL.sourceCapacity-12:96];', binds={'O_': 'O_.WebcraftOpenAL={'})
add(id='openal-source-cap', target='boot:5', anchor='return{gen:function(_){var A=L++;',
    replacement='return{gen:function(_){if(_==="Source"&&O_.WebcraftOpenAL.sourceCapacity&&M.size>=O_.WebcraftOpenAL.sourceCapacity){U(k.AL_OUT_OF_MEMORY);return 0}var A=L++;',
    binds={'O_': 'O_.WebcraftOpenAL={', 'M': 'Filter:T,AuxiliaryEffectSlot:C,Source:M}', 'U': 'function U(_){return N_(_),R=R||_,[]}', 'k': 'k.AL_INVALID_VALUE),V=()=>'})
add(id='openal-configure-sources', target='boot:5', anchor='O_.WebcraftOpenAL={',
    replacement='O_.WebcraftOpenAL={sourceCapacity:0,configureSources(value){if(!Number.isInteger(value)||value<32||value>65536)throw new RangeError("Invalid source capacity "+value);this.sourceCapacity=value},')
json.dump(R, open(os.path.join(OUT, '010-v29-hooks.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

# auto-update off: no OTA chunk override at boot, no update check, no in-place apply
U = [
    dict(id='ota-boot-override-off', target='inline:webcraft.ota.pendingBoot',
         anchor='"file:"!==location.protocol||/[?&]noota=1(?:[&]|$)/.test(location.search||"")||',
         replacement='!0||"file:"!==location.protocol||/[?&]noota=1(?:[&]|$)/.test(location.search||"")||'),
    dict(id='updater-no-inplace', target='js_all:js_updater.js', anchor='function D(){try{return!!(A()&&S("webcraft-ota-pubkey")',
         replacement='function D(){return!1;try{return!!(A()&&S("webcraft-ota-pubkey")'),
    dict(id='updater-no-check', target='js_all:js_updater.js', anchor='function z(e){if(m.checking)',
         replacement='function z(e){return m.checked=!0,m.available=!1,Promise.resolve(!1);if(m.checking)'),
]
json.dump(U, open(os.path.join(OUT, '020-updater-off.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('recipes', len(R), '+', len(U))



