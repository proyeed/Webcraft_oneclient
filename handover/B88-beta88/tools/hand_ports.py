"""hand ports, part 1. Each edit: exact old text in the B88 source -> new text; the new text is the recipe's own code with
the source's names (checked by reading the source around it)."""
import os, json, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(B, os.environ.get('B88_WT', 'src-man'))
TR = 'target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
def rec(fn, i):
    return next(r for r in json.load(open(os.path.join(B, 'recipes', fn), encoding='utf-8')) if r['id'] == i)
def edit(rel, old, new):
    p = os.path.join(W, rel); s = open(p, encoding='utf-8', newline='').read()
    if new in s: print('already', rel); return
    assert s.count(old) == 1, (rel, s.count(old), old[:80]); s = s.replace(old, new)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('edited', rel, len(new) - len(old))
# 131: idle-time steps go into E-033's installer (U3 source names: V = mixins, q = rt, same as the recipe text's names)
r = rec('17__131-S3-bg-idle-time-steps.json', 'S3-bg-idle-time-steps')
a, b = r['anchor'], r['replacement']
assert a.endswith('})(V,ee)') and b.endswith('})(V,ee)')
edit(TR, a[:-len('(V,ee)')] + '(mixins,rt)', b[:-len('(V,ee)')] + '(mixins,rt)')

# 130: least-used-first fiber order in stepBackgroundThreads (readable form of the recipe's code)
OLD130 = """const startIdx=this._bgRoundRobinIdx%n;
let anyDone=false;
for(let k=0;k<n;k++){
if(totalOps>=maxTotalOps||bgNowMs()>=deadline)break;
const f=list[(startIdx+k)%n];
if(!f||f.done){anyDone=true;continue;}
if(f.state==="SLEEPING"||f.state==="WAITING"||f.state==="PARKED"){
if(f.wakeAtMs>0&&vNow>=f.wakeAtMs){
f.state="RUNNABLE";
f.waitObj=null;
f.wakeAtMs=0;
}else{
continue;}
}else if(f.state==="WAITING_QUEUE"){
const q=f.waitQueue;
if(q&&_IA(q._arr)&&q._arr.length>0){
f.state="RUNNABLE";
f.waitQueue=null;
}else{
continue;}}
if(f.state==="RUNNABLE"){
const sliceOps=Math.min(perFiberMaxOps,maxTotalOps-totalOps);
totalOps+=stepBgFiber(this,f,sliceOps,deadline);
if(f.done)anyDone=true;}}
this._bgRoundRobinIdx=(startIdx+1)%Math.max(1,list.length);
"""
NEW130 = """const startIdx=this._bgRoundRobinIdx%n;
let anyDone=false;
// S3-bg-fair-least-used-first: wake every fiber that is due, then run the runnable ones least recently used first
// (their use decays by half per second), so one busy fiber cannot take the whole frame budget from the others.
const runnable=[];
const useNow=bgNowMs();
let served=0;
for(let k=0;k<n;k++){
const f=list[(startIdx+k)%n];
if(!f||f.done){anyDone=true;continue;}
if(f.state==="SLEEPING"||f.state==="WAITING"||f.state==="PARKED"){
if(f.wakeAtMs>0&&vNow>=f.wakeAtMs){
f.state="RUNNABLE";
f.waitObj=null;
f.wakeAtMs=0;
}else{
continue;}
}else if(f.state==="WAITING_QUEUE"){
const q=f.waitQueue;
if(q&&_IA(q._arr)&&q._arr.length>0){
f.state="RUNNABLE";
f.waitQueue=null;
}else{
continue;}}
if(f.state==="RUNNABLE"){
let use=f._bgUse||0;
if(use)use*=Math.pow(0.5,(useNow-(f._bgUseT||useNow))/1000);
f._bgUse=use;
f._bgUseT=useNow;
runnable.push(f);}}
runnable.sort((x,y)=>x._bgUse-y._bgUse);
for(let k=0;k<runnable.length;k++){
if(totalOps>=maxTotalOps||bgNowMs()>=deadline)break;
const f=runnable[k];
if(f.done||f.state!=="RUNNABLE")continue;
const t0=bgNowMs();
const sliceOps=Math.min(perFiberMaxOps,maxTotalOps-totalOps);
totalOps+=stepBgFiber(this,f,sliceOps,deadline);
served++;
f._bgUse+=bgNowMs()-t0+0.01;
f._bgUseT=bgNowMs();
if(f.done)anyDone=true;}
this._bgS3Served=(this._bgS3Served||0)+served;
this._bgRoundRobinIdx=(served+startIdx)%Math.max(1,list.length);
"""
_s = open(os.path.join(W, TR), encoding='utf-8', newline='').read()
_nl = '\r\n' if '\r\n' in _s[:5000] else '\n'
edit(TR, OLD130.replace('\n', _nl), NEW130.replace('\n', _nl))

