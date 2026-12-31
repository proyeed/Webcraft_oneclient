// NET5: run real Java CompletableFuture chains on a REAL Webcraft runtime (createRuntime) from a translator file.
// usage: run5.js <translator> <classes dir> [--net]
const fs=require('fs'),path=require('path'),cp=require('child_process');
const T=require(path.resolve(process.argv[2])); const dir=path.resolve(process.argv[3]); const NET=process.argv.includes('--net');
const warns=[],infos=[]; console.warn=(...a)=>warns.push(a.join(' ')); console.info=(...a)=>infos.push(a.join(' '));
const R=T.createRuntime(); if(process.env.STUBTRACE){const g=R._getOrCreateStub.bind(R); R._getOrCreateStub=function(t){ if(!R.stubClasses.has(t)) process.stdout.write('STUB '+t+'\n'+new Error().stack.split('\n').slice(2,9).map(s=>s.trim().slice(0,90)).join('\n')+'\n'); return g(t)}} const js=x=>R.asJsString?R.asJsString(x):String(x);
function walk(d){for(const f of fs.readdirSync(d)){const p=path.join(d,f); if(fs.statSync(p).isDirectory())walk(p); else if(p.endsWith('.class'))R.defineClass(T.parseClass(new Uint8Array(fs.readFileSync(p))));}}
walk(dir);
const call=(n,d,a)=>{try{return js(R.invokeStatic('n5/N5',n,d,a))}catch(e){return 'HOST THROW '+(e&&e.__cls?e.__cls:'')+' '+(e&&e.stack||'')}};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function steps(ms){const t0=Date.now();while(Date.now()-t0<ms){if(!R._bgActiveFiber&&R.hasBackgroundWork&&R.hasBackgroundWork()){R._bgSteppingFromMain=!0;try{R.stepBackgroundThreads(4)}finally{R._bgSteppingFromMain=!1}}await sleep(10)}}
(async()=>{
  let srv=null;
  if(NET){srv=cp.spawn(process.execPath,[path.join(__dirname,'..','..','NET4-async-futures','tools','mock.js')],{env:Object.assign({},process.env,{ELECTRON_RUN_AS_NODE:'1'}),stdio:['pipe','pipe','inherit']});
    const port=await new Promise(res=>{let b='';srv.stdout.on('data',d=>{b+=d;const m=/PORT (\d+)/.exec(b);if(m)res(+m[1])})});
    console.log(call('startNet','(Ljava/lang/String;)Ljava/lang/String;',[R.newString?R.newString('http://127.0.0.1:'+port):'http://127.0.0.1:'+port]));
    await steps(150);}
  for(const m of [0,1,2]) console.log('mode '+m+': '+call('go','(I)Ljava/lang/String;',[m]));
  console.log(call('startInFiber','()Ljava/lang/String;',[])); await steps(3000); console.log('inFiber: '+call('inFiberResult','()Ljava/lang/String;',[]));
  if(NET){await steps(4000); console.log(call('netResult','()Ljava/lang/String;',[])); srv.stdin.end(); srv.kill();}
  console.log('net lines: '+infos.filter(s=>/\[net\]/.test(s)).join(' | '));
  console.log('stubs: '+warns.filter(s=>/Soft-stub/.test(s)).map(s=>s.replace(/.*class: /,'')).join(', '));
  process.exit(0);
})();



