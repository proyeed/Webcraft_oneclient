"""HOOK2: write recipe 710 (dormant-hook gaps of HOOK1 rows 8/16/17, 11, 15) and patched copies of both b93-32 translators.
usage: python mk710.py            -> recipes\\710-HOOK2-dormant-pc-wakes.json, out\\b32L\\jvm_js_translator.js, out\\b32P\\jvm_js_translator.js
Every anchor is taken verbatim from the b93-32 lithium translator and must occur exactly once in BOTH pages.
"""
import json, os
H = r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"
SRC = H + r"\B32-b93-32-build\src"
D = H + r"\HOOK2-dormant-ports"
T = "jvm:js_translator.js"

SMW_KEY = ("net/minecraft/client/resources/model/SimpleModelWrapper.bake(Lnet/minecraft/client/resources/model/ModelBaker;"
           "Lnet/minecraft/resources/Identifier;Lnet/minecraft/client/renderer/block/dispatch/ModelState;)"
           "Lnet/minecraft/client/renderer/block/dispatch/BlockStateModelPart;")
INDIGO = "net/fabricmc/fabric/impl/client/indigo/renderer/IndigoRenderer"
SRP13 = ('e("net/fabricmc/fabric/api/client/rendering/v1/SubmitRenderPhases","lambda$static$13(Lnet/minecraft/client/renderer/SubmitNodeCollection;)'
         'Lnet/minecraft/client/renderer/feature/phase/FeatureRenderPhase;","level_render_events"),')
SNC = "net/minecraft/client/renderer/SubmitNodeCollection"
SNC_K = ("submitGizmoPrimitives(Lnet/minecraft/client/renderer/gizmos/DrawableGizmoPrimitives$Group;"
         "Lnet/minecraft/client/renderer/state/level/CameraRenderState;Z)V")
DGP = "net/minecraft/client/renderer/gizmos/DrawableGizmoPrimitives"
DGP_K = "submit(Lnet/minecraft/client/renderer/SubmitNodeCollector;Lnet/minecraft/client/renderer/state/level/CameraRenderState;Z)V"
MC = "net/minecraft/client/Minecraft"
BCR_API_TINTS = 'e(u,"register(Lnet/fabricmc/fabric/api/client/rendering/v1/BlockTintsFactory;[Lnet/minecraft/world/level/block/Block;)V","block_tint"),'
BCRI = "net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImpl"

entries = [
    # a. Wake helper: every renderer_api wake except Indigo's own also wakes the new renderer_api_mesh group (row 18 only);
    #    level_render_events wakes are remembered so the gizmo watches can drop themselves; the gizmo wake is deferred to the frame end.
    dict(id="HOOK2-710-a-wake-helper",
         anchor='0!==g.mixins.dormant.length){let r=function(e){g.wakeDormant(e)},',
         replacement='0!==g.mixins.dormant.length){let __h2w=0,__h2q=0,r=function(e){g.wakeDormant(e),"renderer_api"===e&&g.wakeDormant("renderer_api_mesh"),'
                     '"level_render_events"===e&&(__h2w=1)},__h2f=function(){__h2q&&!__h2w&&(__h2q=0,r("level_render_events"))},'),
    # b. Row 18 keeps its own group: SimpleModelWrapper.bake (method rule) ...
    dict(id="HOOK2-710-b-smw-rule",
         anchor='["' + SMW_KEY + '",{g:"renderer_api",',
         replacement='["' + SMW_KEY + '",{g:"renderer_api_mesh",'),
    # c. ... and its web$site$ pieces (site rule).
    dict(id="HOOK2-710-c-smw-site",
         anchor='["net/minecraft/client/resources/model/SimpleModelWrapper",{g:"renderer_api",',
         replacement='["net/minecraft/client/resources/model/SimpleModelWrapper",{g:"renderer_api_mesh",'),
    # d. Rows 8/16/17: Indigo's own RendererManager.registerRenderer wakes renderer_api, as Fabric + Indigo always runs these hooks on a PC.
    dict(id="HOOK2-710-d-indigo-wakes",
         anchor='function(e,t){t=t[0];return null!=t&&"' + INDIGO + '"!==t.__cls&&(r("renderer_api"),!0)}',
         replacement='function(e,t){t=t[0];return null!=t&&("' + INDIGO + '"===t.__cls?g.wakeDormant("renderer_api"):r("renderer_api"),!0)}'),
    # e. Row 11: ALWAYS_ON_TOP fills (Fabric's phase getter, vanilla SubmitNodeCollection.submitGizmoPrimitives(..,true),
    #    vanilla DrawableGizmoPrimitives.submit(..,true) of a non-empty set) only mark the wake; it runs between frames.
    dict(id="HOOK2-710-e-gizmo-wake",
         anchor=SRP13,
         replacement=SRP13.replace('e("', 'i("', 1).replace(',"level_render_events"),', ',function(){return __h2q=1,!0},!0),', 1)
         + 'i("' + SNC + '","' + SNC_K + '",function(e,t){return!!__h2w||!!t[3]&&(__h2q=1,!0)},!1),'
         + 'i("' + DGP + '","' + DGP_K + '",function(e,t){return!!__h2w||!(!t[3]||null==t[0]||e.getField(t[0],"' + DGP + '","isEmpty","Z"))&&(__h2q=1,!0)},!1),'
         + 'f._classExists("' + MC + '")&&("function"==typeof g.preWatch&&(g.preWatch("' + MC + '","runTick(Z)V",__h2f),g.preWatch("' + MC + '","tick()V",__h2f)),'
         + '"function"==typeof g.postWatch&&g.postWatch("' + MC + '","runTick(Z)V",__h2f)),'),
    # f. Row 15 hardening: the public impl methods fill the same maps as the API, so watch them too.
    dict(id="HOOK2-710-f-blocktint-impl",
         anchor=BCR_API_TINTS,
         replacement=BCR_API_TINTS
         + 'e("' + BCRI + '","register(Ljava/util/List;[Lnet/minecraft/world/level/block/Block;)V","block_tint"),'
         + 'e("' + BCRI + '","register(Lnet/fabricmc/fabric/api/client/rendering/v1/BlockTintsFactory;[Lnet/minecraft/world/level/block/Block;)V","block_tint"),'),
]
for e in entries:
    e["target"] = T
entries = [dict(id=e["id"], target=e["target"], anchor=e["anchor"], replacement=e["replacement"]) for e in entries]

def apply(s, ents):
    for e in ents:
        c = s.count(e["anchor"])
        assert c == 1, (e["id"], c)
        s = s.replace(e["anchor"], e["replacement"], 1)
    return s

if __name__ == "__main__":
    os.makedirs(D + r"\recipes", exist_ok=True)
    rp = D + r"\recipes\710-HOOK2-dormant-pc-wakes.json"
    json.dump(entries, open(rp, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print("wrote", rp, len(entries), "entries")
    for page in ("b32L", "b32P"):
        s = open(SRC + "\\" + page + r"\jvm_js_translator.js", encoding="utf-8", newline="").read()
        for e in entries:
            print(page, e["id"], "anchor count", s.count(e["anchor"]), "| replacement already present", s.count(e["replacement"]))
        p = apply(s, entries)
        os.makedirs(D + "\\out\\" + page, exist_ok=True)
        open(D + "\\out\\" + page + r"\jvm_js_translator.js", "w", encoding="utf-8", newline="").write(p)
        print(page, "patched bytes", len(p.encode("utf-8")), "delta", len(p.encode("utf-8")) - len(s.encode("utf-8")))
