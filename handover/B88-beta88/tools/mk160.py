"""mk160.py: write recipes\\38__160-B88-139-keep-pack-mods.json. Upstream #139 (9a21e2a, beta.85) refuses mods that bundle
native files or are on a new id list. With JJ's 140 jars it refuses 7 mods that all ran ("active"/"partial") on beta.84 with
our set: polyplus, oneconfig, smartsearch, spark, voicechat, macos_input_fixes(_helper), and c2me's nested natives-math
module. Their natives are optional side files (EOS SDK, objc bridge, onnxruntime/tokenizers, async-profiler, macOS input
dylib, c2me's native math DLL): the mods do not need them to load. Webcraft's own place for such mods is
ENGINE_NATIVE_SAFE_MODS ("verified pure-Java fallbacks that must never be flagged by generic native-library file scanning")
and its Modrinth twin. Simple Voice Chat ran on beta.84 (records: active) and is kept as D's 010 keeps Ixeris."""
import json, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = ['polyplus', 'gg-sona-eos', 'oneconfig', 'ca-weblite-java-objc-bridge', 'c2me-opts-natives-math', 'smartsearch',
       'com-microsoft-onnxruntime-onnxruntime', 'ai-djl-huggingface-tokenizers', 'spark', 'macos-input-fixes',
       'macos-input-fixes-helper', 'voicechat', 'simple-voice-chat']
VC = 'Simple Voice Chat needs raw UDP networking and desktop audio libraries that browsers block'
head_tr = 'new Set(["distanthorizons","distant-horizons","bobby","vivecraft",'
head_mr = '={distanthorizons:!0,"distant-horizons":!0,bobby:!0,'
rs = [
 {"id": "B88-139-native-safe-pack-mods", "target": "jvm:js_translator.js", "anchor": head_tr,
  "replacement": 'new Set([' + ','.join('"%s"' % i for i in IDS) + ',"distanthorizons","distant-horizons","bobby","vivecraft",'},
 {"id": "B88-139-voicechat-allowed", "target": "jvm:js_translator.js",
  "anchor": '["simple-voice-chat","%s"],["voicechat","%s"],' % (VC, VC), "replacement": ""},
 {"id": "B88-139-modrinth-native-safe-pack-mods", "target": "js_all:js_modrinth.js", "anchor": head_mr,
  "replacement": '={' + ','.join('"%s":!0' % i for i in IDS) + ',distanthorizons:!0,"distant-horizons":!0,bobby:!0,'},
 {"id": "B88-139-modrinth-voicechat-allowed", "target": "js_all:js_modrinth.js",
  "anchor": '"simple-voice-chat":"%s",voicechat:"%s",' % (VC, VC), "replacement": ""},
 {"id": "B88-139-modrinth-voicechat-project-allowed", "target": "js_all:js_modrinth.js",
  "anchor": '"9eGKb6K1":t["simple-voice-chat"],', "replacement": ""},
]
json.dump(rs, open(os.path.join(B, 'recipes', '38__160-B88-139-keep-pack-mods.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(rs))