# S4 140: engine ZipFile.getEntry / getInputStream in the B3 zip view (readable source names: rt, zip, index, centralDirectory)
GE = '"getEntry(Ljava/lang/String;)Ljava/util/zip/ZipEntry;"'; GI = '"getInputStream(Ljava/util/zip/ZipEntry;)Ljava/io/InputStream;"'
edit(TR, 'if(sig!=="entries()Ljava/util/Enumeration;"&&sig!=="stream()Ljava/util/stream/Stream;"&&sig!=="size()I")return null;',
     'if(sig!=="entries()Ljava/util/Enumeration;"&&sig!=="stream()Ljava/util/stream/Stream;"&&sig!=="size()I"&&sig!==' + GE + '&&sig!==' + GI + ')return null;')
edit(TR, 'csize:r32(q+20),size:r32(q+24)});', 'csize:r32(q+20),size:r32(q+24),lho:r32(q+42)});')
edit(TR, 'return zip.__wcZipIdx=out;}', '// S4-140: keep the archive bytes for getInputStream\nzip.__wcZipBytes=u;\nreturn zip.__wcZipIdx=out;}')
S4 = '''if(sig==="size()I")return index.length|0;
// S4-140: getEntry(name) and getInputStream(entry) read the entry from the same central directory and bytes, so mod
// code that opens its own jar through the engine's ZipFile gets the entry (stored or deflated) without the engine.
if(sig===GE||sig===GI){
const a0=arguments[0];
if(a0==null)throw rt.makeException("java/lang/NullPointerException",null);
const name=typeof a0==="string"?a0:sig===GE?String(a0):(typeof a0._name==="string"?a0._name:rt.invokeVirtual(a0,"getName","()Ljava/lang/String;",[]));
let byName=zip.__wcZipByName;
if(!byName){
byName=new Map();
for(let k=0;k<index.length;k++)if(!byName.has(index[k].name))byName.set(index[k].name,index[k]);
zip.__wcZipByName=byName;}
let d=byName.get(name);
if(!d&&sig===GE&&!name.endsWith("/"))d=byName.get(name+"/");
if(!d)return null;
if(sig===GE){
const dosDate=d.time>>>16,dosTime=d.time&65535;
return{__cls:"java/util/zip/ZipEntry",_name:d.name,_size:BigInt(d.size),_csize:BigInt(d.csize),_crc:BigInt(d.crc>>>0),_method:d.method,
_time:BigInt(new Date(1980+(dosDate>>9&127),(dosDate>>5&15)-1,dosDate&31,dosTime>>11&31,dosTime>>5&63,(dosTime&31)*2).getTime()),_comment:null};}
let u=zip.__wcZipBytes;
if(!u){zip.__wcZipIdx=null;centralDirectory(zip);u=zip.__wcZipBytes;}
const o=d.lho,start=o+30+(u[o+26]|u[o+27]<<8)+(u[o+28]|u[o+29]<<8),raw=u.subarray(start,start+d.csize);
let data;
if(d.method===0)data=raw.slice();
else if(d.method===8){
// raw deflate wrapped as gzip (header, data, CRC-32, size) for the runtime's inflater
const g=new Uint8Array(raw.length+18);
g.set([31,139,8,0,0,0,0,0,0,255],0);
g.set(raw,10);
const t=10+raw.length,c=d.crc>>>0,s=d.size>>>0;
g[t]=c&255;g[t+1]=c>>>8&255;g[t+2]=c>>>16&255;g[t+3]=c>>>24&255;
g[t+4]=s&255;g[t+5]=s>>>8&255;g[t+6]=s>>>16&255;g[t+7]=s>>>24&255;
data=rt._inflateGzip(g);}
else throw rt.makeException("java/util/zip/ZipException","invalid compression method "+d.method+" for "+d.name);
const b=new Int8Array(data.buffer,data.byteOffset,data.byteLength);
b.__cls="[B";b.__elemType="B";
globalThis.__wcZipRead=(globalThis.__wcZipRead||0)+1;
if(globalThis.__wcZipRead===1)console.info("[S4-140] engine ZipFile.getInputStream for mod code: first entry "+d.name+" ("+b.length+" bytes)");
return rt.newInstance("java/io/ByteArrayInputStream","([B)V",[b]);}'''.replace('GE', GE).replace('GI', GI)
edit(TR, 'if(sig==="size()I")return index.length|0;', S4)

