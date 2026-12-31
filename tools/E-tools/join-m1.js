()=>{try{
// Test driver action: what the Join Server button does for a server entry "127.0.0.1:25599" (ConnectScreen.startConnecting with a
// ServerData of type OTHER). The connection goes through Webcraft's selected relay (M1's ws://127.0.0.1:8765/socket/).
const rt=__minecraftEngineSite.engine.runtime,M='net/minecraft/client/Minecraft',S='net/minecraft/client/gui/screens/Screen',
SA='net/minecraft/client/multiplayer/resolver/ServerAddress',SD='net/minecraft/client/multiplayer/ServerData',T=SD+'$Type',
CS='net/minecraft/client/gui/screens/ConnectScreen',TS='net/minecraft/client/multiplayer/TransferState';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]),cur=rt.getField(mc,M,'screen','L'+S+';');
const addr=rt.invokeStatic(SA,'parseString','(Ljava/lang/String;)L'+SA+';',['127.0.0.1:25599']);
const sd=rt.newInstance(SD,'(Ljava/lang/String;Ljava/lang/String;L'+T+';)V',['E5 test server','127.0.0.1:25599',rt.getStatic(T,'OTHER','L'+T+';')]);
rt.invokeStatic(CS,'startConnecting','(L'+S+';L'+M+';L'+SA+';L'+SD+';ZL'+TS+';)V',[cur,mc,addr,sd,0,null]);
return {ok:true,from:cur&&cur.__cls}}catch(e){return {ok:false,err:String(e&&(e.stack||e.message)||e).slice(0,600)}}}
