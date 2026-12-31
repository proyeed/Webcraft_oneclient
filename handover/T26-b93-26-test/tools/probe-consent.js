()=>{const out={};try{const rt=__minecraftEngineSite.engine.runtime;const P='org/polyfrost/polyplus/privacy/PrivacyConsent';
try{out.allows=rt.invokeStatic(P,'allowsOnlineServices','()Z',[])}catch(e){out.allowsErr=String(e&&(e.message||e)).slice(0,160)}
let inst=null;for(const f of ['getStatic','getStaticField']){if(!inst&&typeof rt[f]==='function'){try{inst=rt[f](P,'INSTANCE','L'+P+';')}catch(e){out[f+'Err']=String(e&&(e.message||e)).slice(0,120)}}}
if(inst){try{out.needsPrompt=rt.invokeVirtual(inst,'needsPrompt','()Z',[])}catch(e){out.npErr=String(e&&(e.message||e)).slice(0,160)}
try{const s=rt.invokeVirtual(inst,'state','()Lorg/polyfrost/polyplus/privacy/PrivacyConsent$State;',[]);out.state=s?String(rt.invokeVirtual(s,'name','()Ljava/lang/String;',[])):null}catch(e){out.stErr=String(e&&(e.message||e)).slice(0,160)}}
else out.noInstance=Object.keys(rt).filter(k=>/static/i.test(k)).slice(0,10);
for(const p of ['/polyplus/privacy.json','polyplus/privacy.json']){try{const s=rt.newInstance('java/io/FileInputStream','(Ljava/lang/String;)V',[p]);const b=rt.invokeVirtual(s,'readAllBytes','()[B',[]);rt.invokeVirtual(s,'close','()V',[]);const u=b instanceof Uint8Array?b:Uint8Array.from(b||[],v=>v&255);out['file:'+p]=new TextDecoder().decode(u).slice(0,300);break}catch(e){out['fileErr:'+p]=String(e&&(e.message||e)).slice(0,120)}}
}catch(e){out.err=String(e&&(e.message||e)).slice(0,200)}return out}
