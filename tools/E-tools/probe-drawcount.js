()=>{const rt=__minecraftEngineSite.engine.runtime,E=rt._engine;
// E9 test probe: WebGL draw calls issued between GuiRenderer.draw() entry and exit (engine pre/post watches, read-only),
// per call, plus KeptMeshes.byDraw size at draw() exit (before render() TAIL clears it). Also draws per animation frame.
const G='net/minecraft/client/gui/render/GuiRenderer',K='org/polyfrost/compose/minecraft/render/blaze/KeptMeshes';
if(!self.__e9d){const S=self.__e9d={draws:0,samples:[],inDraw:false,cur:0,curBytes:{},frames:0,perFrame:[],gl:0,att:{},ids:0};
 const W=self.WebGL2RenderingContext.prototype;
 for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','drawRangeElements']){const o=W[n];W[n]=function(){S.gl++;if(S.inDraw){S.cur++;try{const b=this.getParameter(this.ARRAY_BUFFER_BINDING),k=b?(b.__e9id||(b.__e9id=++S.ids)):0;S.curBytes[k]=(S.curBytes[k]||0)+1}catch(e){}}return o.apply(this,arguments)}}
 const sz=()=>{try{const m=rt.getStatic(K,'byDraw','Ljava/util/IdentityHashMap;');return m?rt.invokeVirtual(m,'size','()I',[]):-1}catch(e){return 'ERR'}};
 S.att.pre=E.preWatch(G,'draw()V',()=>{S.inDraw=true;S.cur=0;S.curBytes={}});
 S.att.post=E.postWatch(G,'draw()V',()=>{S.inDraw=false;S.draws++;S.samples.length<40&&S.samples.push({gl:S.cur,vbos:Object.keys(S.curBytes).length,byDraw:sz()})});
 let last=S.gl;const raf=()=>{S.frames++;S.perFrame.length<40&&S.perFrame.push(S.gl-last);last=S.gl;requestAnimationFrame(raf)};requestAnimationFrame(raf)}
const S=self.__e9d;const out={draws:S.draws,att:S.att,frames:S.frames,gl:S.gl,samples:S.samples.slice(-12),perFrame:S.perFrame.slice(-12)};
console.log('[E9-draws] '+JSON.stringify(out));return out}