# A4 093: inside E-accessor's installer, which U3 carried as the recipe's own text in ((V,q)=>{...})(mixins,rt);
# the only name to change is Qa (class parser) -> parseClass, as the rest of that installer already uses.
import re as _re
r = rec('20__093-A4-early-class-mixin-field-inits.json', 'A4-early-class-mixin-field-inits')
a, b = r['anchor'], r['replacement']
assert b.endswith(a); ins = b[:-len(a)]
ins = _re.sub(r'(?<![\w$.])Qa(?![\w$])', 'parseClass', ins)
assert not _re.search(r'(?<![\w$.])B\.', ins), 'B used'
edit(TR, a, ins + a)

# S2-060 / S3-100 definitions: self-contained helper functions placed before stepBgFiber (minified `ha`), as the
# recipes do. Global names: Ft = decodeCodeForBg, Gc = BG_YIELD_SIGNAL, Jc = parseMethodDescriptor (source names).
def defs(fn, i, ren):
    r = rec(fn, i); a, b = r['anchor'], r['replacement']
    assert b.endswith(a); ins = b[:-len(a)]
    for k, v in ren.items(): ins = _re.sub(r'(?<![\w$.])%s(?![\w$])' % _re.escape(k), v, ins)
    return ins
ANCH = 'function stepBgFiber(rt,fiber,maxOps,deadlineMs){'
s2 = defs('31__060-S2-interp-compiled-leaves.json', 'S2-060-interp-leaf-def', {'Ft': 'decodeCodeForBg'})
s3 = defs('35__100-S3-compiled-calls-by-receiver.json', 'S3-100-cha-safe-def', {'Ft': 'decodeCodeForBg', 'Gc': 'BG_YIELD_SIGNAL', 'Jc': 'parseMethodDescriptor'})
edit(TR, ANCH, '// S2-060-interp-leaf-def: a compiled callee with no virtual call, no wait and only initialized classes runs as a leaf.\n' + s2 + '\n' + ANCH)
edit(TR, ANCH, '// S3-100-cha-safe-def: virtual calls whose every receiver class (class hierarchy) is safe also run compiled.\n' + s3 + '\n' + ANCH)

# S1-020-interp-field-ic-use: the background interpreter's getfield goes through the field inline cache
edit(TR, 'const obj=S.pop();\nconst v=rt.getField(obj,ref.owner,ref.name,ref.descriptor);\nbgPushRet(S,ref.descriptor,v);',
     'const obj=S.pop();\n// S1-020-interp-field-ic-use: field inline cache on the constant-pool ref\nconst v=rt._s1GetFieldIC(ref,obj);\nbgPushRet(S,ref.descriptor,v);')
