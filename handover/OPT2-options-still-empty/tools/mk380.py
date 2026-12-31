r"""Writes OPT2 recipe 380: OPT1's _wcGsonGap recognises the engine Gson object by the engine's own class name.
usage: python mk380.py   (writes ..\recipes\380-OPT2-gson-gap-engine-class.json)

Why: an engine object whose class is not in the engine table (com.google.gson.Gson is not) is wrapped in a generated
native class (registerNativeClass(<prefix>Other$N), with _engName = the engine class name, e.g. "com.google.gson.Gson").
The inline-cache resolver passes r.name = that generated name, and _stubReturn gets the same name, so OPT1's check
'"com/google/gson/Gson"===c' never matched and the call fell through to the lacks line and the "" stub (t21a log 1311).
The fix asks the receiver's class for its _engName (the same name the lacks line prints) and also accepts the
call's bytecode owner a.o in the resolver. Nothing else in OPT1's answer changes."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'recipes'); os.makedirs(D, exist_ok=True)

OLD_GUARD = ('_wcGsonGap(n,c,sig){if("toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String;"!==sig||null==n||"object"!=typeof n||void 0===n.__e'
             '||"com/google/gson/Gson"!==c&&"com.google.gson.Gson"!==c)return null;')
NEW_GUARD = ('_wcGsonGap(n,c,sig,o){if("toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String;"!==sig||null==n||"object"!=typeof n||void 0===n.__e)return null;'
             'if("com/google/gson/Gson"!==c&&"com.google.gson.Gson"!==c&&"com/google/gson/Gson"!==o){'
             'var en=null;try{var k=this._resolveClassNoInit(this._getClassName(n));en=k&&k._engName}catch(x){en=null}'
             'if("com.google.gson.Gson"!==en&&"com/google/gson/Gson"!==en)return null}')
R_OLD = 'var gv=t._wcGsonGap(n,r.name,i+a.d);'
R_NEW = 'var gv=t._wcGsonGap(n,r.name,i+a.d,a.o);'

R380 = [
 {"id": "OPT2-380a-gson-gap-engine-class", "target": "jvm:js_translator.js", "count": 1,
  "_note": "OPT1 330b's _wcGsonGap matched only by the resolved class name, which for the engine Gson is a generated wrapper (Other$N). Match by the wrapper's _engName (com.google.gson.Gson) or the call's owner. Must apply after OPT1-330b.",
  "anchor": OLD_GUARD, "replacement": NEW_GUARD},
 {"id": "OPT2-380b-resolver-pass-owner", "target": "jvm:js_translator.js", "count": 1,
  "_note": "Resolver passes the call's bytecode owner (a.o) to _wcGsonGap. Must apply after OPT1-330a.",
  "anchor": R_OLD, "replacement": R_NEW},
]
open(os.path.join(D, '380-OPT2-gson-gap-engine-class.json'), 'w', encoding='utf-8').write(json.dumps(R380, indent=1))
print('wrote 380-OPT2-gson-gap-engine-class.json')
