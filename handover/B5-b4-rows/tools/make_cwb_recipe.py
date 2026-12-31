"""Write recipes\\048-b5-cwb-screens.json (reapply.py format). Applies after B3's 030 (b3-cwb-sdl-fullscreen adds the
SDL window functions and the requestFullscreen call these anchor on) and after B4's 045 (which does not touch
getProperty). Three recipes on jvm:js_bridge.js:
  b5-cwb-screens-props   System.getProperty("webcraft.screen*") answers from the browser's screens: the Window Management
                         API (getScreenDetails) when granted, else window.screen; also defines the fullscreen target.
  b5-cwb-sdl-window      SDL_SetWindowResizable / SDL_RaiseWindow / SDL_MaximizeWindow for mods, and an SDLHints class
                         (SDL_SetHint / SDL_GetHint, a real hint store).
  b5-cwb-fullscreen-screen  requestFullscreen({screen}) on the screen cwb's placement picked."""
import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent

SCREENS = r'''globalThis.__webcraftScreens||(function(){var W={d:null,state:"none",hz:0,asked:!1};globalThis.__webcraftScreenState=W;var hasWin="undefined"!=typeof window;try{if(hasWin&&"function"==typeof requestAnimationFrame){var ts=[],last=0,tick=function(t){last&&ts.push(t-last);last=t;if(ts.length<30)requestAnimationFrame(tick);else{ts.sort(function(a,b){return a-b});var m=ts[15];W.hz=m>0?Math.round(1e3/m):0}};requestAnimationFrame(tick)}}catch(x){}function ask(){if(W.asked||!hasWin||"function"!=typeof window.getScreenDetails)return;W.asked=!0;try{window.getScreenDetails().then(function(d){W.d=d;W.state="granted"},function(){W.state="denied"})}catch(x){W.state="denied"}}W.ask=ask;try{if(!hasWin||"function"!=typeof window.getScreenDetails)W.state="unsupported";else if(navigator.permissions&&navigator.permissions.query)navigator.permissions.query({name:"window-management"}).then(function(p){W.state=p.state;"granted"===p.state&&ask()},function(){W.state="prompt"});else W.state="prompt"}catch(x){W.state="unsupported"}function row(i,s){var r=s.devicePixelRatio||(hasWin?window.devicePixelRatio:1)||1,P=function(v){return Math.round((+v||0)*r)};return[i,String(s.label||"Screen "+(i+1)).replace(/[|;]/g," "),P(s.left),P(s.top),P(s.width),P(s.height),P(null!=s.availLeft?s.availLeft:s.left),P(null!=s.availTop?s.availTop:s.top),P(s.availWidth),P(s.availHeight),W.hz].join("|")}globalThis.__webcraftScreens=function(k){if(!hasWin)return null;var d=W.d,list,cur=0;if(d&&d.screens&&d.screens.length){list=d.screens.map(function(s,i){return row(i,s)});cur=Math.max(0,d.screens.indexOf(d.currentScreen))}else{var s=window.screen;list=[row(0,{label:"Browser screen",left:0,top:0,width:s.width,height:s.height,availLeft:s.availLeft||0,availTop:s.availTop||0,availWidth:s.availWidth,availHeight:s.availHeight})]}if("webcraft.screens"===k)return list.join(";");if("webcraft.screen.current"===k)return String(cur);if("webcraft.screen.api"===k)return W.state;return null};globalThis.__webcraftFullscreenOptions=function(){var i=E.sysProps["webcraft.fullscreen.screen"];W.d||"prompt"!==W.state||ask();var d=W.d;if(d&&d.screens&&null!=i){var s=d.screens[0|i];globalThis.__webcraftCwbPlacement={screen:0|i,label:s?String(s.label||""):null,api:W.state};if(s)return{screen:s}}else globalThis.__webcraftCwbPlacement={screen:null==i?null:0|i,label:null,api:W.state};return void 0}})();'''

rec = [
    {
        "id": "b5-cwb-screens-props",
        "target": "jvm:js_bridge.js",
        "note": "System.getProperty webcraft.screens / webcraft.screen.current / webcraft.screen.api from the browser's screens (Window Management API when granted, else window.screen)",
        "anchor": 't.getProperty=function(e,t){e=Zm(e);return Lm.call(E.sysProps,e)?',
        "replacement": 't.getProperty=function(e,t){e=Zm(e);if(0===e.indexOf("webcraft.screen")){' + SCREENS + 'var sv=globalThis.__webcraftScreens(e);if(null!=sv)return sv}return Lm.call(E.sysProps,e)?',
    },
    {
        "id": "b5-cwb-sdl-window",
        "target": "jvm:js_bridge.js",
        "note": "SDL window calls cwb's 26.3 hints and placement make; SDLHints for mods. A page cannot resize, maximise or re-border the browser window, so those succeed without effect; RaiseWindow focuses the page",
        "anchor": 'SDL_SetWindowBordered:$g,SDL_SetWindowPosition:$g,SDL_SetWindowSize:$g}}',
        "replacement": 'SDL_SetWindowBordered:$g,SDL_SetWindowPosition:$g,SDL_SetWindowSize:$g,SDL_SetWindowResizable:$g,SDL_RaiseWindow(){try{"undefined"!=typeof window&&window.focus&&window.focus()}catch(x){}return 1},SDL_MaximizeWindow:$g}}),lt("org/lwjgl/sdl/SDLHints",{staticMethods:{SDL_SetHint(e,t){var h=globalThis.__webcraftSdlHints||(globalThis.__webcraftSdlHints={});h[String(e)]=null==t?null:String(t);return 1},SDL_GetHint(e){var h=globalThis.__webcraftSdlHints;return h&&null!=h[String(e)]?h[String(e)]:null}}}',
    },
    {
        "id": "b5-cwb-fullscreen-screen",
        "target": "jvm:js_bridge.js",
        "note": "fullscreen on the screen cwb's placement picked (requestFullscreen({screen}), Window Management API); without the API the browser uses the screen the page is on",
        "anchor": 'var p=d.documentElement.requestFullscreen();',
        "replacement": 'var p=d.documentElement.requestFullscreen(globalThis.__webcraftFullscreenOptions?globalThis.__webcraftFullscreenOptions():void 0);',
    },
    {
        "id": "b5-cwb-f11-screen",
        "target": "boot:4",
        "note": "Webcraft's own F11 handler requests fullscreen in the key event (the browser needs the user gesture): same screen choice as the SDL path (cwb's last placement; the Window Management prompt, when the API asks, comes from this gesture)",
        "anchor": 'var t=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();',
        "replacement": 'var t=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen(globalThis.__webcraftFullscreenOptions?globalThis.__webcraftFullscreenOptions():void 0);',
    },
]
out = B / 'recipes' / '048-b5-cwb-screens.json'
out.write_text(json.dumps(rec, indent=1), encoding='utf-8')
print('wrote', out)
