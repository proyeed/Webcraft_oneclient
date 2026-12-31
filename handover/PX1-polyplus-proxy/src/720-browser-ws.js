function px1Cfg(){
/* PX1: JJ's proxy, set without a rebuild: open the page once with  #px1=https://<worker host>/?key=<PX1_KEY>
   (vault recipe 721 stores it in localStorage "webcraft.px1.proxy"), or set that key directly.
   https only, except http://127.0.0.1 / localhost for a local test Worker. */
 var px1Raw="";try{px1Raw=String(globalThis.localStorage&&globalThis.localStorage.getItem("webcraft.px1.proxy")||"").trim()}catch(px1E){}
 var px1M=/^(https|http):\/\/([a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*)(:\d{1,5})?\/?\?key=([A-Za-z0-9_-]{24,128})$/i.exec(px1Raw);
 if(!px1M)return null;
 var px1Host=px1M[2].toLowerCase(),px1Http="http"===px1M[1].toLowerCase();
 if(px1Http&&"127.0.0.1"!==px1Host&&"localhost"!==px1Host)return null;
 var px1Origin=(px1Http?"http://":"https://")+px1Host+(px1M[6]||""),px1WsOrigin=(px1Http?"ws://":"wss://")+px1Host+(px1M[6]||"");
 return{host:px1Host,key:px1M[7],fwd:px1Origin+"/fwd",ws:px1WsOrigin+"/fwd/ws?token="+px1M[7],socket:px1WsOrigin+"/socket/?token="+px1M[7]};
};Y("webcraft/net/BrowserWs",{staticMethods:(function(){
/* PX1 (recipe 720): webcraft/net/BrowserWs, the browser WebSocket behind the PX1 port of PolyPlus's Ktor CIOEngine
   (PX1-CIOEngine-websocket port). A browser WebSocket cannot send request headers, so it connects to JJ's PX1 proxy
   (/fwd/ws) and hands the target URL and Ktor's request headers (Authorization: Bearer ...) over in its first message;
   the proxy opens the upstream WebSocket with them. Java sees WebSocket frame bytes, exactly what CIO's socket carries:
   recv() gives server frames built from the browser's messages, send() takes Ktor's masked client frames and sends
   their payloads. A client ping is answered with a pong on this local hop (the browser and the proxy keep their own
   connections alive with their own ping/pong). Webcraft's auth-domain guard ia() runs first.
   Uses only the bound Y, W, U, ia and px1Cfg; every other name starts with px1. */
var px1Socks=new Map(),px1Next=1,px1Pumps=[],px1Enc=new TextEncoder(),px1Dec=new TextDecoder();
function px1Get(id){return px1Socks.get(id|0)||null}
function px1Bytes(javaBytes){if(null==javaBytes)return new Uint8Array(0);var src=javaBytes._arr||javaBytes,len=src.length|0,out=new Uint8Array(len);for(var idx=0;idx<len;idx++)out[idx]=255&src[idx];return out}
function px1Java(bytes){var len=bytes.length|0,out=new Int8Array(len);for(var idx=0;idx<len;idx++)out[idx]=bytes[idx]<<24>>24;out.__cls="[B";return out}
function px1Frame(rec,op,payload){
 var len=payload.length,head=len<126?2:len<65536?4:10,out=new Uint8Array(head+len);out[0]=128|op;
 if(len<126)out[1]=len;else if(len<65536){out[1]=126;out[2]=len>>8&255;out[3]=255&len}else{out[1]=127;for(var idx=0;idx<8;idx++)out[9-idx]=idx<4?Math.floor(len/Math.pow(256,idx))&255:0}
 out.set(payload,head);rec.inbound.push(out);
}
function px1Fail(rec,text){if(0===rec.state){rec.state=-1;rec.error=text}}
return{
"canBlock()Z":(function(){var px1F=function(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0};px1F.__waits=!0;return px1F})(),
"open(Ljava/lang/String;Ljava/lang/String;)I"(url,headerText){
 var px1Url=String(null==url?"":url),id=px1Next++,rec={state:0,status:0,error:"",message:null,inbound:[],pending:new Uint8Array(0),closed:!1,text:[],bin:[],fragOp:0,ws:null,input:null,output:null};
 px1Socks.set(id,rec);
 ia({_raw:px1Url},"BrowserWs.open");
 if(!/^wss?:\/\//i.test(px1Url)){px1Fail(rec,"only ws(s) URLs");return id}
 var px1C=px1Cfg();
 if(!px1C){px1Fail(rec,"no PX1 proxy configured (webcraft.px1.proxy); the browser WebSocket API cannot send the Authorization header this server requires");return id}
 if("function"!=typeof globalThis.WebSocket){px1Fail(rec,"this page has no WebSocket");return id}
 var px1Heads={},lines=String(null==headerText?"":headerText).split("\n");
 for(var idx=0;idx<lines.length;idx++){var colon=lines[idx].indexOf(":");if(colon>0){var name=lines[idx].slice(0,colon).trim(),value=lines[idx].slice(colon+1).trim();px1Heads[name]=null!=px1Heads[name]?px1Heads[name]+","+value:value}}
 var px1Path=px1Url.split("?")[0];
 try{rec.ws=new globalThis.WebSocket(px1C.ws,"msa1-fwd-v1")}catch(err){px1Fail(rec,"proxy WebSocket failed: "+(err&&err.message||err));return id}
 rec.ws.binaryType="arraybuffer";
 rec.ws.onopen=function(){try{rec.ws.send(JSON.stringify({url:px1Url,headers:px1Heads}))}catch(err){px1Fail(rec,"proxy send failed")}};
 rec.ws.onmessage=function(ev){
  if(0===rec.state){
   var ctl=null;try{ctl=JSON.parse("string"==typeof ev.data?ev.data:px1Dec.decode(ev.data))}catch(err){}
   if(!ctl){px1Fail(rec,"proxy sent no handshake answer");return}
   rec.status=0|ctl.status;
   if(!0===ctl.open){rec.state=1;try{console.info("[PX1] WebSocket "+px1Path+" -> 101 through the PX1 proxy "+px1C.host)}catch(err){}}
   else{rec.message=px1Enc.encode(String(ctl.message||""));rec.state=-1;rec.error="upstream refused the WebSocket (HTTP "+rec.status+")";try{console.warn("[PX1] WebSocket "+px1Path+" -> HTTP "+rec.status+" from upstream through "+px1C.host)}catch(err){}}
   return}
  if("string"==typeof ev.data)px1Frame(rec,1,px1Enc.encode(ev.data));else px1Frame(rec,2,new Uint8Array(ev.data));
 };
 rec.ws.onclose=function(ev){
  if(0===rec.state){px1Fail(rec,1006===ev.code?"PX1 proxy not reachable ("+px1C.host+") or the key was refused":"proxy closed ("+ev.code+")");rec.closed=!0;return}
  var reason=px1Enc.encode(String(ev.reason||"")).subarray(0,123),payload=new Uint8Array(2+reason.length),code=ev.code&&1005!==ev.code&&1006!==ev.code?ev.code:1000;
  payload[0]=code>>8&255;payload[1]=255&code;payload.set(reason,2);px1Frame(rec,8,payload);rec.closed=!0;rec.state=-1;
 };
 rec.ws.onerror=function(){0===rec.state&&px1Fail(rec,"PX1 proxy not reachable ("+px1C.host+")")};
 return id;
},
"state(I)I"(id){var rec=px1Get(id);return rec?rec.state:-1},
"status(I)I"(id){var rec=px1Get(id);return rec?rec.status:0},
"error(I)Ljava/lang/String;"(id){var rec=px1Get(id);return rec?rec.error||"":"no such socket"},
"message(I)[B"(id){var rec=px1Get(id);return rec&&rec.message?px1Java(rec.message):null},
"attach(ILjava/lang/Object;Ljava/lang/Object;)V"(id,input,output){var rec=px1Get(id);if(rec){rec.input=input;rec.output=output;px1Pumps.push(id|0)}},
"takePump()I"(){return px1Pumps.length?px1Pumps.shift():0},
"input(I)Ljava/lang/Object;"(id){var rec=px1Get(id);return rec?rec.input:null},
"output(I)Ljava/lang/Object;"(id){var rec=px1Get(id);return rec?rec.output:null},
"recv(I)[B"(id){var rec=px1Get(id);if(!rec||!rec.inbound.length)return null;var total=0,idx;for(idx=0;idx<rec.inbound.length;idx++)total+=rec.inbound[idx].length;var all=new Uint8Array(total),pos=0;for(idx=0;idx<rec.inbound.length;idx++){all.set(rec.inbound[idx],pos);pos+=rec.inbound[idx].length}rec.inbound=[];return px1Java(all)},
"send(I[B)V"(id,javaBytes){
 var rec=px1Get(id);if(!rec)return;
 var add=px1Bytes(javaBytes),buf=new Uint8Array(rec.pending.length+add.length);buf.set(rec.pending,0);buf.set(add,rec.pending.length);
 var pos=0;
 for(;;){
  if(buf.length-pos<2)break;
  var b0=buf[pos],b1=buf[pos+1],op=15&b0,fin=0!=(128&b0),masked=0!=(128&b1),len=127&b1,hp=pos+2;
  if(126===len){if(buf.length-hp<2)break;len=buf[hp]<<8|buf[hp+1];hp+=2}
  else if(127===len){if(buf.length-hp<8)break;len=0;for(var idx=0;idx<8;idx++)len=len*256+buf[hp+idx];hp+=8}
  var mk=hp;masked&&(hp+=4);
  if(buf.length-hp<len)break;
  var payload=new Uint8Array(len);for(var idx2=0;idx2<len;idx2++)payload[idx2]=buf[hp+idx2]^(masked?buf[mk+(3&idx2)]:0);
  pos=hp+len;
  if(9===op){px1Frame(rec,10,payload);continue}
  if(10===op)continue;
  if(8===op){var code=2<=payload.length?payload[0]<<8|payload[1]:1e3,why=2<payload.length?px1Dec.decode(payload.subarray(2)):"";(1e3===code||3e3<=code&&code<=4999)||(code=1e3);try{rec.ws&&rec.ws.close(code,why.slice(0,120))}catch(err){}continue}
  var kind=0===op?rec.fragOp:op;0!==op&&(rec.fragOp=op);
  if(1===kind){rec.text.push(payload);if(fin){var tl=0,ti;for(ti=0;ti<rec.text.length;ti++)tl+=rec.text[ti].length;var tb=new Uint8Array(tl),tp=0;for(ti=0;ti<rec.text.length;ti++){tb.set(rec.text[ti],tp);tp+=rec.text[ti].length}rec.text=[];try{rec.ws.send(px1Dec.decode(tb))}catch(err){}}}
  else if(2===kind){rec.bin.push(payload);if(fin){var bl=0,bi;for(bi=0;bi<rec.bin.length;bi++)bl+=rec.bin[bi].length;var bb=new Uint8Array(bl),bp=0;for(bi=0;bi<rec.bin.length;bi++){bb.set(rec.bin[bi],bp);bp+=rec.bin[bi].length}rec.bin=[];try{rec.ws.send(bb)}catch(err){}}}
 }
 rec.pending=buf.slice(pos);
},
"inboundDone(I)Z"(id){var rec=px1Get(id);return!rec||rec.closed&&!rec.inbound.length?1:0},
"close(I)V"(id){var rec=px1Get(id);if(rec&&rec.ws)try{rec.ws.close(1e3,"")}catch(err){}},
"free(I)V"(id){var rec=px1Get(id);if(rec){if(rec.ws&&!rec.closed)try{rec.ws.close(1e3,"")}catch(err){}px1Socks.delete(id|0)}}
}})()});