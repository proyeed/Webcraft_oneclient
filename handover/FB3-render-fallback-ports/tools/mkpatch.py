"""FB3: engine source patch for EntityRenderDispatcher (keep the map createEntityRenderers returns unless it is an ImmutableMap).
Reads webcraft-b93src (never writes it). Writes engine\\EntityRenderDispatcher.java (new port source), engine\\EntityRenderDispatcher.port263.json
(the patches\\port263 file to drop in, made with the repo's own scripts\\source_edits.make_edits against build\\raw) and engine\\EntityRenderDispatcher.diff."""
import sys, os, json, difflib, hashlib
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src'
sys.path.insert(0, os.path.join(S, 'scripts'))
from source_edits import make_edits, apply_edits
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
rel = r'net\minecraft\client\renderer\entity\EntityRenderDispatcher'
raw = open(os.path.join(S, 'build', 'raw', rel + '.java'), encoding='utf-8', newline='').read()
cur_patch = json.load(open(os.path.join(S, 'patches', 'port263', rel + '.json'), encoding='utf-8'))
port = open(os.path.join(S, 'port263', 'java', rel + '.java'), encoding='utf-8', newline='').read()
print('existing patch reproduces port263 java:', apply_edits(raw, cur_patch) == port)
A1 = '      Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> loaded = new java.util.HashMap<>(EntityRenderers.createEntityRenderers(context));\n'
B1 = ('      // FB3: keep the map createEntityRenderers returns (e.g. ModernFix\'s lazy EntityRendererMap, which its setRendererField\n'
      '      // redirect stores); only Mojang\'s ImmutableMap is copied so webDynamicEntityRenderersHook can add to it.\n'
      '      Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> loaded = EntityRenderers.createEntityRenderers(context);\n'
      '      if (loaded instanceof ImmutableMap) {\n'
      '         loaded = new java.util.HashMap<>(loaded);\n'
      '      }\n')
A2 = '         Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> mutable = new java.util.HashMap<>(this.renderers);\n'
B2 = ('         Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> mutable = this.renderers;\n'
      '         if (mutable instanceof ImmutableMap) {\n'
      '            mutable = new java.util.HashMap<>(mutable);\n'
      '         }\n')
for a in (A1, A2): assert port.count(a.replace('\n', '\r\n') if '\r\n' in port else a) == 1, a
nl = '\r\n' if '\r\n' in port else '\n'
new = port.replace(A1.replace('\n', nl), B1.replace('\n', nl)).replace(A2.replace('\n', nl), B2.replace('\n', nl))
assert 'import com.google.common.collect.ImmutableMap;' in new
edits = make_edits(raw, new)
assert apply_edits(raw, edits) == new
open(os.path.join(D, 'EntityRenderDispatcher.java'), 'w', encoding='utf-8', newline='').write(new)
json.dump(edits, open(os.path.join(D, 'EntityRenderDispatcher.port263.json'), 'w', encoding='utf-8'), indent=2)
diff = ''.join(difflib.unified_diff(port.splitlines(True), new.splitlines(True), 'port263/java/' + rel.replace('\\', '/') + '.java (b93)', 'FB3 engine/EntityRenderDispatcher.java'))
open(os.path.join(D, 'EntityRenderDispatcher.diff'), 'w', encoding='utf-8', newline='').write(diff)
print(diff)
for f in ('EntityRenderDispatcher.java', 'EntityRenderDispatcher.port263.json', 'EntityRenderDispatcher.diff'):
    print(f, hashlib.sha256(open(os.path.join(D, f), 'rb').read()).hexdigest().upper())
