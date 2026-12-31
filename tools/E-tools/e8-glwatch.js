// E8 test-only init probe (harness E_INIT): watches WebGL buffers from page start, to see whether the UNIFORM buffers that
// later fail with "bufferSubData: no buffer" were deleted at WebGL level (and when, next to which other deletes), or are
// still alive while Webcraft binds null for their handle. Read with self.__e8gl.dump() (ET\probe-glwatch.js).
(()=>{const W=self.WebGL2RenderingContext;if(!W||self.__e8gl)return;const t0=performance.now(),T=()=>Math.round(performance.now()-t0)/1000;
const P=W.prototype,oC=P.createBuffer,oD=P.deleteBuffer,oB=P.bindBuffer,oBD=P.bufferData,oS=P.bufferSubData;
const info=new WeakMap,all=[],dels=[],S={created:0,deleted:0,fails:0,firstFail:null,failIds:{},nullBinds:0,deadBinds:0,firstNullBind:null};
const bound=g=>{try{return g.getParameter(g.UNIFORM_BUFFER_BINDING)}catch(e){return null}};
P.createBuffer=function(){const b=oC.apply(this,arguments);if(b){const i={id:++S.created,t:T(),sizes:{},uw:{}};info.set(b,i);all.length<20000&&all.push(i)}return b};
P.deleteBuffer=function(b){const i=b&&info.get(b);if(i&&!i.del){i.del=T();S.deleted++;dels.length<20000&&dels.push({id:i.id,t:i.del,made:i.t,uw:Object.keys(i.uw).join('/'),size:i.size,usage:i.usage})}return oD.apply(this,arguments)};
P.bindBuffer=function(t,b){if(t===this.UNIFORM_BUFFER){if(!b){S.nullBinds++;S.firstNullBind==null&&(S.firstNullBind=T())}else{const i=info.get(b);i&&i.del&&S.deadBinds++}this.__e8lu=b}return oB.apply(this,arguments)};
P.bufferData=function(t,d,u){if(t===this.UNIFORM_BUFFER){const b=bound(this),i=b&&info.get(b);if(i){i.size=typeof d==='number'?d:d&&d.byteLength;i.usage=u;if(i.size>4e6&&(S.bigStacks||(S.bigStacks=[])).length<3)S.bigStacks.push({t:T(),size:i.size,stack:(()=>{const o=Error.stackTraceLimit;Error.stackTraceLimit=400;const st=String(new Error().stack);Error.stackTraceLimit=o;return st.split('\n').map(x=>x.trim()).filter(x=>/jvm__\d+|\[as \w+\]/.test(x)).map(x=>(/jvm__\d+/.exec(x)||[x.slice(0,60)])[0]).slice(0,80)})()})}}return oBD.apply(this,arguments)};
P.bufferSubData=function(t,o,d,so,n){if(t===this.UNIFORM_BUFFER){const b=bound(this),len=n!=null?n:d&&d.byteLength;
 if(b){const i=info.get(b);i&&(i.uw[len]=(i.uw[len]||0)+1,i.lastW=T())}
 else{S.fails++;S.firstFail==null&&(S.firstFail=T());S.failIds[len]=(S.failIds[len]||0)+1}}return oS.apply(this,arguments)};
self.__e8gl={dump(){const ff=S.firstFail,small=all.filter(i=>i.uw[48]||i.uw[64]).slice(0,30).map(i=>({id:i.id,made:i.t,del:i.del||null,uw:i.uw,size:i.size,usage:i.usage,lastW:i.lastW}));
 const near=ff==null?[]:dels.filter(d=>Math.abs(d.t-ff)<3).slice(0,40);
 return{now:T(),...S,bigStacks:S.bigStacks||[],small,deletesNearFirstFail:near,deletesTotal:dels.length}}}})();
