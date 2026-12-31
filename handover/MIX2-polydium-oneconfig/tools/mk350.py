"""MIX2 recipe 350: the server plan also transfers the client-only JARs that its kept mods depend on.

Cause: v29 recipe 010's tr-server-jars sends the in-browser server only the JARs whose mods the server plan keeps.
A client-env mod (OneConfig, env "client", provides oneconfigv1) is dropped from that plan, so its JAR is not sent.
The engine's own rule (planner c(): a mod dropped for its environment still adds its id and provides to N, and b()
counts N as installed) then cannot fire in the worker, and EvergreenHUD / PolySprint / CrashPatch read
"Needs oneconfigv1, which is not installed". This sends those JARs too. The worker still drops them for their
environment (OneConfig does not load on the server, as on desktop), but their ids/provides satisfy the dependents.
"""
import json, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / 'recipes' / '350-MIX2-server-sends-client-deps.json'
T = 'jvm:js_translator.js'
rec = [
 {
  "id": "MIX2-350-plan-record-provides",
  "target": T,
  "anchor": 'reason:i?a.aside:r?"":"Runs on the "+("server"===re?"client":"server")+" only",needs:a.needs||[],blocked:!!a.blocked})',
  "replacement": 'reason:i?a.aside:r?"":"Runs on the "+("server"===re?"client":"server")+" only",needs:a.needs||[],blocked:!!a.blocked,provides:tc(a.json.provides)?a.json.provides.map(String):[]})',
  "count": 1
 },
 {
  "id": "MIX2-350-remember-client-deps",
  "target": T,
  "anchor": 'function webcraftRememberServerRoots(jars,loader){const roots=new Set;for(const mod of loader.mods){if(!mod||mod.bundled)continue;let root=mod;while(root.parent)root=root.parent;roots.add(root.file)}',
  "replacement": (
    'function webcraftRememberServerRoots(jars,loader,planned){const roots=new Set;for(const mod of loader.mods){if(!mod||mod.bundled)continue;let root=mod;while(root.parent)root=root.parent;roots.add(root.file)}'
    'if(Array.isArray(planned)){const have=new Set,need=new Set;for(const mod of loader.mods){if(!mod)continue;have.add(String(mod.id));const p=mod.json&&mod.json.provides;if(Array.isArray(p))for(const x of p)have.add(String(x))}'
    'for(const mod of loader.mods){const d=mod&&mod.json&&mod.json.depends;if(d&&"object"==typeof d)for(const k of Object.keys(d))have.has(k)||need.add(k)}'
    'const sent=[];for(const r of planned){if(!r||"elsewhere"!==r.status||roots.has(r.filename))continue;const ids=[String(r.id)].concat(Array.isArray(r.provides)?r.provides:[]),hit=ids.filter(x=>need.has(x));if(hit.length){roots.add(r.filename);sent.push(r.filename+" ("+hit.join(", ")+")")}}'
    'sent.length&&console.info("[MIX2] server plan also transfers "+sent.length+" client-only JAR(s) that server mods depend on; the server does not load them, their ids satisfy the dependency: "+sent.join("; "))}'
  ),
  "count": 1
 },
 {
  "id": "MIX2-350-pass-plan-1",
  "target": T,
  "anchor": 'loader.plan(all,{side:"server"});roots=webcraftRememberServerRoots(all,loader)',
  "replacement": 'roots=webcraftRememberServerRoots(all,loader,loader.plan(all,{side:"server"}))',
  "count": 1
 },
 {
  "id": "MIX2-350-pass-plan-2",
  "target": T,
  "anchor": 'n.plan(a,{side:"server"});webcraftRememberServerRoots(a,n);',
  "replacement": 'webcraftRememberServerRoots(a,n,n.plan(a,{side:"server"}));',
  "count": 1
 },
]
OUT.write_text(json.dumps(rec, indent=1), encoding='utf-8')
print(OUT)
