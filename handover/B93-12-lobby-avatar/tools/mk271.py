"""Recipe 271: every 10 s, one Console line with the view sizes and game frames vs frames that reached the canvas."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-12-lobby-avatar'
ANCHOR = 'engineTitle:function(){try{(function(){var g=globalThis;if(g.__b937T)return;g.__b937T=1;'
MON = r'''(function(){var g=globalThis;if(g.__b9312V||!g.document)return;g.__b9312V=1;
var M="net/minecraft/client/Minecraft",W="com/mojang/blaze3d/platform/Window",FB=null,mark=0,ticks=0,shown=0,n=0,gl=0,gpu=0;
function hook(P,names,f){if(!P)return;names.forEach(function(k){var o=P[k];if(typeof o!=="function"||o.__b9312)return;var w=function(){f(this,k,arguments);return o.apply(this,arguments)};w.__b9312=1;try{P[k]=w}catch(e){}})}
var GP=g.WebGL2RenderingContext&&g.WebGL2RenderingContext.prototype;
hook(GP,["bindFramebuffer"],function(c,k,a){if(a[0]===36160||a[0]===36009)(c.__b9312fb=a[1]||null)});
hook(GP,["drawArrays","drawElements","drawArraysInstanced","drawElementsInstanced","drawRangeElements","blitFramebuffer","clear"],function(c){c.__b9312fb||(mark=1,gl++)});
var CP=g.GPUCanvasContext&&g.GPUCanvasContext.prototype;hook(CP,["getCurrentTexture"],function(){mark=1,gpu++});
(function loop(){ticks++;mark&&(shown++,mark=0);g.requestAnimationFrame(loop)})();
function rt(){var s=g.__minecraftEngineSite;return s&&s.engine&&s.engine.runtime||null}
function v(f){try{return f()}catch(e){return"n/a"}}
var last=Date.now(),lastFrames=null;
var iv=setInterval(function(){try{var r=rt(),c=g.document.getElementById("game_frame"),dpr=g.devicePixelRatio||1,pr=v(function(){return Math.round(g.__minecraftWebPixelRatio(c)*1000)/1000});
var win=r?v(function(){return r.invokeVirtual(r.invokeStatic(M,"getInstance","()L"+M+";",[]),"getWindow","()L"+W+";",[])}):null;
function wi(nm){return win&&win!=="n/a"?v(function(){return r.invokeVirtual(win,nm,"()I",[])}):"n/a"}
var fw=wi("getWidth"),fh=wi("getHeight"),sw=wi("getScreenWidth"),sh=wi("getScreenHeight"),gs=win&&win!=="n/a"?v(function(){return r.invokeVirtual(win,"getGuiScale","()I",[])}):"n/a";
var fps=r?v(function(){return r.getStatic(M,"fps","I")}):"n/a",now=Date.now(),sec=(now-last)/1e3;last=now;
var a1=c&&c.height?Math.round(c.width/c.height*1000)/1000:"n/a",a2=c&&c.clientHeight?Math.round(c.clientWidth/c.clientHeight*1000)/1000:"n/a",a3=typeof fw==="number"&&fh?Math.round(fw/fh*1000)/1000:"n/a";
console.info("[B93-12] view: canvas backing "+(c?c.width+"x"+c.height:"none")+", CSS "+(c?c.clientWidth+"x"+c.clientHeight:"none")+", devicePixelRatio "+dpr+", Webcraft pixel ratio "+pr+" | Window framebuffer "+fw+"x"+fh+", screen "+sw+"x"+sh+", GUI scale "+gs+" | aspect backing "+a1+" CSS "+a2+" framebuffer "+a3+" | last "+Math.round(sec)+" s: game "+fps+" FPS, browser frames "+ticks+", frames that drew to the canvas "+shown+(gl?" (WebGL2)":"")+(gpu?" (WebGPU)":""));
ticks=0,shown=0,gl=0,gpu=0;if(++n>=60)clearInterval(iv)}catch(e){}},1e4)})();'''
rep = 'engineTitle:function(){try{' + MON.replace('\n', '') + '}catch(_b9312){}try{(function(){var g=globalThis;if(g.__b937T)return;g.__b937T=1;'
rec = [{"id": "B93-12-view-and-present-log", "target": "jvm:js_translator.js", "anchor": ANCHOR, "replacement": rep, "count": 1}]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\271-B93-12-view-and-present-log.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('wrote', p, os.path.getsize(p))
