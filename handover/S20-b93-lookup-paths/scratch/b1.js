var Rg="java/nio/"; var Wt={aliases:{},nativeProtos:{},_hasMixinFieldInits:true,_mixinInitChainCache:{}};
for(var i=0;i<3000;i++){Wt.aliases["x/y/C"+i]="x/y/D"+i;Wt.nativeProtos["a/b/C"+i]={};Wt._mixinInitChainCache["a/b/C"+i]=null}
Wt.nativeProtos[Rg+"file/Path"]={toString(){return this._path}}; Wt._mixinInitChainCache[Rg+"file/Path"]=null;
Wt.getProto=function(e){e=Wt.aliases[e]||e;return Wt.nativeProtos[e]};
Wt.makeObj=function(e,t){var e=Wt.aliases[e]||e,r=Object.create(Wt.getProto(e));if(r.__cls=e,r.__class=e,r.$class=e,t)for(var n in t)r[n]=t[n];if(Wt._hasMixinFieldInits){var i=Wt._mixinInitChainCache[e];if(i===undefined)throw 1}return r};
function Dr(e,t){e=String(null==e?"":e).trim();if(!e||"/"===e)return"/";if(!/(?:\\|^\.|\/[/.]|\/$)/.test(e))return"/"===e[0]?e:"/"+e;for(var r=e.replace(/\\/g,"/").split("/"),n=[],i=0;i<r.length;i++){var a=r[i];if(a&&"."!==a)if(".."===a){if(0<n.length)n.pop();else if(!0===t)return null}else n.push(a)}return"/"+n.join("/")}
function L0(e){return Wt.makeObj(Rg+"file/Path",{_path:Dr(e),_relative:!1})}
var PC=Rg+"file/Path"; function L1(e){return Wt.makeObj(PC,{_path:Dr(e),_relative:!1})}
var base="/_modjar/fabric-resource-loader-v0/assets"; var names=[];for(i=0;i<500;i++)names.push("minecraft/sounds/entity/zombie/step"+i+".ogg");
function run(L,N){var t=process.hrtime.bigint(),s=0;for(var k=0;k<N;k++){var p=L(base+"/"+names[k%500]);s+=p._path.length}return [Number(process.hrtime.bigint()-t)/N,s]}
for(var r=0;r<3;r++){console.log("L0 concat key",run(L0,2e6)[0].toFixed(1),"ns  L1 const key",run(L1,2e6)[0].toFixed(1),"ns")}
