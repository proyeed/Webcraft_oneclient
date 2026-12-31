()=>{try{const rt=__minecraftEngineSite.engine.runtime;
const M='net/minecraft/client/Minecraft';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);
const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');
const o=rt.invokeVirtual(mc,'getOverlay','()Lnet/minecraft/client/gui/screens/Overlay;',[]);
let showing=null;try{showing=rt.invokeStatic('org/polyfrost/polyplus/client/lobby/LobbyScene','showing','()Z',[])}catch(e){}
return {ready:!!(s&&!o&&String(s.__cls||'').indexOf('polyplus')>=0),screen:s&&s.__cls,overlay:o?(o.__cls||'yes'):null,showing}}
catch(e){return {ready:false,err:String(e&&(e.message||e)).slice(0,200)}}}
