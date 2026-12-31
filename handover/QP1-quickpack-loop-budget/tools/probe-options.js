()=>{const out={};try{const rt=__minecraftEngineSite.engine.runtime;
for(const p of ['options.txt','/options.txt']){try{const s=rt.newInstance('java/io/FileInputStream','(Ljava/lang/String;)V',[p]);const b=rt.invokeVirtual(s,'readAllBytes','()[B',[]);rt.invokeVirtual(s,'close','()V',[]);const u=b instanceof Uint8Array?b:Uint8Array.from(b||[],v=>v&255);const t=new TextDecoder().decode(u);out.path=p;out.bytes=u.length;
for(const k of ['fov','guiScale','renderDistance','simulationDistance','fullscreen','maxFps']){const m=t.match(new RegExp('^'+k+':(.*)$','m'));out[k]=m?m[1]:null}break}catch(e){out['err:'+p]=String(e&&(e.message||e)).slice(0,120)}}
try{const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const o=rt.getField(mc,M,'options','Lnet/minecraft/client/Options;');
const g=(n)=>{try{const oi=rt.invokeVirtual(o,n,'()Lnet/minecraft/client/OptionInstance;',[]);const v=rt.invokeVirtual(oi,'get','()Ljava/lang/Object;',[]);return v&&v.__cls?String(rt.invokeVirtual(v,'toString','()Ljava/lang/String;',[])):String(v)}catch(e){return 'ERR '+String(e&&(e.message||e)).slice(0,80)}};
out.live={fov:g('fov'),guiScale:g('guiScale'),renderDistance:g('renderDistance')}}catch(e){out.liveErr=String(e&&(e.message||e)).slice(0,160)}
}catch(e){out.err=String(e&&(e.message||e)).slice(0,200)}return out}
