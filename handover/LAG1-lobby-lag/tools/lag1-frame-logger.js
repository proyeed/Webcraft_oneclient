(()=>{"use strict";
/* LAG1 frame-time logger (recipe 280). Measures only: every wrapped call passes its arguments and return value through.
   One Console line every 10 s:
   - browser frames: our own requestAnimationFrame ticks (what the page could show),
   - canvas updates: browser frames in which the game drew to the visible canvas (WebGL2 default framebuffer
     or WebGPU getCurrentTexture), i.e. frames actually presented with new content,
   - GPU tasks: tasks that sent GPU work (one per game frame in practice), so game frames vs presented frames,
   - long frames (rAF gaps > 50 ms, and Long Animation Frames with the script that ran longest),
   - input delay: input event -> next GPU task (game saw it) and -> next canvas update (screen showed it),
   - canvas backing size vs on-screen size (a squished picture shows up as a mismatch). */
try{
if(typeof window==="undefined"||window.__lag1)return;try{if(/[?&]nolag1(=1)?(&|$)/.test(String(window.location&&window.location.search||"")))return}catch(x){}
var P=window.performance,now=function(){return P.now()},W=window,L={};W.__lag1=L;
var s={t0:now(),raf:0,lastRaf:0,rafGapMax:0,rafOver50:0,canvas:0,lastCanvas:0,canvasGapMax:0,touched:!1,touchT:0,
gpuTasks:0,inTask:!1,inGame:-1,inCanvas:-1,gSum:0,gMax:0,gN:0,cSum:0,cMax:0,cN:0,
loafN:0,loafMax:0,loafBlock:0,loafSrc:"",ltN:0,ltMax:0,gfx:"?"},T={};
function task(){if(s.inTask)return;s.inTask=!0;s.gpuTasks++;var t=now();
if(s.inGame>=0){var d=t-s.inGame;s.gSum+=d;s.gN++;d>s.gMax&&(s.gMax=d);s.inGame=-1}
Promise.resolve().then(function(){s.inTask=!1})}
function touch(){if(!s.touched){s.touched=!0;s.touchT=now()}}
function wrap(proto,name,pre){try{var o=proto&&proto[name];if("function"!=typeof o||o.__lag1)return;
var f=function(){try{pre(this,arguments)}catch(x){}return o.apply(this,arguments)};f.__lag1=!0;f.__lag1raw=o;proto[name]=f}catch(x){}}
/* WebGL2: remember the bound draw framebuffer per context; a draw/clear/blit with none bound reaches the canvas. */
if("undefined"!=typeof WebGL2RenderingContext){var G=WebGL2RenderingContext.prototype;
wrap(G,"bindFramebuffer",function(g,a){var t=a[0];(36160===t||36009===t)&&(g.__lag1fb=a[1]||null);s.gfx="webgl2"});
var vis=function(g){return!g.__lag1fb&&g.canvas&&g.canvas.isConnected};
["drawArrays","drawElements","drawArraysInstanced","drawElementsInstanced","drawRangeElements","clear","blitFramebuffer"].forEach(function(n){
wrap(G,n,function(g){task();vis(g)&&touch()})})}
/* WebGPU: getCurrentTexture is called once per presented canvas frame; submit marks a GPU task. */
if("undefined"!=typeof GPUCanvasContext)wrap(GPUCanvasContext.prototype,"getCurrentTexture",function(){task();touch();s.gfx="webgpu"});
if("undefined"!=typeof GPUQueue)wrap(GPUQueue.prototype,"submit",function(){task()});
/* Input: the oldest input not yet answered. event.timeStamp shares performance.now()'s clock. */
["pointerdown","pointermove","mousedown","keydown","wheel"].forEach(function(n){try{W.addEventListener(n,function(e){
var t=e&&e.timeStamp>0?e.timeStamp:now();s.inGame<0&&(s.inGame=t);s.inCanvas<0&&(s.inCanvas=t)},{capture:!0,passive:!0})}catch(x){}});
function tick(){var t=now();s.raf++;
if(s.lastRaf){var g=t-s.lastRaf;g>s.rafGapMax&&(s.rafGapMax=g);g>50&&s.rafOver50++}s.lastRaf=t;
if(s.touched){s.touched=!1;s.canvas++;if(s.lastCanvas){var c=t-s.lastCanvas;c>s.canvasGapMax&&(s.canvasGapMax=c)}s.lastCanvas=t;
if(s.inCanvas>=0&&s.touchT>=s.inCanvas){var d=s.touchT-s.inCanvas;s.cSum+=d;s.cN++;d>s.cMax&&(s.cMax=d);s.inCanvas=-1}}
T.raf.call(W,tick)}
/* The browser's own requestAnimationFrame, taken before Webcraft's start-up wrapper (which races it with a 20 ms timer). */
T.raf=W.requestAnimationFrame;T.raf.call(W,tick);
try{document.addEventListener("visibilitychange",function(){s.lastRaf=0;s.lastCanvas=0;s.inGame=-1;s.inCanvas=-1})}catch(x){}
try{var PO=W.PerformanceObserver,ty=PO&&PO.supportedEntryTypes||[];
if(ty.indexOf("long-animation-frame")>=0)new PO(function(l){l.getEntries().forEach(function(e){s.loafN++;
if(e.duration>s.loafMax){s.loafMax=e.duration;s.loafBlock=e.blockingDuration||0;var b=null;(e.scripts||[]).forEach(function(x){(!b||x.duration>b.duration)&&(b=x)});
s.loafSrc=b?Math.round(b.duration)+" ms "+String(b.invoker||b.name||"?").slice(0,60)+(b.sourceFunctionName?" "+String(b.sourceFunctionName).slice(0,40):""):"no script"}})}).observe({type:"long-animation-frame"});
else if(ty.indexOf("longtask")>=0)new PO(function(l){l.getEntries().forEach(function(e){s.ltN++;e.duration>s.ltMax&&(s.ltMax=e.duration)})}).observe({type:"longtask"})}catch(x){}
function r1(v){return Math.round(10*v)/10}
function line(){var t=now(),sec=(t-s.t0)/1e3||1,cv=document.getElementById("game_frame")||document.querySelector("canvas"),
size=cv?cv.width+"x"+cv.height+" css "+Math.round(cv.clientWidth)+"x"+Math.round(cv.clientHeight)+" dpr "+(W.devicePixelRatio||1).toFixed(2):"no canvas";
var m="[LAG1] "+r1(sec)+"s"+(document.hidden?" (tab hidden)":"")+": browser frames "+s.raf+" ("+r1(s.raf/sec)+"/s), canvas updates "+s.canvas+" ("+r1(s.canvas/sec)+"/s), GPU tasks "+s.gpuTasks+" ("+r1(s.gpuTasks/sec)+"/s)"+
"; worst gap: frame "+Math.round(s.rafGapMax)+" ms, canvas "+Math.round(s.canvasGapMax)+" ms; frames >50ms "+s.rafOver50+
(s.loafN?"; long frames "+s.loafN+" worst "+Math.round(s.loafMax)+" ms (blocking "+Math.round(s.loafBlock)+" ms, top script "+s.loafSrc+")":s.ltN?"; long tasks "+s.ltN+" worst "+Math.round(s.ltMax)+" ms":"")+
"; input->game "+(s.gN?Math.round(s.gSum/s.gN)+" avg/"+Math.round(s.gMax)+" max ms (n="+s.gN+")":"n=0")+", input->canvas "+(s.cN?Math.round(s.cSum/s.cN)+" avg/"+Math.round(s.cMax)+" max ms (n="+s.cN+")":"n=0")+
"; canvas "+size+"; "+s.gfx;
L.last=m;console.info(m);
var k=s.gfx;s={t0:t,raf:0,lastRaf:s.lastRaf,rafGapMax:0,rafOver50:0,canvas:0,lastCanvas:s.lastCanvas,canvasGapMax:0,touched:s.touched,touchT:s.touchT,
gpuTasks:0,inTask:s.inTask,inGame:s.inGame,inCanvas:s.inCanvas,gSum:0,gMax:0,gN:0,cSum:0,cMax:0,cN:0,loafN:0,loafMax:0,loafBlock:0,loafSrc:"",ltN:0,ltMax:0,gfx:k}}
L.line=line;setInterval(line,1e4);
console.info("[LAG1] frame-time logger on: one [LAG1] line every 10 s (browser frames vs canvas updates vs GPU tasks, long frames, input delay)")
}catch(x){try{console.warn("[LAG1] frame-time logger failed to start: "+x)}catch(y){}}})();
