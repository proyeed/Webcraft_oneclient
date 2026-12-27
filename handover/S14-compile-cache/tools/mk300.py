"""Generate S14-compile-cache\\recipes\\300-S14-compile-cache-line.json from tools\\s14.js (jvm:js_translator.js, 12 entries).
Read-only instrumentation of the Mixin weave and its cache. Apply after the whole b93-13 recipe set."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S14-compile-cache'
src = open(os.path.join(H, 'tools', 's14.js'), encoding='utf-8').read()
code = '\n'.join(l for l in src.splitlines() if not l.lstrip().startswith('//')) + '\n'
G = 'globalThis.__S14&&'
T = 'jvm:js_translator.js'
AO = 'let ao="minecraft_web263_mxcache"'
TR = 'var r,i,l,s,o=pe("transform","(Ljava/lang/String;[B)[B",[t.replace(/\\//g,"."),e]);return u=void 0,'
E = [
    ("funcs", AO, code + AO),
    ("why-config", 'S&&c.add(y),u.has(y)',
     'S&&(c.add(y),' + G + '__S14.r(y,!j?"noconfig":b?"parent":d.has(_)?"dropped":"plugin",!j||b||d.has(_)?null:_)),u.has(y)'),
    ("why-iface", 'if(m.push([n,C,r,!0]),1!==r.length)for(var A of r)c.add(A);',
     'if(m.push([n,C,r,!0]),1!==r.length)for(var A of r)c.add(A),' + G + '__S14.r(A,"iface");'),
    ("why-nobytes", 'else for(var M of r)c.add(M)}', 'else for(var M of r)c.add(M),' + G + '__S14.r(M,"nobytes")}'),
    ("line-partial", '"ms (reused "+oe.size+"/"+$.size+")"),re)Ie(!0);',
     '"ms (reused "+oe.size+"/"+$.size+")"),' + G + '__S14.done(Y.side,te,oe.size,$.size,ae,"partial",Y.configs,Le),re)Ie(!0);'),
    ("line-full15", '" mixin cache hit ("+he+" classes in "+Math.round(te.apply)+" ms)")}',
     '" mixin cache hit ("+he+" classes in "+Math.round(te.apply)+" ms)"),' + G + '__S14.done(Y.side,te,$.size,$.size,ae,"full-v15",Y.configs,Le)}'),
    ("line-full16", '" mixin incremental cache hit ("+he+" classes in "+Math.round(te.apply)+" ms)"),void Ie(!0)}',
     '" mixin incremental cache hit ("+he+" classes in "+Math.round(te.apply)+" ms)"),' + G + '__S14.done(Y.side,te,$.size,$.size,ae,"full-v16",Y.configs,Le),void Ie(!0)}'),
    ("time-qe", 'function qe(){',
     'function qe(){var __s14q=_e();try{return __s14qe()}finally{' + G + '(__S14.q+=_e()-__s14q)}}function __s14qe(){'),
    ("count-served", 'if(ie.has(t))return e=ie.get(t),null===(u=e)?a:(',
     'if(ie.has(t))return ' + G + '__S14.c++,e=ie.get(t),null===(u=e)?a:('),
    ("time-transform", TR, TR.replace('var r,i,l,s,o=', 'var __s14w=_e(),r,i,l,s,o=').replace(';return u=void 0,', ';' + G + '__S14.wt(_e()-__s14w);return u=void 0,')),
    ("time-inspect0", 'if(ae&&!ne&&(qe(),ae.key)&&ae.incKey&&!Ne)try{e=(()=>{',
     'if(ae&&!ne&&(qe(),ae.key)&&ae.incKey&&!Ne)try{' + G + '(__S14.i0=_e());e=(()=>{'),
    ("time-inspect1", '})(),Ee=!0}catch(e){Y.say("Could not inspect prepared mixins for caching",e)}',
     '})(),Ee=!0,' + G + '(__S14.i1=_e())}catch(e){Y.say("Could not inspect prepared mixins for caching",e)}'),
]
recipe = [{"id": "S14-300-" + i, "target": T, "anchor": a, "replacement": r} for i, a, r in E]
out = os.path.join(H, 'recipes', '300-S14-compile-cache-line.json')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(recipe, f, indent=1, ensure_ascii=True)
print(out, os.path.getsize(out))
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-13\x13L\jvm\js_translator.js', encoding='utf-8').read()
for e in recipe: print(e['id'], 'anchor count in b93-13-lithium translator:', s.count(e['anchor']), 'want 1')
print('__S14 already present:', s.count('__S14'))
