()=>{const rt=__minecraftEngineSite.engine.runtime,E=rt._engine,out={};
// E8 test probe: what the engine offers to name the Java method behind a JS frame (jvm__N), and to watch a method.
const src=f=>typeof f==='function'?String(f).slice(0,700):typeof f;
for(const k of ['methodOf','watchCall','preWatch','postWatch','calls','classNo','exports'])out['E.'+k]=src(E[k]);
out.rtKeys=Object.keys(rt).filter(k=>/method|name|debug|stack|frame|trace|fn/i.test(k)).slice(0,60);
const g=self.__e8gl&&self.__e8gl.dump();out.bigStacks=g?g.bigStacks:null;
try{const names={};for(const s of (out.bigStacks||[]))for(const line of s.stack){const m=/jvm__(\d+)/.exec(line);if(m&&!(m[0] in names)){let n=null;try{const r=typeof E.methodOf==='function'?E.methodOf(Number(m[1])):null;n=r?(r.cls+'.'+r.name+r.desc):null}catch(e){n='ERR '+e}
 if(n==null){const fn=self[m[0]]||rt[m[0]];n=fn?('global: '+(fn.__name||fn.name||'?')):null}names[m[0]]=n==null?null:String(n).slice(0,200)}}out.names=names;out.resolved=(out.bigStacks||[]).map(s=>({t:s.t,size:s.size,frames:s.stack.map(x=>names[x]||x)}))}catch(e){out.namesErr=String(e)}
console.log('[E8-api] '+JSON.stringify(out));return{logged:true,big:out.bigStacks?out.bigStacks.length:null}}
