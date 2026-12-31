()=>{try{const rt=__minecraftEngineSite.engine.runtime,M='net/minecraft/client/Minecraft';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]),s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');
const lv=rt.getField(mc,M,'level','Lnet/minecraft/client/multiplayer/ClientLevel;'),pl=rt.getField(mc,M,'player','Lnet/minecraft/client/player/LocalPlayer;');
let fps=null,gt=null,pos=null;try{fps=rt.invokeStatic(M,'getFps','()I',[])}catch(e){}
try{gt=lv?Number(rt.invokeVirtual(lv,'getGameTime','()J',[])):null}catch(e){}
try{if(pl){const E='net/minecraft/world/entity/Entity';pos=[rt.invokeVirtual(pl,'getX','()D',[]),rt.invokeVirtual(pl,'getY','()D',[]),rt.invokeVirtual(pl,'getZ','()D',[])].map(v=>Math.round(v*10)/10)}}catch(e){}
return {t:Math.round(performance.now()/100)/10,screen:s?s.__cls:null,level:!!lv,player:!!pl,fps,gameTime:gt,pos}}catch(e){return {err:String(e).slice(0,200)}}}