# S1-021-interp-virtual-ic: the background interpreter's invokevirtual/invokeinterface caches the receiver class,
# member alias and target on the constant-pool ref (keyed by receiver class, cache epoch and calling class)
OLD21 = """if(!handledDirect){
const rClsName=rt._getClassName(recv);
const rCls=rt._resolveClassNoInit(rClsName);
const rName=rt.resolveMemberAliasInHierarchy(ref.owner||rClsName,ref.name,ref.descriptor);
if(rCls.name===_JLI+"MethodHandle"&&(rName==="invoke"||rName==="invokeExact")){"""
NEW21 = """if(!handledDirect){
// S1-021-interp-virtual-ic: inline cache of receiver class, member alias and target on the constant-pool ref
const icv=ref.__s1v,icEpoch=rt._cacheEpoch;
const icHit=icv!==undefined&&recv!=null&&typeof recv==="object"&&recv.__cls===icv.c&&icv.e===icEpoch&&icv.k===frame.cls.name&&!rt._deferInvalidate;
const rClsName=icHit?icv.r:rt._getClassName(recv);
const rCls=icHit?icv.M:rt._resolveClassNoInit(rClsName);
const rName=icHit?icv.T:rt.resolveMemberAliasInHierarchy(ref.owner||rClsName,ref.name,ref.descriptor);
if(rCls.name===_JLI+"MethodHandle"&&(rName==="invoke"||rName==="invokeExact")){"""
OLD21b = """}else{
found=lookupVirtualTarget(rt,rCls,ref.owner,ref.name,ref.descriptor,rName,op===0xB9,frame.cls.name,null);
if(found&&found.fn&&found.fn.__abstractMethodTrap&&(rCls.isStub||rCls.isNative||rt._hasStubAncestor(rCls))){
found=null;}
if(!found){"""
NEW21b = """}else{
if(icHit){found=icv.n;}else{
found=lookupVirtualTarget(rt,rCls,ref.owner,ref.name,ref.descriptor,rName,op===0xB9,frame.cls.name,null);
if(found&&found.fn&&found.fn.__abstractMethodTrap&&(rCls.isStub||rCls.isNative||rt._hasStubAncestor(rCls))){
found=null;}
if(found&&recv!=null&&typeof recv==="object"&&typeof recv.__cls==="string"&&!rt._deferInvalidate&&icEpoch===rt._cacheEpoch)
ref.__s1v={c:recv.__cls,e:icEpoch,k:frame.cls.name,r:rClsName,M:rCls,T:rName,n:found};}
if(!found){"""
edit(TR, OLD21, NEW21)
edit(TR, OLD21b, NEW21b)

# S1-023-remap-scan-indexof: remap262ClassBytes checks ~45 markers; decode the class bytes once as latin1 and use
# indexOf, falling back to the byte scan (bytesContainAscii) when decoding is not possible.
p = os.path.join(W, TR); s = open(p, encoding='utf-8', newline='').read()
if 'S1-023-remap-scan-indexof' not in s:
    a = s.index('function remap262ClassBytes(b,is121,isSrg){\nb=webcraftSourcePort(b);\n')
    h0 = a + len('function remap262ClassBytes(b,is121,isSrg){\nb=webcraftSourcePort(b);\n')
    e = s.index('if(!has262&&!has121&&!hasSrg)return b;', h0)
    body = s[h0:e]; n = body.count('bytesContainAscii(b,')
    _ra = rec('25__023-S1-remap-scan-indexof.json', 'S1-023-remap-scan-indexof')['anchor']; assert n == _ra.count('cr(t,'), (n, _ra.count('cr(t,'))
    helper = ('// S1-023-remap-scan-indexof: decode the class bytes once as latin1 and look the markers up with indexOf\n'
              'let latin1;\n'
              'const has=function(marker){\n'
              'if(latin1===undefined){latin1=null;\n'
              'try{if(b instanceof Uint8Array&&!(typeof SharedArrayBuffer!=="undefined"&&b.buffer instanceof SharedArrayBuffer))'
              'latin1=(globalThis.__s1Latin1||(globalThis.__s1Latin1=new TextDecoder("latin1"))).decode(b);}catch(x){latin1=null;}}\n'
              'return latin1===null?bytesContainAscii(b,marker):latin1.indexOf(marker)>=0;};\n')
    s = s[:h0] + helper + body.replace('bytesContainAscii(b,', 'has(') + s[e:]
    open(p, 'w', encoding='utf-8', newline='').write(s); print('edited S1-023', n)
