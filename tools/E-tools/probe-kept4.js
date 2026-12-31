()=>{const out={};const rt=__minecraftEngineSite.engine.runtime;const S=s=>{try{return s==null?null:rt.asJsString(s)}catch(e){return 'ERR '+e}};
// E7 test probe: what Mixin's own PolyCompose configs hold for GuiRenderer / GuiRenderState (prepared, pending, per-target lists).
const J=s=>rt.newString?rt.newString(s):s;
const step=(k,f)=>{try{out[k]=f()}catch(e){out[k]='ERR '+String(e&&(e.stack||e.message)||e).slice(0,400)}};
const P='org/spongepowered/asm/mixin/';
const list=l=>{const r=[];if(!l)return r;const it=rt.invokeInterface(l,'java/util/Collection','iterator','()Ljava/util/Iterator;',[]);
 while(rt.invokeInterface(it,'java/util/Iterator','hasNext','()Z',[]))r.push(rt.invokeInterface(it,'java/util/Iterator','next','()Ljava/lang/Object;',[]));return r};
const TARGETS=['net.minecraft.client.gui.render.GuiRenderer','net.minecraft.client.renderer.state.gui.GuiRenderState','net.minecraft.client.gui.render.state.GuiRenderState'];
const II=P+'extensibility/IMixinInfo';
const info=m=>{const e={n:S(rt.invokeInterface(m,II,'getName','()Ljava/lang/String;',[]))};
 try{e.t=list(rt.invokeInterface(m,II,'getTargetClasses','()Ljava/util/List;',[])).map(S)}catch(x){e.t='ERR '+String(x).slice(0,150)}
 try{e.ph=S(rt.invokeVirtual(rt.invokeInterface(m,II,'getPhase','()L'+P+'MixinEnvironment$Phase;',[]),'toString','()Ljava/lang/String;',[]))}catch(x){}
 return e};
let cfgs=[];
step('configs',()=>{cfgs=list(rt.getStatic('net/minecraft/client/web/mixin/WebMixin','CONFIGS','Ljava/util/List;'));return cfgs.length});
step('compose',()=>{const r=[];for(const c of cfgs){const ic=c;
 const name=S(rt.invokeInterface(ic,P+'extensibility/IMixinConfig','getName','()Ljava/lang/String;',[]));if(name.indexOf('polycompose')<0)continue;
 const e={name,cls:ic.__cls};
 try{e.targets=list(rt.invokeInterface(ic,P+'extensibility/IMixinConfig','getTargets','()Ljava/util/Set;',[])).map(S).filter(t=>/GuiRender/.test(t))}catch(x){e.targets='ERR '+x}
 for(const t of TARGETS){try{e['for '+t]=list(rt.invokeVirtual(ic,'getMixinsFor','(Ljava/lang/String;)Ljava/util/List;',[J(t)])).map(m=>S(rt.invokeInterface(m,II,'getClassName','()Ljava/lang/String;',[])))}catch(x){e['for '+t]='ERR '+String(x).slice(0,200)}}
 for(const f of ['mixins','pendingMixins']){try{e[f]=list(rt.getField(ic,ic.__cls,f,'Ljava/util/List;')).map(info)}catch(x){e[f]='ERR '+String(x).slice(0,200)}}
 for(const f of ['mixinClasses','mixinClassesClient','mixinClassesServer']){try{e[f]=list(rt.getField(ic,ic.__cls,f,'Ljava/util/List;')).map(S)}catch(x){e[f]='ERR '+String(x).slice(0,120)}}
 try{e.unhandled=list(rt.getField(ic,ic.__cls,'unhandledTargets','Ljava/util/Set;')).map(S).filter(t=>/GuiRender/.test(t))}catch(x){e.unhandled='ERR '+String(x).slice(0,120)}
 try{e.plugin=list(rt.invokeInterface(rt.invokeInterface(ic,P+'extensibility/IMixinConfig','getPlugin','()L'+P+'extensibility/IMixinConfigPlugin;',[]),P+'extensibility/IMixinConfigPlugin','getMixins','()Ljava/util/List;',[])).map(S)}catch(x){e.plugin='ERR '+String(x).slice(0,200)}
 r.push(e)}return r});
console.log('[E7-kept4] '+JSON.stringify(out));
return {logged:true,configs:out.configs}}
