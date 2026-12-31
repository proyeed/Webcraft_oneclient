()=>{try{
// Test probe: does Mixin's output for GuiRenderer, produced now, contain PolyCompose's kept-meshes handlers?
const rt=__minecraftEngineSite.engine.runtime,V=rt._modLoader&&rt._modLoader.mixins,E=rt._engine,G="net/minecraft/client/gui/render/GuiRenderer",out={};
const raw=E&&(E.classBytes(G)||E.officialBytes(G));out.raw=raw?raw.length:0;
let o=null;try{o=V.transform(G,raw)}catch(e){out.trErr=String(e&&(e.detailMessage||e.message)||e).slice(0,300)}
if(o){out.out=o.length;const s=new TextDecoder("latin1").decode(o);out.hasBeginFrame=s.indexOf("beginFrame")>=0;out.hasDrawKept=s.indexOf("drawKept")>=0;out.hasNoteKept=s.indexOf("noteKept")>=0;out.hasScissor=s.indexOf("targetScissorBeforeScalers")>=0}
out.early=V&&V.early?(V.early.has?V.early.has(G):null):null;out.applied=V&&V.applied?(V.applied.has?V.applied.has(G):typeof V.applied):null;
console.log("[E6-kept3] "+JSON.stringify(out));return out}catch(e){return{err:String(e).slice(0,300)}}}
