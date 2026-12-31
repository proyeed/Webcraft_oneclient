/* PP2 361 (jvm:js_bridge.js). Replaces the bridge's MinecraftSessionService.joinServer, which threw
   "SecurityException: Direct session joinServer blocked", with a real join through the vault:
   globalThis.__webcraftAuthVault.joinServerRaw(serverId, uuid) (recipe 360). The token argument a mod passes is
   Webcraft's redacted sentinel and is not used: the vault holds the real token.
   Waiting is the runtime's own async completion, as ReentrantLock.lock and ExecutorService.awaitTermination do:
   the native is marked __waits, parks the calling background fiber on a record (_retryInvoke + _bgYieldWait),
   and the vault's promise wakes it (_bgNotifyObject); the interpreter then retries the same call, which returns
   or throws the result. No loop runs while it waits. On the main thread (no fiber) it throws at once instead.
   Not signed in: InvalidCredentialsException, the same as a desktop offline account (PolyPlus then waits for a
   new token instead of retrying). Also stores _t._pp2SessionService for recipe 362 (Services.sessionService). */
(_t._pp2SessionService=function(){return ot._sessionServiceSingleton||(ot._sessionServiceSingleton=ct(Wm+"authlib/minecraft/SessionService",{}))}),
lt(Wm+"authlib/minecraft/MinecraftSessionService",{isInterface:!0,methods:{joinServer:Object.assign(function(pp2Uuid,pp2Token,pp2Sid){
var pp2F=_t._bgActiveFiber,pp2R=pp2F&&pp2F._pp2Join,pp2X=Wm+"authlib/exceptions/";
if(!pp2R){
 var pp2V=globalThis.__webcraftAuthVault,pp2P=null;
 try{pp2P=pp2V&&"function"==typeof pp2V.getPublicProfile?pp2V.getPublicProfile():null}catch(pp2E){}
 if(!pp2P||!pp2P.linked)throw wg("bridge_call","MinecraftSessionService.joinServer","offline"),_t.makeException(pp2X+"InvalidCredentialsException","Not signed in with a Microsoft account (Webcraft offline profile)");
 if(!pp2F||0!==_t._bgNativeDepth||"function"!=typeof pp2V.joinServerRaw)throw _t.makeException(pp2X+"AuthenticationUnavailableException","Webcraft: a session join waits for Mojang, so it must run on a background thread");
 var pp2S=null==pp2Sid?"":String(pp2Sid),pp2U=null==pp2Uuid?"":ng(_t,pp2Uuid);
 pp2R={done:!1,ok:!1,status:0,error:"",until:Date.now()+3e4,sid:pp2S};
 pp2F._pp2Join=pp2R;
 Promise.resolve(pp2V.joinServerRaw(pp2S,pp2U)).then(function(pp2Res){pp2R.done=!0;pp2R.ok=!(!pp2Res||!pp2Res.ok);pp2R.status=pp2Res&&pp2Res.status|0;pp2R.error=pp2Res&&pp2Res.error?String(pp2Res.error):"";pp2R.via=pp2Res&&pp2Res.transport||"";_t._bgNotifyObject(pp2R,!0)},function(pp2Err){pp2R.done=!0;pp2R.error=String(pp2Err&&pp2Err.message||pp2Err);_t._bgNotifyObject(pp2R,!0)});
}
if(!pp2R.done){if(Date.now()<pp2R.until)throw pp2F._retryInvoke=!0,_t._bgYieldWait(pp2R,1e3);pp2F._pp2Join=null;throw _t.makeException(pp2X+"AuthenticationUnavailableException","Mojang session join timed out after 30 s")}
pp2F._pp2Join=null;
if(pp2R.ok)return void console.info("[PP2] session join ok ("+(pp2R.via||"vault")+"), serverId "+pp2R.sid.length+" chars");
console.warn("[PP2] session join failed: HTTP "+pp2R.status+" "+pp2R.error);
throw _t.makeException(pp2X+(401===pp2R.status||403===pp2R.status?"InvalidCredentialsException":"AuthenticationUnavailableException"),pp2R.error||"Mojang session join failed (HTTP "+pp2R.status+")")
},{__waits:!0})
