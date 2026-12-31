()=>{try{const rt=__minecraftEngineSite.engine.runtime;let showing=false;try{showing=!!rt.invokeStatic('org/polyfrost/polyplus/client/lobby/LobbyScene','showing','()Z',[])}catch(e){}
const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');
return {ready:showing,showing,screen:s&&s.__cls}}catch(e){return {ready:false,err:String(e&&(e.message||e)).slice(0,200)}}}
