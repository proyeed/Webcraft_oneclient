()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,240)+(e&&e.__cls?' cls='+e.__cls:'');try{const rt=__minecraftEngineSite.engine.runtime;o.fn=typeof rt._pp2SessionService;o.keys=Object.keys(rt).filter(k=>/pp2|sessionService/i.test(k));o.ctx=!!rt.__bridgeCtx;o.ctxSame=rt.__bridgeCtx?rt.__bridgeCtx.rt===rt:null;
const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);
try{const s=rt.invokeVirtual(mc,'services','()Lnet/minecraft/server/Services;',[]);o.svc=s&&String(s.__cls);o.svcE=s&&s.__e!==undefined;
for(const d of ['()Lcom/mojang/authlib/minecraft/SessionService;','()Lcom/mojang/authlib/minecraft/MinecraftSessionService;']){try{const ss=rt.invokeVirtual(s,'sessionService',d,[]);o['ss'+d.length]=ss?String(ss.__cls):null}catch(e){o['ssErr'+d.length]=E(e)}}}catch(e){o.svcErr=E(e)}
try{const C=rt._resolveClassNoInit?rt._resolveClassNoInit('net/minecraft/server/Services'):null;o.md=C&&C.methodDefs?Object.keys(C.methodDefs).filter(k=>k.startsWith('sessionService')):null}catch(e){o.mdErr=E(e)}
}catch(e){o.err=E(e)}return o}
