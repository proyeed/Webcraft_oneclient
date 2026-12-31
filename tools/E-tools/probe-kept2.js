()=>{try{
// Test probe: did Mixin apply PolyCompose's kept-meshes mixin to GuiRenderer? (plugin's APPLIED set, merged handler names)
const rt=__minecraftEngineSite.engine.runtime,out={};
try{const s=rt.getStatic("org/polyfrost/compose/minecraft/PolyComposeMixinPlugin","APPLIED","Ljava/util/Set;");const a=[];const it=rt.invokeInterface(s,"java/util/Set","iterator","()Ljava/util/Iterator;",[]);
while(rt.invokeInterface(it,"java/util/Iterator","hasNext","()Z",[]))a.push(String(rt.invokeInterface(it,"java/util/Iterator","next","()Ljava/lang/Object;",[])));out.applied=a}catch(e){out.appliedErr=String(e).slice(0,200)}
try{const d=rt._resolveClassNoInit("net/minecraft/client/gui/render/GuiRenderer");out.handlers=Object.keys(d.methodDefs||{}).filter(k=>/polycompose|kept/i.test(k)).slice(0,40);out.methodsN=Object.keys(d.methodDefs||{}).length}catch(e){out.defErr=String(e).slice(0,200)}
try{const V=rt._modLoader&&rt._modLoader.mixins;out.targetsKept=V&&V.mixinsTargeting?V.mixinsTargeting("net/minecraft/client/gui/render/GuiRenderer"):null;out.dropped=V&&V.dropped?V.dropped.filter(x=>/polycompose/i.test(JSON.stringify(x))).map(x=>JSON.stringify(x).slice(0,300)):null}catch(e){out.vErr=String(e).slice(0,200)}
console.log("[E6-kept2] "+JSON.stringify(out));return{logged:true}}catch(e){return{err:String(e).slice(0,300)}}}
