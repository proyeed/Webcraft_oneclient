// NET5: Java CompletableFuture chains (RegistryDataLoader, reload-listener barrier, supplyAsync/thenApply; on the
// caller, inside supplyAsync(..., Tracing record executor) and inside pool fibers) plus three network tasks (NET3
// submit, NET4 runAsync, NET4 supplyAsync(pool).thenCompose), run on a REAL Webcraft runtime (createRuntime) of each
// translator through run5.js. Pass = same chain output as the translator without 740, all 3 network tasks moved and
// answered, and the gate created no class stub that the old runtime does not create.
// usage: t740b-real.js <old translator> <translator under test> [more under test...]
const cp=require('child_process'),path=require('path');
const run=f=>cp.execFileSync(process.execPath,[path.join(__dirname,'..','work','run5.js'),f,path.join(__dirname,'..','work','java','out'),'--net'],{env:Object.assign({},process.env,{ELECTRON_RUN_AS_NODE:'1',STUBTRACE:''}),maxBuffer:1<<26}).toString();
const pick=(s,re)=>(s.match(re)||[])[1]||'';
const parse=s=>({chains:s.split('\n').filter(l=>/^mode |^inFiber/.test(l)).join('\n'),net:pick(s,/^(A=.*)$/m),moved:(pick(s,/^net lines: (.*)$/m).match(/-> background fiber/g)||[]).length,stubs:pick(s,/^stubs: (.*)$/m).trim()});
const old=parse(run(process.argv[2])); let bad=0;
console.log('old: stubs ['+old.stubs+'] moved '+old.moved);
for(const f of process.argv.slice(3)){const r=parse(run(f)); const c=[
  ['chains equal old (values, thenCompose results, barrier wait)',r.chains===old.chains&&/rdl=/.test(r.chains)&&!/threw|null/.test(r.chains)],
  ['3 network tasks moved to fibers and answered',r.moved===3&&/A=bytes:3000 B=bytes:3000 C=bytes:3000\+composed/.test(r.net)],
  ['gate created no new class stub (old ['+old.stubs+'], this ['+r.stubs+'])',r.stubs===old.stubs]];
  console.log('== '+path.basename(f)); for(const [m,ok] of c){console.log((ok?'ok   ':'FAIL ')+m); ok||bad++}}
console.log(bad?'RESULT: '+bad+' failed check(s)':'RESULT: all checks pass');
