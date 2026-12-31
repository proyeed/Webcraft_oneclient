/* PP2 363 (jvm:js_translator.js, inside NET1's webcraft/net/BrowserFetch.start). Polyfrost's API and data hosts
   send no CORS headers (NET1 section 4), so a page's fetch() to them always fails. For those hosts only, the request
   goes to the MSA1 relay's allowlisted forward on this PC (POST /fwd, HANDOVER MSA1 section 5) and the relay's
   answer is handed back as a normal Response: same status, the upstream's content headers and body. Every other
   URL, and these hosts when no relay forward is set up or reachable, use the browser's fetch() exactly as before.
   Forward URL: localStorage "webcraft.pp2.forward", else the selected relay ws://127.0.0.1:<P>/socket/ gives
   http://127.0.0.1:<P+1>/fwd. Console gets method, host and path only (no query, header, body or token). */
(function(pp2Url,pp2Init){
var pp2H="";try{pp2H=new URL(pp2Url).hostname.toLowerCase()}catch(pp2E){}
if(!/^(?:plus\.polyfrost\.org|data-v2\.polyfrost\.org|polyfrost\.org)$/.test(pp2H))return globalThis.fetch(pp2Url,pp2Init);
var pp2Fw="";try{var pp2L=globalThis.localStorage;pp2Fw=pp2L&&pp2L.getItem("webcraft.pp2.forward")||"";if(!pp2Fw){var pp2Sel=pp2L&&pp2L.getItem("minecraft_web:relay.selected")||"",pp2M=/^wss?:\/\/(127\.0\.0\.1|localhost|\[::1\]):(\d+)\/socket\/?$/i.exec(pp2Sel);pp2M&&(pp2Fw="http://"+pp2M[1]+":"+(1+(0|pp2M[2]))+"/fwd")}}catch(pp2E){}
if(!/^http:\/\/(?:127\.0\.0\.1|localhost|\[::1\]):\d+\/fwd$/i.test(pp2Fw))return globalThis.fetch(pp2Url,pp2Init);
var pp2Hd={};pp2Init.headers&&pp2Init.headers.forEach(function(pp2V,pp2K){pp2Hd[pp2K]=pp2V});
var pp2B="";if(pp2Init.body){var pp2Y=pp2Init.body,pp2S="";for(var pp2I=0;pp2I<pp2Y.length;pp2I+=32768)pp2S+=String.fromCharCode.apply(null,pp2Y.subarray(pp2I,pp2I+32768));pp2B=btoa(pp2S)}
var pp2Path=pp2Url.split("?")[0];
return globalThis.fetch(pp2Fw,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({method:pp2Init.method||"GET",url:pp2Url,headers:pp2Hd,bodyB64:pp2B||void 0}),credentials:"omit",cache:"no-store",signal:pp2Init.signal}).then(function(pp2R){return pp2R.json().then(function(pp2J){
 if(!pp2R.ok||!pp2J||"number"!=typeof pp2J.status)throw new TypeError("MSA1 relay forward refused "+pp2Path+": "+(pp2J&&(pp2J.message||pp2J.error)||"HTTP "+pp2R.status));
 var pp2D=atob(pp2J.bodyB64||""),pp2A=new Uint8Array(pp2D.length);for(var pp2I=0;pp2I<pp2D.length;pp2I++)pp2A[pp2I]=pp2D.charCodeAt(pp2I);
 var pp2St=pp2J.status,pp2Ok=200<=pp2St&&pp2St<=599;
 try{console.info("[PP2] relay forward "+(pp2Init.method||"GET")+" "+pp2Path+" -> HTTP "+pp2St)}catch(pp2E){}
 return new Response(pp2Ok&&204!==pp2St&&205!==pp2St&&304!==pp2St?pp2A:null,{status:pp2Ok?pp2St:502,headers:pp2J.headers||{}})})},function(pp2Err){
 if(pp2Init.signal&&pp2Init.signal.aborted)throw pp2Err;
 try{console.warn("[PP2] relay forward not reachable at "+pp2Fw+" ("+(pp2Err&&pp2Err.message||pp2Err)+"); trying the browser fetch")}catch(pp2E){}
 return globalThis.fetch(pp2Url,pp2Init)})
})(net1Url,init).then(function(resp){
