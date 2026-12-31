# E5 engine hook points for beta.84 (patch for the beta.84 / v31 integrator)

`scripts/mod_engine/mixins.txt` is Webcraft's engine hook list. EngineWeaver prepares only the methods listed there, as "mixin <owner> <selector>" lines, for mixin weaving, and the engine's `replace()` refuses any other method (`no hook for <cls>.<method>`). `index_hooks.py` extends the list from mod jars.

Checked against the U1 beta.84 checkout `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src`, whose HEAD is the "Release 26.3.3-beta.84 (#138)" commit named in U1's hand-over. These are PolyCompose 3.0.10's early-class mixins:

| Mixin | Target method | In the beta.84 hook list |
|---|---|---|
| Mixin_GuiRendererKeptMeshes `polycompose$noteKept` @Inject TAIL | GuiRenderer.addElementToMesh | yes |
| Mixin_GuiRendererKeptMeshes `polycompose$drawKept` @Inject HEAD cancellable | **GuiRenderer.executeDraw** | **no: added by this patch** |
| Mixin_GuiRendererKeptMeshes `polycompose$splitForGlass` @WrapMethod | GuiRenderer.executeDrawRange | yes |
| Mixin_GuiRendererKeptMeshes `polycompose$notePrepare` @Inject HEAD | GuiRenderer.prepare | yes |
| Mixin_GuiRendererKeptMeshes `polycompose$beginFrame`/`endFrame` @Inject HEAD/TAIL | GuiRenderer.render | yes |
| Mixin_GuiRendererLegacyTarget (@ModifyExpressionValue/@ModifyArg/@WrapOperation) | GuiRenderer.draw | yes |
| Mixin_GuiRenderStateSharedBlur @Inject HEAD cancellable | GuiRenderState.blurBeforeThisStratum | yes |
| Mixin_GuiRenderStateStacking @Inject HEAD cancellable | GuiRenderState.findAppropriateNode | yes |

So every target has a hook point except `GuiRenderer.executeDraw`. The patch adds that one line (`E5-hook-points.patch`; the hunk header is approximate, since the file is sorted, so put the line after `... GuiRenderer endFrame`). Rerun `index_hooks.py --corpus` over JJ's 140 jars to pick up any other missing selectors: it keeps manual lines and merges.

The other reason these injectors never run is not a missing hook point. PolyCompose lists them only through its `IMixinConfigPlugin.getMixins()` (`PolyComposeMixinPlugin`). The OneClient task's recipe 070 passes only the plugin's **interface** mixins (accessors) on to the loader (`__cc&&0!=(512&__cc.accessFlags)&&l.push(...)`). So class mixins such as Mixin_GuiRendererKeptMeshes never reach Mixin at all, on beta.70 or beta.84. Test variant without that condition: `WORK\recipes-test\070b-plugin-mixins-all.json` (E-c11).

## E9 (2026-12-26 07:05): patch extended
- The mixins.txt hunk header is corrected (line 797, -797,2 +797,3); the old file is kept as E5-hook-points.before-E9.patch.
- New hunk on target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js (planClass, after the tries loop): a split candidate
  whose original body invokes a same-class method that the same transform changed runs whole, so the engine's own copy
  (web$own$...) cannot skip the mixin on the callee. Same logic as beta.70 recipe 095
  (webcraft-E\recipes\095-split-callers-of-changed.json). With the executeDraw hook slot from the first hunk the engine copy
  of executeDrawRange would also reach the merged executeDraw; the second hunk covers callees that still have no slot.
- git apply --check against U1 HEAD b6238a8: clean. Not built or run on beta.84 by me.

- E9 13:15: third hunk after mixins.arm(): GuiRenderer port executeDrawRange(...,Z) goes through the mixin-changed Mojang executeDrawRange/executeDraw when mixins changed them (same code as beta.70 recipe 096). Split-callers hunk narrowed to callees with about().never. git apply --check clean.
