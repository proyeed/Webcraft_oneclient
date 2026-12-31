"""DIAGNOSIS ONLY (E8 bisect, never handed over): 070 with a localStorage e8.hold list of plugin mixins it does not add. Build recipe 070 (E6, owner E): a mixin config's IMixinConfigPlugin.getMixins() names go into the config's own mixin list.
usage: mkrecipe-070d.py <out.json> <held,names>
On desktop Mixin asks the config plugin for extra mixins (getMixins()) and adds them to the config. In Webcraft those names never
reach the config, so Mixin refuses the classes ("The mixin is missing from mixins.polycompose.json which owns package ...") and
never applies them (PolyCompose's Mixin_GuiRendererKeptMeshes). Here the config parser asks the plugin itself (the plugin class is
instantiated and its getMixins() called, the list Mixin would get) and appends the names to the config's "mixins" list; the
config's resource bytes are served with that list too, so Mixin's own reading of the config sees the same names."""
import json, sys, subprocess
anchor = 'function Q(e){var t;return void 0!==e.json?e.json:(t=e.mod,t=q.getResourceBytes(e.name)||(t&&t.dir&&t.dir.entries.has(e.name)?Vo(t.dir,t.dir.entries.get(e.name),!1):null),e.json=t?JSON.parse(Hc(t)):null)}'
repl = ('function Q(e){var t;if(void 0!==e.json)return e.json;t=e.mod,t=q.getResourceBytes(e.name)||(t&&t.dir&&t.dir.entries.has(e.name)?Vo(t.dir,t.dir.entries.get(e.name),!1):null),e.json=t?JSON.parse(Hc(t)):null;'
        'try{var __j=e.json,__p=__j&&"string"==typeof __j.plugin?__j.plugin.trim():"";if(__p){var __pn=__p.replace(/\\./g,"/"),__o=q.newInstance(__pn,"()V",[]),'
        '__L=__o?q.invokeVirtual(__o,"getMixins","()Ljava/util/List;",[]):null,__a=[];if(__L){if(Array.isArray(__L))__a=__L.slice();else{var __n=q.invokeInterface(__L,"java/util/List","size","()I",[])|0;'
        'for(var __i=0;__i<__n;__i++)__a.push(q.invokeInterface(__L,"java/util/List","get","(I)Ljava/lang/Object;",[__i]))}}'
        'var __hold=new Set(' + json.dumps(sys.argv[2].split(',')) + ');__hold.size&&console.warn(\"[E-070d] DIAGNOSIS ONLY: holding back \"+[...__hold].join(\", \"));var __m=Array.isArray(__j.mixins)?__j.mixins:__j.mixins=[],__have=new Set([].concat(__j.mixins||[],__j.client||[],__j.server||[]).map(String)),__add=[];'
        'for(var __x of __a){var __s=null==__x?"":"string"==typeof __x?__x:q.asJsString?String(q.asJsString(__x)):String(__x);__s&&!__have.has(__s)&&!__hold.has(__s)&&(__have.add(__s),__m.push(__s),__add.push(__s))}'
        'if(__add.length){e.__pluginMixins=__add;var __b=new TextEncoder().encode(JSON.stringify(__j)),__nm=e.name;if(!q.__e070rb){q.__e070rb=new Map;var __g=q.getResourceBytes;'
        'q.getResourceBytes=function(n){var r=q.__e070rb.get(String(n));return r?r:__g.apply(this,arguments)}}q.__e070rb.set(__nm,__b);'
        '"undefined"!=typeof console&&console.info&&console.info("[E-070] "+__nm+": "+__add.length+" mixin(s) from its plugin "+__p+".getMixins(): "+__add.join(", "))}}}'
        'catch(__x){"undefined"!=typeof console&&console.warn&&console.warn("[E-070] plugin mixins for "+e.name+" failed: "+(__x&&(__x.detailMessage||__x.message)||__x))}return e.json}')
open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\chk070d.js', 'w', encoding='utf-8').write('function z(q,Vo,Hc){' + repl + '}')
if subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\chk070d.js']): sys.exit('syntax error')
json.dump([{"id": "E-plugin-mixins-config-DIAG-hold", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": repl}], open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(repl))


