(function(){if(window.__rld1Wasm)return;var W=window.__rld1Wasm={patched:0,already:0,seen:0,at:-1};
var S=[35,237,148,10,65,172,2,78,13,1,35,134,147,5,65,2,72,13,1];
function find(u,v){var n=S.length,c=0,p=-1;for(var i=u.indexOf(S[0]);i>=0&&i<=u.length-n;i=u.indexOf(S[0],i+1)){var k=1;while(k<n&&u[i+k]===(k===5?v[0]:k===6?v[1]:S[k]))k++;if(k===n){c++;p=i;if(c>1)return -2}}return c===1?p:-1}
function fix(s){try{var u=s instanceof Uint8Array?s:s instanceof ArrayBuffer?new Uint8Array(s):ArrayBuffer.isView(s)?new Uint8Array(s.buffer,s.byteOffset,s.byteLength):null;
if(!u||u.length<4e7||u[0]!==0||u[1]!==97||u[2]!==115||u[3]!==109)return s;W.seen++;
var at=find(u,[0xac,0x02]);if(at>=0){u[at+5]=0x80;u[at+6]=0;W.patched++;W.at=at;console.info("[RLD1] engine wasm: a failing frame now reloads with WebGL2 only on GPU evidence (device lost, or new WebGPU errors during start-up), not on any exception; patched at byte "+at);return s}
at=find(u,[0x80,0]);if(at>=0){W.already++;W.at=at;console.info("[RLD1] engine wasm: frame-failure check already patched at byte "+at);return s}
console.warn("[RLD1] engine wasm: frame-failure check not found exactly once; left as is (other engine build?)")}catch(e){console.warn("[RLD1] engine wasm patch skipped: "+e)}return s}
var A=WebAssembly,oc=A.compile,oi=A.instantiate,os=A.compileStreaming,ois=A.instantiateStreaming;
A.compile=function(s){var a=Array.prototype.slice.call(arguments);a[0]=fix(s);return oc.apply(this,a)};
A.instantiate=function(s){var a=Array.prototype.slice.call(arguments);if(!(s instanceof A.Module))a[0]=fix(s);return oi.apply(this,a)};
function big(r){var n=0;try{n=+r.headers.get("content-length")||0}catch(e){}return n}
if(os)A.compileStreaming=function(r,o){var a=arguments,t=this;return Promise.resolve(r).then(function(x){if(!x||typeof x.arrayBuffer!=="function"||(big(x)&&big(x)<4e7))return os.apply(t,a);
return x.arrayBuffer().then(function(b){var u=fix(new Uint8Array(b));return a.length>1?oc.call(A,u,o):oc.call(A,u)})})};
if(ois)A.instantiateStreaming=function(r,i,o){var a=arguments,t=this;return Promise.resolve(r).then(function(x){if(!x||typeof x.arrayBuffer!=="function"||(big(x)&&big(x)<4e7))return ois.apply(t,a);
return x.arrayBuffer().then(function(b){var u=fix(new Uint8Array(b));return a.length>2?oi.call(A,u,i,o):oi.call(A,u,i)})})};
window.__rld1FixWasm=fix})();