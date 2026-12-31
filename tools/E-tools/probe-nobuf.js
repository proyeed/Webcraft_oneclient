()=>{
// E7 test probe: install a bufferSubData watch that records the JS stack when no buffer is bound to the target
// (the "INVALID_OPERATION: bufferSubData: no buffer" warnings that appear once PolyCompose's kept meshes apply).
const W=self.WebGL2RenderingContext;if(!W)return{err:'no WebGL2'};
if(!self.__e7nb){self.__e7nb={n:0,ok:0,stacks:{}};const o=W.prototype.bufferSubData;
 W.prototype.bufferSubData=function(t){try{const b=t===this.ARRAY_BUFFER?this.ARRAY_BUFFER_BINDING:t===this.ELEMENT_ARRAY_BUFFER?this.ELEMENT_ARRAY_BUFFER_BINDING:t===this.UNIFORM_BUFFER?this.UNIFORM_BUFFER_BINDING:t===this.COPY_WRITE_BUFFER?this.COPY_WRITE_BUFFER_BINDING:t===this.COPY_READ_BUFFER?this.COPY_READ_BUFFER_BINDING:0;
  if(b&&!this.getParameter(b)){const S=self.__e7nb;S.n++;const a=arguments,d=a[2],k='target '+(t===this.UNIFORM_BUFFER?'UNIFORM':t===this.ARRAY_BUFFER?'ARRAY':t===this.ELEMENT_ARRAY_BUFFER?'ELEMENT':t===this.COPY_WRITE_BUFFER?'COPY_WRITE':t)+' off '+a[1]+' len '+(d&&d.byteLength)+(a.length>3?' srcOff '+a[3]+' n '+a[4]:'');S.stacks[k]=(S.stacks[k]||0)+1}else self.__e7nb.ok++}catch(e){}
  return o.apply(this,arguments)}}
const S=self.__e7nb;const top=Object.entries(S.stacks).sort((a,b)=>b[1]-a[1]).slice(0,4);
console.log('[E7-nobuf] '+JSON.stringify({n:S.n,ok:S.ok,top}));return{n:S.n,ok:S.ok,kinds:Object.keys(S.stacks).length}}
