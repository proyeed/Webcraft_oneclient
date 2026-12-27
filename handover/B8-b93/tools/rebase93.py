"""rebase93.py RECIPEDIR: rewrite the recipe entries that no longer fit beta.93 (in place, in B8's own copy of b90-7's recipes).
Every change is a re-anchor or a name update for beta.93's minified names; the replacement keeps the same job.
Run on B8\\recipes and B8\\recipesL. Idempotent: an entry already rewritten is left alone."""
import sys, json, os, glob
D = sys.argv[1]
def load(name):
    p = os.path.join(D, name); return p, json.load(open(p, encoding='utf-8-sig'))
def save(p, j): json.dump(j, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def ent(j, i):
    for e in j:
        if e['id'] == i: return e
    return None
log = []
# ---- 010 (R010's file, LO1-owned) -------------------------------------------------------------------------------------------
p, j = load('01__010-v29-hooks-C.json')
e = ent(j, 'tr-gpu-ports-classload')
if e is not None:
    # beta.93 moved the class-remap scan to a WebAssembly marker scanner (function tt) and put its blob (let w=...) right after the
    # remap-string function, so the old single anchor (`}):n}function Ie(t,a,e){`) no longer exists. Split into two entries:
    # (a) GPU relocation + device-name list + port block, at the end of the remap-string function; (b) source port + GUI-graphics flag
    # at the start of the class remap function tt (where beta.90 had them at the start of Ie/Xe).
    i = j.index(e)
    a = {'id': 'tr-gpu-ports-reloc-b93', 'target': 'jvm:js_translator.js',
         'anchor': '.indexOf("blaze3d")?n.replace(l,function(e,t,a,n,r,i,l){var s="com"+t+"mojang"+t+"renderpearl"+t+"api"+t;return a?s+"pipeline"+t+a:n?"TextureFormat"===n||"GpuFormat"===n?s+"GpuFormat":s+"textures"+t+n:r?s+"buffers"+t+r:i?s+"vertex"+t+i:l?"GpuDevice"===l?s+"device"+t+"GpuDevice":s+"commands"+t+l:e}):n}let w="',
         'replacement': '.indexOf("blaze3d")?n.replace(/com([/.])mojang\\1blaze3d\\1(?:[A-Za-z0-9_$]+\\1)*[A-Z][A-Za-z0-9_$]*/g,function(name,sep){const mapped=webcraftGpuRelocations[name.replace(/\\./g,"/")];return mapped?(sep==="."?mapped.replace(/\\//g,"."):mapped):name}).replace(l,function(e,t,a,n,r,i,l){var s="com"+t+"mojang"+t+"renderpearl"+t+"api"+t;return a?s+"pipeline"+t+a:n?"TextureFormat"===n||"GpuFormat"===n?s+"GpuFormat":s+"textures"+t+n:r?s+"buffers"+t+r:i?s+"vertex"+t+i:l?["GpuDevice","DeviceInfo","DeviceLimits","DeviceFeatures","DeviceType","HintsAndWorkarounds"].includes(l)?s+"device"+t+l:s+"commands"+t+l:e}):n}function webcraftBytesHas(b,s){var n=s.length,c=s.charCodeAt(0);for(var i=0,m=b.length-n;i<=m;i++)if(b[i]===c){var k=1;for(;k<n&&b[i+k]===s.charCodeAt(k);k++);if(k===n)return!0}return!1}@@PORT_BLOCK@@let w="'}
    b = {'id': 'tr-gpu-ports-classload-b93', 'target': 'jvm:js_translator.js',
         'anchor': 'function tt(t,a,e){if(!t||t.length<12||202!==t[0]||254!==t[1]||186!==t[2]||190!==t[3])return t;e=(A=A||',
         'replacement': 'function tt(t,a,e){t=webcraftSourcePort(t);globalThis.__webcraftKeepGuiGraphics=!!t&&(webcraftBytesHas(t,"com/wwaypoints/")||webcraftBytesHas(t,"guiRenderStateField"));if(!t||t.length<12||202!==t[0]||254!==t[1]||186!==t[2]||190!==t[3])return t;e=(A=A||'}
    j[i:i + 1] = [a, b]; log.append('010 tr-gpu-ports-classload -> tr-gpu-ports-reloc-b93 + tr-gpu-ports-classload-b93')
e = ent(j, 'tr-remap-trigger-1')
if e is not None and 'RedStoneWireBlock DynamicUniforms' not in e['replacement']:
    # beta.93: class-level markers are the WebAssembly scanner's list l(1,"...") (was hr(t,"class_")||...)
    e['anchor'] = 'return l(1,"com/mojang/blaze3d/ com.mojang.blaze3d. class_ '
    e['replacement'] = 'return l(1,"RedStoneWireBlock DynamicUniforms com/mojang/blaze3d/ com.mojang.blaze3d. class_ '
    e.pop('binds', None); log.append('010 tr-remap-trigger-1 re-anchored on the beta.93 marker list')
e = ent(j, 'tr-remap-trigger-2')
if e is not None and 'let a=["RedStoneWireBlock"' not in e['replacement']:
    # beta.93: per-constant markers are the array a=[...] (was 0<=g.indexOf("blaze3d")||...)
    e['anchor'] = 'let a=["blaze3d","class_","BlockPathTypes",'
    e['replacement'] = 'let a=["RedStoneWireBlock","DynamicUniforms","blaze3d","class_","BlockPathTypes",'
    e.pop('binds', None); log.append('010 tr-remap-trigger-2 re-anchored on the beta.93 marker array')
e = ent(j, 'tr-server-roots-def')
if e is not None and 'function ys(a){' not in e['anchor']:
    rep = e['replacement']
    body = rep[rep.index('const webcraftServerRoots'):rep.rindex('function Gl(a){')].replace('Xl(null)', 'Ts(null)')
    e['anchor'] = '}}}return!n}function ys(a){'
    e['replacement'] = '}}}return!n}' + body + 'function ys(a){'
    e.pop('binds', None); log.append('010 tr-server-roots-def re-anchored before ys (server-mod scan), loader factory Xl -> Ts')
e = ent(j, 'tr-server-jars')
if e is not None and 'jars:_,' not in e['anchor']:
    # beta.93: the worker engine data has two branches (cached / uncached), both with jars:_ (_ = i.slice(), i = all jars)
    e['anchor'] = 'jars:_,configs:e[3],'; e['replacement'] = 'jars:webcraftServerJars(i,_),configs:e[3],'; e['count'] = 2
    e.pop('binds', None); log.append('010 tr-server-jars: both beta.93 branches, (u,o) -> (i,_)')
e = ent(j, 'modrinth-size-limits')
if e is not None and '\\[' not in e['regex']:
    e['regex'] = '(\\w)=12582912,(\\w)=(\\[[^\\]]*\\]),(\\w)=536870912,(\\w)=536870912,'
    e['replacement'] = '\\1=1073741824,\\2=\\3,\\4=1073741824,\\5=1073741824,'; log.append('010 modrinth-size-limits: beta.93 has a version list between the limits')
e = ent(j, 'openal-source-cap')
if e is not None and 'binds' in e:
    e['anchor'] = 'return{gen:function(_){var A=g++;'
    e['replacement'] = 'return{gen:function(_){if(_==="Source"&&e_.WebcraftOpenAL.sourceCapacity&&C.size>=e_.WebcraftOpenAL.sourceCapacity){U($.AL_OUT_OF_MEMORY);return 0}var A=g++;'
    e.pop('binds'); log.append('010 openal-source-cap: beta.93 names (O_->e_, M->C, k->$, L->g; U unchanged)')
save(p, j)
# ---- 050 / X4 narrator (bind resolution ambiguous in beta.93: use the names of the enclosing scope) --------------------------
for fn, i in (('09__050-A2-narrator-speech.json', 'A2-narrator-speech-synthesis'), ('40__U1-071-X4-text2speech.json', 'x4-browser-speech-native')):
    p, j = load(fn); e = ent(j, i)
    if e is not None and 'binds' in e:
        r = e['replacement']
        if i.startswith('A2'):
            r = r.replace('Z.__wcNarrator', 'U.__wcNarrator').replace('z("webcraft/text2speech/WebSpeechNarrator",_c)', 'z("webcraft/text2speech/WebSpeechNarrator",xc)')
        e['replacement'] = r; e.pop('binds'); save(p, j); log.append('%s: binds -> beta.93 scope names (z, U, G, xc)' % i)
# ---- S2 060 / S3 100 definitions: the interpreter step function ha -> Sa, the bytecode decoder Ft -> Wt -------------------
p, j = load('31__060-S2-interp-compiled-leaves.json'); e = ent(j, 'S2-060-interp-leaf-def')
if e is not None and 'function au(e)' not in e['anchor']:
    r = e['replacement']; assert r.endswith('function ha(l,t,F,V){')
    r = r[:-len('function ha(l,t,F,V){')].replace('Ft(', 'Wt(')
    e['anchor'] = 'function au(e){return e.__waits=!0,e}function Sa(l,t,F,V){'
    e['replacement'] = 'function au(e){return e.__waits=!0,e}' + r + 'function Sa(l,t,F,V){'; save(p, j); log.append('S2-060-interp-leaf-def: ha->Sa, Ft->Wt')
p, j = load('35__100-S3-compiled-calls-by-receiver.json'); e = ent(j, 'S3-100-cha-safe-def')
if e is not None and 'return m.__s2leaf=ok}' not in e['anchor']:
    r = e['replacement']; assert r.endswith('function ha(l,t,F,V){')
    r = r[:-len('function ha(l,t,F,V){')].replace('Ft(', 'Wt(')
    e['anchor'] = 'return m.__s2leaf=ok}function Sa(l,t,F,V){'
    e['replacement'] = 'return m.__s2leaf=ok}' + r + 'function Sa(l,t,F,V){'; save(p, j); log.append('S3-100-cha-safe-def: after S2 def, ha->Sa, Ft->Wt')
# ---- S1 023: beta.93 replaced the hr() string scan with its own WebAssembly marker scanner (same job, faster) -------------
p, j = load('25__023-S1-remap-scan-indexof.json'); e = ent(j, 'S1-023-remap-scan-indexof')
if e is not None and not e.get('_b93_superseded'):
    e['_b93_superseded'] = 'beta.93 (#160/#163) scans class constants with a WebAssembly trie (functions tt/ue); this optional speed recipe has no anchor and no job left'
    save(p, j); log.append('S1-023: superseded by beta.93 scanner (optional entry stays, skips)')
# ---- S3 110: beta.93 does it (Ue checks the parent chain) ------------------------------------------------------------------
p, j = load('36__110-S3-mixin-reuse-parent-configs.json')
if any(x['id'] == 'S3-110-mixin-reuse-parent-configs' for x in j):
    j2 = [x for x in j if x['id'] != 'S3-110-mixin-reuse-parent-configs']
    keep = os.path.join(D, '..', 'superseded-by-b93'); os.makedirs(keep, exist_ok=True)
    json.dump(j, open(os.path.join(keep, os.path.basename(D) + '-36__110-S3-mixin-reuse-parent-configs.json'), 'w'), indent=1)
    if j2: save(p, j2)
    else: os.remove(p)
    log.append('S3-110: removed from the set, beta.93 #163 does the same job (function Ue: parent config reused only when it has no mixin lists and a pure or no plugin, recursively); original kept in superseded-by-b93')
# ---- A15 196 isolation: beta.93 #162 restructured the isolation return (bounded retry guard uo) ----------------------------
p, j = load('50b__196-A15-restart-chain-ends.json'); e = ent(j, 'A15-196-isolation-keeps-start-count')
if e is not None and 'uo(O)' not in e['anchor']:
    e['anchor'] = '&&uo(O)){let e=j(!0);return oo(0),{action:"reload",isolated:!0,'
    e['replacement'] = '&&uo(O)){let e=j(!0);return(typeof console!=="undefined"&&console.warn&&console.warn("[mods] A15: restart "+O+" of 2 without "+c.name+"; modded starts in a row without a menu: "+oo())),{action:"reload",isolated:!0,'
    save(p, j); log.append('A15-196-isolation: on beta.93 #162 isolation return (Rs->oo, Ps->co, 1+v->O), keeps the start count')
# ---- names that changed inside replacements whose anchors still match (tools\\ctxmap.py) -----------------------------------
for fn, i, pairs in (('38__160-S5-held-field-readers.json', 'S5-160-hold-finds-nest-readers', [('yt(ci)', 'Ot(ci)')]),
                     ('58__101-c8-c2me-fullupdate-dispatch.b90.json', 'C8-c2me-fullupdate-dispatch-b90', [('un(Xe(u0,0<Mt.size,0<Tt.size))', 'cn(tt(u0,0<Mt.size,0<Et.size))'), ('T.', 'E.')]),
                     ('51__195-B90-154-merges.json', 'B90-154-standin-classes-yield', [('Z.nativeClasses', 'U.nativeClasses')])):
    p, j = load(fn); e = ent(j, i); r = e['replacement']; n0 = r
    for a, b in pairs:
        if a == 'T.':
            import re
            r = re.sub(r'(?<![\w$.])T\.', 'E.', r)
        else: r = r.replace(a, b)
    if r != n0: e['replacement'] = r; save(p, j); log.append('%s: %s' % (i, pairs))
print('\n'.join(log))
