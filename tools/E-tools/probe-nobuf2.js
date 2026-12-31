()=>{
// E8 test probe: for each UNIFORM bufferSubData that finds no buffer bound, record what the last bindBuffer on that target
// passed (null / a deleted buffer / a live one), how that buffer was made (bufferData size+usage, or never sized), and the
// floats written, to tell a dead GL handle from a bind that never reached WebGL, and to name the writer by its data.
const W=self.WebGL2RenderingContext;if(!W)return{err:'no WebGL2'};
if(!self.__e8nb){const S=self.__e8nb={n:0,ok:0,kinds:{},samples:[],binds:0,nullBinds:0,deleted:0,ubb:0};const del=new WeakSet,info=new WeakMap,last={};
 const P=W.prototype,oB=P.bindBuffer,oD=P.deleteBuffer,oBD=P.bufferData,oS=P.bufferSubData,oBB=P.bindBufferBase,oBR=P.bindBufferRange;
 P.bindBuffer=function(t,b){S.binds++;if(t===this.UNIFORM_BUFFER){last.u={b,at:S.binds};if(!b)S.nullBinds++}return oB.apply(this,arguments)};
 P.bindBufferBase=function(t,i,b){if(t===this.UNIFORM_BUFFER){S.ubb++;last.u={b,at:S.binds,via:'base'}}return oBB.apply(this,arguments)};
 P.bindBufferRange=function(t,i,b){if(t===this.UNIFORM_BUFFER){S.ubb++;last.u={b,at:S.binds,via:'range'}}return oBR.apply(this,arguments)};
 P.deleteBuffer=function(b){if(b){del.add(b);S.deleted++}return oD.apply(this,arguments)};
 P.bufferData=function(t,d,u){try{const b=this.getParameter(t===this.UNIFORM_BUFFER?this.UNIFORM_BUFFER_BINDING:t===this.ARRAY_BUFFER?this.ARRAY_BUFFER_BINDING:t===this.COPY_WRITE_BUFFER?this.COPY_WRITE_BUFFER_BINDING:this.ELEMENT_ARRAY_BUFFER_BINDING);
  b&&info.set(b,{size:typeof d==='number'?d:d&&d.byteLength,usage:u,t})}catch(e){}return oBD.apply(this,arguments)};
 P.bufferSubData=function(t,o,d,so,n){try{if(t===this.UNIFORM_BUFFER){const cur=this.getParameter(this.UNIFORM_BUFFER_BINDING);
  if(!cur){S.n++;const L=last.u,b=L&&L.b;const kind=!L?'never bound':!b?'bound null'+(L.via?' via '+L.via:''):del.has(b)?'bound deleted':!this.isBuffer(b)?'bound not-a-buffer':'bound live then unbound';
   const inf=b&&info.get(b);const k=kind+' | '+(inf?'made size '+inf.size+' usage '+inf.usage:'no bufferData seen')+' | n '+n;S.kinds[k]=(S.kinds[k]||0)+1;
   if(S.samples.length<6&&d&&d.buffer){try{const f=new Float32Array(d.buffer,(d.byteOffset||0)+(so||0)*(d.BYTES_PER_ELEMENT||1),Math.min(16,(n||d.byteLength)/4|0));S.samples.push({k,f:Array.from(f).map(x=>+x.toFixed(4))})}catch(e){S.samples.push({k,err:String(e).slice(0,80)})}}}
  else S.ok++}}catch(e){}return oS.apply(this,arguments)}}
const S=self.__e8nb;console.log('[E8-nobuf] '+JSON.stringify(S));return{n:S.n,ok:S.ok,kinds:Object.keys(S.kinds).length,nullBinds:S.nullBinds}}
