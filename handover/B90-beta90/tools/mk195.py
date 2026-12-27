"""mk195.py (was 193; renumbered for A14's 193): B90 merges with upstream #154 (37be6ff), written into B90\\p1 only.
195a B90-154-keptmeshes-capture-runs: #154 empties PolyCompose KeptMeshes.capture() (a no-op body) so kept meshes stay
     on the plain GuiRenderer path. E9's recipes 070/095/096 make the real capture + drawKept path work (card drew in
     E9-k1 with the mixins applied). JJ's rule allows no no-op bodies, so the mod's own capture() stays.
195b B90-154-standin-classes-yield: #154 registers JS natives for java/awt Component/Cursor/KeyEvent/Toolkit and LWJGL
     STBTruetype/STBTTFontinfo. Natives win class lookup unless fallbackOnly, so the stand-in jar's fuller Java classes
     (KeyEvent constructors and InputEvent parent, Component state, STB kerning/glyph shapes, which upstream answers with
     0/null) would never load. They are marked fallbackOnly: with the stand-in jar its classes run, without it upstream's.
Also: drops 'ca-weblite-java-objc-bridge' from recipe 161 (#154 treats libjcocoa as an optional native, so OneConfig
is no longer flagged), and drops D's v29 port 'OneConfig utils: annotation values ... (no JDK AnnotationInvocationHandler)'
(#154 adds AnnotationInvocationHandler.memberValues, AccessibleObject.override and MethodHandles.Lookup.IMPL_LOOKUP,
so OneConfig's own code runs)."""
import json, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(B, 'p1')
X = open(os.path.join(B, 'tools', 'x90', 'jvm', 'js_translator.js'), encoding='utf-8').read()
A1 = '"org/polyfrost/compose/minecraft/render/blaze/KeptMeshes"===a&&(m="capture(Lorg/polyfrost/compose/minecraft/render/blaze/BlazeRenderer$Mesh;JI)V",Mc.call(f,m))&&(delete f[m],i[m]=function(){});'
A2 = '"stbtt_FreeSDF(Ljava/nio/ByteBuffer;)V"(){}})})}'
for a in (A1, A2): assert X.count(a) == 1, (a[:40], X.count(a))
names = ["java/awt/Component", "java/awt/Cursor", "java/awt/event/KeyEvent", "java/awt/Toolkit", "org/lwjgl/stb/STBTruetype", "org/lwjgl/stb/STBTTFontinfo"]
rs = [
 {"id": "B90-154-keptmeshes-capture-runs", "target": "jvm:js_translator.js", "anchor": A1, "replacement": ""},
 {"id": "B90-154-standin-classes-yield", "target": "jvm:js_translator.js", "anchor": A2,
  "replacement": '"stbtt_FreeSDF(Ljava/nio/ByteBuffer;)V"(){}})});' + json.dumps(names, separators=(',', ':')) +
                 '.forEach(function(n){var c=Z.nativeClasses.get(n);c&&(c.fallbackOnly=!0)})}'},
]
json.dump(rs, open(os.path.join(P, 'recipes', '51__195-B90-154-merges.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
f = os.path.join(P, 'recipes', '39__161-B88-139-keep-pack-mods.json'); d = json.load(open(f, encoding='utf-8'))
for r in d:
    for k in ('replacement',):
        r[k] = r[k].replace('"ca-weblite-java-objc-bridge",', '').replace('"ca-weblite-java-objc-bridge":!0,', '')
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
f = os.path.join(P, 'ports', '14-d-nopolydium', '000-v29-ports-nopolydium.json'); d = json.load(open(f, encoding='utf-8'))
n0 = len(d); d = [e for e in d if not e.get('name', '').startswith('OneConfig utils: annotation values read through the annotation element methods')]
assert len(d) == n0 - 1
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')

