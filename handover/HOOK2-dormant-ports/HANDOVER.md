# HOOK2: recipe 710, the four HOOK1 (c) dormant-hook gaps made to behave like a PC (item it_a0062894)

Written 2026-12-28, 11:03 AM-11:20 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\HOOK2-dormant-ports`, `H` = `...\webcraft-goal\handover`.
Offline only: no browser, no CDP, no InitTest, no build. Nothing was written outside `D`. No mixin was switched off, no handler skipped, no body stubbed. The recipe only changes **when** already-woven Fabric bodies are installed, so they run in the same cases as on a PC.

## 1. Recipe

`D\recipes\710-HOOK2-dormant-pc-wakes.json`: 6 entries, all `jvm:js_translator.js`, same form as B32's `600b` (`id/target/anchor/replacement`, anchor replaced once). sha256 `CF0C35421FF5E8FF2A310AE791662B9D240672B1C0159AC1FD0CFD3C2BB0AABA`. Generator: `D\tools\mk710.py`, which takes every anchor verbatim from the b93-32 translator. Number 710 was chosen because the only other 7xx recipe is NET2's 700. The other open recipes are 610 (S31), 620 (S32) and 633 (S33).

| entry | anchor (b93-32 minified) | change | HOOK1 row |
|---|---|---|---|
| `HOOK2-710-a-wake-helper` | `0!==g.mixins.dormant.length){let r=function(e){g.wakeDormant(e)},` | The trigger block's wake helper `r` now also wakes the new group `renderer_api_mesh` whenever it wakes `renderer_api`. It remembers when `level_render_events` is awake (`__h2w`). It adds `__h2f`, which runs a pending gizmo wake (`__h2q`) between frames. | 8/16/17/18, 11 |
| `HOOK2-710-b-smw-rule` | `["net/minecraft/client/resources/model/SimpleModelWrapper.bake(...)...BlockStateModelPart;",{g:"renderer_api",` | Moves this method rule to group `renderer_api_mesh`. | 18 |
| `HOOK2-710-c-smw-site` | `["net/minecraft/client/resources/model/SimpleModelWrapper",{g:"renderer_api",` | Moves the `web$site$` rule for the same class to `renderer_api_mesh`. | 18 |
| `HOOK2-710-d-indigo-wakes` | `function(e,t){t=t[0];return null!=t&&"net/fabricmc/fabric/impl/client/indigo/renderer/IndigoRenderer"!==t.__cls&&(r("renderer_api"),!0)}` | Removes the `!== IndigoRenderer` exclusion. Indigo's own `RendererManager.registerRenderer` now calls `g.wakeDormant("renderer_api")` directly, so row 18's group stays asleep. Any other renderer still goes through `r`, which wakes both groups as before. | 8, 16, 17 |
| `HOOK2-710-e-gizmo-wake` | `e("net/fabricmc/fabric/api/client/rendering/v1/SubmitRenderPhases","lambda$static$13(...)...FeatureRenderPhase;","level_render_events"),` | Three fill paths now set `__h2q`, a pending wake, instead of waking at once: (1) Fabric's ALWAYS_ON_TOP getter (`lambda$static$13`, the old trigger, now deferred too); (2) a new watch on vanilla `SubmitNodeCollection.submitGizmoPrimitives(Group,CameraRenderState,Z)V` when its boolean is true; (3) a new watch on vanilla `DrawableGizmoPrimitives.submit(SubmitNodeCollector,CameraRenderState,Z)V` when its boolean is true and the set is not empty. `__h2f` then wakes `level_render_events` from `preWatch` on `Minecraft.runTick(Z)V` and `Minecraft.tick()V` and from `postWatch` on `runTick(Z)V`, which is outside `LevelRenderer.render`. So no frame runs half-woven, and the woven `submitBlockOutline` never sees a null `renderContext.levelState()` (review C gap 4). Once the group is awake, each gizmo watch removes itself on its next call. | 11 |
| `HOOK2-710-f-blocktint-impl` | `e(u,"register(Lnet/fabricmc/fabric/api/client/rendering/v1/BlockTintsFactory;[Lnet/minecraft/world/level/block/Block;)V","block_tint"),` | Adds `block_tint` wakes on both public `BlockColorRegistryImpl.register` overloads, `(List,Block[])` and `(BlockTintsFactory,Block[])`. javap shows these are the methods that fill `factories` and `map`. | 15 (hardening) |

Why the split group: on a PC, Fabric + Indigo always runs rows 8/16/17. Indigo registers from its client entrypoint (`Indigo.onInitializeClient`, javap `D\work\javap-renderer.txt`: `Renderer.register(IndigoRenderer.INSTANCE)` → `RendererManager.registerRenderer`, which accepts only one renderer). `engineFabricDormant` installs its watches when Mixin is armed, which is before the entrypoints run (b88 source line 85507). So with 710, `renderer_api` wakes at every client start, exactly as it does on a PC. Row 18 (`SimpleModelWrapper.bake`, storeModelBakery) is a true no-op without a `MeshQuadCollection`, and the conductor asked to keep it parked. It now has its own group, which every non-Indigo `renderer_api` trigger still wakes: the `MeshQuadCollection.<init>` and `emitter()` watches, a non-Indigo renderer, `registerPlugin`, `UnbakedModelDeserializerRegistry`, `CustomUnbakedBlockStateModel` and the Composite bake.

Side effect, which is the PC behaviour: Indigo's registration also wakes any other parked method in `renderer_api` (`SectionCompiler.compile`, `extractPlayerState`, `CuboidItemModelWrapper.update`, `LayerRenderState.submit/clear`), so they run woven as on a PC. The first three were probably never parked in this pack, because other mods also hook them.

The pack has no other fill path for gap 1 (`D\tools\gizmoscan.py`, output `D\out\gizmoscan.txt`, 141 jars plus nested jars): only Fabric's `SubmitRenderPhases` and `LevelRendererMixin` name `alwaysOnTopGizmos`. blockhighlight uses `SubmitRenderPhase` but never names `alwaysOnTopGizmos`. Polydium has mixins on `DrawableGizmoPrimitives` (`MixinGizmoCollectionReuse`, `MixinDebugLineFastPath`), so the `DrawableGizmoPrimitives.submit` watch also matters for its woven body. The remaining unwatched fill paths are a mod writing to the public field directly, or `new SubmitRenderPhase(c -> c.alwaysOnTopGizmos)`. No jar in the pack does either.

## 2. Proof (offline), raw output

**Anchors** (`python D\tools\mk710.py`, output `D\out\mk710.txt`):
```
b32L HOOK2-710-a-wake-helper anchor count 1 | replacement already present 0
b32L HOOK2-710-b-smw-rule anchor count 1 | replacement already present 0
b32L HOOK2-710-c-smw-site anchor count 1 | replacement already present 0
b32L HOOK2-710-d-indigo-wakes anchor count 1 | replacement already present 0
b32L HOOK2-710-e-gizmo-wake anchor count 1 | replacement already present 0
b32L HOOK2-710-f-blocktint-impl anchor count 1 | replacement already present 0
b32L patched bytes 16912846 delta 1509
b32P (same six lines, each count 1 / 0)
b32P patched bytes 16912846 delta 1509
```
The anchors also stay x1 after each of 610, 620, 633 and 700 is applied on its own to b93-32: `[1, 1, 1, 1, 1, 1]` for every one.

Patched translators: `D\out\b32L\jvm_js_translator.js` sha256 `DECEBAAA469E915DA5966257C7E7282CAA0B0986DD72041574CE2756429FCB79`, `D\out\b32P\jvm_js_translator.js` `AA72397F446159EC3ADC926EA4D1CF37EB9B74B0F62EA79E70527B1A3D8B2C23`.

**node --check** (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`, `D\out\nodecheck.txt`). A deliberately broken file is included to show the check really fails on bad syntax:
```
out\b32L\jvm_js_translator.js node --check exit 0
out\b32P\jvm_js_translator.js node --check exit 0
work\broken.js node --check exit 1
```

**Harness** `D\tools\h710.mjs`. It cuts the real trigger IIFE out of the given translator text and runs it. It uses a mock engine whose `watchCall`, `preWatch`, `postWatch` and `wakeDormant` follow the real contract (b88 lines 81329-81350 and 81494-81575): one watch per method, `done=cb(r,args)`, and `once||done` drops the watch. Parked rows are grouped by the translator's own parsed `DORMANT_RULES`. Output: `D\out\h710-b32L.txt` (b32P identical, `D\out\h710-b32P.txt`):
```
PASS T1 Indigo's registerRenderer wakes rows 8/16/17, row 18 stays parked | woken 8/16/17/18 = true,true,true,false calls renderer_api
PASS T2 another renderer wakes renderer_api and row 18 | calls renderer_api,renderer_api_mesh
PASS T3 MeshQuadCollection.<init> wakes row 18 (as before) | calls renderer_api,renderer_api_mesh
PASS T4 registerPlugin wakes model_loading + renderer_api + row 18 (as before) | calls model_loading,renderer_api,renderer_api_mesh
PASS T5 vanilla submitGizmoPrimitives(..,true) wakes row 11 at the frame end, not mid-frame | false-path asleep true, mid-frame asleep true, after frame end true, wakes 1
PASS T6 DrawableGizmoPrimitives.submit(..,true) of a non-empty set wakes at the frame end | empty asleep true, false asleep true, mid-frame asleep true, after true
PASS T7 Fabric ALWAYS_ON_TOP getter (lambda$static$13) is deferred to the frame end too | mid-frame asleep true, after true
PASS T8 a LevelRenderEvents listener still wakes at once and the gizmo watches drop themselves | woken true, wakes 1, SNC watch left false
PASS T9 BlockColorRegistryImpl.register (both overloads) wakes block_tint | impl overloads wake: true,true
suite on out\b32L\jvm_js_translator.js: 9 pass, 0 fail
  CAUGHT M1 Indigo still excluded (entry d reverted) (1 failing tests)
  CAUGHT M2 Indigo wakes through r (row 18 would wake) (1 failing tests)
  CAUGHT M3 SimpleModelWrapper rules left in renderer_api (entries b+c reverted) (1 failing tests)
  CAUGHT M4 gizmo wake mid-frame (no deferral) (1 failing tests)
  CAUGHT M5 boolean argument ignored (1 failing tests)
  CAUGHT M6 no frame-end flush installed (3 failing tests)
  CAUGHT M7 DrawableGizmoPrimitives isEmpty check dropped (1 failing tests)
  CAUGHT M8 block-tint impl watches missing (entry f reverted) (1 failing tests)
exit 0
```
The same harness on the **unpatched** b93-32 translator (`D\out\h710-unpatched-b32L.txt`) shows the gaps HOOK1 found: `FAIL T1 ... woken 8/16/17/18 = false,false,false,false`, `FAIL T5 ... after frame end false`, `FAIL T6`, `FAIL T7 ... mid-frame asleep false` (that is gap 4) and `FAIL T9`, for a total of `4 pass, 5 fail`.

Commands:
```
cd D\tools
python mk710.py
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\out\b32L\jvm_js_translator.js
& 'C:\Program Files\KiroCrew\KiroCrew.exe' h710.mjs ..\out\b32L\jvm_js_translator.js --mutants
& 'C:\Program Files\KiroCrew\KiroCrew.exe' h710.mjs ..\..\B32-b93-32-build\src\b32L\jvm_js_translator.js --expect-fail
python gizmoscan.py
```

## 3. What a browser test must check (not possible offline)

1. **Woken list.** After the lobby loads, read `EaglerJvmTranslator.getSharedRuntime()._engine.mixins` (as `scripts\mod_engine\live_check.mjs` line 850 does):
   - `.woken` must contain `LevelExtractor.extractBlockOutline`, `LevelRenderer.submitBlockDestroyAnimation` and `MovingBlockFeatureRenderer.buildGroup`, if they were parked.
   - `SimpleModelWrapper.bake` must not be in `.woken` unless a mesh, plugin or other renderer trigger fired. Continuity, LambdaBetterGrass and Polytone probably fire one, which is fine.
   - The `dormant hooks N` count is not decremented, so look at `.woken`, not N.
2. **The engine hooks really fire.** Do `watchCall` on the engine class `SubmitNodeCollection`/`DrawableGizmoPrimitives` and `preWatch`/`postWatch` on `Minecraft.runTick` fire at runtime? The harness proves the logic, not the engine plumbing. Check that `level_render_events` wakes after an always-on-top gizmo appears, with no `NullPointerException` from `beforeRenderBlockOutline` while a block is targeted in the first woven frame.
3. **Pixels.**
   - The crumbling overlay while mining (now Indigo's Mesh path) should look like vanilla's.
   - Pistons moving blocks: lighting is now Indigo AO, as on a PC.
   - The block outline on blocks with mixed-material variants.
4. **Cost.** Lobby FPS and in-world FPS against b93-32, because `renderer_api` is now awake at every start, as on a PC. Also the cold-start time, because `SimpleModelWrapper.bake` stays parked, so model baking should not be slower.

## 4. Fold-in steps for the next build worker

1. Copy `D\recipes\710-HOOK2-dormant-pc-wakes.json` to `<build>\r710\`, the same layout B32 used for `r600b`.
2. Append `;<build>\r710` to the end of `SRC3_EXTRA_DIRS` in the build's `build.ps1`, after any 6xx/700 directories. No ordering need was found: the anchors are x1 after each of 610, 620, 633 and 700 alone.
3. Build both kinds. Expect 6 new lines `ok HOOK2-710-...`, each `jvm:js_translator.js exact x1`, on both pages.
4. Run `node --check` on the dumped translators, then `h710.mjs <dumped translator> --mutants`. It must print `9 pass, 0 fail` and 8 `CAUGHT`.
5. The builder may rename minified identifiers (`g`, `r`, `i`, `e`, `f`, `u`) in later bases. The anchors contain them, so a fuzzy or renamed apply is expected then. The new `__h2*` names are prefixed and do not collide.

Not checked: any browser run (JJ online). The engine-side `watchCall` on vanilla engine classes is not exercised offline (the existing `addAlias` / `withPrimitiveTopology` watches use the same route). I did not prove pixel equality of Indigo's crumbling overlay. A mod filling `alwaysOnTopGizmos` through the public field or a custom `SubmitRenderPhase` is still not watched; there is none in the pack. Risk: `renderer_api` now wakes at every start, so it adds the PC-equivalent render work (Indigo AO on moving blocks, Mesh crumbling, and `SectionCompiler.compile` if it was parked), with an FPS effect that has not been measured.
