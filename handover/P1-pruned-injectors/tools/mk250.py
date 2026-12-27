r"""P1: writes recipes\250-P1-pruner-names-designed-drops.json.
Webcraft's pruneCompatMixinBytes logs every injector it strips as 'Pruned N incompatible 26.3 injector(s)'. Two kinds
of strip are not 26.3 incompatibilities:
  d) ports A2/A6/C8 aim an injector at a webcraft$ method on purpose, so Mixin leaves it out and recipes 092/094/101
     run its handler on the native 26.3 method (their 'A3:'/'A6:'/'C8:' lines say so);
  s) MixinSquared hooks (@TargetHandler, method "@MixinSquared:Handler", require=0) into another mod's mixin
     handler; the stripped ones name Iris (refused), Bobby and Cirrus (not in the pack).
The recipe only changes the console text: the same injectors are stripped, the same prunedCompat records are kept.
Real incompatibilities keep the old 'Pruned ... incompatible 26.3' wording."""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR = ('0<d.length&&console.info("[mods] Pruned "+d.length+" incompatible 26.3 injector(s) from compat mixin "+r+": "'
          '+d.join(", "))')
JS = r'''0<d.length&&((__p1recs,__p1mx,__p1all)=>{let __p1o=[],__p1d=[],__p1s=[],__p1seen=new Set;for(const __p1x of __p1recs){if(!__p1x||__p1x.keep||!__p1x.md)continue;const __p1m=__p1x.md,__p1k=__p1m.name+(__p1m.descriptor||"");if(__p1seen.has(__p1k))continue;__p1seen.add(__p1k);let __p1why="o",__p1th="";try{for(const __p1a of(__p1m.annotations||[])){const __p1t=__p1a&&(__p1a.type||(__p1a.internalName?"L"+__p1a.internalName+";":""))||"",__p1v=__p1a&&__p1a.values||{};if(__p1t==="Lcom/bawnorton/mixinsquared/TargetHandler;"){__p1th=String(__p1v.mixin||"?")+"."+String(__p1v.name||"?");continue}if(__p1t!==__p1x.t)continue;const __p1ms=Array.isArray(__p1v.method)?__p1v.method:(null!=__p1v.method?[__p1v.method]:[]);if(__p1ms.length&&__p1ms.every(function(__p1q){return 0===String(__p1q).indexOf("webcraft$")}))__p1why="d";else if(__p1ms.length&&__p1ms.every(function(__p1q){return"@MixinSquared:Handler"===String(__p1q)}))__p1why="s"}}catch(__p1e){__p1why="o"}if("d"===__p1why)__p1d.push(__p1m.name);else if("s"===__p1why)__p1s.push(__p1m.name+" -> "+(__p1th||"?"));else __p1o.push(__p1m.name)}const __p1named=new Set;for(const __p1x of __p1recs)__p1x&&__p1x.md&&!__p1x.keep&&__p1named.add(__p1x.md.name);for(const __p1n of __p1all)__p1named.has(__p1n)||__p1o.indexOf(__p1n)>=0||__p1o.push(__p1n);0<__p1o.length&&console.info("[mods] Pruned "+__p1o.length+" incompatible 26.3 injector(s) from compat mixin "+__p1mx+": "+__p1o.join(", "));0<__p1d.length&&console.info("[mods] P1: "+__p1d.length+" injector(s) of compat mixin "+__p1mx+" left to Webcraft's engine hook on the native 26.3 method (the port aims them at a webcraft$ method on purpose; see the A3/A6/C8 line for that method): "+__p1d.join(", "));0<__p1s.length&&console.info("[mods] P1: "+__p1s.length+" MixinSquared hook(s) of compat mixin "+__p1mx+" name another mod's mixin handler that this class does not have (require=0; the same as a PC without that mod): "+__p1s.join(", "))})(_,r,d)'''
rec = [{
    'id': 'P1-250-pruner-names-designed-drops',
    'target': 'jvm:js_translator.js',
    'anchor': ANCHOR,
    'replacement': JS,
    'count': 1,
    'binds': {'_': '_.push({md:p,t:L,keep:s,tKeys:$,shareKeys:U})'},
    '_note': ("P1 (it_020806e1). Log text only, in pruneCompatMixinBytes: the same injectors are stripped and the same "
              "prunedCompat records kept. Injectors whose method targets all start with webcraft$ (ports A2-MixinConnectScreen, "
              "A6 x3, C8 MixinChunkRenderingDataPreparer; recipes 092/094/101 run their handlers on the native body) and "
              "MixinSquared @TargetHandler hooks (method \"@MixinSquared:Handler\") are logged as '[mods] P1: ...' lines; "
              "everything else keeps the 'Pruned N incompatible 26.3 injector(s)' line. Anchor exact x1 in stock beta.93 "
              "and in b93-7/b93-7-lithium."),
}]
os.makedirs(P + r'\recipes', exist_ok=True)
out = P + r'\recipes\250-P1-pruner-names-designed-drops.json'
json.dump(rec, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', out)
