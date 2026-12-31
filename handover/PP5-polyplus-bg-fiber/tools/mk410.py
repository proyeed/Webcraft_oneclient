import json, os
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = '"canBlock()Z"(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0},'
r = ('"canBlock()Z"(){var pp5F=U._bgActiveFiber,pp5D=U._bgNativeDepth|0,pp5Ok=pp5F&&0===pp5D?1:0;'
     'if(!pp5Ok){U.__pp5n=1+(0|U.__pp5n);if(U.__pp5n<=40)try{'
     'var pp5Fr=pp5F&&pp5F.frames?pp5F.frames.map(function(fr){return fr.cls&&fr.cls.name+"."+(fr.method&&fr.method.name)}).reverse().slice(0,30).join(" < "):"";'
     'var pp5St="";try{pp5St="function"==typeof tu?tu(40).map(function(fr){return fr._className+"."+fr._methodName}).join(" < "):"no tu"}catch(err){pp5St="tu err "+err}'
     'console.info("[PP5-diag] canBlock false #"+U.__pp5n+": fiber="+(pp5F?(pp5F.threadObj&&pp5F.threadObj._name)+" frames="+pp5F.frames.length:"none")'
     '+" nativeDepth="+pp5D+" s3in="+(0|U.__s3in)+" stepFromMain="+!!U._bgSteppingFromMain+" execDepth="+(0|U._execDepth)'
     '+"; fiberFrames: "+pp5Fr+"; javaStack: "+pp5St)}catch(err){console.info("[PP5-diag] log err "+err)}}return pp5Ok},')
json.dump([{"id": "PP5-410-diag-canblock",
            "why": "PP5 diagnostic only: log why BrowserFetch.canBlock() is false (fiber, native depth, stacks). Not for fold-in.",
            "target": "jvm:js_translator.js", "anchor": a, "replacement": r}],
          open(os.path.join(Q, 'recipes', '410-PP5-diag-canblock.json'), 'w', encoding='utf-8'), indent=1)
