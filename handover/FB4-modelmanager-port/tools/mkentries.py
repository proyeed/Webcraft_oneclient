"""FB4: write ports/FB4-ports.json (one port entry {original, ported, length, name}, reapply.py format, as INJ1)
and recipes/625-FB4-dormant-web263reload.json (one translator recipe)."""
import base64, json, os, hashlib
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
o = open(os.path.join(D, 'classes', 'fabric-ModelManagerMixin-original.class'), 'rb').read()
p = open(os.path.join(D, 'classes', 'fabric-ModelManagerMixin-good.class'), 'rb').read()
name = ("Fabric API fabric-model-loading-api-v1 (Webcraft 0.169.0+26.3): ModelManagerMixin hookModels/hookBlockStateModels/hookItemModels/"
        "hookModelCollect/hookModelBaking/resetEventDispatcherFuture retargeted to Webcraft's ModelManager.web263Reload (the 26.3 reload body "
        "the port's reload delegates to; same at/ordinal/index, Mojang reload kept as 2nd selector for the 5 INVOKE hooks); onHeadReload stays on "
        "reload HEAD; same handlers, so block/item model loading stays deferred past the title screen (FB4)")
os.makedirs(os.path.join(D, 'ports'), exist_ok=True)
json.dump([{'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o), 'name': name}],
          open(os.path.join(D, 'ports', 'FB4-ports.json'), 'w', encoding='utf-8'), indent=0)
K = lambda m: ('["net/minecraft/client/resources/model/ModelManager.' + m + '",{g:"model_loading",m:["fabric-model-loading-api-v1"]}]')
R = 'reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;'
W = 'web263Reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Ljava/util/concurrent/CompletableFuture;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;'
os.makedirs(os.path.join(D, 'recipes'), exist_ok=True)
rec = [{'id': 'FB4-625-dormant-rule-web263Reload', 'target': 'jvm:js_translator.js', 'count': 1,
        'note': 'FB4: with FB4-ports.json the six reload-body hooks live in web263Reload and only onHeadReload stays in reload. The dormant rule moves with them: web263Reload is parked/woken with model_loading, reload (onHeadReload) is always woven, so eventDispatcherFuture is always set before any web263Reload runs (no NPE asleep or on a wake between the title-screen reload and the deferred bake).',
        'anchor': K(R), 'replacement': K(W)}]
json.dump(rec, open(os.path.join(D, 'recipes', '625-FB4-dormant-web263reload.json'), 'w', encoding='utf-8'), indent=1)
for f in ['ports/FB4-ports.json', 'recipes/625-FB4-dormant-web263reload.json']:
    b = open(os.path.join(D, f), 'rb').read(); print(f, len(b), hashlib.sha256(b).hexdigest().upper())
print('original', hashlib.sha256(o).hexdigest().upper(), 'ported', hashlib.sha256(p).hexdigest().upper(), len(p))
t = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32L\jvm_js_translator.js', encoding='utf-8').read()
print('anchor in b32L translator:', t.count(K(R)), ' replacement already present:', t.count(K(W)))
