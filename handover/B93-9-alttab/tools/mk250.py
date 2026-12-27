"""Generate B93-9-alttab\\recipes\\250-B93-9-no-blame-for-background-tab-gl-loss.json"""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-9-alttab'

# 1. Watch the page: tab hidden/shown and WebGL context lost/restored (capture phase on window: the events
#    do not bubble, but capture listeners on window still see them). Installed once, on the main thread,
#    when the engine reads the stored mod list (before the mods compile).
A_ANCHOR = '(function(S){try{var g=globalThis,ls=g.localStorage,doc=g.document;if(!ls||!doc)return;'
A_PRE = r'''(function(){try{var g=globalThis;if(g.__b939||!g.document||!g.addEventListener)return;var t0=g.performance&&g.performance.now?function(){return g.performance.now()}:function(){return Date.now()};
var W=g.__b939={lost:!1,lostAt:-1e9,restoredAt:-1e9,hidden:!!g.document.hidden,hiddenAt:g.document.hidden?t0():-1e9,shownAt:g.document.hidden?-1e9:t0(),
glitch:function(){var n=t0();return W.lost||n-W.lostAt<9e4||n-W.restoredAt<3e4||W.hidden||n-W.shownAt<1e4&&W.hiddenAt>-1e9},
why:function(){var n=t0(),s=[];W.lost?s.push("WebGL context is lost now"):n-W.lostAt<9e4&&s.push("WebGL context was lost "+Math.round((n-W.lostAt)/1e3)+" s ago");W.hidden?s.push("tab is in the background now"):W.hiddenAt>-1e9&&n-W.shownAt<1e4&&s.push("tab came back "+Math.round((n-W.shownAt)/1e3)+" s ago");return s.join(", ")||"none"}};
function sec(){return Math.round(t0()/100)/10+" s after page open"}
g.document.addEventListener("visibilitychange",function(){var h=!!g.document.hidden;W.hidden=h;h?W.hiddenAt=t0():W.shownAt=t0();console.info("[B93-9] tab "+(h?"hidden (Chrome pauses frames)":"visible again")+" at "+sec()+(W.lost?", WebGL context still lost":""))},!0);
g.addEventListener("webglcontextlost",function(){W.lost=!0;W.lostAt=t0();console.warn("[B93-9] WebGL context lost at "+sec()+(W.hidden?" while the tab was in the background":" while the tab was visible"))},!0);
g.addEventListener("webglcontextrestored",function(){W.lost=!1;W.restoredAt=t0();console.warn("[B93-9] WebGL context restored at "+sec())},!0)}catch(e){}})();'''

# 2. beta.93's recovery after a failed modded start: when the failure came while the WebGL context was lost
#    (or the tab was hidden or had just come back), no jar is blamed: nothing goes into state.txt (beta.93 #162)
#    and nothing into the one-launch session. The page still reloads, like Webcraft's own GPU recovery does.
B_ANCHOR = 'engineRecoverFromFailure:function(e,t,a){'
B_CODE = r'''engineRecoverFromFailure:function(e,t,a){try{var __w=globalThis.__b939;if(__w&&__w.glitch()){var __d=String(e&&(e.detailMessage||e.message)||e).slice(0,300);"undefined"!=typeof console&&console.warn&&console.warn("[B93-9] "+String(t||"Starting game with mods")+" failed while "+__w.why()+"; no mod is blamed or switched off, the page reloads with every mod: "+__d);return{action:"reload",isolated:!1,persisted:!0,reloadCapped:!1,culprit:"Graphics (the WebGL context was lost while the tab was in the background); no mod",filename:null,detail:__d,failedMods:{},persistPromise:Promise.resolve(!1)}}}catch(__x){}'''

# 3. Diagnostic for the AnalyzerException ("ClassInfo.isInterface() on null"): name each class Mixin's host was
#    asked for and could not give bytes for (first 300 names; JDK names skipped). Bytes and return unchanged.
C_ANCHOR = 'q.addMethod(K,"classBytes","(Ljava/lang/String;)[B",function(e){var t,a=xe.get(e);return void 0===a&&(a=(t=Se(e))?je(t):null,xe.set(e,a)),a})'
C_CODE = r'''q.addMethod(K,"classBytes","(Ljava/lang/String;)[B",function(e){var t,a=xe.get(e);return void 0===a&&(a=(t=Se(e))?je(t):null,xe.set(e,a),null===a&&(function(n){try{var g=globalThis,s=g.__b939Miss||(g.__b939Miss=new Set);n=String(n);if(s.has(n)||s.size>=300||/^(java|javax|jdk|sun)\//.test(n))return;s.add(n);console.info("[B93-9] Mixin asked for class bytes of "+n+" and none exist here")}catch(x){}})(e)),a})'''

recipes = [
    {"id": "B93-9-watch-tab-and-gl-context", "target": "jvm:js_translator.js", "anchor": A_ANCHOR,
     "replacement": A_PRE.replace('\n', '') + A_ANCHOR, "count": 1},
    {"id": "B93-9-no-blame-after-gl-loss", "target": "jvm:js_translator.js", "anchor": B_ANCHOR,
     "replacement": B_CODE.replace('\n', ''), "count": 1},
    {"id": "B93-9-log-missing-mixin-class-bytes", "target": "jvm:js_translator.js", "anchor": C_ANCHOR,
     "replacement": C_CODE.replace('\n', ''), "count": 1},
]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\250-B93-9-no-blame-for-background-tab-gl-loss.json'
json.dump(recipes, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', p, os.path.getsize(p))
