/* NET3 (recipe 730): ExecutorService.submit() ran every task inline on the CALLER's thread (ja), so a task that a PC
   runs on a pool thread and that opens an http(s) URLConnection reached recipe 700's synchronous XMLHttpRequest on
   the render thread and froze the whole page. OneConfig's Multithreading.submit (sounds, CrashData, VanillaHUD,
   third-party categories) is the start-up case. When the task's entry method can reach a URL/URLConnection network
   call, the task now runs on a background fiber, as execute() (pa) already does for tasks with an entry frame, and
   the returned Future settles when that fiber ends: value (Callable result or the given result), or the task's
   exception, as a PC FutureTask does. Tasks that cannot reach the network keep the old inline path byte for byte.
   Uses only names from this scope: uc, yn, Wt, __s3V; every new name starts with net3. */
var net3Sinks=(function(){var o={"java/net/URL.openStream":1},k=["java/net/URLConnection","java/net/HttpURLConnection","javax/net/ssl/HttpsURLConnection"],m=["getInputStream","getResponseCode","getResponseMessage","getContentLength","getContentLengthLong","getContentType","getHeaderField"];for(var i=0;i<k.length;i++)for(var j=0;j<m.length;j++)o[k[i]+"."+m[j]]=1;return o})(),net3Logged=new Set;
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
function net3Entry(a,n,r){
 if(!n||"object"!=typeof n||"function"==typeof n.__jsCallable||"function"!=typeof a._resolveBgEntryFrame||"function"!=typeof a._runBgRunnable)return null;
 if(a.isInstanceOf(n,uc+"FutureTask")||a.isInstanceOf(n,uc+"ForkJoinTask"))return null;
 var fr=null;
 if(!r||n.__lambdaTarget)fr=a._resolveBgEntryFrame(n);
 else{var C=a._resolveClassNoInit(a._getClassName(n)),f=C&&a._lookupMethodHierarchy(C,"call","()Ljava/lang/Object;",!0),F=f&&f.fn;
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
 e._settleFuture(x.fut,err?null:v,err)}
