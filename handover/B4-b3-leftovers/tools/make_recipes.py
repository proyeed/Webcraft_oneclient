"""Write Task B3's hook recipes (reapply.py format) to recipes/030-b3-hooks.json.
Anchors are taken from v30 (D-v30a = stock beta.70 + D's 010/020 recipes), the build the integrator folds these into."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []

# ---------------------------------------------------------------- Async Logger: frame-flushed log queue
ASYNC_Q = (
    'var Q=globalThis.__webcraftAsyncLog;if(!Q){Q=globalThis.__webcraftAsyncLog={on:!1,q:[],s:!1,cap:16384,policy:"",threshold:"INFO",f:null,g:!1,'
    'lv:{TRACE:600,DEBUG:500,INFO:400,WARN:300,ERROR:200,FATAL:100},'
    'drop(l,p,m){var f=this.f;if(!f)return!1;var n=String(p).slice(5,-1);m=String(m);'
    'return f.levels.indexOf(String(l).toUpperCase())>=0||f.loggers.indexOf(n)>=0||f.strings.some(function(s){return m.indexOf(s)>=0})||f.regexes.some(function(r){return r.test(m)})},'
    'write(l,p,m){"error"===l?console.error(p,m):console.warn(p,m)},'
    'push(l,p,m){if(this.g&&this.drop(l,p,m))return;if(this.q.length/3>=this.cap){if(/^discard$/i.test(this.policy)&&(this.lv[String(l).toUpperCase()]||0)>=(this.lv[String(this.threshold).toUpperCase()]||400))return;this.flush()}'
    'this.q.push(l,p,m);if(!this.s){this.s=!0;var F=this.flush.bind(this);"function"==typeof requestAnimationFrame?requestAnimationFrame(F):setTimeout(F,16)}},'
    'flush(){this.s=!1;var q=this.q;this.q=[];for(var i=0;i<q.length;i+=3)(this.g||!this.drop(q[i],q[i+1],q[i+2]))&&this.write(q[i],q[i+1],q[i+2])}};'
    '"function"==typeof addEventListener&&addEventListener("pagehide",function(){Q.flush()})}'
)
ASYNC_PROPS = (
    'if(0===e.indexOf("asynclogger.webcraft.")||"log4j2.asyncLoggerRingBufferSize"===e||"log4j2.asyncQueueFullPolicy"===e||"log4j2.discardThreshold"===e){' + ASYNC_Q +
    'var v=c[e],L=function(x){return String(x).split("\\n").filter(Boolean)};'
    'if("asynclogger.webcraft.queue"===e)Q.on="true"===v;else if("log4j2.asyncLoggerRingBufferSize"===e)Q.cap=Number(v)||16384;'
    'else if("log4j2.asyncQueueFullPolicy"===e)Q.policy=v;else if("log4j2.discardThreshold"===e)Q.threshold=v;'
    'else if("asynclogger.webcraft.filter.global"===e)Q.g="true"===v;'
    'else if(0===e.indexOf("asynclogger.webcraft.filter.")){Q.f=Q.f||{levels:[],loggers:[],strings:[],regexes:[]};var k2=e.slice(28);'
    'Q.f[k2]="regexes"===k2?L(v).map(function(x){return new RegExp("^(?:"+x+")$")}):L(v)}}'
)
R.append(dict(
    id='b3-asynclogger-props', target='jvm:js_translator.js',
    anchor='c[e]=null==t?"null":b(t);if(e==="webcraft.rsls.sources"',
    replacement='c[e]=null==t?"null":b(t);' + ASYNC_PROPS + 'if(e==="webcraft.rsls.sources"',
    note='Async Logger (B3): System.setProperty of asynclogger.webcraft.* / log4j2 async keys configures the frame-flushed log queue.'))
R.append(dict(
    id='b3-asynclogger-queue', target='jvm:js_translator.js',
    anchor='"error"===a&&console.error?console.error("[mod:"+e+"]",t):"warn"===a&&console.warn&&console.warn("[mod:"+e+"]",t))}}',
    replacement='globalThis.__webcraftAsyncLog&&globalThis.__webcraftAsyncLog.on&&("error"===a||"warn"===a)?globalThis.__webcraftAsyncLog.push(a,"[mod:"+e+"]",t):'
                '"error"===a&&console.error?console.error("[mod:"+e+"]",t):"warn"===a&&console.warn&&console.warn("[mod:"+e+"]",t))}}',
    note='Async Logger (B3): mod log calls enqueue when the queue is on; the queue is written once per frame (requestAnimationFrame).'))

# ---------------------------------------------------------------- Polytone: 26.2 calls its RenderPassMixin port leads into
SHIM_BIND = ('q(M).has("getSwingAnimation(F)F")&&(A.methodDefs[e]={name:"getAttackAnim",descriptor:"(F)F",accessFlags:Ka,code:null},'
             'ne.set(A.name+"."+e,ae(function(e,t,a){return e.invokeVirtual(t,"getSwingAnimation"')
TEX = '(Ljava/lang/String;Lcom/mojang/renderpearl/api/textures/GpuTextureView;Lcom/mojang/renderpearl/api/textures/GpuSampler;)V'
POLY_SHIMS = (
    'if("com/mojang/renderpearl/api/pipeline/RenderPipeline"===A.name&&q(M).has("getShaders()Ljava/util/Map;"))'
    'for(let[e,t]of[["getFragmentShader","FRAGMENT"],["getVertexShader","VERTEX"]]){let a=e+"()Lnet/minecraft/resources/Identifier;";'
    'void 0===A.methodDefs[a]&&(A.methodDefs[a]={name:e,descriptor:"()Lnet/minecraft/resources/Identifier;",accessFlags:Ka,code:null},'
    'ne.set(A.name+"."+a,ae(function(e,n){var r=e.invokeVirtual(n,"getShaders","()Ljava/util/Map;",[]);'
    'return null==r?null:e.invokeVirtual(r,"get","(Ljava/lang/Object;)Ljava/lang/Object;",[e.getStatic("com/mojang/renderpearl/api/pipeline/ShaderType",t)])})))}'
    'if("com/mojang/renderpearl/frontend/FrontendRenderPass"===A.name&&q(M).has("setUniform' + TEX + '")){let e="bindTexture' + TEX + '";'
    'void 0===A.methodDefs[e]&&(A.methodDefs[e]={name:"bindTexture",descriptor:"' + TEX + '",accessFlags:Ka,code:null},'
    'ne.set(A.name+"."+e,ae(function(e,t,a,n,r){return e.invokeVirtual(t,"setUniform","' + TEX + '",[a,n,r])})))}'
)
R.append(dict(
    id='b3-polytone-shims', target='jvm:js_translator.js',
    anchor='if("net/minecraft/world/entity/LivingEntity"===A.name){let e="getAttackAnim(F)F",',
    replacement=POLY_SHIMS + 'if("net/minecraft/world/entity/LivingEntity"===A.name){let e="getAttackAnim(F)F",',
    binds={k: SHIM_BIND for k in ('q', 'M', 'Ka', 'ne', 'ae')},
    note='Polytone (B3): 26.2 RenderPipeline.getFragmentShader()/getVertexShader() -> 26.3 getShaders().get(ShaderType), '
         'RenderPass.bindTexture(name, view, sampler) -> FrontendRenderPass.setUniform(name, view, sampler), next to Webcraft\'s own legacy shims.'))

# ---------------------------------------------------------------- cwb: 26.3 Window's SDL fullscreen calls -> browser Fullscreen API
FS = ('SDL_SetWindowFullscreen(e,t){try{if("undefined"!=typeof document){var a=!!t&&0!==t,d=document;'
      'if(a&&!d.fullscreenElement&&d.documentElement&&d.documentElement.requestFullscreen){var p=d.documentElement.requestFullscreen();p&&p.catch&&p.catch(function(){})}'
      'else if(!a&&d.fullscreenElement&&d.exitFullscreen){var q=d.exitFullscreen();q&&q.catch&&q.catch(function(){})}}}catch(x){}return 1},'
      'SDL_SetWindowFullscreenMode:$g,SDL_GetWindowFullscreenMode(){return null},SDL_SyncWindow:$g,SDL_RestoreWindow:$g,'
      'SDL_SetWindowBordered:$g,SDL_SetWindowPosition:$g,SDL_SetWindowSize:$g')
R.append(dict(
    id='b3-cwb-sdl-fullscreen', target='jvm:js_bridge.js',
    anchor='SDL_GetWindowFlags(){return ag(ot,0)},SDL_SetWindowTitle:eg,SDL_FlashWindow:$g}}',
    replacement='SDL_GetWindowFlags(){return ag(ot,"undefined"!=typeof document&&document.fullscreenElement?1:0)},SDL_SetWindowTitle:eg,SDL_FlashWindow:$g,' + FS + '}}',
    note='Cubes Without Borders (B3): 26.3 Window.setMode() SDL calls go to the browser Fullscreen API (requestFullscreen / exitFullscreen); '
         'SDL_GetWindowFlags reports SDL_WINDOW_FULLSCREEN from document.fullscreenElement; no display modes (exclusive resolves to borderless); '
         'window move/resize/border calls succeed with nothing to do, as the page canvas follows the browser viewport.'))

# ---------------------------------------------------------------- zip gap: mod-side java.util.zip.ZipFile view over engine archives
R.append(dict(
    id='b3-zip-tag-engine-alloc', target='jvm:js_translator.js',
    anchor='var e=this._engine.allocFor(i);if(null!==e)return i._allocFn=e,i._allocEpoch=z,e}',
    replacement='var e=this._engine.allocFor(i);if(null!==e){if("java/util/zip/ZipFile"===i.name||"java/util/jar/JarFile"===i.name){let f=e,N=i.name;'
                'e=function(){var o=f.apply(this,arguments);return o&&"object"==typeof o&&o.__cls!==N&&(o.__wcAs=N),o}}return i._allocFn=e,i._allocEpoch=z,e}}',
    note='zip view (B3): a java.util.zip.ZipFile/JarFile that interpreted code creates is an engine object whose wrapper class is '
         'web/engine/Other$N (the engine table does not name ZipFile); remember the class it was created as.'))
R.append(dict(
    id='b3-zip-instanceof', target='jvm:js_translator.js',
    anchor='isInstanceOf(t,e){if(null==t)return!1;var a=this.resolveClassName(e);if(a===ac)return!0;',
    replacement='isInstanceOf(t,e){if(null==t)return!1;var a=this.resolveClassName(e);if(a===ac)return!0;if(void 0!==t.__wcAs&&this._isAssignableFrom(t.__wcAs,a))return!0;',
    note='zip view (B3): an object created as java.util.zip.ZipFile is an instance of ZipFile for checkcast/instanceof '
         '(fixes ModernFix "Other$N cannot be cast to java/util/zip/ZipFile").'))
R.append(dict(
    id='b3-zip-init-arg', target='jvm:js_translator.js',
    anchor='invokeSpecial(e,t,a,n,r,i){if(null==e)throw this.makeException(nc,"Cannot invokeSpecial "+t+"."+a+n+" on null");',
    replacement='invokeSpecial(e,t,a,n,r,i){if(null==e)throw this.makeException(nc,"Cannot invokeSpecial "+t+"."+a+n+" on null");'
                '"<init>"===a&&void 0!==e.__wcAs&&r&&0<r.length&&(e.__wcZipArg=r[0]);',
    note='zip view (B3): remember the File/String a ZipFile was opened on, for the methods the engine does not give mods.'))

ZIPVIEW = (
    '(globalThis.__webcraftZipView||(globalThis.__webcraftZipView=function(t,n,sig){'
    'if("entries()Ljava/util/Enumeration;"!==sig&&"stream()Ljava/util/stream/Stream;"!==sig&&"size()I"!==sig)return null;'
    'function cd(z){'
    'if(z.__wcZipIdx)return z.__wcZipIdx;var f=z.__wcZipArg,p=null;'
    'if(null!=f)p="string"==typeof f?f:t.invokeVirtual(f,"getPath","()Ljava/lang/String;",[]);'
    'else if("function"==typeof z.getName)p=z.getName();'
    'if(null==p)throw t.makeException("java/io/IOException","zip view: archive path unknown");'
    'var s=t.newInstance("java/io/FileInputStream","(Ljava/lang/String;)V",[p]),b;'
    'try{b=t.invokeVirtual(s,"readAllBytes","()[B",[])}finally{try{t.invokeVirtual(s,"close","()V",[])}catch(x){}}'
    'var u=b instanceof Uint8Array?b:ArrayBuffer.isView(b)?new Uint8Array(b.buffer,b.byteOffset,b.byteLength):Uint8Array.from(b||[],function(v){return 255&v}),'
    'L=u.length,r16=function(o){return u[o]|u[o+1]<<8},r32=function(o){return(u[o]|u[o+1]<<8|u[o+2]<<16|u[o+3]<<24)>>>0},e=-1,out=[];'
    'for(var k=L-22;k>=Math.max(0,L-65557);k--)if(80===u[k]&&75===u[k+1]&&5===u[k+2]&&6===u[k+3]){e=k;break}'
    'if(0<=e){var cnt=r16(e+10),off=r32(e+16),td=new TextDecoder;'
    # shortcut: ZIP64 archives (> 65535 entries or > 4 GB) are read only up to what the 32-bit directory names; upgrade if a pack needs it
    'for(var j=0,q=off;(j<cnt||65535===cnt)&&q+46<=L&&33639248===r32(q);j++){var nl=r16(q+28),xl=r16(q+30),cl=r16(q+32);'
    'out.push({name:td.decode(u.subarray(q+46,q+46+nl)),method:r16(q+10),time:r32(q+12),crc:r32(q+16),csize:r32(q+20),size:r32(q+24)});q+=46+nl+xl+cl}}'
    'return z.__wcZipIdx=out}'
    'return function(){var z=this&&"object"==typeof this&&void 0!==this.__e?this:n,idx=cd(z);'
    'if("size()I"===sig)return 0|idx.length;'
    'var l=t.newInstance("java/util/ArrayList","()V",[]);'
    'for(var k=0;k<idx.length;k++){var d=idx[k],en=null;'
    'if("function"==typeof z.getEntry)try{en=z.getEntry(d.name)}catch(x){en=null}'
    'if(en&&"object"==typeof en){void 0!==en.__e&&"java/util/zip/ZipEntry"!==en.__cls&&(en.__wcAs="java/util/zip/ZipEntry")}'
    'else{var dt=d.time>>>16,tm=65535&d.time;'
    'en={__cls:"java/util/zip/ZipEntry",_name:d.name,_size:BigInt(d.size),_csize:BigInt(d.csize),_crc:BigInt(d.crc>>>0),_method:d.method,'
    '_time:BigInt(new Date(1980+(dt>>9&127),(dt>>5&15)-1,31&dt,tm>>11&31,tm>>5&63,2*(31&tm)).getTime()),_comment:null}}'
    't.invokeVirtual(l,"add","(Ljava/lang/Object;)Z",[en])}'
    'return"stream()Ljava/util/stream/Stream;"===sig?t.invokeVirtual(l,"stream","()Ljava/util/stream/Stream;",[])'
    ':t.invokeStatic("java/util/Collections","enumeration","(Ljava/util/Collection;)Ljava/util/Enumeration;",[l])}}))'
)
LACKS_ANCHOR = 'if("object"==typeof n&&void 0!==n.__e&&null!==t._engine&&(t._engine.lacks(n,i+a.d),'
R.append(dict(
    id='b3-zip-view-methods', target='jvm:js_translator.js',
    anchor=LACKS_ANCHOR,
    replacement='if("object"==typeof n&&void 0!==n.__wcAs){var zv=' + ZIPVIEW + '(t,n,i+a.d);if(zv)return wa.kind=2,wa.jsFn=zv,wa}' + LACKS_ANCHOR,
    binds={'wa': 'if("object"==typeof n&&"function"==typeof n[i])return wa.kind=2,wa.jsFn=n[i],wa;'},
    note='zip view (B3): ZipFile.entries()/stream()/size(), which the engine does not give mods, read from the archive\'s own central '
         'directory (the file the ZipFile was opened on, through Webcraft\'s FileInputStream); each entry is the engine\'s own '
         'getEntry(name) result when the engine offers it, else a ZipEntry with the directory\'s name, sizes, CRC, method and time.'))

os.makedirs(os.path.join(H, 'recipes'), exist_ok=True)
out = os.path.join(H, 'recipes', '030-b3-hooks.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
print('wrote', out, len(R), 'recipes')
