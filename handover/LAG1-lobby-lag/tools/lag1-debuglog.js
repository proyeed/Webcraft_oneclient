(function(){"use strict";
/* LAG1 recipe 281: mod DEBUG/TRACE log lines go to a debug.log buffer, formatted in idle time.
   On a PC, Fabric Loader's log4j config sends DEBUG to logs/debug.log and only INFO and up to the console/latest.log.
   Webcraft's bridge logger printed every DEBUG line to the browser Console from inside the frame (Blur logs 3 per frame).
   Same lines, same text, same order; the formatting (the mod's own {} arguments and toString calls) runs in idle time.
   Read them with __webcraftDebugLog.lines() or print them with __webcraftDebugLog.dump().
   ?moddebugconsole (or localStorage webcraft.modDebugConsole=1) also prints them to the Console, as before. */
var G=globalThis,q=[],lines=[],sched=!1,busy=!1,now=G.performance&&G.performance.now?function(){return G.performance.now()}:Date.now,
/* shortcut: the buffer keeps the newest 20000 lines (debug.log grows without limit on a PC); raise CAP if a longer history is needed. */
CAP=2e4,MAXQ=5e3*5,D={console:!1,lines:function(){return lines.slice()},
dump:function(){console.log("[debug.log] "+lines.length+" line(s), "+D.dropped+" older line(s) rotated out:\n"+lines.join("\n"))},
dropped:0,deferred:0,formatted:0,
now:function(f){return f},
defer:function(f){D._f=f;return D._q},
_q:function(a,b,c,d){q.push(D._f,a,b,c,d);D.deferred++;if(q.length>MAXQ&&!busy)R(null,!0);else sched||(sched=!0,S())},
out:function(r){lines.push(r);lines.length>CAP&&(D.dropped+=lines.length-CAP,lines.splice(0,lines.length-CAP));D.console&&(console.debug?console.debug(r):console.log(r))}};
try{var u=String(G.location&&G.location.search||"");D.console=/[?&]moddebugconsole(=1)?(&|$)/.test(u)}catch(x){}
try{D.console=D.console||!!(G.localStorage&&"1"===G.localStorage.getItem("webcraft.modDebugConsole"))}catch(x){}
function S(){"function"==typeof G.requestIdleCallback?G.requestIdleCallback(R,{timeout:250}):setTimeout(R,50)}
function R(dl,all){if(busy)return;busy=!0;sched=!1;try{var rem=dl&&"function"==typeof dl.timeRemaining?dl.timeRemaining():0,end=now()+(all?1e9:Math.max(4,Math.min(rem,12))),i=0;
for(;i<q.length;){var f=q[i],a=q[i+1],b=q[i+2],c=q[i+3],d=q[i+4];q[i]=q[i+1]=q[i+2]=q[i+3]=q[i+4]=null;i+=5;
try{f(a,b,c,d)}catch(x){D.out("[debug.log] a mod debug line could not be formatted: "+x)}D.formatted++;if(!all&&now()>=end)break}
q.splice(0,i)}finally{busy=!1}q.length&&!sched&&(sched=!0,S())}
G.__webcraftDebugLog=D;return D})()
