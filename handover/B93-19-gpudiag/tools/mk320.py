"""Recipe 320 (B93-19): read-only GPU diagnostics, a [B93-19] gpu line every 10 s.
Wraps (pass-through, same this/args/return) GPUQueue.writeBuffer/submit, GPUCommandEncoder.beginRenderPass,
GPURenderPassEncoder.end, WebGL2RenderingContext.bufferSubData. A 64-byte upload whose floats form a perspective
matrix (column-major m23 = -1, m33 = 0) is a projection: its aspect = m11/m00 is compared with the canvas aspect."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-19-gpudiag'
ANCHOR = '(function(){try{var g=globalThis;if(g.__b9316||'
CODE = r'''(function(){try{var g=globalThis;if(g.__b9319||!g.document)return;g.__b9319=1;
var now=function(){return g.performance.now()},S=g.__b9319s={};
function reset(){S.wb=0;S.wbBytes=0;S.sub=0;S.gpuMs=0;S.gpuN=0;S.gpuMax=0;S.passes={};S.proj={};S.projN=0;S.projBad=0;S.frames=0;S.pw=0;S.pwMs=0;S.t0=now()}reset();S.first=null;S.backend="?";
function wrap(P,k,f){if(!P||typeof P[k]!=="function"||P[k].__b9319)return;var o=P[k],w=function(){return f(o,this,arguments)};w.__b9319=1;P[k]=w}
function canvasAspect(){var c=g.document.getElementById("game_frame");return c&&c.height?c.width/c.height:0}
function proj(f,off){/* f: Float32Array of 16; perspective: f[11]=-1 (m23), f[15]=0 (m33) */
if(!f||f.length<off+16)return;var m00=f[off],m11=f[off+5],m23=f[off+11],m33=f[off+15];if(!(m23<-0.99&&m23>-1.01&&Math.abs(m33)<1e-6&&m00>0&&m11>0))return;
var a=m11/m00,ca=canvasAspect(),k=(Math.round(a*1000)/1000).toFixed(3);S.proj[k]=(S.proj[k]||0)+1;S.projN++;if(ca&&Math.abs(a-ca)/ca>0.02)S.projBad++;
if(!S.first&&ca){S.first=1;console.info("[B93-19] first projection matrix seen: m11/m00 = "+a.toFixed(3)+" (horizontal FOV ratio), canvas width/height = "+ca.toFixed(3)+(Math.abs(a-ca)/ca>0.02?" -> DIFFERENT: the picture is squished by "+(a/ca).toFixed(3):" -> same: no squish from this matrix"))}}
function f32(d,off,len){try{if(d instanceof ArrayBuffer)return new Float32Array(d,off||0,(len||d.byteLength-(off||0))>>2);if(ArrayBuffer.isView(d)){var b=d.byteOffset+(off||0)*(d.BYTES_PER_ELEMENT||1);return new Float32Array(d.buffer,b,Math.min(16,(d.byteLength-(b-d.byteOffset))>>2))}}catch(e){}return null}
var Q=g.GPUQueue&&g.GPUQueue.prototype;
wrap(Q,"writeBuffer",function(o,t,a){S.backend="WebGPU";S.wb++;var n=a[2]&&a[2].byteLength||0,sz=a[4]!=null?a[4]*((a[2]&&a[2].BYTES_PER_ELEMENT)||1):n-(a[3]||0)*((a[2]&&a[2].BYTES_PER_ELEMENT)||1);S.wbBytes+=sz>0?sz:0;if(sz===64||n===64){var v=f32(a[2],a[3]||0,64);v&&proj(v,0)}return o.apply(t,a)});
wrap(Q,"submit",function(o,t,a){S.backend="WebGPU";S.sub++;var r=o.apply(t,a),t0=now();try{var p=t.onSubmittedWorkDone&&t.onSubmittedWorkDone.__b9319raw?t.onSubmittedWorkDone.__b9319raw.call(t):null;p&&p.then(function(){var d=now()-t0;S.gpuMs+=d;S.gpuN++;d>S.gpuMax&&(S.gpuMax=d)})}catch(e){}return r});
if(Q&&typeof Q.onSubmittedWorkDone==="function"&&!Q.onSubmittedWorkDone.__b9319){var od=Q.onSubmittedWorkDone,wd=function(){var t0=now(),p=od.apply(this,arguments);try{p.then(function(){S.pw++;S.pwMs+=now()-t0})}catch(e){}return p};wd.__b9319=1;wd.__b9319raw=od;Q.onSubmittedWorkDone=wd}
var E=g.GPUCommandEncoder&&g.GPUCommandEncoder.prototype;
wrap(E,"beginRenderPass",function(o,t,a){var p=o.apply(t,a);try{p.__b9319l=String(a[0]&&a[0].label||"unnamed");p.__b9319t=now()}catch(e){}return p});
var R=g.GPURenderPassEncoder&&g.GPURenderPassEncoder.prototype;
wrap(R,"end",function(o,t,a){try{var l=t.__b9319l||"unnamed",e=S.passes[l]||(S.passes[l]={n:0,ms:0});e.n++;e.ms+=t.__b9319t!=null?now()-t.__b9319t:0}catch(x){}return o.apply(t,a)});
var GP=g.WebGL2RenderingContext&&g.WebGL2RenderingContext.prototype;
wrap(GP,"bufferSubData",function(o,t,a){if(S.backend==="?")S.backend="WebGL2";if(S.backend==="WebGL2"){S.wb++;var d=a[2],n=a[4]!=null?a[4]*4:(d&&d.byteLength)||0;S.wbBytes+=n;if(n===64||(d&&d.byteLength===64)){var v=f32(d,a[3]||0,64);v&&proj(v,0)}}return o.apply(t,a)});
(function loop(){S.frames++;g.requestAnimationFrame(loop)})();
var k=0,iv=setInterval(function(){try{var sec=(now()-S.t0)/1e3,pk=Object.keys(S.passes).sort(function(a,b){return S.passes[b].ms-S.passes[a].ms}).slice(0,3).map(function(l){var e=S.passes[l];return l+" "+e.n+"x "+Math.round(e.ms)+" ms"}),
pj=Object.keys(S.proj).sort(function(a,b){return S.proj[b]-S.proj[a]}).slice(0,4).map(function(a){return a+" x"+S.proj[a]});
console.info("[B93-19] gpu "+Math.round(sec)+" s: backend "+S.backend+" | canvas aspect "+canvasAspect().toFixed(3)+" | projection uploads "+S.projN+" (aspects m11/m00: "+(pj.join(", ")||"none")+"; "+S.projBad+" differ from the canvas by >2%) | buffer writes "+S.wb+" ("+Math.round(S.wbBytes/1024)+" KB), submits "+S.sub+(S.gpuN?" , submit->GPU done avg "+Math.round(S.gpuMs/S.gpuN)+" ms max "+Math.round(S.gpuMax)+" ms":"")+" | pacer/other GPU waits "+S.pw+" ("+Math.round(S.pwMs)+" ms) | browser frames "+S.frames+" | top passes by record time: "+(pk.join("; ")||"none")+(g.document.hidden?" (tab hidden)":""));
reset();if(++k>=90)clearInterval(iv)}catch(e){}},1e4)}catch(e){}})();'''
rec = [{"id": "B93-19-gpu-line", "target": "jvm:js_translator.js", "anchor": ANCHOR, "replacement": CODE.replace('\n', '') + ANCHOR, "count": 1}]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\320-B93-19-gpu-line.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('wrote', p, os.path.getsize(p))
open(H + r'\tools\_320.js', 'w', encoding='utf-8').write(CODE.replace('\n', ''))