# S1-024-loop-budget-working-loops: a loop whose steps take >= 0.25 ms each is doing work, not spinning: 10x budget
edit(TR, 'const budget=poisoned?LOOP_POISON_MS:((rt.loopBudgetMs>0)?rt.loopBudgetMs:LOOP_BUDGET_MS);',
     '// S1-024-loop-budget-working-loops: steps of 0.25 ms or more each are real work, not a spin: 10x the budget\n'
     'const budget=poisoned?LOOP_POISON_MS:((rt.loopBudgetMs>0)?rt.loopBudgetMs:LOOP_BUDGET_MS)*(steps>0&&el/steps>=0.25?10:1);')

BR = 'target_teavm_263/wasm-gc/minecraft-web-jvm-bridge.js'
# S1-030-file-creation-time: a file's creationTime stays the same across calls (first value kept per path)
edit(BR, 'creationTime(){return _O(_JN+"file/attribute/FileTime",{_ms:this._ms||Date.now()});},',
     'creationTime(){\n// S1-030-file-creation-time: the first creation time seen for a path is kept, so it does not change on every call\n'
     'var times=globalThis.__s1CreationTimes||(globalThis.__s1CreationTimes=new Map()),path=String(this._path||"/"),t=times.get(path);\n'
     'if(t===undefined){t=this._ms||Date.now();times.set(path,t);}\n'
     'return _O(_JN+"file/attribute/FileTime",{_ms:t});},')
# S1-031-filechannel-open-dir: FileChannel.open(dir) for reading gives an empty read-only channel instead of NoSuchFileException
edit(BR, '}else{\nif(!o.write||!(o.create||o.createNew)){throw rt.makeException(_JN+"file/NoSuchFileException",norm);}',
     '}else{\n// S1-031-filechannel-open-dir: a directory opened for reading is an empty read-only channel\n'
     'if(!o.write&&VFS.isDirectory(norm)){return _O(_JN+"channels/FileChannel",{_path:norm,_pos:0,_append:false,_closed:false,_read:true,_write:false,_del:false,_ro:new Uint8Array(0)});}\n'
     'if(!o.write||!(o.create||o.createNew)){throw rt.makeException(_JN+"file/NoSuchFileException",norm);}')
# S2-050-moddata-persist: mod-made top-level folders are kept in IndexedDB and restored on the next start
r = rec('30__050-S2-moddata-persist.json', 'S2-050-moddata-persist-init')
rep = r['replacement']; h = 'sg=((globalThis.__s2ModData||(globalThis.__s2ModData='; t = ')),()=>{var e,_=Object.create(null),'
assert rep.startswith(h) and rep.endswith(t); iife = rep[len(h):-len(t)]
edit(BR, 'var VFS=createVirtualFs();',
     '// S2-050-moddata-persist-init: mod-made top-level folders (outside the game\'s own) are stored in IndexedDB\n'
     '// ("minecraft_web263_moddata") and put back when the engine file system attaches.\n'
     'if(!globalThis.__s2ModData)globalThis.__s2ModData=' + iife + ';\nvar VFS=createVirtualFs();')
edit(BR, 'if(idbReady){carryOver();}else if(!idbFailed){carryPending=true;}},\nhasEngine(){',
     'if(idbReady){carryOver();}else if(!idbFailed){carryPending=true;}\n// S2-050-moddata-persist-attach\ntry{if(globalThis.__s2ModData)globalThis.__s2ModData.attach(engineFs);}catch(_eMd){}},\nhasEngine(){')

