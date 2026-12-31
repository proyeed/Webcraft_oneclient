()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,220)+(e&&e.__cls?' cls='+e.__cls:'');try{const rt=__minecraftEngineSite.engine.runtime;const c=rt.__bridgeCtx;o.side=c._envSide;
const nd=c.nativeDefs;o.nd=!!nd;const MSS='com/mojang/authlib/minecraft/MinecraftSessionService',SS='com/mojang/authlib/minecraft/SessionService';
if(nd){o.ndMSS=nd[MSS]?Object.keys(nd[MSS].methods||{}):null;o.ndSS=nd[SS]?Object.keys(nd[SS].methods||{}):null;o.ndUser=nd['net/minecraft/client/User']?Object.keys(nd['net/minecraft/client/User'].methods||{}).slice(0,6):null;o.waits=nd[MSS]&&nd[MSS].methods&&nd[MSS].methods.joinServer?!!nd[MSS].methods.joinServer.__waits:null}
const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const s=rt.invokeVirtual(mc,'services','()Lnet/minecraft/server/Services;',[]);
const ss=rt.invokeVirtual(s,'sessionService','()L'+SS+';',[]);o.obj=ss&&ss.__cls;o.objJoin=typeof(ss&&ss.joinServer);o.protoKeys=ss?Object.keys(Object.getPrototypeOf(ss)).slice(0,12):null;o.same=ss===c._sessionServiceSingleton;
const U=rt.invokeStatic('java/util/UUID','randomUUID','()Ljava/util/UUID;',[]);
for(const [k,cls] of [['iSS',SS],['iMSS',MSS]]){try{rt.invokeInterface(ss,'joinServer','(Ljava/util/UUID;Ljava/lang/String;Ljava/lang/String;)V',[U,rt.newString?rt.newString('x'):'x',rt.newString?rt.newString('abc'):'abc'],cls);o[k]='returned'}catch(e){o[k]=E(e)}}
const ctxs=(globalThis.__webcraftBridge&&globalThis.__webcraftBridge.activeRuntimes)||null;o.ctxs=ctxs?ctxs.length:null;
o.g=Object.keys(globalThis).filter(k=>/bridge|runtime|pp2|pp3/i.test(k)).slice(0,20);
}catch(e){o.err=E(e)}return o}
