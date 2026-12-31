const fs=require('fs'),path=require('path');
const T=require(path.resolve(process.argv[2]));
const warns=[],infos=[]; console.warn=(...a)=>warns.push(a.join(' ')); console.info=(...a)=>infos.push(a.join(' '));
const R=T.createRuntime();
const p=path.join(process.argv[3],'n5','N5.class'); R.defineClass(T.parseClass(new Uint8Array(fs.readFileSync(p))));
(async()=>{
const C=Map.prototype.get.call(R.definedClasses,'n5/N5'); console.log('class keys',Object.keys(C).join(' '));
console.log('parsed keys', C.parsed&&Object.keys(C.parsed).join(' '), 'cp===parsed.constantPool', C.parsed&&C.cp===C.parsed.constantPool);
const ms=C.parsed&&C.parsed.methods||[]; console.log('method keys', ms[0]&&Object.keys(ms[0]).join(' '));
const f=R._lookupMethodHierarchy(C,'go','(I)Ljava/lang/String;',false); console.log('lookup keys',f&&Object.keys(f).join(' '), '| fn keys', f&&f.fn&&Object.keys(f.fn).join(' '), '| def in parsed.methods?', f&&f.fn&&ms.includes(f.fn.__methodDef));
console.log('C.methods', typeof C.methods, C.methods&&Object.keys(C.methods).slice(0,4).join(' '), '| staticMethods', C.staticMethods&&Object.keys(C.staticMethods).slice(0,4).join(' '));
console.log('native get', typeof R.nativeClasses.get, !!R.nativeClasses.get('java/util/concurrent/CompletableFuture'));
process.exit(0)})();
