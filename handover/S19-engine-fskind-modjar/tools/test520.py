"""S19: offline check of recipe 520 in KiroCrew's Node. The old and new fsOps (recipe anchor / replacement text, run as is)
talk to a mock engine whose x_fsKind is a line-by-line port of FileExports.x_fsKind/clean/ModJarFs.inside (beta.93 source)
over a mutable file table. The table is changed between rounds (files written, renamed, deleted, including keys under
/_modjar that a hypothetical engine might hold), and every path is asked through both. Also counts engine calls.
usage: test520.py"""
import json, os, subprocess, tempfile
S19 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S19-engine-fskind-modjar'
r = json.load(open(os.path.join(S19, 'recipes', '520-S19-fskind-modjar.json'), encoding='utf-8'))[0]
tail = 'return null===e?null:e}};'  # close the object after read(e){ for the test
mk = lambda body: '(function(j){' + body + 'e=j.x_fsRead(e);' + tail + 'return ya})'
js = r'''
var BLOCKED=["auth-vault","auth_vault","webcraft_vault","ms_token","microsoft_token","launcher_accounts"];
function inside(k){return k.startsWith("/_modjar")&&(k.length===8||k.charAt(8)==="/")}
function clean(k){if(k==null||typeof k!=="string")k=k==null?null:String(k);
 if(k==null||k.length===0||k.charAt(0)!=="/"||k.indexOf("//")>=0||k.indexOf("/../")>=0||k.endsWith("/..")||k.indexOf("/./")>=0||k.endsWith("/.")||k.indexOf("\\")>=0||BLOCKED.some(function(b){return k.toLowerCase().indexOf(b)>=0})||inside(k))return null;
 return k.length>1&&k.endsWith("/")?k.substring(0,k.length-1):k}
var T=new Map(),calls=0;
var J={x_fsKind:function(p){calls++;var k=clean(p);return k==null?0:(T.get(k)|0)},x_fsRead:function(){return null}};
var OLD=(%s)(J),NEW=(%s)(J);
var paths=["/","/config","/config/a.json","/_modjar","/_modjar/","/_modjar/x","/_modjar/x/","/_modjar/x/a/b.png","/_modjar//a","/_modjarx","/_modjarx/a","/_MODJAR/a","/a/_modjar/x","_modjar/x","","/_modja","/_modjar/x/../y","/_modjar\\x","/config/auth_vault","/_modjar/minecraft/assets/minecraft/sounds.json","/_modjar/\u00e9/\ud83d\ude00.png",null,undefined,42];
for(var i=0;i<300;i++)paths.push("/_modjar/m"+(i%%17)+"/assets/ns/sounds/s"+i+".ogg"),paths.push("/mods/f"+i+".bin");
var bad=0,n=0;
function round(){for(var i=0;i<paths.length;i++){var a=OLD.kind(paths[i]),b=NEW.kind(paths[i]);n++;if(a!==b){bad++;console.log("DIFF",JSON.stringify(paths[i]),a,b)}}}
round();
for(var r=0;r<40;r++){var p=paths[(r*37)%%paths.length];if(typeof p==="string"){T.set(p,1+(r%%2));T.set("/_modjar/x/a/b.png",2);T.set("/_modjar",2);T.set("/config/new"+r,1);if(r%%3===0)T.delete("/config/new"+(r-1));if(r%%5===0){var v=T.get("/config/a.json");T.delete("/config/a.json");T.set("/config/b.json",v|1)}}round()}
var c0=calls;calls=0;for(var i=0;i<paths.length;i++)NEW.kind(paths[i]);var cn=calls;calls=0;for(var i=0;i<paths.length;i++)OLD.kind(paths[i]);var co=calls;
console.log("cases",n,"diffs",bad,"engine calls per pass: old",co,"new",cn);process.exit(bad?1:0)
''' % (mk(r['anchor']), mk(r['replacement']))
p = os.path.join(tempfile.gettempdir(), 's19-test520.js'); open(p, 'w', encoding='utf-8').write(js)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
res = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', p], env=env, capture_output=True, text=True)
print(res.stdout, res.stderr, 'exit', res.returncode); os.remove(p)
