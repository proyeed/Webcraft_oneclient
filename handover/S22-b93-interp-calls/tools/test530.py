"""S20: offline check of recipe 530 in KiroCrew's Node. Old (anchor) and new (replacement) texts are run as is, each in
its own copy of the bridge's helpers (Dr, M, Zm, Ee, L, T copied from the s19L dump), against a mock engine kind() that
follows the engine's rule for /_modjar (0) and a mutable table elsewhere. Compares, for many inputs and nearby edge
cases: jvmfs isDirectory/isFile/exists, Path.resolve (path text, relative flag, identity when it returns this) and the
/_modjar parse ae() (modId, rel).  usage: test530.py"""
import json, os, re, subprocess, tempfile
S20 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S21-b93-startup-profile'
br = open(os.path.join(S20, 'src', 's19L', 'jvm_js_bridge.js'), encoding='utf-8').read()
R = {x['id']: x for x in json.load(open(os.path.join(S20, 'recipes', '530-S20-path-chain.json'), encoding='utf-8'))}
def grab(start, end):
    i = br.index(start); j = br.index(end, i); return br[i:j]
Dr = grab('function Dr(e,t){e=String(null==e?"":e).trim()', 'function j(e){')
M = grab('function M(e){e=String(e||"").toLowerCase()', 'function O(e){')
Zm = grab('function Zm(e){if(null==e)return"null"', 'function Xt(e)')
Ee = grab('function Ee(e){for(var t=String(e||"")', 'function T(e)')
ae_full = grab('function ae(e){var v,k=e;', 'function I(e,t,r)')
a, b, c = R['S20-530a-modjar-kind-first'], R['S20-530b-path-resolve-no-op-replace'], R['S20-530c-modjar-parse-no-op-strip']
def realm(fs, res, ae):
    return ('(function(){var Ym="java/lang/",Vm="net/minecraft/network/",kr=function(){return 1},g=ENG,O=function(){return null},b=function(){return{}};' + Dr + M + Zm + Ee +
            'function mk(o){return o}function L(e){return mk({_path:Dr(e),_relative:!1})}function T(e){return mk({_path:Ee(e),_relative:!0})}'
            'var R={};' + res.rstrip(',') + ';' + ae +
            'var fs={' + fs + '};return{fs:fs,R:R,ae:ae}})()')
