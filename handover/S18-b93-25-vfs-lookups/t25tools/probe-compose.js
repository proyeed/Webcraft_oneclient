()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,300);try{const rt=__minecraftEngineSite.engine.runtime;
const gs=(c,f,d)=>{for(const k of ['getStatic','getStaticField']){if(typeof rt[k]==='function')return rt[k](c,f,d)}throw 'no getStatic'};
const C='org/polyfrost/compose/minecraft/screen/ComposeSupport';
try{const i=gs(C,'INSTANCE','L'+C+';');const r=rt.invokeVirtual(i,'unavailableReason','()Ljava/lang/String;',[]);o.reason=r==null?null:String(rt.invokeVirtual(r,'toString','()Ljava/lang/String;',[]));
for(const m of ['isAvailable','getAvailable','available']){try{o[m]=rt.invokeVirtual(i,m,'()Z',[])}catch(e){}}}catch(e){o.err1=E(e)}
}catch(e){o.err=E(e)}return o}
