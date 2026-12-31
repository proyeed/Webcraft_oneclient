// Checks the BUILT scratch translator / slot 4: OPT1 text present once, identical to gap.js, and the built _wcGsonGap
// (cut from the translator) behaves like the tested copy. usage: node t330built.js <extract dir>
const fs=require('fs'),path=require('path'),{GAP,LINE}=require('./gap.js');const X=process.argv[2];
const tr=fs.readFileSync(path.join(X,'jvm','js_translator.js'),'utf8'),s4=fs.readFileSync(path.join(X,'boot','slot4.bin'),'utf8');
let p=0,f=0;const ok=(c,m)=>{c?p++:f++;console.log((c?'ok   ':'FAIL ')+m)};
const cnt=(s,x)=>s.split(x).length-1;
ok(cnt(tr,GAP)===1,'translator holds _wcGsonGap x1');
ok(cnt(tr,'var gv=t._wcGsonGap(n,r.name,i+a.d);if(gv)return Ba.kind=2,Ba.jsFn=gv,Ba;')===1,'resolver call x1');
ok(cnt(tr,'var gv0=this._wcGsonGap(e,t,a+i);if(gv0)return gv0.apply(e,r||[]);')===1,'_stubReturn call x1');
ok(tr.indexOf('var gv=t._wcGsonGap')<tr.indexOf('t._engine.lacks(n,i+a.d)',tr.indexOf('var gv=t._wcGsonGap')),'resolver asks before the lacks line');
ok(cnt(s4,LINE)===1,'slot 4 holds the [OPT1] line x1');
ok(s4.indexOf(LINE)<s4.indexOf('var __s8k="mc:/options.txt"'),'[OPT1] wrapper sits before S8-213');
try{new Function(s4);ok(true,'slot 4 parses')}catch(e){ok(false,'slot 4 parses: '+e.message)}
console.log((f?'FAILED ':'ALL PASS ')+p+' passed, '+f+' failed');process.exitCode=f?1:0;
