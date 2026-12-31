()=>{const rt=__minecraftEngineSite.engine.runtime;
// E9 test probe: count calls through GuiRenderer's JavaScript method table (a counting wrapper around each entry, same
// arguments and result) for draw, executeDrawRange and its Mixin copies, executeDraw and the drawKept handler.
const G='net/minecraft/client/gui/render/GuiRenderer';
if(!self.__e9c){const S=self.__e9c={n:{},kinds:{},err:null};
 try{const d=rt._resolveClassNoInit(G),M=d.methods||{};const want=k=>/^(draw\(|executeDraw|web\$own\$|handler\$.*drawKept|wrapMethod\$.*splitForGlass|mixinextras\$bridge)/.test(k);
  for(const k of Object.keys(M)){if(!want(k))continue;const f=M[k];S.kinds[k]=typeof f+(f&&f.__isCompiled?' compiled':'')+(f&&f.__own?' own':'');
   if(typeof f!=='function')continue;const w=function(){S.n[k]=(S.n[k]||0)+1;return f.apply(this,arguments)};for(const p of Object.keys(f))try{w[p]=f[p]}catch(e){}
   M[k]=w}
  rt._invalidateCaches&&rt._invalidateCaches(!1)}catch(e){S.err=String(e).slice(0,300)}}
const S=self.__e9c;console.log('[E9-chain] '+JSON.stringify(S));return{n:S.n,err:S.err,kinds:Object.keys(S.kinds).length}}
