"""S25: offline check of recipe 560 in KiroCrew's Node (ELECTRON_RUN_AS_NODE).
The OLD code (fsOps.read, sg.readBytes, FileChannel.size/read, cut from the base dump of b93-29+550) and the NEW code
(the same text with recipe 560's replacements) run side by side against one mock engine: x_fsRead returns a fresh copy
of the file table entry (like FileExports.x_fsRead), x_arrayLength its length, x_save copies a range into the block.
Between rounds the table is changed the way any writer would change it (engine writes, appends, same-size rewrites,
truncates, renames, deletes, zero-length files, files above 1 MB). Every channel call (positional and channel-position
read with many remaining() sizes, size(), read-only channels, missing files, the no-engine fallback) is asked of both,
and the return value, the bytes put into the buffer and the channel position are compared. usage: test560.py"""
import json, os, subprocess, tempfile
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S25-b93-filechannel-read'
R = json.load(open(os.path.join(D, 'recipes', '560-S25-filechannel-range.json'), encoding='utf-8'))
tr = open(os.path.join(D, 'scratch', 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8').read()
br = open(os.path.join(D, 'scratch', 'src', 'base', 'jvm_js_bridge.js'), encoding='utf-8').read()
A1 = R[0]['anchor']; i = tr.find('read(e){e=j.x_fsRead(e);'); j = tr.find(A1); READ = tr[i:j]
assert tr.count(READ) == 1 and 0 < j - i < 400
NEWPART = R[0]['replacement'][:len(R[0]['replacement']) - len(A1) + 1]
FS_OLD = '({' + READ + '}})'; FS_NEW = '({' + READ + NEWPART + '})'
A2 = R[1]['anchor']; k = br.find(A2); e = br.find('},writeString', k)
assert e < 0 or True
# old readBytes method text: from A2 up to ',writeBytes('
rb_end = br.find(',writeBytes(', k); RB = br[k:rb_end]; assert 0 < len(RB) < 300, len(RB)
SG_OLD = '({' + RB + '})'; SG_NEW = '({' + R[1]['replacement'][:-len(A2)] + RB + '})'
A3, A4 = R[2]['anchor'], R[3]['anchor']
p4 = br.find(A4); p0 = br.rfind('read(e,t){if(B(this)', 0, p4); PRE = br[p0:p4]; assert 0 < len(PRE) < 400, len(PRE)
CH_OLD = '({' + A3 + ',' + PRE + A4 + '})'; CH_NEW = '({' + R[2]['replacement'] + ',' + PRE + R[3]['replacement'] + '})'
js = r'''
var T=new Map(),block=new Uint8Array(65536),reads=0,copied=0;
var j={x_fsRead:function(p){reads++;var v=T.get(p);return v===undefined?null:{arr:v.slice()}},x_arrayLength:function(a){return a.arr.length},
 x_fsWrite:function(){return 1}};
function be(a,off,n){copied+=n;for(var i=0;i<n;i++)block[i]=a.arr[off+i]}
function h(){return{B:new Int8Array(block.buffer)}}
function Sa(x){return x}
function mk(FS,SG,CH,hasG){
 var g=hasG?(%FSO%):null; if(hasG&&FS===2)g=(%FSN%);
 var Dr=function(e){return e},M=function(e){return e.indexOf("auth_vault")>=0},O=function(e){var v=T.get(e);return v===undefined?null:"b64:"+Buffer.from(v).toString("base64")},I=function(s){return new Uint8Array(Buffer.from(s,"base64"))},k=function(s){return new Uint8Array(Buffer.from(s))};
 var sg=SG===2?(%SGN%):(%SGO%);
 var E=null,ag=function(_,v){return v},De=function(e,t){e=Math.floor(Number(e));if(e<0)throw new Error("neg");return e};
 var C={invokeVirtual:function(b){return b.rem},_buffers:{fill:function(b,src){b.got=Array.from(src)}},makeException:function(c,m){return new Error(c+":"+m)}};
 function B(e){if(e._closed)throw new Error("closed")}
 function Ne(e){return void 0!==e._ro?e._ro:sg.readBytes(e._path)||new Uint8Array(0)}
 var Rg="java/nio/",Ym="java/lang/";
 var ch=CH===2?(%CHN%):(%CHO%);
 return ch}
var OLD=mk(1,1,1,true),NEW=mk(2,2,2,true),OLDF=mk(1,1,1,false),NEWF=mk(2,2,2,false);
function rnd(n){return Math.floor(Math.random()*n)}
function bytes(n,s){var a=new Uint8Array(n);for(var i=0;i<n;i++)a[i]=(i*131+s*7+(i>>8))&255;return a}
var paths=["/config/a.toml","/smartsearch-db/_0.cfs","/smartsearch-db/segments_2","/x/empty","/x/missing","/config/auth_vault.bin","/big/b.bin"];
var cases=0,bad=0,ret=["0","-1"];
function ask(A,Bc,p,ro){
 var sizes=[0,1,2,15,16,1023,1024,4096,8192,65535,65536,65537,200000,3000000];
 var poss=[0,1,15,16,1024,4095,4096,65535,65536,65537,99999,1048575,1048576,2999999,1e7,2147483647,2147483648];
 var L=T.has(p)?T.get(p).length:0;poss.push(L,L-1,L+1,rnd(L+1));
 var cha={_path:p,_pos:0,_append:!1,_closed:!1,_read:!0,_write:!1,_del:!1,_ro:ro},chb=Object.assign({},cha);
 var sa,sb;try{sa=A.size.call(cha)}catch(x){sa="E"+x.message}try{sb=Bc.size.call(chb)}catch(x){sb="E"+x.message}cases++;if(sa!==sb){bad++;if(bad<20)console.log("DIFF size",p,sa,sb)}
 for(var q=0;q<poss.length;q++)for(var z=0;z<sizes.length;z+=1+rnd(2)){
  var t=poss[q];if(t<0)continue;var ba={rem:sizes[z]},bb={rem:sizes[z]},ra,rb;
  try{ra=A.read.call(cha,ba,t)}catch(x){ra="E"+x.message}try{rb=Bc.read.call(chb,bb,t)}catch(x){rb="E"+x.message}cases++;
  if(ra!==rb||JSON.stringify(ba.got)!==JSON.stringify(bb.got)||cha._pos!==chb._pos){bad++;if(bad<20)console.log("DIFF read",p,t,sizes[z],ra,rb)}
  // channel-position read (no position arg)
  cha._pos=chb._pos=Math.min(t,2147483647)|0;var ca={rem:sizes[z]},cb={rem:sizes[z]},xa,xb;
  try{xa=A.read.call(cha,ca)}catch(x){xa="E"+x.message}try{xb=Bc.read.call(chb,cb)}catch(x){xb="E"+x.message}cases++;
  if(xa!==xb||JSON.stringify(ca.got)!==JSON.stringify(cb.got)||cha._pos!==chb._pos){bad++;if(bad<20)console.log("DIFF read-pos",p,t,sizes[z],xa,xb)}}
 // closed channel and non-readable channel throw the same
 var c1=Object.assign({},cha,{_closed:!0}),c2=Object.assign({},cha,{_closed:!0}),e1,e2;try{A.read.call(c1,{rem:4},0)}catch(x){e1=x.message}try{Bc.read.call(c2,{rem:4},0)}catch(x){e2=x.message}cases++;if(e1!==e2){bad++;console.log("DIFF closed",e1,e2)}
}
var rounds=0;
function round(){rounds++;for(var i=0;i<paths.length;i++){ask(OLD,NEW,paths[i],undefined);ask(OLDF,NEWF,paths[i],undefined)}ask(OLD,NEW,"/_modjar/m/x.class",bytes(5000,9))}
T.set("/config/a.toml",bytes(300,1));T.set("/smartsearch-db/_0.cfs",bytes(140000,2));T.set("/smartsearch-db/segments_2",bytes(155,3));T.set("/x/empty",new Uint8Array(0));T.set("/config/auth_vault.bin",bytes(10,4));T.set("/big/b.bin",bytes(1100000,5));
round();
for(var r=0;r<12;r++){var op=r%%6;
 if(op===0)T.set("/smartsearch-db/_0.cfs",bytes(140000,100+r));             // same-size rewrite (engine or any writer)
 if(op===1){var v=T.get("/config/a.toml");var n=new Uint8Array(v.length+777);n.set(v);n.set(bytes(777,r),v.length);T.set("/config/a.toml",n)} // append
 if(op===2)T.set("/smartsearch-db/_0.cfs",T.get("/smartsearch-db/_0.cfs").slice(0,65536+r)); // truncate
 if(op===3){T.set("/x/missing",T.get("/smartsearch-db/segments_2"));T.delete("/smartsearch-db/segments_2")} // rename
 if(op===4){T.delete("/x/missing");T.set("/smartsearch-db/segments_2",bytes(156,r))} // delete + new file
 if(op===5)T.set("/x/empty",new Uint8Array(0));
 round()}
// engine copy cost per call, for one 140000-byte file, a 4096-byte read at 0: old vs new
T.set("/smartsearch-db/_0.cfs",bytes(140000,1));
var c0={_path:"/smartsearch-db/_0.cfs",_pos:0,_closed:!1,_read:!0,_ro:void 0};
copied=0;OLD.read.call(Object.assign({},c0),{rem:4096},0);var co=copied;copied=0;NEW.read.call(Object.assign({},c0),{rem:4096},0);var cn=copied;
copied=0;OLD.size.call(Object.assign({},c0));var so=copied;copied=0;NEW.size.call(Object.assign({},c0));var sn=copied;
console.log("rounds",rounds,"cases",cases,"diffs",bad,"| bytes copied out of the engine array for read(4096 @0) of 140000 B: old",co,"new",cn,"; size(): old",so,"new",sn);
process.exit(bad?1:0)
'''
js = js.replace('%FSO%', FS_OLD).replace('%FSN%', FS_NEW).replace('%SGO%', SG_OLD).replace('%SGN%', SG_NEW) \
       .replace('%CHO%', CH_OLD).replace('%CHN%', CH_NEW).replace('%%', '%')
p = os.path.join(D, 'scratch', 'test560.js'); open(p, 'w', encoding='utf-8').write(js)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
res = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', p], env=env, capture_output=True, text=True)
print(res.stdout[-3000:], res.stderr[-3000:], 'exit', res.returncode)
