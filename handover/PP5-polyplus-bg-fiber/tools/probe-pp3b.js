()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,200);try{const rt=__minecraftEngineSite.engine.runtime;const c=rt.__bridgeCtx;o.ctxKeys=Object.keys(c).filter(k=>/pp2|session|^rt$/i.test(k));o.ctxFn=typeof c._pp2SessionService;
const nc=rt.nativeClasses;o.nc=!!nc;if(nc){const s=nc.get('net/minecraft/server/Services');o.svcNative=s?Object.keys(s.methods||{}).filter(k=>/session/i.test(k)):null;o.svcNativeFlags=s?{fallbackOnly:!!s.fallbackOnly}:null;
const m=nc.get('com/mojang/authlib/minecraft/MinecraftSessionService');o.mss=m?Object.keys(m.methods||{}):null;const j=m&&m.methods&&m.methods.joinServer;o.joinWaits=j?!!j.__waits:null;o.joinSrc=j?String(j).slice(0,120):null;
const ss=nc.get('com/mojang/authlib/minecraft/SessionService');o.ss=ss?{methods:Object.keys(ss.methods||{}),ifaces:ss.interfaces||null,isIf:!!ss.isInterface}:null;}
const own=[];for(let p=rt;p&&own.length<3;p=Object.getPrototypeOf(p)){if(Object.prototype.hasOwnProperty.call(p,'_pp2SessionService'))own.push('has')}o.protoHas=own;
o.rtCtor=rt.constructor&&rt.constructor.name;o.frozen=Object.isFrozen(rt)||!Object.isExtensible(rt);
}catch(e){o.err=E(e)}return o}