old = realm(a['anchor'], b['anchor'], ae_full)
new = realm(a['replacement'], b['replacement'], ae_full.replace(c['anchor'], c['replacement']))
assert ae_full.count(c['anchor']) == 1
js = r'''
var T=new Map(),kc=0;
var ENG={kind:function(p){kc++;if(typeof p!=="string")return 0;if(p.startsWith("/_modjar")&&(p.length===8||p.charCodeAt(8)===47))return 0;return T.get(p)|0}};
var OLD=%s, NEW=%s;
var P=["/","","/config","/config/a.json","/config/","/config//a.json","/config/./a","/config/../config/a.json","config/a.json","\\config\\a.json"," /config/a.json ",
 "/_modjar","/_modjar/","/_modjar/x","/_modjar/x/","/_modjar//x","/_modjar/x//a","/_modjar/x/a/b.png","/_modjar/x/../y/a","/_modjar\\x\\a","/_modjarx","/_modjarx/a","/_MODJAR/a",
 "/a/_modjar/x","_modjar/x","/_modja","/_modjar/x/auth_vault.json","/_modjar/x/MS_TOKEN","/config/auth-vault/x","/config/Ms_Token.json","/_modjar/\u00e9/\ud83d\ude00.png",
 "/_modjar/x/a/","/_modjar/x/a/.","/_modjar/x/a/..","/saves/w/level.dat","/config/\u212a.json",null,undefined,42];
for(var i=0;i<200;i++)P.push("/_modjar/m"+(i%%13)+"/assets/ns/sounds/s"+i+".ogg","/mods/f"+i+".bin","/config/c"+i+".json");
var bad=0,n=0;function cmp(what,x,y,inp){n++;if(x!==y){bad++;if(bad<20)console.log("DIFF",what,JSON.stringify(inp),JSON.stringify(x),JSON.stringify(y))}}
function fsRound(){for(var i=0;i<P.length;i++){var p=P[i];["isDirectory","isFile","exists"].forEach(function(m){cmp(m,OLD.fs[m](p),NEW.fs[m](p),p)})}}
fsRound();for(var r=0;r<30;r++){var p=P[(r*41)%%P.length];if(typeof p==="string"){T.set(OLD.fs.normalize?p:p,1+(r%%2));T.set("/config/a.json",1);T.set("/config",2);T.set("/config/auth-vault/x",1);T.set("/config/Ms_Token.json",1);if(r%%3===0)T.delete("/config/a.json");T.set("/config/c"+r+".json",1)}fsRound()}
var bases=[{_path:"/",_relative:false},{_path:"/_modjar/x",_relative:false},{_path:"/_modjar/x/.",_relative:false},{_path:"/a/.",_relative:false},{_path:"/.",_relative:false},{_path:"",_relative:true},{_path:"a/b",_relative:true},{_path:"a/.",_relative:true},{_path:".",_relative:true},{_relative:false},{_relative:true},{_path:"/x/./",_relative:false},{_path:"ab",_relative:false}];
var args=["assets/minecraft/sounds.json","a\\b\\c.png","/abs/x","\\abs\\x","","."," . ","..","../x","./x","x/./y","x//y","x/","/","\\",null,undefined,42,{_path:"rel/p",_relative:true},{_path:"/abs/p",_relative:false},{_path:"",_relative:true},{_path:".",_relative:true},"assets/\u00e9/\\\u212a"];
for(var i=0;i<100;i++)args.push("assets/minecraft/sounds/entity/zombie/step"+i+".ogg");
for(var i=0;i<bases.length;i++)for(var k=0;k<args.length;k++){var A=OLD.R.resolve.call(bases[i],args[k]),B=NEW.R.resolve.call(bases[i],args[k]);
 cmp("resolve-this",A===bases[i],B===bases[i],[bases[i],args[k]]);cmp("resolve-arg",A===args[k],B===args[k],[bases[i],args[k]]);
 cmp("resolve",JSON.stringify(A&&[A._path,A._relative]),JSON.stringify(B&&[B._path,B._relative]),[bases[i],args[k]])}
function tr(f,x){try{return f(x)}catch(e){return "THROW "+e.constructor.name}}for(var i=0;i<P.length;i++){var x=tr(OLD.ae,P[i]),y=tr(NEW.ae,P[i]);cmp("ae",JSON.stringify(x),JSON.stringify(y),P[i]);var x2=tr(OLD.ae,P[i]),y2=tr(NEW.ae,P[i]);cmp("ae-memo",JSON.stringify(x2),JSON.stringify(y2),P[i])}
["/_modjar/m//","/_modjar/m///a///","/_modjar/m/a/","/_modjar/m/ a /","/_modjar/m/\\a\\"].forEach(function(p){cmp("ae",JSON.stringify(OLD.ae(p)),JSON.stringify(NEW.ae(p)),p)});
kc=0;for(var i=0;i<P.length;i++)OLD.fs.exists(P[i]);var ko=kc;kc=0;for(var i=0;i<P.length;i++)NEW.fs.exists(P[i]);var kn=kc;
console.log("cases",n,"diffs",bad,"engine kind calls per exists pass: old",ko,"new",kn);process.exit(bad?1:0)
''' % (old, new)
p = os.path.join(tempfile.gettempdir(), 's20-test530.js'); open(p, 'w', encoding='utf-8').write(js)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', p], env=env, capture_output=True, text=True, encoding='utf-8')
print(r.stdout.strip()); print(r.stderr.strip()[-1500:]); print('exit', r.returncode)



