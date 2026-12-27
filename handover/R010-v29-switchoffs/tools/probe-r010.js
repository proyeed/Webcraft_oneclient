()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,160);try{const rt=__minecraftEngineSite.engine.runtime;
const gs=(c,f,d)=>{for(const k of ['getStatic','getStaticField']){if(typeof rt[k]==='function')return rt[k](c,f,d)}throw 'no getStatic'};
const X='me/decce/ixeris/core/Ixeris';
try{o.sdlInit=gs(X,'sdlInitialized','Z')}catch(e){o.sdlInitErr=E(e)}
try{o.glfwInit=gs(X,'glfwInitialized','Z')}catch(e){o.glfwInitErr=E(e)}
try{const t=gs(X,'mainThread','Ljava/lang/Thread;');o.mainThread=t?String(rt.invokeVirtual(t,'getName','()Ljava/lang/String;',[])):null}catch(e){o.mainThreadErr=E(e)}
try{const h=rt.invokeStatic(X,'getEventHandler','()Lme/decce/ixeris/core/EventHandler;',[]);o.handler=h&&h.__cls}catch(e){o.handlerErr=E(e)}
try{const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);
const sm=rt.invokeVirtual(mc,'getSoundManager','()Lnet/minecraft/client/sounds/SoundManager;',[]);
const se=rt.getField(sm,'net/minecraft/client/sounds/SoundManager','soundEngine','Lnet/minecraft/client/sounds/SoundEngine;');
const ex=rt.getField(se,'net/minecraft/client/sounds/SoundEngine','executor','Lnet/minecraft/client/sounds/SoundEngineExecutor;');
const th=rt.invokeVirtual(ex,'getThread','()Ljava/lang/Thread;',[]);o.rslsThread=th?String(rt.invokeVirtual(th,'getName','()Ljava/lang/String;',[])):null;
try{o.rslsOffthread=rt.invokeVirtual(sm,'rsls$shouldRunOffthread','()Z',[])}catch(e){o.rslsOffErr=E(e)}}catch(e){o.rslsErr=E(e)}
try{o.inEarlyDisplay=gs(X,'inEarlyDisplay','Z')}catch(e){o.inEarlyErr=E(e)}
try{o.isPoT1024=rt.invokeStatic('org/lwjgl/system/MathUtil','mathIsPoT','(I)Z',[1024]);o.roundPoT1000=rt.invokeStatic('org/lwjgl/system/MathUtil','mathRoundPoT','(I)I',[1000])}catch(e){o.mathErr=E(e)}
try{const IF='net/raphimc/immediatelyfast/ImmediatelyFast',C='net/raphimc/immediatelyfast/feature/core/ImmediatelyFastConfig';let c=null;
for(const d of ['Lnet/raphimc/immediatelyfast/feature/core/ImmediatelyFastConfig;','Lnet/raphimc/immediatelyfast/ImmediatelyFastConfig;']){try{c=gs(IF,'config',d);if(c){o.ifCfgCls=c.__cls;break}}catch(e){}}
if(c){o.ifFont=rt.getField(c,c.__cls,'font_atlas_size','I');o.ifMap=rt.getField(c,c.__cls,'map_atlas_size','I')}}catch(e){o.ifErr=E(e)}
}catch(e){o.err=E(e)}return o}
