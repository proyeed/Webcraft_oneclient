()=>{const o={};const E=e=>{try{return String(e&&(e.message||e)).slice(0,300)+(e&&e.__cls?' cls='+e.__cls:'')}catch(x){return 'err'}};try{const rt=__minecraftEngineSite.engine.runtime;const M='net/minecraft/client/Minecraft';
const gs=(c,f,d)=>{for(const k of ['getStatic','getStaticField']){if(typeof rt[k]==='function')return rt[k](c,f,d)}throw 'no getStatic'};
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const scr=()=>{const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');return s&&s.__cls};
o.before=scr();const P='org/polyfrost/polyplus/client/gui/PolyPlusOneConfigIntegration';
try{const i=gs(P,'INSTANCE','L'+P+';');rt.invokeVirtual(i,'openSettingsReturning','()V',[]);o.called=1}catch(e){o.callErr=E(e)}
o.after=scr();
try{const U='org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen';const u=rt.invokeStatic(U,'minimal','()L'+U+';',[]);o.minimal=u&&u.__cls;
rt.invokeVirtual(mc,'setScreen','(Lnet/minecraft/client/gui/screens/Screen;)V',[u]);o.afterSet=scr()}catch(e){o.setErr=E(e)}
}catch(e){o.err=E(e)}return o}
