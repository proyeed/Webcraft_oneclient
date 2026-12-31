"""S18 diag recipe 590 (MEASUREMENT ONLY, never fold in): performance.now() timers, readable with no DevTools client.
- Java methods by name (wrapped where the translator compiles them): lobby build, Lithium block info, sound/resource lookups.
- Webcraft VFS / resource lookup entry points in js_bridge.js: Files.*, File.*, the jvmfs object (sg.*), the engine fs object
  (eng.kind/read/list/size), and the mod-jar helpers Dr (normalize), ae (modjar parse), S (modjar read), b (modjar isDir), D, Ie.
- Engine exception path: takeStackTrace start -> X() end (wasm throw, unwind, catch landing, X), takeStackTrace and X alone.
Every timer counts only the outermost call of its own name. Every second a [S18q] line is logged when the totals changed; when
the 1 s timer fired late by more than 3 s (a long task), an [S18gap] line gives the totals' change across that gap.
Anchors are checked x1 against S18\\src\\s17L (b93-25-lithium + S17 recipe 500). Writes S18\\diag\\590-S18-diag-timers.json."""
import json, os
S18 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S18-b93-25-vfs-lookups'
src = os.path.join(S18, 'src', 's17L')
tr = open(os.path.join(src, 'jvm_js_translator.js'), encoding='utf-8').read()
br = open(os.path.join(src, 'jvm_js_bridge.js'), encoding='utf-8').read()
rt = open(os.path.join(src, 'all_runtime'), encoding='utf-8').read()
JAVA = ['net/minecraft/client/sounds/SoundManager.play', 'net/minecraft/client/sounds/WeighedSoundEvents.<init>',
        'traben/entity_sound_features/ESFVariantSupplier.getOrNull',
        'traben/entity_texture_features/features/texture_handlers/ETFDirectory.findDirectoryOf',
        'traben/entity_texture_features/features/property_reading/PropertiesRandomProvider.of',
        'net/minecraft/server/packs/resources/MultiPackResourceManager.getResource',
        'net/fabricmc/fabric/impl/resource/pack/ModNioPackResources.getResource',
        'net/fabricmc/fabric/impl/resource/pack/ModNioPackResources.getPath',
        'net/fabricmc/fabric/impl/resource/pack/ModNioPackResources.exists',
        'net/fabricmc/fabric/impl/resource/pack/ModNioPackResources.hasAbsentNs',
        'traben/entity_model_features/utils/EMFDirectoryHandler.<init>',
        'traben/entity_model_features/utils/EMFResourceCaching.resourceExists',
        'net/minecraft/client/renderer/entity/EntityRenderDispatcher.onResourceManagerReload',
        'net/minecraft/client/gui/font/FontManager.apply', 'net/minecraft/client/gui/font/FontSet.selectProviders',
        'org/polyfrost/polyplus/client/lobby/LobbyScene.build', 'org/polyfrost/polyplus/client/lobby/LobbyScene.populate',
        'org/polyfrost/polyplus/client/lobby/LobbyScene.finishBuild', 'org/polyfrost/polyplus/client/lobby/LobbyRegistries$Companion.load',
        'net/minecraft/client/multiplayer/ClientPacketListener.<init>',
        'net/caffeinemc/mods/lithium/common/initialization/BlockInfoInitializer.initializeBlockInfo',
        'net/caffeinemc/mods/lithium/common/initialization/BlockInfoInitializer.pathing',
        'net/caffeinemc/mods/lithium/common/initialization/BlockInfoInitializer.flags',
        'net/caffeinemc/mods/lithium/mixin/ai/pathing/BlockStateBaseMixin.lithium$initializePathNodeTypeCache',
        'net/minecraft/world/level/block/state/BlockBehaviour$BlockStateBase$Cache.<init>',
        'net/minecraft/util/thread/BlockableEventLoop.pollTask', 'main/walksy/lib/core/WalksyLib.onClientReady',
        'net/minecraft/resources/RegistryDataLoader.load', 'net/minecraft/client/Minecraft.onResourceLoadFinished',
        'net/minecraft/client/Minecraft.runTick', 'net/minecraft/client/gui/screens/LoadingOverlay.tick',
        'net/minecraft/world/level/chunk/LevelChunkSection.recalcBlockCounts', 'net/minecraft/world/phys/shapes/Shapes.joinIsNotEmpty']
