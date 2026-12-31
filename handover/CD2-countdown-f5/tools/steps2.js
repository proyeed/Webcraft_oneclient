// CD2: step times + stalls + mixin line per page for any console log. usage: steps2.js log...
const fs=require('fs');
const P=/screen=(GenericMessageScreen|ConnectScreen|LevelLoadingScreen|ReceivingLevelScreen|ProgressScreen)|overlay=LoadingOverlay/,Z=/ screen=TitleScreen overlay=- /;
for(const f of process.argv.slice(2)){let pg=[],cur=null;
for(const line of fs.readFileSync(f,'utf8').split(/\r?\n/)){const m=/^\s*(\d+\.\d)\s+(\S+)\s(.*)$/.exec(line);if(!m)continue;if(m[2]==='navigated'){cur={t0:+m[1],k:{},st:[],cd:[],mx:'',nre:0};pg.push(cur);continue}if(!cur)continue;const t=+m[1]-cur.t0,e=m[3],k=cur.k;
const s=/^\[S11\] stall (\d+) ms at ([\d.]+) s/.exec(e);if(s)cur.st.push((+s[2]).toFixed(1)+'+'+(+s[1]/1000).toFixed(1));
if(/\[T36cd\]/.test(e))cur.cd.push(t.toFixed(1)+' '+e.replace(/.*\[T36cd\]\s*/,'').slice(0,90));
if(e.indexOf('Reloading ResourceManager:')>=0)cur.nre++;
if(k.c==null&&e.indexOf('[mods] client mixin timing:')==0){k.c=t;cur.mx=e.slice(0,160)}else if(k.c!=null&&k.r==null&&e.indexOf('Reloading ResourceManager:')>=0)k.r=t;else if(k.r!=null&&k.f==null&&e.indexOf('Resource reload finished')>=0)k.f=t;else if(k.f!=null&&k.t==null&&e.indexOf('[26.3-web] frame ')>=0&&e.indexOf(' screen=')>=0&&(Z.test(e)||!P.test(e)&&/ screen=(?!-[ ]|WebModErrorsScreen[ ])\S+ overlay=- /.test(e)))k.t=t;}
pg.forEach((p,i)=>{const k=p.k;if(k.t==null){console.log(f.split('\\').pop(),i,'no lobby', JSON.stringify(k));return}console.log(f.split('\\').pop(),'page',i,'compile',k.c.toFixed(1),'start',(k.r-k.c).toFixed(1),'pass1',(k.f-k.r).toFixed(1),'menu',(k.t-k.f).toFixed(1),'total',k.t.toFixed(1),'reloads',p.nre);console.log('  mixin:',p.mx);console.log('  stalls:',p.st.join(' '));console.log('  cd:\n    '+p.cd.slice(0,80).join('\n    '))})}
