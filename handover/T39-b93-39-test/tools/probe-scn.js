()=>{const out={};try{const rt=__minecraftEngineSite.engine.runtime;
const gs=(c,f,d)=>{for(const k of ['getStatic','getStaticField']){if(typeof rt[k]==='function')return rt[k](c,f,d)}throw 'no getStatic'};
const L='org/polyfrost/polyplus/client/lobby/LobbyScene',P='org/polyfrost/polyplus/client/gui/panorama/CustomPanorama',M='net/minecraft/client/Minecraft';
const tr=(k,f)=>{try{out[k]=f()}catch(e){out[k+'Err']=String(e&&(e.message||e)).slice(0,160)}};
tr('showing',()=>rt.invokeStatic(L,'showing','()Z',[]));
tr('terrainActive',()=>rt.invokeStatic(L,'terrainActive','()Z',[]));
tr('hasRealPlayer',()=>rt.invokeStatic(L,'hasRealPlayer','()Z',[]));
tr('ownsFrame',()=>rt.invokeStatic(L,'ownsFrame','()Z',[]));
tr('entry',()=>{const e=gs(L,'currentEntry','Lorg/polyfrost/polyplus/client/lobby/LobbySceneEntry;');return e?String(rt.invokeVirtual(e,'getId','()Ljava/lang/String;',[])):null});
tr('session',()=>!!gs(L,'session','Lorg/polyfrost/polyplus/client/lobby/LobbySession;'));
tr('cubeMapReady',()=>gs(P,'cubeMapReady','Z'));
tr('overlayReady',()=>gs(P,'overlayReady','Z'));
tr('screen',()=>{const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');return s&&s.__cls});
}catch(e){out.err=String(e&&(e.message||e)).slice(0,200)}return out}