LITE = os.environ.get('S18_LITE') == '1'
if LITE: JAVA = [j for j in JAVA if j.split('/')[-1] in ('MultiPackResourceManager.getResource', 'LobbyScene.build', 'ClientPacketListener.<init>', 'SoundManager.play', 'EntityRenderDispatcher.onResourceManagerReload', 'FontManager.apply', 'WalksyLib.onClientReady', 'BlockInfoInitializer.initializeBlockInfo', 'LobbyScene.populate', 'Minecraft.runTick', 'BlockableEventLoop.pollTask')]
# DEF: an expression that defines the helpers once and yields globalThis.__s18w (timer wrapper factory).
DEF = ('(globalThis.__s18w||(function(){var G=globalThis,Q=G.__s18q={},J=new Set(' + json.dumps(JAVA) + ');'
       'G.__s18w=function(n,f){if("function"!=typeof f)return f;var d=0,w=function(){var o=0===d++,a=o?performance.now():0;'
       'try{return f.apply(this,arguments)}finally{d--;var c=Q[n]||(Q[n]=[0,0,0]);c[2]++;o&&(c[0]+=performance.now()-a,c[1]++)}};'
       'for(var k in f)w[k]=f[k];return w};'
       'G.__s18j=function(f,n){return J.has(n)?G.__s18w("J:"+n,f):f};'
       'G.__s18obj=function(p,o,ks){for(var i=0;i<ks.length;i++)"function"==typeof o[ks[i]]&&!o[ks[i]].__s18&&(o[ks[i]]=G.__s18w(p+ks[i],o[ks[i]]),o[ks[i]].__s18=1)};'
       'var a=performance.now(),i=0;for(;i<200000;i++)performance.now();Q.__pnow_ns=Math.round(5*(performance.now()-a));'
       'var cp=function(){var r={};for(var k in Q){var v=Q[k];r[k]=Array.isArray(v)?v.slice():v}return r},'
       'fm=function(o,b){var r={};for(var k in o){var v=o[k],u=b&&b[k];if("__tt"===k)continue;'
       'if(Array.isArray(v)){var x=[+(v[0]-(u?u[0]:0)).toFixed(1),v[1]-(u?u[1]:0),v[2]-(u?u[2]:0)];x[2]&&(r[k]=x)}else if("number"==typeof v){var y=+(v-(u||0)).toFixed(1);y&&(r[k]=y)}}return JSON.stringify(r)},'
       'last=performance.now(),prev=cp(),ps="";'
       'setInterval(function(){try{var t=performance.now(),c=cp();if(t-last>3e3)console.info("[S18gap] from "+(last/1e3).toFixed(1)+" s, "+((t-last)/1e3).toFixed(1)+" s: "+fm(c,prev));'
       'var s=fm(c,null);s!==ps&&console.info("[S18q] t="+(t/1e3).toFixed(1)+" "+s);ps=s;prev=c;last=t}catch(e){}},1e3);'
       'console.info("[S18] diag timers on (measurement build), performance.now() call "+Q.__pnow_ns+" ns");return G.__s18w})())')
W = lambda n, f: DEF + '(' + json.dumps(n) + ',' + f + ')'
R = []
def add(id, target, s, anchor, repl):
    n = s.count(anchor); assert n == 1, (id, n); R.append(dict(id=id, target=target, anchor=anchor, replacement=repl)); print('ok x1', id)
# 1. Java methods, wrapped at compile.
a = 'F=new Function("H","C","Math","BigInt","undefined",E+"return function "+k+"("+D+") {\\n"+x+"\\n};")(kc,M,Math,BigInt,void 0),'
add('S18-D1-java-method-timers', 'jvm:js_translator.js', tr, a,
    'F=(' + DEF + ',globalThis.__s18j)(new Function("H","C","Math","BigInt","undefined",E+"return function "+k+"("+D+") {\\n"+x+"\\n};")(kc,M,Math,BigInt,void 0),Vt.name+"."+Bt.name),')
# 2. X() timing + exception path pairing (prefix survives S17-500d).
a = 'function X(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?'
add('S18-D2-time-X', 'jvm:js_translator.js', tr, a,
    'function X(e){var __q=(' + DEF + ',globalThis.__s18q),__a=performance.now(),__p=__q.__tt;__q.__tt=0;try{return X0(e)}finally{var __b=performance.now(),c=__q["exc.X()"]||(__q["exc.X()"]=[0,0,0]);c[0]+=__b-__a;c[1]++;c[2]++;'
    'if(__p&&__b-__p<50){c=__q["exc.throw->X end"]||(__q["exc.throw->X end"]=[0,0,0]);c[0]+=__b-__p;c[1]++;c[2]++}}}'
    'function X0(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?')
