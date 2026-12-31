
var T=new Map(),block=new Uint8Array(65536),reads=0,copied=0;
var j={x_fsRead:function(p){reads++;var v=T.get(p);return v===undefined?null:{arr:v.slice()}},x_arrayLength:function(a){return a.arr.length},
 x_fsWrite:function(){return 1}};
function be(a,off,n){copied+=n;for(var i=0;i<n;i++)block[i]=a.arr[off+i]}
function h(){return{B:new Int8Array(block.buffer)}}
function Sa(x){return x}
function mk(FS,SG,CH,hasG){
 var g=hasG?(({read(e){e=j.x_fsRead(e);return null===e?null:(t=>{var a=j.x_arrayLength(t),n=new Uint8Array(a);for(let e=0;e<a;e+=65536){var r=a-e<65536?a-e:65536;be(t,e,r),n.set(h().B.subarray(0,r),e)}return n})(e)}})):null; if(hasG&&FS===2)g=(({read(e){e=j.x_fsRead(e);return null===e?null:(t=>{var a=j.x_arrayLength(t),n=new Uint8Array(a);for(let e=0;e<a;e+=65536){var r=a-e<65536?a-e:65536;be(t,e,r),n.set(h().B.subarray(0,r),e)}return n})(e)},readRange(e,t,r){e=j.x_fsRead(e);if(null===e)return null;var a=j.x_arrayLength(e),n=t<a?Math.min(r,a-t-1):0,o=new Uint8Array(n);for(let i=0;i<n;i+=65536){var s=n-i<65536?n-i:65536;be(e,t+i,s),o.set(h().B.subarray(0,s),i)}return{n:a,b:o}},length(e){e=j.x_fsRead(e);return null===e?0:j.x_arrayLength(e)}}));
 var Dr=function(e){return e},M=function(e){return e.indexOf("auth_vault")>=0},O=function(e){var v=T.get(e);return v===undefined?null:"b64:"+Buffer.from(v).toString("base64")},I=function(s){return new Uint8Array(Buffer.from(s,"base64"))},k=function(s){return new Uint8Array(Buffer.from(s))};
 var sg=SG===2?(({readRange(e,t,r){var n=Dr(e);if(g&&g.readRange)return M(n)?null:g.readRange(n,t,r);var a=this.readBytes(e);return a?{n:a.length,b:t<a.length?a.subarray(t,t+Math.min(r,a.length-t)):new Uint8Array(0)}:null},fileLength(e){var n=Dr(e);if(g&&g.length)return M(n)?0:g.length(n);var a=this.readBytes(e);return a?a.length:0},readBytes(e){var e=Dr(e);return g?M(e)?null:g.read(e):null===(e=O(e))?null:0===e.indexOf("b64:")?I(e.slice(4)):0===e.indexOf("utf8:")?k(e.slice(5)):k(e)}})):(({readBytes(e){var e=Dr(e);return g?M(e)?null:g.read(e):null===(e=O(e))?null:0===e.indexOf("b64:")?I(e.slice(4)):0===e.indexOf("utf8:")?k(e.slice(5)):k(e)}}));
 var E=null,ag=function(_,v){return v},De=function(e,t){e=Math.floor(Number(e));if(e<0)throw new Error("neg");return e};
 var C={invokeVirtual:function(b){return b.rem},_buffers:{fill:function(b,src){b.got=Array.from(src)}},makeException:function(c,m){return new Error(c+":"+m)}};
 function B(e){if(e._closed)throw new Error("closed")}
 function Ne(e){return void 0!==e._ro?e._ro:sg.readBytes(e._path)||new Uint8Array(0)}
 var Rg="java/nio/",Ym="java/lang/";
 var ch=CH===2?(({size(){return B(this),ag(E,void 0!==this._ro?this._ro.length:sg.fileLength(this._path))},read(e,t){if(B(this),!1===this._read)throw C.makeException(Rg+"channels/NonReadableChannelException",null);var r,n=2<=arguments.length&&null!=t,t=n?De(t,"position"):0|this._pos,i=C.invokeVirtual(e,"remaining","()I",[]);return 0===i?0:void 0!==this._ro?t>=(r=this._ro).length?-1:(i=Math.min(i,r.length-t),C._buffers.fill(e,r.subarray(t,t+i)),n||(this._pos=t+i),0|i):null===(r=sg.readRange(this._path,t,i))||t>=r.n?-1:(i=r.b.length,C._buffers.fill(e,r.b),n||(this._pos=t+i),0|i)}})):(({size(){return B(this),ag(E,Ne(this).length)},read(e,t){if(B(this),!1===this._read)throw C.makeException(Rg+"channels/NonReadableChannelException",null);var r,n=2<=arguments.length&&null!=t,t=n?De(t,"position"):0|this._pos,i=C.invokeVirtual(e,"remaining","()I",[]);return 0===i?0:t>=(r=Ne(this)).length?-1:(i=Math.min(i,r.length-t),C._buffers.fill(e,r.subarray(t,t+i)),n||(this._pos=t+i),0|i)}}));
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
for(var r=0;r<12;r++){var op=r%6;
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
