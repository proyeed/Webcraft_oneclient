()=>{const o={};const E=e=>String(e&&(e.message||e)).slice(0,220)+(e&&e.__cls?' cls='+e.__cls:'');try{const rt=__minecraftEngineSite.engine.runtime;const SS='com/mojang/authlib/minecraft/SessionService',MSS='com/mojang/authlib/minecraft/MinecraftSessionService';
const M='net/minecraft/client/Minecraft';const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);const s=rt.invokeVirtual(mc,'services','()Lnet/minecraft/server/Services;',[]);
const ss=rt.invokeVirtual(s,'sessionService','()L'+SS+';',[]);o.obj=ss&&ss.__cls;o.ncSS=!!rt.nativeClasses.get(SS);
const U=rt.invokeStatic('java/util/UUID','randomUUID','()Ljava/util/UUID;',[]);const D='(Ljava/util/UUID;Ljava/lang/String;Ljava/lang/String;)V';
for(const [k,c] of [['viaSS',SS],['viaMSS',MSS]]){try{rt.invokeInterface(ss,c,'joinServer',D,[U,'x','abcDEF']);o[k]='returned'}catch(e){o[k]=E(e);try{o[k+'IsIC']=rt.isInstanceOf(e,'com/mojang/authlib/exceptions/InvalidCredentialsException');o[k+'IsAE']=rt.isInstanceOf(e,'com/mojang/authlib/exceptions/AuthenticationException');o[k+'IsEx']=rt.isInstanceOf(e,'java/lang/Exception');o[k+'Msg']=String(rt.asJsString(rt.invokeVirtual(e,'getMessage','()Ljava/lang/String;',[])))}catch(x){o[k+'IsErr']=E(x)}}}
try{o.hasJoined=String(rt.invokeInterface(ss,SS,'hasJoinedServer','(Ljava/lang/String;Ljava/lang/String;Ljava/net/InetAddress;)Lcom/mojang/authlib/yggdrasil/ProfileResult;',['n','s',null]))}catch(e){o.hasJoinedErr=E(e)}
try{o.fetch=String(rt.invokeInterface(ss,SS,'fetchProfile','(Ljava/util/UUID;Z)Lcom/mojang/authlib/services/ProfileResult;',[U,0]))}catch(e){o.fetchErr=E(e)}
}catch(e){o.err=E(e)}return o}

