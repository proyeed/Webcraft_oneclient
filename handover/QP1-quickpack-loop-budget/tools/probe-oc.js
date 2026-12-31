()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,140);try{const rt=__minecraftEngineSite.engine.runtime;const M='net/minecraft/client/Minecraft';
const gs=(c,f,d)=>{for(const k of ['getStatic','getStaticField']){if(typeof rt[k]==='function')return rt[k](c,f,d)}throw 'no getStatic'};
const arr=a=>a==null?null:Array.from(a.data||a.__a||a._a||a,v=>v|0).slice(0,8);
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');o.screen=s&&s.__cls;
const LS='org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen',SH='org/polyfrost/polyplus/client/gui/lobbyshell/LobbyShell';
let lob=null;try{lob=rt.getField(s,LS,'lobby','L'+SH+';')}catch(e){o.lobErr=E(e)}
if(lob){try{o.setup=rt.invokeVirtual(lob,'getSetup','()Z',[])}catch(e){o.setupErr=E(e)}try{o.tour=!!rt.invokeVirtual(lob,'getTour','()Lorg/polyfrost/polyplus/client/gui/lobbyshell/LobbyTour;',[])}catch(e){o.tourErr=E(e)}}
try{o.typing=rt.invokeStatic('org/polyfrost/oneconfig/api/ui/v1/keybind/TextInputFocus','isTyping','()Z',[])}catch(e){o.typingErr=E(e)}
try{const kb=gs('org/polyfrost/oneconfig/internal/OneConfigConfig','oneConfigKeybind','Lorg/polyfrost/oneconfig/api/ui/v1/keybind/OneConfigKeybind;');
o.kbKeys=arr(rt.invokeVirtual(kb,'getKeyCodes','()[I',[]));o.kbBtns=arr(rt.invokeVirtual(kb,'getMouseBtns','()[I',[]));
try{const h=rt.invokeStatic('org/polyfrost/oneconfig/api/ui/v1/keybind/KeybindManager','getHeldKeys','()Ljava/util/Set;',[]);o.held=String(rt.invokeVirtual(h,'toString','()Ljava/lang/String;',[]))}catch(e){o.heldErr=E(e)}}catch(e){o.kbErr=E(e)}
for(const [k,sc] of [[344,0],[344,229],[229,229],[229,0]]){try{o['opens_'+k+'_'+sc]=rt.invokeVirtual(s,'opensOneConfig','(II)Z',[k,sc])}catch(e){o['opensErr_'+k]=E(e)}}
}catch(e){o.err=E(e)}return o}
