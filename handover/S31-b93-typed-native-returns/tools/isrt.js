// S31 audit: is a closure object named in a native's scope the runtime itself? usage: isrt.js <translator> "Class.m(d)" helperName varName...
'use strict';
const path=require('path'),inspector=require('inspector');const S=path.join(__dirname,'..');
const T=require(path.resolve(process.argv[2]));const B=require(path.join(S,'src','b31L','jvm_js_bridge.js'));
const rt=T.createRuntime({});B.install(rt,{side:'client'});const ses=new inspector.Session();ses.connect();
function post(m,p){let r,e;ses.post(m,p,(er,re)=>{e=er;r=re});if(e)throw e;return r}
function oid(v){globalThis.__q=v;return post('Runtime.evaluate',{expression:'globalThis.__q'}).result.objectId}
function scope(o){const p=post('Runtime.getProperties',{objectId:o,ownProperties:true});const sc=(p.internalProperties||[]).find(x=>x.name==='[[Scopes]]');const L=post('Runtime.getProperties',{objectId:sc.value.objectId,ownProperties:true}).result;const m=new Map;for(const s of L){if(!s.value||!s.value.objectId)continue;for(const v of post('Runtime.getProperties',{objectId:s.value.objectId,ownProperties:true}).result)if(!m.has(v.name))m.set(v.name,v.value)}return m}
const k=process.argv[3];const i=k.indexOf('.'),j=k.indexOf('(');const C=rt._resolveClassNoInit(k.slice(0,i));const f=rt._lookupMethodHierarchy(C,k.slice(i+1,j),k.slice(j),true);
let m=scope(oid(f.fn));for(const hn of process.argv[4].split(',').filter(Boolean)){const h=m.get(hn);if(h&&h.objectId)m=scope(h.objectId)}
const rid=oid(rt);
for(const n of process.argv.slice(5)){const v=m.get(n);if(!v){console.log(n,'not in scope');continue}if(!v.objectId){console.log(n,'=',JSON.stringify(v.value));continue}
const r=post('Runtime.callFunctionOn',{functionDeclaration:'function(r){return {same:this===r,hasMix:this._hasMixinFieldInits,aliasAL:this.aliases&&this.aliases["java/util/ArrayList"],aliasIt:this.aliases&&this.aliases["java/util/Iterator"],keys:Object.keys(this).length,onRt:(function(t){var o=[];for(var q of Object.getOwnPropertyNames(r)){try{if(r[q]===t)o.push(q)}catch(x){}}return o})(this)}}',objectId:v.objectId,arguments:[{objectId:rid}],returnByValue:true}).result.value;console.log(n,JSON.stringify(r))}
console.log('rt aliases?',typeof rt.aliases, 'mix', rt._hasMixinFieldInits, 'proto', typeof rt.getProto, typeof rt.nativeProtos);



