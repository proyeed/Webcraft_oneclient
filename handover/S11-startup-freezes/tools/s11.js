// S11 (recipe 290): start-up stall logger + a countdown clock that keeps ticking while the page's main thread is blocked.
// Inserted into boot slot 4 after S7-210 / S10-215 (before `function W(e){var t;`). Lines starting with // are dropped by mk_s11.py.
var __s11={done:!1,st:[],ring:[],rt:[],ri:0,RN:16384,obs:null,mode:"",lastF:0,ck:null,iv:0,endT:0,css:!1};
// Console hook (called first in S7's hook): keeps the last 16384 lines with their time, to name what ran during a stall.
function __s11h(e){var S=__s11;if(S.done||"string"!=typeof e||0===e.indexOf("[S11]"))return;var i=S.ri++%S.RN;S.rt[i]=performance.now();S.ring[i]=110<e.length?e.slice(0,110):e}
// S10's step at time t (ms since page open), from S10's finished step lengths.
function __s11step(t){var S="object"==typeof __s10&&__s10;if(!S||!S.steps)return"page start";var a=0,i,s,n=S.done?S.steps.length-1:S.step;for(i=0;i<n;i++){s=S.steps[i];if(t<a+(S.ms[s]||0))return __s10N[s];a+=S.ms[s]||0}return __s10N[S.steps[Math.max(0,n)]]||"?"}
function __s11q(s){return'"'+String(s).replace(/"/g,"'")+'"'}
function __s11stall(t0,d,how){var S=__s11;if(S.done||200>d)return;var t1=t0+d,N=Math.min(S.ri,S.RN),k,i,t,c=0,f=null,l=null,b=null;
for(k=1;k<=N;k++){i=(S.ri-k)%S.RN;t=S.rt[i];if(t>t1)continue;if(t<t0){b=S.ring[i];break}c++;l||(l=S.ring[i]);f=S.ring[i]}
var st=__s11step(t0);S.st.push({t:t0,d:d,s:st});
console.info("[S11] stall "+Math.round(d)+" ms at "+(t0/1e3).toFixed(1)+" s ("+how+"), step: "+st+"; Console lines during it: "+c+(f?", first: "+__s11q(f)+", last: "+__s11q(l):"")+(b?"; line before it: "+__s11q(b):""))}
function __s11sum(why){var S=__s11;if(S.done)return;S.done=!0;clearInterval(S.iv);try{S.obs&&S.obs.disconnect()}catch(e){}
var a=S.st.slice(),tot=0,by={},T=performance.now(),i;for(i=0;i<a.length;i++)tot+=a[i].d,by[a[i].s]=(by[a[i].s]||0)+a[i].d;a.sort(function(x,y){return y.d-x.d});
var top=a.slice(0,5).map(function(x,j){return j+1+") "+(x.d/1e3).toFixed(1)+" s at "+(x.t/1e3).toFixed(1)+" s ("+x.s+")"}).join(", "),bs=Object.keys(by).map(function(k){return k+" "+(by[k]/1e3).toFixed(1)+" s"}).join(", ");
console.info("[S11] stall summary "+why+" ("+__s10fmt(T/1e3)+" after page open, "+S.mode+"): "+a.length+" stall(s) over 200 ms, "+(tot/1e3).toFixed(1)+" s stalled in all ("+Math.round(100*tot/T)+"% of the time); top 5: "+(top||"none")+(bs?"; by step: "+bs:""))}
function __s11init(){var S=__s11;try{var P=window.PerformanceObserver;if(P&&P.supportedEntryTypes&&0<=P.supportedEntryTypes.indexOf("longtask")){S.mode="longtask";S.obs=new P(function(l){l.getEntries().forEach(function(x){__s11stall(x.startTime,x.duration,"long task")})});S.obs.observe({type:"longtask",buffered:!0})}}catch(e){S.obs=null}
if(!S.obs&&"function"==typeof requestAnimationFrame){S.mode="frame gap";var f=function(t){if(S.done)return;var n=performance.now();S.lastF&&!document.hidden&&__s11stall(S.lastF,n-S.lastF,"frame gap");S.lastF=n;requestAnimationFrame(f)};requestAnimationFrame(f)}
S.iv=setInterval(function(){var R="object"==typeof __s10&&__s10;if(R&&R.done){S.endT||(S.endT=performance.now());3e3<performance.now()-S.endT&&__s11sum("at the lobby")}else 18e5<performance.now()&&__s11sum("after 30 minutes, no lobby yet")},1e3)}
// Clock: digit wheels moved by CSS transform animations, which the browser's compositor runs even while the main thread is blocked.
// __s11plan(V,down) -> one entry per digit place: n digits, period per (s), start offset o (s), iterations cnt, digit column.
function __s11plan(V,down){var Vp=down?Math.max(0,V)+.5:Math.max(0,V),m=Math.floor(Vp/60),P=[6e3,600,60,10],N=[10,10,6,10],r=[],p,n,per,f,o,c,j;
Vp=Math.min(Vp,5999.4);for(p=6e3>Vp&&10>m?1:0;4>p;p++){n=N[p];per=P[p];f=Vp%per;o=down?per-f:f;c=[];for(j=0;j<n;j++)c.push(down?n-1-j:j);c.push(0);r.push({n:n,per:per,o:o,cnt:down?Math.round((o+Vp)/per):0,c:c})}return r}
function __s11css(){var S=__s11;if(S.css)return;S.css=!0;var s=document.createElement("style");s.textContent="@keyframes s11k10{from{transform:translateY(0)}to{transform:translateY(-13.5em)}}@keyframes s11k6{from{transform:translateY(0)}to{transform:translateY(-8.1em)}}.s11w{display:inline-block;vertical-align:top;white-space:nowrap}.s11d{display:inline-block;height:1.35em;line-height:1.35em;overflow:hidden;vertical-align:top}.s11c{display:block;will-change:transform;font-variant-numeric:tabular-nums;white-space:pre}";(document.head||document.documentElement).appendChild(s)}
function __s11wheel(w,V,down){var a=__s11plan(V,down),h="",i,x;for(i=0;i<a.length;i++){x=a[i];a.length-2===i&&(h+=":");h+='<span class="s11d"><span class="s11c" style="animation:s11k'+x.n+" "+x.per+"s steps("+x.n+",end) -"+x.o.toFixed(3)+"s "+(down?x.cnt:"infinite")+' forwards">'+x.c.join("\n")+"</span></span>"}w.innerHTML=h;return a.length}
function __s11paint(d,t){var S=__s11,c=S.ck,now=performance.now(),R="object"==typeof __s10&&__s10,m,V=null,down=!1,A=t,B="";
if(!c){__s11css();c=S.ck={a:document.createElement("span"),w:document.createElement("span"),b:document.createElement("span"),k:null};c.w.className="s11w";c.w.setAttribute("aria-hidden","true")}
if(c.a.parentNode!==d||d.childNodes.length!==3){d.textContent="";d.appendChild(c.a);d.appendChild(c.w);d.appendChild(c.b);c.k=null}
if(m=/(about )(\d+):(\d\d)( left)/.exec(t))V=R&&null!=R.shown?R.shown:60*+m[2]+ +m[3],down=!0,A=t.slice(0,m.index+m[1].length),B=t.slice(m.index+m[1].length+m[2].length+1+m[3].length);
else if(0<=t.indexOf("Start-up: estimating time left"))V=now/1e3,A=t+" \u00b7 ",B=" since page open";
if(null==V){c.w.style.display="none";c.k=null}else{c.w.style.display="";var k=c.k,pv=k&&(k.down?k.V-(now-k.t)/1e3:k.V+(now-k.t)/1e3),md=600<=V?2:1;(!k||k.down!==down||k.md!==md||1.5<Math.abs(pv-V))&&(__s11wheel(c.w,V,down),c.k={V:V,t:now,down:down,md:md})}
c.a.textContent=A;c.b.textContent=B;d.setAttribute("aria-label",t)}
try{__s11init()}catch(e){}
