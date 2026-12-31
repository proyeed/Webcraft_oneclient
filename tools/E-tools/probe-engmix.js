()=>{try{
// Test probe: what Webcraft's engine knows about mixins on engine-run classes (hook slots, dormant hooks, applied replacements).
const rt=__minecraftEngineSite.engine.runtime,E=rt&&rt._engine,out={};if(!E)return{err:"no engine on runtime"};
const M=E.mixins;out.mixinKeys=M?Object.keys(M):null;
const d=(v)=>{try{if(v==null)return null;if(Array.isArray(v))return{arr:v.length,sample:v.slice(0,6).map(x=>typeof x==="object"?JSON.stringify(x).slice(0,300):String(x))};if(v instanceof Map||v instanceof Set)return{size:v.size,sample:[...v].slice(0,6).map(x=>JSON.stringify(x).slice(0,300))};if(typeof v==="object"){const k=Object.keys(v);return{keys:k.length,sample:k.slice(0,12)}}return String(v).slice(0,200)}catch(e){return"?"}};
if(M)for(const k of Object.keys(M))out["m."+k]=d(M[k]);
// every entry of the engine's mixin stats lists that names GuiRenderer / GuiRenderState
const f=(v)=>{try{const a=Array.isArray(v)?v:v instanceof Set||v instanceof Map?[...v]:v&&typeof v==="object"?Object.keys(v):[];return a.map(x=>typeof x==="object"?JSON.stringify(x):String(x)).filter(s=>/GuiRender(er|State)[^A-Za-z$]/.test(s)).slice(0,40).map(s=>s.slice(0,260))}catch(e){return["?"]}};
if(M)for(const k of Object.keys(M)){const r=f(M[k]);r.length&&(out["gui."+k]=r)}
const G="net/minecraft/client/gui/render/GuiRenderer";
out.ownRender=typeof E.own==="function"?!!E.own(G,"render(Lnet/minecraft/client/gui/render/state/GuiRenderState;)V"):null;
out.engineKeys=Object.keys(E).slice(0,80);
try{const u=M&&M.unhooked;out.unhookedGui=Array.isArray(u)?u.filter(x=>/GuiRender/.test(JSON.stringify(x))).map(x=>JSON.stringify(x).slice(0,300)):null;
const w=M&&M.whole;out.wholeGui=Array.isArray(w)?w.filter(x=>/GuiRender/.test(String(x))).slice(0,40):null;
const p=M&&M.placed;out.placedAll=Array.isArray(p)?p.map(x=>JSON.stringify(x).slice(0,200)):null;
const dm=M&&M.dormant;out.dormantGui=Array.isArray(dm)?dm.filter(x=>/GuiRender/.test(String(x))):null;out.dormantN=dm&&dm.length}catch(e){out.listErr=String(e)}
console.log("[E6-engmix] "+JSON.stringify(out));return{logged:true,keys:Object.keys(out).length}}catch(e){return{err:String(e&&e.stack||e).slice(0,500)}}}
