()=>{const o={};const E=e=>{try{return String(e&&(e.message||e)).slice(0,300)+(e&&e.__cls?' cls='+e.__cls:'')}catch(x){return 'err'}};try{const rt=__minecraftEngineSite.engine.runtime;const M='net/minecraft/client/Minecraft';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const scr=()=>{const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');return s&&s.__cls};
for(const v of [1073742053,229,344,16]){try{o['glfw_'+v]=rt.invokeStatic('webcraft/input/GlfwKeys','key','(I)I',[v])}catch(e){o['glfwErr_'+v]=E(e)}}
const s=rt.getField(mc,M,'screen','Lnet/minecraft/client/gui/screens/Screen;');o.before=s&&s.__cls;
try{o.handle=rt.invokeVirtual(s,'handleKeyPressed','(II)Z',[344,344])}catch(e){o.handleErr=E(e)}
o.after=scr();
}catch(e){o.err=E(e)}return o}
