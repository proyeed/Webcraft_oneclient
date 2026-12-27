;Y("webcraft/net/BrowserFetch",{staticMethods:(function(){
/* NET1: webcraft/net/BrowserFetch, the browser fetch() that PolyPlus's ported Ktor CIOEngine calls
   (NET1-CIOEngine-browser-fetch port). Same request a PC sends: method, URL, headers, body bytes.
   Webcraft's auth-domain guard (ia) runs first, as for URLConnection and HttpClient.
   No identifier of 2 characters or less is used except the bound Y, W, U and ia. */
var net1Requests=new Map(),net1Next=1;
function net1ToBytes(javaBytes){if(null==javaBytes)return null;var src=javaBytes._arr||javaBytes,len=src.length|0,out=new Uint8Array(len);for(var idx=0;idx<len;idx++)out[idx]=255&src[idx];return out}
function net1ToJava(bytes){var len=bytes.length|0,out=new Int8Array(len);for(var idx=0;idx<len;idx++)out[idx]=bytes[idx]<<24>>24;out.__cls="[B";return out}
function net1Get(reqId){return net1Requests.get(reqId|0)||null}
return{
"canBlock()Z"(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0},
"start(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;[B)I"(method,url,headerText,body){
 var net1Method=String(null==method?"GET":method).toUpperCase(),net1Url=String(null==url?"":url);
 ia({_raw:net1Url},"BrowserFetch.start");
 if(!/^https?:\/\//i.test(net1Url))throw W("java/net/MalformedURLException","BrowserFetch: only http(s) URLs: "+net1Url);
 if("function"!=typeof globalThis.fetch)throw W("java/io/IOException","BrowserFetch: this page has no fetch()");
 var net1Headers=new globalThis.Headers(),lines=String(null==headerText?"":headerText).split("\n");
 for(var idx=0;idx<lines.length;idx++){var line=lines[idx],colon=line.indexOf(":");if(colon>0)try{net1Headers.append(line.slice(0,colon).trim(),line.slice(colon+1).trim())}catch(err){}}
 var reqId=net1Next++,rec={state:0,status:0,statusText:"",headers:"",body:null,error:"",abort:null};
 net1Requests.set(reqId,rec);
 var init={method:net1Method,headers:net1Headers,redirect:"follow",credentials:"omit",cache:"no-store"};
 if(null!=body&&"GET"!==net1Method&&"HEAD"!==net1Method)init.body=net1ToBytes(body);
 if("function"==typeof globalThis.AbortController){rec.abort=new globalThis.AbortController();init.signal=rec.abort.signal}
 globalThis.fetch(net1Url,init).then(function(resp){
  rec.status=resp.status|0;rec.statusText=String(resp.statusText||"");
  var list=[];resp.headers.forEach(function(value,name){list.push(name+": "+value)});rec.headers=list.join("\n");
  return resp.arrayBuffer()
 }).then(function(buf){rec.body=new Uint8Array(buf);rec.state=1;
  try{console.info("[net] NET1 BrowserFetch "+net1Method+" "+net1Url.split("?")[0]+" -> HTTP "+rec.status+" ("+rec.body.length+" bytes)")}catch(err){}
 },function(err){rec.error=String(err&&(err.name?err.name+": "+err.message:err.message)||err);rec.state=-1;
  try{console.warn("[net] NET1 BrowserFetch "+net1Method+" "+net1Url.split("?")[0]+" failed: "+rec.error)}catch(err2){}
 });
 return reqId},
"state(I)I"(reqId){var rec=net1Get(reqId);return rec?rec.state:-1},
"status(I)I"(reqId){var rec=net1Get(reqId);return rec?rec.status:0},
"statusText(I)Ljava/lang/String;"(reqId){var rec=net1Get(reqId);return rec?rec.statusText:""},
"headers(I)Ljava/lang/String;"(reqId){var rec=net1Get(reqId);return rec?rec.headers:""},
"body(I)[B"(reqId){var rec=net1Get(reqId);return rec&&rec.body?net1ToJava(rec.body):null},
"error(I)Ljava/lang/String;"(reqId){var rec=net1Get(reqId);return rec?rec.error||"unknown":"no such request"},
"free(I)V"(reqId){var rec=net1Get(reqId);if(rec){if(0===rec.state&&rec.abort)try{rec.abort.abort()}catch(err){}net1Requests.delete(reqId|0)}}
}})()});
