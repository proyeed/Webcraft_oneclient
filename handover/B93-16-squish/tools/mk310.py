"""Recipe 310: one [B93-16] size line at start-up and after every canvas resize: drawing buffer, CSS (client) size,
devicePixelRatio, Webcraft pixel ratio, and Minecraft's Window framebuffer/screen size once the game exists."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-16-squish'
ANCHOR = '(function(){try{var g=globalThis;if(g.__b939||!g.document||!g.addEventListener)return;'
CODE = r'''(function(){try{var g=globalThis;if(g.__b9316||!g.document||!g.addEventListener)return;g.__b9316=1;
var M="net/minecraft/client/Minecraft",W="com/mojang/blaze3d/platform/Window",last="",n=0,t0=g.performance&&g.performance.now?g.performance.now():0;
function mc(){try{var s=g.__minecraftEngineSite,r=s&&s.engine&&s.engine.runtime;if(!r)return"not started";var m=r.invokeStatic(M,"getInstance","()L"+M+";",[]);if(!m)return"not started";var w=r.invokeVirtual(m,"getWindow","()L"+W+";",[]);if(!w)return"no window";
function i(k){try{return r.invokeVirtual(w,k,"()I",[])}catch(e){return"?"}}return i("getWidth")+"x"+i("getHeight")+" (screen "+i("getScreenWidth")+"x"+i("getScreenHeight")+")"}catch(e){return"n/a"}}
function line(why){try{var c=g.document.getElementById("game_frame");if(!c)return;var pr="";try{pr=g.__minecraftWebPixelRatio?" Webcraft pixel ratio "+Math.round(g.__minecraftWebPixelRatio(c)*1000)/1000:""}catch(e){}
var s="buffer "+c.width+"x"+c.height+", client "+c.clientWidth+"x"+c.clientHeight+", dpr "+(g.devicePixelRatio||1)+pr+", Minecraft window "+mc();
if(s===last&&why!=="start")return;last=s;var a=c.height&&c.clientHeight?Math.abs(c.width/c.height-c.clientWidth/c.clientHeight):0;
console.info("[B93-16] size ("+why+", "+Math.round(((g.performance&&g.performance.now?g.performance.now():0)-t0)/100)/10+" s): "+s+(a>0.02?" | buffer and client aspect differ by "+Math.round(a*1000)/1000:""))}catch(e){}}
function arm(){var c=g.document.getElementById("game_frame");if(!c){if(++n<200)setTimeout(arm,250);return}line("start");
try{if(typeof ResizeObserver==="function")new ResizeObserver(function(){setTimeout(function(){line("resize")},0)}).observe(c)}catch(e){}
g.addEventListener("resize",function(){setTimeout(function(){line("window resize")},250)});g.document.addEventListener("fullscreenchange",function(){setTimeout(function(){line("fullscreen")},250)});
var k=0,iv=setInterval(function(){line("check");if(++k>=120)clearInterval(iv)},5000)}
arm()}catch(e){}})();'''
rec = [{"id": "B93-16-size-line", "target": "jvm:js_translator.js", "anchor": ANCHOR, "replacement": CODE.replace('\n', '') + ANCHOR, "count": 1}]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\310-B93-16-size-line.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
s = open(H + r'\x15L\jvm\js_translator.js', encoding='utf-8', errors='replace').read()
print('wrote', p, os.path.getsize(p), '| anchor on b93-15-lithium x%d' % s.count(ANCHOR))
