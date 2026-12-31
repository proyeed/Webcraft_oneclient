()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,200);try{const rt=__minecraftEngineSite.engine.runtime;const c=rt.__bridgeCtx;const nc=rt.nativeClasses;
const MSS='com/mojang/authlib/minecraft/MinecraftSessionService',SS='com/mojang/authlib/minecraft/SessionService',U='net/minecraft/client/User';
const st=()=>({fn:typeof rt._pp2SessionService,ncU:!!(nc&&nc.get(U)),ncMSS:!!(nc&&nc.get(MSS)),ncSS:!!(nc&&nc.get(SS)),ndU:!!(c.nativeDefs&&c.nativeDefs[U]),ndMSS:!!(c.nativeDefs&&c.nativeDefs[MSS]),ndSS:!!(c.nativeDefs&&c.nativeDefs[SS])});
o.before=st();o.mat=typeof c._materializeLazyMc;o.lazyRes=typeof c.regLazyResolver;o.ctxKeys=Object.keys(c).length;o.ctxFnKeys=Object.keys(c).filter(k=>/lazy|materi|resolver/i.test(k));
if(typeof c._materializeLazyMc==='function'){for(const n of [U,MSS,SS]){try{o['m_'+n.split('/').pop()]=String(c._materializeLazyMc(n))}catch(e){o['mErr_'+n.split('/').pop()]=E(e)}}}
o.after=st();
}catch(e){o.err=E(e)}return o}
