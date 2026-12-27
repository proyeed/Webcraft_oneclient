"""Write U1's recipe set for beta.84 (u1/recipes) from the hand-over snapshot (in/recipes).
Changes are listed in CHANGES and printed; everything else is copied unchanged."""
import os, json, glob, shutil
W = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(W, 'in', 'recipes'); OUT = os.path.join(W, 'u1', 'recipes')
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)

# Files not in the build: C3's 047 replacement is from an unfinished hand-over (C3 says "work in progress").
LEFT_OUT_FILES = {'047c-C3-zip-engine.json'}
PLUGIN_BINDS = {  # resolve the translator's own helpers by their call sites, so the recipe follows renames
    'Qa': 'Qa(Ie(h,0<Mt.size,0<Tt.size))', 'Ie': 'Qa(Ie(h,0<Mt.size,0<Tt.size))',
    'Mt': 'Qa(Ie(h,0<Mt.size,0<Tt.size))', 'Tt': 'Qa(Ie(h,0<Mt.size,0<Tt.size))',
    'Pu': 'if("client"===Y.side&&Pu(m.client))', 'Vo': '?Vo(f.dir,f.dir.entries.get(S),!1):null)',
    'q': '=q.getResourceBytes(S)||'}
CHANGES = []


def fix(fname, r):
    rid = r['id']
    if rid == 'boot-defer-teavm-load':
        CHANGES.append((fname, rid, 'dropped: fixed upstream by 6e790a5 (#104, beta.71): TeaVM.wasmGC.load now runs after the asset globals are published'))
        return None
    if rid == 'boot-asset-snapshot':
        old = r['anchor']
        r['anchor'] = 'window.__minecraftWorkerExtraAssetsIndex=R),R=L=f=null,'
        r['replacement'] = ('window.__minecraftWorkerExtraAssetsIndex=R),x&&(window.__minecraftModAssetSnapshot={index:window.__minecraftAssetsIndex,'
                            'parsed:window.__minecraftParsedAssetsIndex,raw:window.__minecraftAssetsBinRaw,extraIndex:window.__minecraftExtraAssetsIndex,'
                            'extraRaw:window.__minecraftExtraAssetsRaw}),R=L=f=null,')
        r['binds'] = {'x': 'fn=!!x,x?(window.__minecraftEngineChosen=!0'}
        CHANGES.append((fname, rid, 're-anchored: only the snapshot part is kept (the deferred load is upstream); anchor ends before the main() check, which beta.84 moved'))
        return r
    if rid == 'c2-ctor-wrapop-4':
        assert r['anchor'].startswith('return ') and r['replacement'].startswith('return ')
        r['anchor'] = r['anchor'][len('return '):]; r['replacement'] = r['replacement'][len('return '):]
        CHANGES.append((fname, rid, 're-anchored: the beta.84 translator emits "return Tl(...),c.push(u?176:177)", so the anchor starts at c.push'))
        return r
    if rid == 'A2-plugin-mixins-targeting':
        pre = '.mod;try{var n=Q(t);if(n){var r,i=String(n.package||"").replace(/\\./g,"/"),l=[];if(Pu(n.mixins))for(var s of n.mixins)l.push(s);if("client"===Y.side&&Pu(n.client))for(var o of n.client)l.push(o);'
        post = 'var c=(i?i.endsWith("/")?i:i+"/":"")+String(r).replace(/\\./g,"/")+".class",h=q.getResourceBytes(c)'
        assert r['anchor'].endswith('for(r of l){') and r['replacement'].endswith('for(r of l){')
        r['anchor'] = pre + r['anchor'] + post
        r['replacement'] = pre + r['replacement'] + post
        r['binds'] = dict(PLUGIN_BINDS)
        CHANGES.append((fname, rid, 're-anchored + binds: beta.84 (dccf8bb/#128) adds a 4th mixin-config loop, so the anchor now includes the loop head and body start; binds for Qa/Ie/Pu/Vo/Mt/Tt/q (beta.84 names nn/Qe/tc/Vo/Mt/Tt/q)'))
        return r
    if rid == 'x4-plugin-mixins-polynametag':
        r['binds'] = dict(PLUGIN_BINDS)
        CHANGES.append((fname, rid, 'binds added: anchor still matches, but the replacement called Qa/Ie/Pu, which beta.84 renamed to nn/Qe/tc (stale names would call other functions)'))
        return r
    if rid in ('x2-member-ports', 'x3-member-ports'):
        r['binds'] = {'Ka': 'accessFlags:Ka|yo,code:null', 'yo': 'accessFlags:Ka|yo,code:null'}
        CHANGES.append((fname, rid, 'binds added: the replacement used Ka (ACC_PUBLIC=1 in beta.70); beta.84 renamed it to en and reuses Ka for an Object.freeze([...]) array, so accessFlags would be an array'))
        return r
    if rid in ('x2-static-field-ports', 'x3-static-field-ports'):
        r['binds'] = {'mc': 'var e=b(e),a=mc.call(c,e)?c[e]:null;'}
        CHANGES.append((fname, rid, 'binds added: the replacement used mc (Object.prototype.hasOwnProperty in beta.70); beta.84 renamed it to Mc and mc is now the string "java/time/", which caused "mc.call is not a function" in run U1-all-a1'))
        return r
    return r


for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
    name = os.path.basename(f)
    if name in LEFT_OUT_FILES:
        CHANGES.append((name, '*', 'not in the build: C3 hand-over is work in progress; B4 047 is used')); continue
    out = [x for x in (fix(name, r) for r in json.load(open(f, encoding='utf-8'))) if x is not None]
    json.dump(out, open(os.path.join(OUT, name), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for c in CHANGES: print(' | '.join(c))
json.dump(CHANGES, open(os.path.join(W, 'u1', 'recipe-changes.json'), 'w'), indent=1)