# 3. takeStackTrace.
a = 'takeStackTrace(__J){var __E=new Error;'
add('S18-D3-time-takeStackTrace', 'js_all:runtime.js', rt, a,
    'takeStackTrace(__J){var __q=globalThis.__s18q||{},__a=performance.now();__q.__tt=__a;var __E=new Error;var __c=__q["exc.takeStackTrace"]||(__q["exc.takeStackTrace"]=[0,0,0]);__c[0]+=performance.now()-__a;__c[1]++;__c[2]++;')
if LITE:
    os.makedirs(os.path.join(S18, 'diag-lite'), exist_ok=True)
    json.dump(R, open(os.path.join(S18, 'diag-lite', '591-S18-diag-lite.json'), 'w', encoding='utf-8'), indent=1); print(len(R), 'lite entries', len(JAVA), 'java'); raise SystemExit
# 4. engine fs object and jvmfs object, wrapped when the engine attaches.
a = 'attachEngine(e){if(g=e||null){'
add('S18-D4-wrap-fs-objects', 'jvm:js_bridge.js', br, a,
    'attachEngine(e){if(e&&(' + DEF + ',globalThis.__s18obj("eng.",e,["kind","read","list","size","write","mkdirs","remove","move"]),globalThis.__s18obj("sg.",this,["exists","isFile","isDirectory","readString","readBytes","list","normalize","size"])),g=e||null){')
# 5. Files.* and File.*.
for nm, body in (('Files.exists', 'tg(function(e){return sg.exists(N(e))||!!D(e)||Ie(e)})'),
                 ('Files.notExists', 'tg(function(e){return!(sg.exists(N(e))||D(e)||Ie(e))})'),
                 ('Files.isDirectory', 'tg(function(e){return sg.isDirectory(N(e))||Ie(e)})'),
                 ('Files.isRegularFile', 'tg(function(e){return sg.isFile(N(e))||!!D(e)})')):
    key = 'x.' + nm.split('.')[1] + '=' + body
    add('S18-D5-' + nm, 'jvm:js_bridge.js', br, key, 'x.' + nm.split('.')[1] + '=' + W(nm, body))
for nm, body in (('File.exists', 'tg(function(){return sg.exists(this._path)||!!S(this._path)||b(this._path)})'),
                 ('File.isFile', 'tg(function(){return sg.isFile(this._path)||!!S(this._path)})'),
                 ('File.isDirectory', 'tg(function(){return sg.isDirectory(this._path)||b(this._path)})')):
    key = 'k.' + nm.split('.')[1] + '=' + body
    add('S18-D6-' + nm, 'jvm:js_bridge.js', br, key, 'k.' + nm.split('.')[1] + '=' + W(nm, body))
# 6. bridge helpers: rename to X0 and time a thin wrapper.
def wrapfn(id, name, label, sig, head):
    a = 'function %s(%s){%s' % (name, sig, head)
    add(id, 'jvm:js_bridge.js', br, a,
        'function %s(%s){var __w=%s.__s18w||(%s.__s18w=%s);return __w.apply(this,arguments)}function %s__s18(%s){%s'
        % (name, sig, name, name, W(label, '%s__s18' % name), name, sig, head))
wrapfn('S18-D7-Dr', 'Dr', 'bridge.Dr(normalize)', 'e,t', 'e=String(null==e?"":e).trim();')
wrapfn('S18-D7-ae', 'ae', 'bridge.ae(modjar parse)', 'e', 'var t,r;return e&&0===e.indexOf("/_modjar/")')
wrapfn('S18-D7-S', 'S', 'bridge.S(modjar read)', 'e', 'e=ae(e);if(e&&e.rel&&C){if(C._modFiles){')
wrapfn('S18-D7-b', 'b', 'bridge.b(modjar isDir)', 'e', 'var t=ae(e);if(t&&C){if(!t.rel)return!0;if(C._modFiles){')
wrapfn('S18-D7-D', 'D', 'bridge.D(Files read)', 'e', 'if(!C)return null;if(e&&e._jarRes){')
wrapfn('S18-D7-Ie', 'Ie', 'bridge.Ie(Files isDir)', 'e', 'if(!C||!C._resources)return!1;if(e&&e._jarResDir)')
os.makedirs(os.path.join(S18, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S18, 'diag', '590-S18-diag-timers.json'), 'w', encoding='utf-8'), indent=1)
print(len(R), 'entries')

