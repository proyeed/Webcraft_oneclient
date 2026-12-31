/* NET4 (recipe 740, replaces NET3's 730): a task that a PC runs on a pool thread and that opens an http(s)
   URLConnection must not run inline on the CALLER's thread, because there it reaches recipe 700's synchronous
   XMLHttpRequest and freezes the whole page. Two dispatch points use this gate:
   - ExecutorService.submit() (ja), as in 730 (OneConfig Multithreading.submit: sounds, CrashData, VanillaHUD);
   - CompletableFuture.supplyAsync/runAsync/completeAsync (C() in the CompletableFuture natives), new in 740
     (Resourcify, ChatTweaks image preview, OneConfig postAsync), with no executor (PC: ForkJoinPool common pool)
     or with one of Webcraft's own pools (PC: that pool's thread).
   730 refused every object with a __jsCallable, and every Webcraft lambda proxy has one ({__jsCallable,
   __lambdaSite}); compiled code's Supplier/Callable proxies also carry no __lambdaTarget. 740 lets lambda proxies
   through (JS-closure wrappers, which have no __lambdaSite, are still refused) and reads the target that
   740's indy entries record as __net4Lt. Tasks that cannot reach the network keep the old inline path.
   Uses only names from this scope: uc, yn, Wt, __s3V; every new name starts with net3 or net4. */
var net3Sinks=(function(){var o={"java/net/URL.openStream":1},k=["java/net/URLConnection","java/net/HttpURLConnection","javax/net/ssl/HttpsURLConnection"],m=["getInputStream","getResponseCode","getResponseMessage","getContentLength","getContentLengthLong","getContentType","getHeaderField"];for(var i=0;i<k.length;i++)for(var j=0;j<m.length;j++)o[k[i]+"."+m[j]]=1;return o})(),net3Logged=new Set,net4MainWait=0;
function net3Reach(l,c,m,d,st){
 if(!m||!m.code||!c||!c.cp)return!1;
 if(m.__net3v===st.v)return 1===m.__net3r;
 if(8<d||600<++st.n){st.cut=!0;return!1}
 if(st.on.has(m))return!1;st.on.add(m);
 var hit=!1,cut0=st.cut;st.cut=!1;
 try{
  var I=Wt(m.code,c.cp).insns,P=c.cp;
  for(var i=0;i<I.length&&!hit;i++){
   var u=I[i].op;if(182!==u&&183!==u&&184!==u&&185!==u)continue;
   var e=P[I[i].idx];if(!e||!e.owner)continue;
   if(1===net3Sinks[e.owner+"."+e.name]){hit=!0;break}
   var C=l._resolveClassNoInit(e.owner);if(!C||C.isStub||C.isNative)continue;
   var f=l._lookupMethodHierarchy(C,e.name,e.descriptor,184!==u),F=f&&f.fn;
   F&&F.__isCompiled&&F.__methodDef&&F.__clsObj&&(hit=net3Reach(l,F.__clsObj,F.__methodDef,d+1,st));
  }
 }catch(x){hit=!1}
 st.on.delete(m);
 (hit||!st.cut)&&(m.__net3v=st.v,m.__net3r=hit?1:0);/* a miss found under the depth/size cap is not remembered */
 st.cut=st.cut||cut0;
 return hit}
