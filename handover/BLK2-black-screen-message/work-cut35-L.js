/* BLK2 black-screen message (recipe 790). Prepended to the vault inline script just before CR1 (370), so its console
   wrapper is the innermost one and sees every line. It only READS: console lines, graphics events, and a count of
   frames drawn on #game_frame (WebGPU getCurrentTexture / WebGL2 clear, passed through unchanged). It shows a short
   message over the canvas when the canvas would otherwise stay black with no explanation:
   - frame loop stopped (engine: "FRAME LOOP STOPPED ...");
   - WebGPU failed and a WebGL2 reload is under way (engine: "graphics: WebGPU failed after start (...); reloading with
     WebGL2"), and the hint after 15 s when the page still has not reloaded;
   - reload held (engine: "Reload paused. Keep this tab open. ..."), only when the engine's own box is not on screen;
   - WebGL context lost (webglcontextlost / "[26.3-web] WebGL2 context lost ...").
   It hides again when frames are drawn on #game_frame again (or the context is restored). It never reloads, saves,
   schedules frames or changes any value by itself: Reload runs only when the person presses it. */
(function(G){"use strict";
try{
if(!G||G.__blk2||!G.console||!G.document)return;
var con=G.console,D=G.document,P=G.performance,now=function(){return P&&P.now?P.now():Date.now()},
B={draws:0,state:"",since:0,base:0,box:null,iv:0,traps:0,lost:!1,detail:"",shown:[],hint:!1};
G.__blk2=B;
/* ---------- frame count on the game canvas (pass-through wrappers, same this/arguments/return) ---------- */
function game(c){try{return!!c&&c.id==="game_frame"}catch(x){return!1}}
function wrap(Pr,k){try{var o=Pr&&Pr[k];if("function"!=typeof o||o.__blk2)return;
var w=function(){game(this&&this.canvas)&&B.draws++;return o.apply(this,arguments)};w.__blk2=1;Pr[k]=w}catch(x){}}
G.GPUCanvasContext&&wrap(G.GPUCanvasContext.prototype,"getCurrentTexture");
G.WebGL2RenderingContext&&wrap(G.WebGL2RenderingContext.prototype,"clear");
/* ---------- the message ---------- */
var TXT={
stopped:["Graphics stopped","The game hit errors several frames in a row and stopped drawing, so the screen stays black. Press Reload to start again. If it happens again, open this page with ?webgl=1 added to the address."],
gpu:["Graphics failed, reloading","WebGPU failed, so Webcraft is saving and reloading this page with WebGL2. Keep this tab open; this takes a few seconds."],
gpuslow:["The reload has not started","WebGPU failed and Webcraft asked for a reload with WebGL2, but the page has not reloaded yet. Saving is already done at this point. Press Reload; it opens with WebGL2."],
paused:["Reload paused","Saving before the reload could not be confirmed, so the page is not reloading yet. Keep this tab open."],
glreload:["Reloading graphics","Chrome gave the graphics back, and Webcraft is reloading this page to rebuild them. Keep this tab open; this takes a few seconds."],
glslow:["The reload has not started","Chrome gave the graphics back and Webcraft asked for a reload, but the page has not reloaded yet. Press Reload."],
lost:["Graphics paused by Chrome","Chrome took the graphics away from this tab (usually while it was in the background). Keep this tab in front: Webcraft restores them, or reloads by itself, within a few seconds."]};
function btn(t,f){var b=D.createElement("button");b.textContent=t;b.style.cssText="all:initial;cursor:pointer;font:14px/1.3 system-ui,sans-serif;color:#fff;background:#3a6ea5;padding:6px 12px;border-radius:5px;margin:10px 8px 0 0";b.onclick=f;return b}
function render(){try{var s=B.state,t=TXT[B.hint&&s==="gpu"?"gpuslow":B.hint&&s==="glreload"?"glslow":s];if(!t)return;
if(s==="paused"&&engineBox())return remove();
var host=D.body||D.documentElement;if(!host)return;var w=B.box;
if(!w){w=B.box=D.createElement("div");w.setAttribute("role","status");w.setAttribute("aria-live","polite");w.setAttribute("data-blk2","1");
w.style.cssText="position:fixed;left:50%;top:38%;transform:translate(-50%,-50%);z-index:2147483645;max-width:min(560px,86vw);background:#151515ee;color:#fff;padding:18px 22px;border-radius:8px;font:16px/1.45 system-ui,sans-serif;box-shadow:0 2px 14px #000a;text-align:left"}
w.textContent="";var h=D.createElement("div");h.style.cssText="font-weight:600;font-size:18px;margin-bottom:6px";h.textContent=t[0];w.appendChild(h);
var p=D.createElement("div");p.textContent=t[1]+(s==="paused"&&B.detail?" ("+B.detail+")":"");w.appendChild(p);
(s==="stopped"||B.hint&&(s==="gpu"||s==="glreload"||s==="lost"))&&w.appendChild(btn("Reload",function(){try{G.location.reload()}catch(x){}}));
var c=G.__cr1;c&&"function"==typeof c.save&&w.appendChild(btn("Save its log",function(){try{c.save("now")}catch(x){}}));
w.parentNode!==host&&host.appendChild(w);B.shown.push(s+(B.hint?"+hint":""))}catch(x){}}
function engineBox(){try{var a=D.querySelectorAll('[role="alert"]');for(var i=0;i<a.length;i++)if(String(a[i].textContent||"").indexOf("Reload paused")>=0)return!0}catch(x){}return!1}
function remove(){try{B.box&&B.box.parentNode&&B.box.parentNode.removeChild(B.box)}catch(x){}}
function clear(){B.state="";B.hint=!1;B.traps=0;remove();B.iv&&(clearInterval(B.iv),B.iv=0)}
function set(s){if(B.state===s)return;/* a reload in progress outranks a context loss; nothing outranks a stopped loop */
if(B.state==="stopped"||(B.state==="gpu"||B.state==="glreload"||B.state==="paused")&&(s==="lost"||s==="glreload"))return;
B.state=s;B.since=now();B.base=B.draws;B.hint=!1;render();B.iv||(B.iv=setInterval(tick,500))}
function tick(){try{if(!B.state)return clear();
if(B.draws-B.base>=5)return clear();/* frames are drawn again */
var age=now()-B.since;
if(!B.hint&&((B.state==="gpu"||B.state==="glreload")&&age>15e3||B.state==="lost"&&age>2e4&&!D.hidden)){B.hint=!0;render()}
else if(B.state==="paused"&&B.box&&engineBox())remove()}catch(x){}}
B.clear=clear;B.set=set;B.tick=tick;
/* ---------- signals ---------- */
var RX=/FRAME LOOP STOPPED|reloading with WebGL2|Reload paused\. Keep this tab open\.|WebGL2 context lost/;
function line(s){try{if(!RX.test(s))return;
if(s.indexOf("FRAME LOOP STOPPED")>=0)set("stopped");
else if(s.indexOf("reloading with WebGL2")>=0&&s.indexOf("WebGPU failed")>=0)set("gpu");
else if(s.indexOf("Reload paused. Keep this tab open.")>=0){B.detail=s.split("Reload paused. Keep this tab open.")[1].trim().slice(0,200);B.state!=="stopped"&&(B.state="",set("paused"))}
else if(s.indexOf("WebGL2 context lost")>=0){B.lost=!0;set("lost")}}catch(x){}}
B.line=line;
["log","info","warn","error","debug"].forEach(function(k){var o=con[k];if("function"!=typeof o)return;
var w=function(){var a=arguments[0];"string"==typeof a&&a.length<4e3&&line(a);return o.apply(con,arguments)};
try{con[k]=w}catch(x){}});
G.addEventListener&&G.addEventListener("webglcontextlost",function(e){game(e&&e.target)&&(B.lost=!0,set("lost"))},!0);
G.addEventListener&&G.addEventListener("webglcontextrestored",function(e){game(e&&e.target)&&(B.lost=!1,B.state==="lost"&&(B.state="",set("glreload")))},!0);/* the engine's restore handler reloads the page (WebMain installGlContextLossGuard -> reloadForGpuRecovery) */
}catch(e){try{G.console&&G.console.warn("[BLK2] black-screen message failed to start: "+e)}catch(x){}}
})("undefined"!=typeof globalThis?globalThis:window);
