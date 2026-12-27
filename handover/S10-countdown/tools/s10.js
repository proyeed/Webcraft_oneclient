var __s10={step:-1,steps:null,stepT:0,stepL:0,ms:{},ln:{},cv:{},sm:[],om:!1,pass:0,p2:!1,cold:!0,hist:null,base:null,shown:null,lastT:0,zeroT:0,titleT:0,line:"",done:!1,iv:0,key:"?",db:null,src:""};
var __s10N={compile:"Compiling mods",start:"Starting Minecraft",pass1:"Loading resources, pass 1",menu:"Building the menu",pass2:"Loading resources, pass 2",finish:"Opening the title screen"};
var __s10ALL=["compile","start","pass1","menu","pass2","finish"];
// Shape of a start on our PC (CHK-b90-4 chk1, 140 jars): used ONLY as ratios, scaled by this device's own measured speed
// once a step has finished, and only for steps this device has no record of. Never shown before a measurement.
var __s10REF={cold:{compile:34e3,start:22e3,pass1:39e3,menu:97e3,pass2:72e3,finish:33e3},warm:{compile:26e3,start:17e3,pass1:37e3,menu:62e3,pass2:67e3,finish:21e3}};
function __s10init(){var S=__s10;try{var mk=document.querySelector('meta[name="minecraft-cache-key"]');S.key=mk&&mk.content||"?"}catch(e){}
var db=null;try{db=JSON.parse(localStorage.getItem("webcraft.s10.eta")||"null")}catch(e){}db&&"object"==typeof db||(db={b:{}});db.b||(db.b={});S.db=db;
var mine=db.b[S.key];mine&&!mine.warm&&!mine.cold&&(mine=null);S.hist=mine?mine.warm||mine.cold:db.cold||db.any||null;S.src=mine?"this build":db.cold?"last new build":db.any?"another build":"";
var o=null;try{o=localStorage.getItem("mc:/options.txt")}catch(e){}S.om=!!o&&0<=o.indexOf("__mcweb_mod_");
S.p2=!S.om||!!(S.hist&&S.hist.om&&S.hist.p2);
S.steps=S.p2?__s10ALL.slice():__s10ALL.slice(0,4);S.step=0;S.stepT=0;S.stepL=0;
S.iv=setInterval(__s10tick,1e3)}
function __s10go(id){var S=__s10;if(S.done||!S.steps)return;var j=S.steps.indexOf(id);if(j<0){if(id!=="pass2")return;S.steps=__s10ALL.slice();S.p2=!0;j=4}if(j<=S.step)return;
var t=performance.now(),c=S.steps[S.step];__s10cv(c,t);S.ms[c]=t-S.stepT;S.ln[c]=S.stepL;for(var i=S.step+1;i<j;i++)S.ms[S.steps[i]]=0,S.ln[S.steps[i]]=0;S.step=j;S.stepT=t;S.stepL=0}
function __s10h(e){var S=__s10;if(S.done||!S.steps||"string"!=typeof e)return;S.stepL++;
if(S.step===0&&0===e.indexOf("[mods] client mixin timing:")){var m=/reused (\d+)\//.exec(e);S.cold=!m||"0"===m[1];__s10go("start")}
else if(0<=e.indexOf("Reloading ResourceManager:")){S.pass++;__s10go(1===S.pass?"pass1":"pass2")}
else if(0<=e.indexOf("Resource reload finished")){1===S.pass?__s10go("menu"):2===S.pass&&__s10go("finish")}
else if("finish"===S.steps[S.step]&&0<=e.indexOf("[26.3-web] frame ")&&0<=e.indexOf(" overlay=- "))__s10end()}
function __s10end(te){var S=__s10;if(S.done)return;var t=te||performance.now(),c=S.steps[S.step];__s10cv(c,t);S.ms[c]=t-S.stepT;S.ln[c]=S.stepL;S.done=!0;clearInterval(S.iv);
try{var db=S.db,r={ms:S.ms,ln:S.ln,cv:S.cv,p2:S.p2,om:S.om,cold:S.cold},m=db.b[S.key]||{};m[S.cold?"cold":"warm"]=r;m.at=Date.now();db.b[S.key]=m;db.any=r;S.cold&&(db.cold=r);
var ks=Object.keys(db.b).sort(function(a,b){return(db.b[b].at||0)-(db.b[a].at||0)});ks.slice(4).forEach(function(k){delete db.b[k]});localStorage.setItem("webcraft.s10.eta",JSON.stringify(db))}catch(e){}
S.line="Start-up took "+__s10fmt(t/1e3);__s10show();setTimeout(function(){S.line="";__s10show()},8e3)}
function __s10cv(c,t){var S=__s10,d=t-S.stepT,L=S.stepL,sm=S.sm,q=[],i,j=0;S.sm=[];if(!(L>50&&d>0))return;sm.push([L,t]);for(i=1;i<10;i++){for(;j<sm.length&&sm[j][0]<i*L/10;)j++;q.push(j<sm.length?Math.round(1e3*(sm[j][1]-S.stepT)/d)/1e3:1)}S.cv[c]=q}
function __s10p(f,q){if(!q||9!==q.length)return f;for(var g=0,i=0;i<=9;i++)g=Math.max(g,(9>i?q[i]:1)-(i?q[i-1]:0));if(.35<g)return 0;var i=Math.floor(10*f),a=i?q[i-1]:0,b=9<=i?1:q[i];return a+(b-a)*(10*f-i)}
function __s10fmt(s){s=Math.max(0,Math.round(s));var m=Math.floor(s/60),x=s%60;return m+":"+(x<10?"0":"")+x}
function __s10est(t){var S=__s10,st=S.steps,cur=st[S.step],h=S.hist,R=__s10REF[S.cold?"cold":"warm"],B={},i,s,hs=0,rs=0,a=0,b=0;
for(i=0;i<st.length;i++){s=st[i];if(h&&h.ms&&h.ms[s]>0)hs+=h.ms[s],rs+=R[s]}
for(i=0;i<st.length;i++){s=st[i];B[s]=h&&h.ms&&h.ms[s]>0?h.ms[s]:R[s]*(hs>0?hs/rs:1)}
for(i=0;i<S.step;i++){s=st[i];S.ms[s]>0&&(a+=S.ms[s],b+=B[s])}
if(!h&&!(a>0))return null;var k=b>0?a/b:1;h&&b<5e3&&(k=1);k=Math.min(6,Math.max(.15,k));
var el=t-S.stepT,E=B[cur]*k,rc=Math.max(0,E-el),kf=el>E?Math.min(6,(a+el)/(b+B[cur])):k,L=h&&h.ln&&h.ln[cur]||0;
if(L>50&&S.stepL>0&&el>3e3){var f=S.stepL/L,p=f<.9?__s10p(f,h.cv&&h.cv[cur]):0;p>.05&&(rc=p*(el*(1-p)/p)+(1-p)*rc)}
for(i=S.step+1;i<st.length;i++)rc+=B[st[i]]*kf;return rc/1e3}
function __s10tick(){var S=__s10;if(S.done||!S.steps)return;var t=performance.now(),dt=S.lastT?(t-S.lastT)/1e3:1;S.lastT=t;
if(C.titleSeen&&!S.titleT&&(S.titleT=t),S.titleT&&S.step<=3){if(!S.p2){__s10go("menu");__s10end(S.titleT);return}if(t-S.titleT>3e4){S.p2=!1;S.steps=__s10ALL.slice(0,4);__s10go("menu");__s10end(S.titleT);return}}
S.sm.push([S.stepL,t]);var T=__s10est(t),name=__s10N[S.steps[S.step]];
if(null==T){S.line="Start-up: estimating time left\u2026 \u00b7 now: "+name;__s10show();return}
var v=S.shown;if(null==v)v=T;else{v-=dt;v=T<v?v-(v-T)*.35:v+Math.min(3,(T-v)*.35)}S.shown=v=Math.max(0,v);
var w;if(v<1){S.zeroT||(S.zeroT=t);w=t-S.zeroT<3e4?"almost done":"a bit longer"}else S.zeroT=0,w="about "+__s10fmt(v)+" left";
S.line="Start-up: "+w+" \u00b7 now: "+name;__s10show()}
function __s10show(){try{__s7note(null==__s10.base?"":__s10.base)}catch(e){}}
function __s10txt(t){var S="object"==typeof __s10&&__s10;if(!S)return t;S.base=t;var l=S.line;return t&&l?t+"\n"+l:t||l}
try{__s10init()}catch(e){}