# S2-080-semaphore-blocks: Semaphore.acquire with too few permits makes a background thread wait (its fiber yields and
# the call is retried after a release notifies) instead of taking the count below zero; release notifies waiters.
edit(TR, 'const _semRel=function(n){const d=n===undefined?1:(n|0);this._permits=(this._permits|0)+d;};\n',
     'const _semRel=function(n){const d=n===undefined?1:(n|0);this._permits=(this._permits|0)+d;};\n'
     '// S2-080-semaphore-blocks: acquire waits in a background thread when permits are short; release wakes it\n'
     'const _semAcqWait=function(n){\n'
     'const d=n===undefined?1:(n|0);\n'
     'if(d<0)throw rt.makeException("java/lang/IllegalArgumentException",null);\n'
     'if((this._permits|0)>=d){this._permits=(this._permits|0)-d;return;}\n'
     'const f=rt._bgActiveFiber;\n'
     'if(f&&rt._bgNativeDepth===0&&typeof rt._bgYieldWait==="function"){f._retryInvoke=true;rt._bgYieldWait(this._s2wait||(this._s2wait={}),0);}\n'
     'this._permits=(this._permits|0)-d;};\n'
     '_semAcqWait.__waits=true;\n'
     'const _semRelNotify=function(n){\n'
     'const d=n===undefined?1:(n|0);\n'
     'if(d<0)throw rt.makeException("java/lang/IllegalArgumentException",null);\n'
     'this._permits=(this._permits|0)+d;\n'
     'if(this._s2wait)rt._bgNotifyObject(this._s2wait,true);};\n')
edit(TR, 'acquire:_semAcq,"acquire()V"(){this._permits=(this._permits|0)-1;},"acquire(I)V":_semAcq,\n'
         'acquireUninterruptibly:_semAcq,"acquireUninterruptibly()V"(){this._permits=(this._permits|0)-1;},"acquireUninterruptibly(I)V":_semAcq,',
     'acquire:_semAcqWait,"acquire()V":_semAcqWait,"acquire(I)V":_semAcqWait,\n'
     'acquireUninterruptibly:_semAcqWait,"acquireUninterruptibly()V":_semAcqWait,"acquireUninterruptibly(I)V":_semAcqWait,')
edit(TR, 'release:_semRel,"release()V"(){this._permits=(this._permits|0)+1;},"release(I)V":_semRel,',
     'release:_semRelNotify,"release()V":_semRelNotify,"release(I)V":_semRelNotify,')

# S3-100-cha-safe-run: a compiled callee proven safe (S3 check, still valid for this class set) runs through __s3Run
edit(TR, 'rv=(targetFn.__methodDef&&!0===targetFn.__methodDef.__s2leaf&&(rt._bgNativeDepth=1),rt._callFound(found,isStatic?void 0:recv,args,ref.descriptor));',
     'rv=(targetFn.__methodDef&&!0===targetFn.__methodDef.__s3r&&targetFn.__methodDef.__s3v===__s3V(rt)?__s3Run(rt,found,isStatic?void 0:recv,args,ref.descriptor,targetFn.__methodDef):rt._callFound(found,isStatic?void 0:recv,args,ref.descriptor));')

# 161 (B88-139-modrinth-native-safe-pack-mods): the same ids in the Modrinth twin of the native-file scan's safe list
IDS = ['polyplus', 'gg-sona-eos', 'oneconfig', 'ca-weblite-java-objc-bridge', 'c2me-opts-natives-math', 'smartsearch',
       'com-microsoft-onnxruntime-onnxruntime', 'ai-djl-huggingface-tokenizers', 'spark', 'macos-input-fixes',
       'macos-input-fixes-helper', 'voicechat', 'simple-voice-chat']
MR = 'target_teavm_263/wasm-gc/minecraft-web-modrinth.js'
edit(MR, '\tvar NATIVE_SAFE_MOD_SLUGS = {\n',
     '\tvar NATIVE_SAFE_MOD_SLUGS = {\n\t\t// B88 recipe 161: mods of the pack whose native side files are optional (they ran on beta.84 without them)\n\t\t'
     + ', '.join('"%s": true' % i for i in IDS) + ',\n')