/* r: false = Runnable, true = Callable, 2 = Supplier */
function net3Entry(a,n,r){
 if(!n||"object"!=typeof n||"function"==typeof n.__jsCallable&&!n.__lambdaSite||"function"!=typeof a._resolveBgEntryFrame||"function"!=typeof a._runBgRunnable)return null;
 if(a.isInstanceOf(n,uc+"FutureTask")||a.isInstanceOf(n,uc+"ForkJoinTask"))return null;
 var fr=null,lt=n.__lambdaTarget||n.__net4Lt;
 if(lt)fr=a._resolveBgEntryFrame(n.__lambdaTarget?n:{__lambdaTarget:lt,__lambdaSite:n.__lambdaSite});
 else if(!r)fr=a._resolveBgEntryFrame(n);
 else{var C=a._resolveClassNoInit(a._getClassName(n)),f=C&&a._lookupMethodHierarchy(C,2===r?"get":"call","()Ljava/lang/Object;",!0),F=f&&f.fn;
  F&&F.__isCompiled&&F.__methodDef&&F.__methodDef.code&&!(F.__methodDef._weaves&&F.__methodDef._weaves.length)&&(fr=yn(F.__clsObj,F.__methodDef,[n]))}
 if(!fr||!fr.method||!fr.cls)return null;
 if(r&&!/^[L\[]/.test(fr.retDesc||""))return null;/* a primitive lambda body is boxed by the proxy, not by the fiber */
 return net3Reach(a,fr.cls,fr.method,0,{v:"function"==typeof __s3V?__s3V(a):0,n:0,on:new Set,cut:!1})?fr:null}
function net3Submit(a,n,r,i,e,l){
 if(e!==uc+"Future"||16<=(0|a._execDepth))return null;
 var fr=net3Entry(a,n,r);if(!fr)return null;
 var fut=a.newInstance(uc+"CompletableFuture");fut._val=null;fut._err=null;fut._done=!1;fut._deps=null;
 var key=fr.cls.name+"."+fr.method.name+fr.method.descriptor;
 if(!net3Logged.has(key)&&net3Logged.size<64){net3Logged.add(key);try{console.info("[net] NET3 ExecutorService.submit -> background fiber (task reaches URLConnection): "+key)}catch(x){}}
 var prev=a._net3Next;a._net3Next={fut:fut,callable:!!r,res:void 0!==i?i:null};
 try{a._runBgRunnable(n,fr,l)}finally{a._net3Next=prev}
 return fut}
function net3Settle(e,t){
 var x=t._net3Fut,err=t._net3Err||null,v=x.callable?(void 0===t._net3Ret?null:t._net3Ret):x.res;
 t._net3Fut=null;t._net3Err=null;t._net3Ret=void 0;
 if(x.net4){/* the dependents run as they do today (inline, no fiber active), not on the ended fiber */
  var B=e._bgActiveFiber;e._bgActiveFiber=null;try{x.net4(err?null:v,err)}finally{e._bgActiveFiber=B}return}
 e._settleFuture(x.fut,err?null:v,err)}
/* CompletableFuture.supplyAsync/runAsync/completeAsync: fut = the CompletableFuture, k = the task closure from
   w()/X() (carries net4Obj, net4Sup), x = the executor or null, done(v,err) completes fut as AsyncSupply/AsyncRun do.
   Returns true when the task now runs on a background fiber. */
function net4Async(a,fut,k,x,done){
 var o=k&&k.net4Obj;if(!o||16<=(0|a._execDepth))return!1;
 if(null!=x){/* only Webcraft's own pools (execute = native pa); a mod's or Minecraft's executor decides the thread itself */
  if("object"!=typeof x||x._shutdown||x._shut||!(a.isInstanceOf(x,uc+"ThreadPoolExecutor")||a.isInstanceOf(x,uc+"ForkJoinPool")))return!1;
  var C=a._resolveClassNoInit(a._getClassName(x)),f=C&&a._lookupMethodHierarchy(C,"execute","(Ljava/lang/Runnable;)V",!0);
  if(f&&f.fn&&f.fn.__isCompiled)return!1;
  if(0<x._maxWorkers&&x._bgFibers&&x._bgFibers.length>=x._maxWorkers)return!1}
 var fr=net3Entry(a,o,k.net4Sup?2:!1);if(!fr)return!1;
 var key=fr.cls.name+"."+fr.method.name+fr.method.descriptor;
 if(!net3Logged.has(key)&&net3Logged.size<64){net3Logged.add(key);try{console.info("[net] NET4 CompletableFuture."+(k.net4Sup?"supplyAsync":"runAsync")+" -> background fiber (task reaches URLConnection): "+key)}catch(e){}}
 /* net4Defer: the fiber is queued, not stepped here, so a render-thread join() right after supplyAsync steps it
    inside its own wait (net4MainWait > 0), where recipe 700 uses the blocking request the waiting PC thread sees */
 var prev=a._net3Next;a._net3Next={fut:fut,callable:!!k.net4Sup,res:null,net4:done,net4Defer:!0};
 try{a._runBgRunnable(o,fr,null!=x?x:null)}finally{a._net3Next=prev}
 return!0}
