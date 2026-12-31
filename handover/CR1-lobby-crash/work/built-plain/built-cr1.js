
/* CR1 crash-safe Console log (recipe 370). Runs before Webcraft's auth guard in the vault inline script, so the guard
   binds these console wrappers as "the original console" and calls them with already-scrubbed arguments.
   - Every console line (log/info/warn/error/debug/trace/dir/table) plus uncaught errors and unhandled rejections goes
     to an IndexedDB ring (last 20000 lines), written in batches every ~500 ms and on pagehide/visibilitychange.
   - A session marker in localStorage tells the next start whether this one ended cleanly (pagehide) or died.
   - Every 5 s: JS heap, step/screen, Console volume, GPU resource counters, our diagnostic buffer sizes.
   - WebGL context lost/restored and WebGPU device.lost are logged with their reason.
   - Download: small button on the loading screen, ?crashlog, or __cr1.save() / __cr1.save("prev") in the Console.
   Tokens are redacted again here (bearer, JWT, token:..., key=value secrets, long opaque runs). */
(function(G){"use strict";
try{
if(!G||G.__cr1||!G.console)return;
var CAP=20000,PMAX=4000,LMAX=2000,DB="webcraft-cr1-log",MK="webcraft.cr1.session",con=G.console,P=G.performance,
now=function(){return P&&P.now?P.now():Date.now()},T0=Date.now(),sid=T0.toString(36)+Math.random().toString(36).slice(2,6),
C={sid:sid,seq:0,pend:[],drop:0,timer:0,db:null,dbErr:0,off:!1,store:"a",prev:null,crash:null,step:"page start",screen:"",last:"",
n5:0,b5:0,lv:{},top:Object.create(null),topN:0,ctx:"",gpu:{glTex:0,glTexDel:0,glBuf:0,glBufDel:0,up:0,wTex:0,wTexB:0,wTexDel:0,wBuf:0,wBufB:0,wBufDel:0,wErr:0},
heap0:0,hmax:0,k:0,clean:!1,ui:null};
G.__cr1=C;
/* ---------- redaction ---------- */
var RT=/eyJ|bearer|token|secret|passw|authoriz|code|xbl3|cookie|M\.C\d|[A-Za-z0-9_\-+\/=]{120}/i,
RJ=/eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{6,}/g,
RB=/\b(Bearer\s+)[A-Za-z0-9._~+\/-]{8,}=*/gi,
RS=/\btoken:[A-Za-z0-9._-]{8,}:[0-9a-fA-F-]{32,36}\b/g,
RX=/\bXBL3\.0\s+x=[^;\s]+;[A-Za-z0-9._~+\/=-]{8,}/g,
RK=/\b((?:access|refresh|id|session|auth|xbl|xsts|msa|mc|ms|user|device)?[_-]?token|authorization|password|passwd|secret|client_secret|cookie|set-cookie|device_code|user_code|code)(\\?["']?\s*[:=]\s*\\?["']?)([^"'\\&\s,;}\]]{6,})/gi,
RL=/[A-Za-z0-9_\-+\/=]{120,}/g;
function red(s){if(!RT.test(s))return s;
s=s.replace(RJ,"[REDACTED_JWT]").replace(RB,"$1[REDACTED]").replace(RS,"token:[REDACTED]").replace(RX,"XBL3.0 x=[REDACTED]");
s=s.replace(RK,function(m,k,sep,v){return/^\[REDACTED/.test(v)?m:k+sep+"[REDACTED]"});
return s.replace(RL,"[REDACTED_LONG]")}
C.red=red;
/* ---------- formatting (cheap: strings as they are, objects shallow) ---------- */
function fmt1(a){var t=typeof a;if("string"===t)return a;if(null==a||"number"===t||"boolean"===t||"bigint"===t)return String(a);
if("function"===t)return"[function "+(a.name||"")+"]";
try{if(a instanceof Error||"string"==typeof a.stack&&"string"==typeof a.message)return String(a.stack||a.name+": "+a.message).slice(0,1500)}catch(x){}
try{if(Array.isArray(a))return"Array("+a.length+")";var n=a.constructor&&a.constructor.name||"Object",ks=Object.keys(a),o=[],i,v;
for(i=0;i<ks.length&&o.length<8;i++){v=a[ks[i]];t=typeof v;("string"===t||"number"===t||"boolean"===t||null==v)&&o.push(ks[i]+": "+("string"===t?JSON.stringify(v.slice(0,120)):String(v)))}
return n+" {"+o.join(", ")+(ks.length>o.length?", \u2026":"")+"}"}catch(x){return"[object]"}}
/* ---------- recording ---------- */
var LV={log:"I",info:"I",warn:"W",error:"E",debug:"D",trace:"T",dir:"I",table:"I"};
function rec(lv,s){try{if(C.off)return;if(s.length>LMAX)s=s.slice(0,LMAX)+" \u2026[cut "+(s.length-LMAX)+" chars]";s=red(s);
var t=now();C.n5++;C.b5+=s.length;C.lv[lv]=(C.lv[lv]||0)+1;
if(s.charCodeAt(0)===91&&0===s.indexOf("[26.3-web] frame ")){var m=/screen=(\S+)/.exec(s),o=/overlay=(\S+)/.exec(s);m&&(C.screen=m[1]+(o&&"-"!==o[1]?" overlay "+o[1]:""))}
if("C"!==lv){C.last=s.length>160?s.slice(0,160):s;var key=s.slice(0,48).replace(/\d+/g,"#"),e=C.top[key];
if(e)e[0]++,e[1]+=s.length;else if(C.topN<300)C.top[key]=[1,s.length],C.topN++;else(C.top["(other)"]||(C.top["(other)"]=[0,0]))[0]++}
C.pend.push([++C.seq,(t/1e3).toFixed(3)+" "+lv+" "+s]);
if(C.pend.length>PMAX){var d=C.pend.length-PMAX+500;C.pend.splice(0,d);C.drop+=d}
C.timer||(C.timer=setTimeout(flush,500))}catch(x){}}
C.rec=rec;
["log","info","warn","error","debug","trace","dir","table"].forEach(function(k){var o=con[k];if("function"!=typeof o)return;
var w=function(){try{var n=arguments.length,s="",i;for(i=0;i<n;i++)s+=(i?" ":"")+fmt1(arguments[i]);rec(LV[k]||"I",s)}catch(x){}return o.apply(con,arguments)};
try{con[k]=w}catch(x){}});
function gscrub(s){try{var g=G.__webcraftAuthGuard;if(g&&"function"==typeof g.scrubText)return String(g.scrubText(s))}catch(x){}return s}
G.addEventListener&&G.addEventListener("error",function(e){try{if(!e||!e.message&&!e.error)return;
rec("E","[CR1] uncaught error: "+gscrub(String(e.message||""))+(e.filename?" at "+String(e.filename).slice(-60)+":"+e.lineno+":"+e.colno:"")+(e.error&&e.error.stack?" | "+gscrub(String(e.error.stack)).slice(0,1200):""))}catch(x){}},!0);
G.addEventListener&&G.addEventListener("unhandledrejection",function(e){try{var r=e&&e.reason;
rec("E","[CR1] unhandled rejection: "+gscrub(r&&r.stack?String(r.stack).slice(0,1200):fmt1(r)))}catch(x){}});
/* ---------- IndexedDB ring ---------- */
function idbOpen(cb){try{var I=G.indexedDB;if(!I){C.off=!0;return}var q=I.open(DB,1);
q.onupgradeneeded=function(){var d=q.result;["a","b","meta"].forEach(function(n){d.objectStoreNames.contains(n)||d.createObjectStore(n)})};
q.onsuccess=function(){C.db=q.result;cb()};q.onerror=function(){C.off=!0;C.pend=[]}}catch(x){C.off=!0}}
function flush(){C.timer=0;if(!C.db||!C.pend.length)return;var b=C.pend;C.pend=[];
try{var tx=C.db.transaction([C.store,"meta"],"readwrite"),st=tx.objectStore(C.store),i;
for(i=0;i<b.length;i++)st.put(b[i],b[i][0]%CAP);
tx.objectStore("meta").put({sid:sid,seq:C.seq,drop:C.drop,up:Math.round(now()/100)/10,step:stepOf()},C.store);
tx.onerror=function(){if(++C.dbErr>=3){C.off=!0;C.pend=[];try{con.warn("[CR1] IndexedDB writes failed 3 times; the saved log is off for this session")}catch(x){}}}}
catch(x){if(++C.dbErr>=3)C.off=!0}}
C.flush=flush;
function readStore(name,cb){if(!C.db)return cb([],null);try{var tx=C.db.transaction([name,"meta"],"readonly"),a=tx.objectStore(name).getAll(),m=tx.objectStore("meta").get(name);
tx.oncomplete=function(){var r=a.result||[];r.sort(function(x,y){return x[0]-y[0]});cb(r,m.result||null)};tx.onerror=function(){cb([],null)}}catch(x){cb([],null)}}
C.readStore=readStore;
/* ---------- session marker (localStorage: synchronous, survives a dead tab) ---------- */
var LS=null;try{LS=G.localStorage}catch(x){}
function meta(n){try{var e=G.document.querySelector('meta[name="'+n+'"]');return e&&e.content||""}catch(x){return""}}
var page="";try{page=decodeURIComponent(String(G.location.pathname||"").split(/[\/\\]/).pop())}catch(x){}
function heap(){var m=P&&P.memory;return m&&m.usedJSHeapSize?{u:m.usedJSHeapSize/1048576,t:m.totalJSHeapSize/1048576,l:m.jsHeapSizeLimit/1048576}:null}
function stepOf(){var M=G.MinecraftWeb,mk=M&&M.marks&&M.marks.length?String(M.marks[M.marks.length-1]):"";
return C.screen?"screen "+C.screen:mk?"boot mark "+mk:C.step}
function mark(clean){if(!LS)return;try{var h=heap();LS.setItem(MK,JSON.stringify({sid:sid,store:C.store,page:page,build:meta("webcraft-version"),t0:T0,
up:Math.round(now()/100)/10,at:Date.now(),step:stepOf(),last:C.last,heap:(h?Math.round(h.u)+"/"+Math.round(h.l)+" MB":"n/a")+", WebAssembly "+wasmMB()+" MB",ctx:C.ctx,hidden:!!(G.document&&G.document.hidden),clean:!!clean}))}catch(x){}}
var prev=null;try{prev=LS&&JSON.parse(LS.getItem(MK)||"null")}catch(x){}
C.prev=prev;C.store=prev&&"a"===prev.store?"b":"a";
if(prev&&prev.sid&&!prev.clean)C.crash=prev;
mark(!1);
G.addEventListener&&G.addEventListener("pagehide",function(e){C.clean=!0;rec("C","[CR1] pagehide"+(e&&e.persisted?" (to back/forward cache)":"")+": clean exit at "+(now()/1e3).toFixed(1)+" s");flush();mark(!0)},!0);
G.addEventListener&&G.addEventListener("pageshow",function(e){e&&e.persisted&&(C.clean=!1,mark(!1))},!0);
G.document&&G.document.addEventListener&&G.document.addEventListener("visibilitychange",function(){rec("C","[CR1] tab "+(G.document.hidden?"hidden":"visible")+" at "+(now()/1e3).toFixed(1)+" s");flush();mark(C.clean)},!0);
G.document&&G.document.addEventListener&&G.document.addEventListener("freeze",function(){rec("C","[CR1] page frozen by the browser");flush();mark(C.clean)},!0);
/* ---------- graphics: context loss, device loss, resource counters ---------- */
function lost(what){C.ctx=what+" at "+(now()/1e3).toFixed(1)+" s";var h=heap();
try{con.error("[CR1] "+what+" at "+(now()/1e3).toFixed(1)+" s; JS heap "+(h?Math.round(h.u)+"/"+Math.round(h.l)+" MB":"n/a")+"; step: "+stepOf())}catch(x){}flush();mark(C.clean)}
G.addEventListener&&G.addEventListener("webglcontextlost",function(e){lost("WebGL context lost"+(e&&e.statusMessage?" ("+e.statusMessage+")":""))},!0);
G.addEventListener&&G.addEventListener("webglcontextrestored",function(){lost("WebGL context restored")},!0);
G.addEventListener&&G.addEventListener("webglcontextcreationerror",function(e){lost("WebGL context creation error"+(e&&e.statusMessage?" ("+e.statusMessage+")":""))},!0);
function wrap(Pr,k,pre,post){try{var o=Pr&&Pr[k];if("function"!=typeof o||o.__cr1)return;var w=function(){try{pre&&pre(this,arguments)}catch(x){}var r=o.apply(this,arguments);if(post)try{post(this,arguments,r)}catch(x){}return r};w.__cr1=1;Pr[k]=w}catch(x){}}
var g=C.gpu,GL=G.WebGL2RenderingContext&&G.WebGL2RenderingContext.prototype;
if(GL){wrap(GL,"createTexture",function(){g.glTex++});wrap(GL,"deleteTexture",function(c,a){a[0]&&g.glTexDel++});
wrap(GL,"createBuffer",function(){g.glBuf++});wrap(GL,"deleteBuffer",function(c,a){a[0]&&g.glBufDel++});
/* texImage2D(t,l,if,w,h,border,f,ty,src..) / (t,l,if,f,ty,source); texSubImage2D(t,l,x,y,w,h,f,ty,src..) / (t,l,x,y,f,ty,source) */
var up=function(sub,a){var n=a.length,w=0,h=0,s;if(n>=9)w=sub?a[4]:a[3],h=sub?a[5]:a[4];else{s=a[n-1];w=s&&(s.width||s.videoWidth||s.displayWidth)||0;h=s&&(s.height||s.videoHeight||s.displayHeight)||0}g.up+=4*(+w||0)*(+h||0)};
wrap(GL,"texImage2D",function(c,a){up(!1,a)});wrap(GL,"texSubImage2D",function(c,a){up(!0,a)});
wrap(GL,"texStorage2D",function(c,a){g.up+=4*(a[3]||0)*(a[4]||0)})}
function tsz(d){var s=d&&d.size;if(!s)return 0;var w=s.width!=null?s.width:s[0]||1,h=s.height!=null?s.height:s[1]||1,z=s.depthOrArrayLayers!=null?s.depthOrArrayLayers:s[2]||1;return 4*w*h*z*((d.mipLevelCount||1)>1?1.34:1)}
var GD=G.GPUDevice&&G.GPUDevice.prototype;
if(GD){wrap(GD,"createTexture",null,function(c,a,r){var b=tsz(a[0]);g.wTex++;g.wTexB+=b;try{r.__cr1b=b}catch(x){}});
wrap(GD,"createBuffer",null,function(c,a,r){var b=a[0]&&a[0].size||0;g.wBuf++;g.wBufB+=b;try{r.__cr1b=b}catch(x){}})}
G.GPUTexture&&wrap(G.GPUTexture.prototype,"destroy",function(t){t.__cr1b!=null&&!t.__cr1d&&(t.__cr1d=1,g.wTexDel++,g.wTexB-=t.__cr1b)});
G.GPUBuffer&&wrap(G.GPUBuffer.prototype,"destroy",function(t){t.__cr1b!=null&&!t.__cr1d&&(t.__cr1d=1,g.wBufDel++,g.wBufB-=t.__cr1b)});
G.GPUQueue&&wrap(G.GPUQueue.prototype,"writeTexture",function(c,a){g.up+=a[1]&&a[1].byteLength||0});
G.GPUAdapter&&wrap(G.GPUAdapter.prototype,"requestDevice",null,function(c,a,p){p&&p.then&&p.then(function(d){try{
d.lost&&d.lost.then(function(i){lost("WebGPU device lost (reason "+(i&&i.reason||"?")+(i&&i.message?": "+String(i.message).slice(0,300):"")+")")});
d.addEventListener&&d.addEventListener("uncapturederror",function(e){++g.wErr<=10&&rec("E","[CR1] WebGPU uncaptured error #"+g.wErr+": "+String(e&&e.error&&e.error.message||"?").slice(0,400))})}catch(x){}},function(){})});
/* WebAssembly memories (outside the JS heap number): remember them, sample their size. Same objects and promises returned. */
var WA=G.WebAssembly,WM=[],OM=WA&&WA.Memory;
function addMem(m){try{m&&WM.indexOf(m)<0&&WM.length<16&&WM.push(m)}catch(x){}}
function scanEx(ex){try{for(var k in ex){var v=ex[k];OM&&v instanceof OM&&addMem(v)}}catch(x){}}
if(WA&&"function"==typeof Proxy&&"undefined"!=typeof Reflect){
try{OM&&(WA.Memory=new Proxy(OM,{construct:function(t,a,n){var m=Reflect.construct(t,a,n);addMem(m);return m}}))}catch(x){}
try{var OI=WA.Instance;OI&&(WA.Instance=new Proxy(OI,{construct:function(t,a,n){var i=Reflect.construct(t,a,n);scanEx(i.exports);return i}}))}catch(x){}
["instantiate","instantiateStreaming"].forEach(function(k){var o=WA[k];if("function"!=typeof o)return;try{WA[k]=function(){var p=o.apply(WA,arguments);try{p.then(function(r){scanEx((r&&r.instance||r).exports)},function(){})}catch(x){}return p}}catch(x){}})}
function wasmMB(){var s=0;for(var i=0;i<WM.length;i++)try{s+=WM[i].buffer.byteLength}catch(x){}return Math.round(s/1048576)}
C.wasm=WM;
/* ---------- 5 s sampler ---------- */
function mb(b){return Math.round(b/1048576)}
function sample(){try{C.k++;var t=now()/1e3,h=heap(),dl=G.__webcraftDebugLog;
h&&(C.heap0||(C.heap0=h.u),h.u>C.hmax&&(C.hmax=h.u));
var line="[CR1] "+t.toFixed(0)+" s: JS heap "+(h?mb(h.u*1048576)+" MB used / "+mb(h.t*1048576)+" total / "+mb(h.l*1048576)+" limit ("+Math.round(100*h.u/h.l)+"%), peak "+Math.round(C.hmax):"n/a")+
" | WebAssembly memory "+wasmMB()+" MB ("+WM.length+")"+
" | step: "+stepOf()+" | Console last 5 s: "+C.n5+" lines, "+Math.round(C.b5/1024)+" KB"+(C.drop?" ("+C.drop+" dropped before saving)":"")+
" | GL textures +"+g.glTex+"/-"+g.glTexDel+", buffers +"+g.glBuf+"/-"+g.glBufDel+"; WebGPU textures +"+g.wTex+"/-"+g.wTexDel+" ("+mb(g.wTexB)+" MB live), buffers +"+g.wBuf+"/-"+g.wBufDel+" ("+mb(g.wBufB)+" MB live); texture uploads total "+mb(g.up)+" MB"+
(dl&&dl.lines?" | mod debug.log buffer: "+(dl.formatted||0)+" formatted ("+(dl.dropped||0)+" rotated out), "+((dl.deferred||0)-(dl.formatted||0))+" waiting":"")+
(G.__S14&&G.__S14.lines?" | S14 lines "+G.__S14.lines.length:"")+
(G.document&&G.document.hidden?" (tab hidden)":"");
C.n5=0;C.b5=0;
var loud=C.k%6===0||h&&h.u>.8*h.l;
if(loud){var top=Object.keys(C.top).map(function(k){return[k,C.top[k]]}).sort(function(a,b){return b[1][1]-a[1][1]}).slice(0,3).map(function(e){return JSON.stringify(e[0])+" x"+e[1][0]+" "+Math.round(e[1][1]/1024)+" KB"});
C.top=Object.create(null);C.topN=0;try{con.info(line+" | top Console lines last 30 s: "+(top.join("; ")||"none"))}catch(x){}}
else rec("C",line);mark(C.clean)}catch(x){}}
setInterval(sample,5e3);
/* ---------- download ---------- */
function save(which){var nm=which==="prev"?(C.store==="a"?"b":"a"):C.store,info=which==="prev"?C.prev:null;flush();
setTimeout(function(){readStore(nm,function(r,m){try{var d=new Date(),p=function(n){return(n<10?"0":"")+n},
stem=String(info&&info.page||page||"webcraft").replace(/\.html?$/i,"").replace(/[^\w.-]+/g,"_"),
head=["# Webcraft saved Console log (CR1): "+(which==="prev"?"previous session":"this session")+", "+r.length+" line(s), newest "+CAP+" kept",
"# page "+(info&&info.page||page)+", build "+(info&&info.build||meta("webcraft-version"))+", saved "+d.toString(),
info?"# previous session: started "+new Date(info.t0).toString()+", last sign of life at "+info.up+" s, clean exit: "+(info.clean?"yes":"NO")+", last step: "+info.step+", JS heap "+info.heap+(info.ctx?", "+info.ctx:""):"# this session: "+(now()/1e3).toFixed(1)+" s since page open",
m&&m.drop?"# "+m.drop+" line(s) were dropped before they could be saved (writes fell behind)":"# columns: seconds since page open, level (I info, W warn, E error, D debug, T trace, C CR1 sample), text",""],
txt=head.join("\n")+r.map(function(x){return x[1]}).join("\n")+"\n",
f="webcraft-console-"+stem+"-"+d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+"-"+p(d.getHours())+p(d.getMinutes())+(which==="prev"?"-previous":"-now")+".log",
u=URL.createObjectURL(new Blob([txt],{type:"text/plain"})),a=G.document.createElement("a");a.href=u;a.download=f;a.style.display="none";
(G.document.body||G.document.documentElement).appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(u);a.remove&&a.remove()},5e3);
con.info("[CR1] saved "+r.length+" line(s) as "+f+" (your Downloads folder)")}catch(x){try{con.warn("[CR1] could not save the log: "+x)}catch(y){}}})},60)}
C.save=save;
/* ---------- small button on the loading screen (and with ?crashlog) ---------- */
var want=!1;try{want=/[?&]crashlog(=|&|$)/.test(String(G.location.search||""))}catch(x){}
function btn(t,bg,f){var b=G.document.createElement("button");b.textContent=t;b.style.cssText="all:initial;cursor:pointer;font:12px/1.3 system-ui,sans-serif;color:#fff;background:"+bg+";padding:4px 9px;border-radius:5px;margin:0 6px 0 0;pointer-events:auto";b.onclick=f;return b}
function ui(){try{var D=G.document;if(!D.body)return void setTimeout(ui,200);var w=D.createElement("div");
w.style.cssText="position:fixed;left:8px;bottom:8px;z-index:2147483646;pointer-events:none;display:flex;flex-wrap:wrap;gap:4px";
C.crash&&w.appendChild(btn("Last session ended without a clean exit at "+C.crash.up+" s \u00b7 Save its log","#b3261e",function(){save("prev")}));
!C.crash&&want&&C.prev&&w.appendChild(btn("Save the previous session's log","#5b5b5b",function(){save("prev")}));
w.appendChild(btn("Save log","rgba(0,0,0,.6)",function(){save("now")}));
D.body.appendChild(w);C.ui=w;
var t0=0,iv=setInterval(function(){var M=G.MinecraftWeb;if(want)return clearInterval(iv);if(M&&M.titleSeen){t0||(t0=Date.now());if(Date.now()-t0>(C.crash?6e4:1e4)){w.style.display="none";clearInterval(iv)}}},1e3)}catch(x){}}
G.document&&(G.document.readyState==="loading"?G.document.addEventListener("DOMContentLoaded",ui):ui());
/* ---------- start ---------- */
idbOpen(function(){try{var tx=C.db.transaction([C.store],"readwrite");tx.objectStore(C.store).clear();
tx.oncomplete=function(){C.timer||(C.timer=setTimeout(flush,0))}}catch(x){}
want&&C.prev&&setTimeout(function(){save("prev")},300)});
con.info("[CR1] crash-safe Console log on: the newest "+CAP+" lines are kept in this browser (IndexedDB "+DB+"), saved every 0.5 s. Save it with the Save log button on the loading screen, by opening the page with ?crashlog, or with __cr1.save() / __cr1.save(\"prev\") here.");
C.crash&&con.warn("[CR1] previous session ended without a clean exit at "+C.crash.up+" s (last step "+C.crash.step+"; page "+C.crash.page+", JS heap "+C.crash.heap+(C.crash.ctx?", "+C.crash.ctx:"")+(C.crash.hidden?", tab was hidden":"")+"; last line: "+JSON.stringify(String(C.crash.last||"").slice(0,160))+"). Its log is kept: press the red button at the bottom left, or open the page with ?crashlog.");
}catch(e){try{G.console&&G.console.warn("[CR1] crash-safe log failed to start: "+e)}catch(x){}}
})("undefined"!=typeof globalThis?globalThis:window);
