"""S20 diag 593 (MEASUREMENT ONLY, do not fold in). Applies after recipe 530 (its anchors are 530's replacement texts).
- On every 64th call (every call while globalThis.__s20all is set) the jvmfs isDirectory/isFile/exists, Path.resolve
  and the /_modjar parse (ae, rel part) also compute the OLD expression on the same input and compare:
  boolean for fs; path text + relative flag + identity (returned this / returned the argument) for resolve; rel text for ae.
  [S20q] lines every 5 s when counts change; up to 5 [S20diag] differs warnings.
- 150 s after page start (client realm): [S20check] edge cases with every call compared: missing files, directories,
  mod roots, odd separators, '..', '.', vault-named paths, a /config file written, seen, deleted at run time, an engine
  write into /_modjar (refused), resolve on odd bases and arguments. Then [S20check] counts.
Writes S20\\diag\\593-S20-diag.json."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S20 = os.path.join(H, 'S21-b93-startup-profile')
R530 = {x['id']: x for x in json.load(open(os.path.join(S20, 'recipes', '530-S20-path-chain.json'), encoding='utf-8'))}
CMP = ('(globalThis.__s20c||(globalThis.__s20c=function(nm,inp,nv,of){var S=globalThis.__s20st||(globalThis.__s20st={}),s=S[nm]||(S[nm]={n:0,cmp:0,bad:0});'
       's.n++;if(globalThis.__s20all||0===(63&s.n)){s.cmp++;var ov=of();if(ov!==nv){s.bad++;var B=globalThis.__s20bad=(globalThis.__s20bad|0)+1;'
       'B<=5&&console.warn("[S20diag] differs "+nm+" "+JSON.stringify(inp)+" old "+JSON.stringify(ov)+" new "+JSON.stringify(nv))}}return nv}))')
R = []
# --- fs methods
a = R530['S20-530a-modjar-kind-first']['replacement']
MJ = 'e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))'
rep = a
for m, k, tail in (('isDirectory', '2===g.kind(e)', '!!b()[e]'), ('isFile', '1===g.kind(e)', 'null!==O(e)'), ('exists', '0!==g.kind(e)', 'null!==O(e)||!!b()[e]')):
    newb = 'return g?(' + MJ + '?' + k + '&&!M(e):!M(e)&&' + k + '):' + tail + '}'
    oldx = 'g?!M(e)&&' + k + ':' + tail
    assert rep.count(m + '(e){e=Dr(e);' + newb) == 1, m
    rep = rep.replace(m + '(e){e=Dr(e);' + newb,
                      m + '(e){e=Dr(e);var __n=g?(' + MJ + '?' + k + '&&!M(e):!M(e)&&' + k + '):' + tail + ';return ' + CMP +
                      '("fs.' + m + '",e,__n,function(){return ' + oldx + '})}')
R.append(dict(id='S20-593a-fs-compare', target='jvm:js_bridge.js', anchor=a, replacement=rep))
# --- resolve
b = R530['S20-530b-path-resolve-no-op-replace']
anew, aold = b['replacement'], b['anchor']
body_new = anew[len('R.resolve=function(e){'):-2]; body_old = aold[len('R.resolve=function(e){'):-2]
rep = ('globalThis.__s20R=R,globalThis.__s20LT=[L,T],R.resolve=function(e){var __t=this,__e=e,__n=(function(e){' + body_new + '}).call(__t,__e);'
       'return ' + CMP + '("resolve",[__t&&__t._path,__t&&__t._relative,"object"==typeof __e&&__e?[__e._path,__e._relative]:__e],__n===__t?__n:__n,function(){'
       'var o=(function(e){' + body_old + '}).call(__t,__e);var k=function(x){return x===__t?"THIS":x===__e?"ARG":x&&"object"==typeof x?JSON.stringify([x._path,x._relative]):String(x)};'
       'return k(o)===k(__n)?__n:"old="+k(o)+" new="+k(__n)})},')
R.append(dict(id='S20-593b-resolve-compare', target='jvm:js_bridge.js', anchor=anew, replacement=rep))
# --- ae rel
c = R530['S20-530c-modjar-parse-no-op-strip']
newrel = '47===e.charCodeAt(0)||47===e.charCodeAt(e.length-1)?e.replace(/^\\/+|\\/+$/g,""):e'
assert c['replacement'].startswith('rel:' + newrel + '}')
rep = c['replacement'].replace('rel:' + newrel + '}', 'rel:' + CMP + '("ae.rel",e,' + newrel + ',function(){return e.replace(/^\\/+|\\/+$/g,"")})}', 1)
R.append(dict(id='S20-593c-ae-compare', target='jvm:js_bridge.js', anchor=c['replacement'], replacement=rep))
# --- File.exists probe (exists after 510) + timers + edge check, in the bridge
k = 'k.exists=tg(function(){globalThis.__s18once||'
EDGE = r'''globalThis.__s20exists=function(p){return sg.exists(p)||__s18has(p)||b(p)},globalThis.__s20edge||(globalThis.__s20edge=1,"undefined"!=typeof document&&(setInterval(function(){var S=globalThis.__s20st||{},t=JSON.stringify(S);t!==globalThis.__s20last&&(globalThis.__s20last=t,console.info("[S20q] t="+(performance.now()/1e3).toFixed(1)+" "+t))},5e3),setTimeout(function(){try{var X=globalThis.__s20exists,R=globalThis.__s20R,LT=globalThis.__s20LT,i,j,out=[];globalThis.__s20all=1;
var row=function(p){return JSON.stringify(p)+": exists "+sg.exists(p)+" isFile "+sg.isFile(p)+" isDir "+sg.isDirectory(p)+" File.exists "+X(p)};
var P=["/","/config","/config/","/config//mods","/config/./mods","/config/../config/mods","config/mods","\\config\\mods","/_modjar","/_modjar/","/_modjarx/a","/_MODJAR/a","/_modjar//a","/_modjar/minecraft","/_modjar/minecraft/assets/minecraft/sounds.json","/_modjar/fabric-resource-loader-v0/assets/minecraft/nope.json","/_modjar/fabric-resource-loader-v0/../fabric-resource-loader-v0/fabric.mod.json","/_modjar/fabric-resource-loader-v0/fabric.mod.json","/_modjar/fabric-resource-loader-v0/assets/","/_modjar/fabric-resource-loader-v0/assets","/_modjar/x/auth_vault.json","/_modjar/x/MS_TOKEN","/config/auth-vault/x","/config/s20-missing.txt","/saves"];
for(i=0;i<P.length;i++)console.info("[S20check] "+row(P[i]));
var F="/config/s20check.txt";console.info("[S20check] runtime file before: "+row(F));sg.writeString(F,"S20",!1);console.info("[S20check] after write: "+row(F));sg.deleteEntry(F);console.info("[S20check] after delete: "+row(F));
var D="/config/s20dir/a";sg.mkdirs(D);console.info("[S20check] after mkdirs: "+row("/config/s20dir")+" | "+row(D));sg.deleteEntry(D);sg.deleteEntry("/config/s20dir");console.info("[S20check] after rmdir: "+row("/config/s20dir"));
console.info("[S20check] write into /_modjar: mkdirs "+sg.mkdirs("/_modjar/s20")+", then "+row("/_modjar/s20"));
var bases=[LT[0]("/"),LT[0]("/_modjar/fabric-resource-loader-v0"),LT[0]("/_modjar/x/."),LT[1]("a/b"),LT[1]("")],args=["assets/minecraft/sounds.json","a\\b\\c.png","/abs/x","","."," . ","..","../x","./x","x//y","x/","\\",LT[1]("rel/p"),LT[0]("/abs/p")];
for(i=0;i<bases.length;i++)for(j=0;j<args.length;j++){var r=R.resolve.call(bases[i],args[j]);out.push(r&&r._path)}console.info("[S20check] resolve edges "+out.length+": "+JSON.stringify(out));
globalThis.__s20all=0;console.info("[S20check] counts "+JSON.stringify(globalThis.__s20st)+" differs "+(globalThis.__s20bad|0))}catch(x){globalThis.__s20all=0;console.warn("[S20check] failed "+x+" "+(x&&x.stack))}},15e4))),'''
R.append(dict(id='S20-593d-probe-edge', target='jvm:js_bridge.js', anchor=k, replacement=EDGE.replace('\n', '') + k))
os.makedirs(os.path.join(S20, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S20, 'diag', '593-S20-diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok', [x['id'] for x in R])

