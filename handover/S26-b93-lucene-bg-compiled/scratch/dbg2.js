const path=require('path'),fs=require('fs');const S=path.join(__dirname,'..');const T=require(path.join(S,'src','base','jvm_js_translator.js'));const B=require(path.join(S,'src','base','jvm_js_bridge.js'));const rt=T.createRuntime({});B.install(rt,{side:'client'});
for(const j of ['lucene-core-10.5.0.jar','lucene-analysis-common-10.5.0.jar','s26probe.jar'])T.loadJar(j,new Uint8Array(fs.readFileSync(path.join(S,'scratch',j))),{runtime:rt});
console.log(String(rt.invokeStatic('S26Probe','dbg2','(Ljava/lang/String;)Ljava/lang/String;',[fs.readFileSync(path.join(S,'scratch','docs.txt'),'utf8').split('\n')[0]])));

