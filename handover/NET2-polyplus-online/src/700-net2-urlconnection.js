var net2Http=(function(){
/* NET2 (recipe 700): http(s) URLConnection, HttpURLConnection and URL.openStream go out through the browser's
   own network stack, instead of Webcraft's "Offline sandbox" answer (an IOException, or a fixed HTTP 503).
   The request is the one a PC sends: method, URL, request properties, body bytes. Webcraft's auth-domain guard
   ia() runs first, so sessionserver/minecraftservices/login.live and the other protected hosts stay blocked.
   On a background fiber the call waits with the runtime's own yield (as Semaphore and Thread.sleep do) while
   fetch() runs. Anywhere else (render thread, compiled caller) it uses a synchronous XMLHttpRequest, which
   blocks that thread the way a socket read blocks it on a PC.
   Uses only the bound names U, W, fc, ia, lu from this scope; every other name starts with net2. */
var net2Skip={"user-agent":1,"content-length":1,"host":1,"connection":1,"accept-encoding":1,"cookie":1,"keep-alive":1,"transfer-encoding":1,"expect":1,"upgrade":1};
var net2Drop={"content-encoding":1,"content-length":1,"transfer-encoding":1};
function net2Raw(conn){var url=conn&&conn._url;return String(url&&(url._raw||url._str)||"")}
function net2Text(err){return err&&err.name?err.name+": "+err.message:String(err)}
function net2Plan(conn){
 var raw=net2Raw(conn);ia(conn._url||{_raw:raw},"URLConnection.getInputStream");
 if(!/^https?:\/\//i.test(raw))throw W(fc+"IOException","Webcraft: not an http(s) URL: "+lu(raw));
 var method=String(conn._method||"GET").toUpperCase(),out=conn._net2Out,body=null;
 if(out&&"GET"===method)method="POST";/* JDK: getOutputStream() turns a GET into a POST */
 if(out&&"HEAD"!==method)body=Uint8Array.from(out._chunks||[]);
 var headers=[],src=conn._headers||{};
 for(var key in src)if(!net2Skip[String(key).toLowerCase()])headers.push([String(key),String(src[key])]);
 return{method:method,url:raw,headers:headers,body:body,limit:(0|conn._connectTimeout)+(0|conn._readTimeout)};
}
function net2Log(rec){try{console.info("[net] NET2 URLConnection "+rec.plan.method+" "+lu(rec.plan.url.split(/[?#]/)[0])+(0<rec.state?" -> HTTP "+rec.status+" ("+rec.bytes.length+" bytes)":" failed: "+rec.error)+(rec.sync?" [sync XHR]":""))}catch(err){}}
function net2Done(rec,status,statusText,pairs,bytes){
 var heads=Object.create(null);
 for(var idx=0;idx<pairs.length;idx++){var name=String(pairs[idx][0]).toLowerCase(),value=String(pairs[idx][1]);if(name&&!net2Drop[name])heads[name]=null!=heads[name]?heads[name]+", "+value:value}
 rec.state=1;rec.status=0|status;rec.statusText=String(statusText||"");rec.headers=heads;rec.bytes=bytes;
}
function net2Fail(rec,text){if(0===rec.state){rec.state=-1;rec.error=text}}
function net2CanWait(){return!!(U._bgActiveFiber&&0===U._bgNativeDepth&&"function"==typeof U._bgYieldWait)}
function net2Start(conn){
 var plan=net2Plan(conn),rec={state:0,plan:plan,sync:!1};conn._net2=rec;
 if(net2CanWait()&&"function"==typeof globalThis.fetch){
  var ctl="function"==typeof globalThis.AbortController?new globalThis.AbortController:null;
  rec.abort=ctl;if(0<plan.limit)rec.deadline=Date.now()+plan.limit;
  globalThis.fetch(plan.url,{method:plan.method,headers:plan.headers,body:plan.body,credentials:"omit",redirect:"follow",signal:ctl?ctl.signal:void 0})
   .then(function(resp){return resp.arrayBuffer().then(function(buf){var pairs=[];resp.headers.forEach(function(value,name){pairs.push([name,value])});0===rec.state&&net2Done(rec,resp.status,resp.statusText,pairs,new Uint8Array(buf))})})
   .catch(function(err){net2Fail(rec,net2Text(err))})
   .then(function(){rec.timedOut||net2Log(rec);try{"function"==typeof U._bgNotifyObject&&U._bgNotifyObject(rec,!0)}catch(err){}});
 }else if("function"==typeof globalThis.XMLHttpRequest){
  /* shortcut: a synchronous XHR in a page cannot set a timeout or responseType, so connect/read timeouts are not
     applied here and bytes come through charset x-user-defined; upgrade if a render-thread caller needs timeouts. */
  rec.sync=!0;
  try{
   var xhr=new globalThis.XMLHttpRequest();xhr.open(plan.method,plan.url,!1);
   try{xhr.overrideMimeType("text/plain; charset=x-user-defined")}catch(err){}
   for(var idx=0;idx<plan.headers.length;idx++)try{xhr.setRequestHeader(plan.headers[idx][0],plan.headers[idx][1])}catch(err){}
   xhr.send(plan.body);
   if(0===xhr.status)net2Fail(rec,"NetworkError: no HTTP status");
   else{
    var text=String(xhr.responseText||""),bytes=new Uint8Array(text.length),pairs=[],lines=String(xhr.getAllResponseHeaders()||"").split(/\r?\n/);
    for(var pos=0;pos<text.length;pos++)bytes[pos]=255&text.charCodeAt(pos);
    for(var line=0;line<lines.length;line++){var colon=lines[line].indexOf(":");0<colon&&pairs.push([lines[line].slice(0,colon).trim(),lines[line].slice(colon+1).trim()])}
    net2Done(rec,xhr.status,xhr.statusText,pairs,bytes);
   }
  }catch(err){net2Fail(rec,net2Text(err))}
  net2Log(rec);
 }else net2Fail(rec,"this page has neither fetch() nor XMLHttpRequest");
 return rec;
}
function net2Exchange(conn){
 var rec=conn._net2||net2Start(conn);
 if(0===rec.state){
  if(rec.deadline&&Date.now()>rec.deadline){rec.timedOut=!0;net2Fail(rec,"timeout");try{rec.abort&&rec.abort.abort()}catch(err){}net2Log(rec)}
  else{
   if(net2CanWait()){U._bgActiveFiber._retryInvoke=!0;U._bgYieldWait(rec,250)}
   throw W(fc+"IOException","Webcraft: the browser request for "+lu(rec.plan.url)+" is still running and this thread cannot wait for it");
  }
 }
 if(0>rec.state){
  if("timeout"===rec.error)throw W("java/net/SocketTimeoutException","Read timed out");
  throw W(fc+"IOException","Webcraft: browser request failed for "+rec.plan.method+" "+lu(rec.plan.url)+": "+rec.error+" (a browser reports a CORS refusal and a network error the same way)");
 }
 conn._responseHeaders=rec.headers;
 return rec;
}
function net2Stream(conn){
 var rec=net2Exchange(conn),status=rec.status;
 if(400<=status){if(404===status||410===status)throw W(fc+"FileNotFoundException",lu(rec.plan.url));throw W(fc+"IOException","Server returned HTTP response code: "+status+" for URL: "+lu(rec.plan.url))}
 return{__cls:fc+"ByteArrayInputStream",_bytes:rec.bytes,_pos:0};
}
function net2Waits(fn){var wrapped=function(){return fn.apply(this,arguments)};wrapped.__waits=!0;return wrapped}
/* JDK getHeaderField/getContentType/getContentLength answer null or -1 when the request failed; the runtime's
   yield (request still running) and every other error are passed on. */
function net2Quiet(conn,use,fallback){try{return use(net2Exchange(conn))}catch(err){if(conn._net2&&0>conn._net2.state)return fallback;throw err}}
return{
 waits:net2Waits,
 exchange:net2Exchange,
 stream:net2Stream,
 quiet:net2Quiet,
 openUrl:function(url){var conn=url._net2Open||(url._net2Open={_url:url,_headers:Object.create(null)});try{return net2Stream(conn)}finally{conn._net2&&0!==conn._net2.state&&(url._net2Open=null)}},
 output:function(conn){return conn._net2Out||(conn._net2Out={__cls:fc+"ByteArrayOutputStream",_chunks:[]})},
 header:function(conn,name){return net2Quiet(conn,function(rec){var value=rec.headers[String(name).toLowerCase()];return null==value?null:value},null)},
 errorStream:function(conn){var rec=conn._net2;return rec&&1===rec.state&&400<=rec.status&&rec.bytes.length?{__cls:fc+"ByteArrayInputStream",_bytes:rec.bytes,_pos:0}:null}
};
})();
