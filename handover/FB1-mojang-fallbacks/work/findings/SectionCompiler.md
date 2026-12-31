# SectionCompiler (net/minecraft/client/renderer/chunk/SectionCompiler)

## 1. Fallback
- Restored: `compile(SectionPos, RenderSectionRegion, VertexSorting, SectionBufferBuilderPack)Results` plus Mojang's `lambda$compile$0/1/2`
  (sets match; the port has no `lambda$compile$*`).
- Culprit: mod `fabric-renderer-api-v1`, `fabric-renderer-api-v1.mixins.json:block.render.SectionCompilerMixin`, handler `beforeLoopCompile`,
  `@Inject(method="compile", at=@At(value="INVOKE", target="Lnet/minecraft/core/BlockPos;betweenClosed(...)Ljava/lang/Iterable;"))` with
  `@Local(name="startedLayers") Map`, `@Share("altBlockRenderer")`, `@Share("altQuadOutput")`. Its partner is `tesselateBlockProxy`, a
  `@Redirect(method="compile", at=INVOKE ModelBlockRenderer.tesselateBlock(...))` that sends every block to FRAPI's `AltModelBlockRenderer`.
- Error: `Callback method beforeLoopCompile(...) ... (0/1) succeeded. Scanned 0 target(s).` (defaultRequire 1).
- Other handlers now in the restored body (out class): obe `getBlockEntity` (ModifyExpressionValue), obe `getRenderShape` / `wrapRenderModel`
  (WrapOperation), polydium `skipEnclosedFluid` (WrapWithCondition on FluidRenderer.tesselate), modernfix `fastBetweenClosed` (Redirect betweenClosed).

## 2. Why it failed on the port body
The port's `compile` is 42 lines. It contains no `betweenClosed` call and no `startedLayers` local. It is only
`results = new Results(); ShaderBlockIds.compiling = ShaderBlockIds.active; try { return web263Compile(results, ...); } finally { compiling=false; current=0; }`.
The loop lives in the port-added `web263Compile(Results, SectionPos, Region, Sorting, Pack)`.

## 3. What the port delegates to, and what it does differently
- **It does not delegate to a native or fast mesher.** `web263Compile` is Mojang's compile body moved into a helper that takes `Results` as a parameter.
  A normalised diff of Mojang `compile` against port `web263Compile` (`findings\tmp\sc-diff.txt`, 229 lines) shows the same calls in the same order, apart from these additions:
  1. **Shader-pack block IDs (browser hook):** before `fluidRenderer.tesselate` it sets `ShaderBlockIds.current = bitsFor(fluidState.createLegacyBlock())`, and before
     `tesselateBlock` it sets `ShaderBlockIds.current = bitsFor(blockState)`, both only when `ShaderBlockIds.compiling`. The port's twin `BufferBuilder` ORs `current` into
     UV2 when `compiling` (`patches\twins\com\mojang\blaze3d\vertex\BufferBuilder.json`). `compiling` mirrors `ShaderBlockIds.active`, which is set by `ShaderPacks` when a shader pack is on.
  2. **Visible-animation tracking:** the port's quad lambdas and the anonymous `SectionCompiler$1` FluidRenderer.Output call `results.addAnimatedSprite(sprite)`.
     `CompiledSectionMesh` keeps `results.animatedSprites`. `LevelRenderer` calls `markAnimationsActive()` on visible meshes, and `SpriteContents` only animates
     tracked sprites for 2 ticks after a mark (`SpriteContents.java:472-499`). `VISIBLE_ANIMATIONS` is on in the browser by default (`WebMain.java:117`, off only with `noanimationculling`).
  3. **WASM-SIMD translucent sort:** `mesh.sortQuads(buffer, web263SortTranslucent(mesh, vertexSorting))` uses `WebSimdKernels.sortTranslucentQuadsOrder` (speed-up).
  4. **Bug fix:** `BlockModelLighter.clearCache()` moved into `finally`, so the cache is cleared on the exception path too.
- Who calls `compile` in the browser: `SectionRenderDispatcher.CompileTask` first tries `Web263MeshOffload.trySubmit` (off-thread worker mesher).
  It falls back to `sectionCompiler.compile(...)` when the worker is absent or saturated, for the fixed buffers, and for sections whose palette has blocks the worker
  cannot mesh (`NOTE_FALLBACK`, e.g. modded or FRAPI models). `Web263MeshOffload.sendReference` also uses `compiler.compile` to build reference meshes, including
  `animatedSprites`, for worker verification. The constructor, which is not restored, still installs `Web263MeshOffload.translucentSortHook` for worker results.

## 4. Ruling: (b-func)
For every section compiled on the Java path (the worker fallback, which includes modded-model sections, and reference builds):
- **Animated textures stop animating** (water, lava, fire, portal, and modded animated blocks in those sections), because `animatedSprites` stays empty and no visible
  mesh marks them. They keep animating only if the same sprite is also in a worker-built visible section.
- **Shader packs lose `mc_Entity` block IDs** in those sections, so waving plants, water detection and so on are wrong while a shader pack is active.
- Worker reference meshes lose the sprite list and ID bits. If the worker compares against them, it could report false mismatches. That compare code decides it; I did not check it.
- Lost (perf): the SIMD translucent sort; Mojang's Java sort runs instead.
- Cost of restoring Mojang's body: about the same CPU as the port's helper (same loop), minus the SIMD sort. The cost is the two functional losses above.
- Port plan: retarget the fabric mixin, and the other `compile` handlers, onto `web263Compile`:
  1. `beforeLoopCompile`: `method="compile"` -> `method="web263Compile"`, with the same `at` (INVOKE `BlockPos.betweenClosed`, port's single call after `ModelBlockRenderer`/`FluidRenderer`
     setup). The handler signature must follow the new target's args: add a leading `SectionCompiler.Results results` param, giving
     `(Results, SectionPos, RenderSectionRegion, VertexSorting, SectionBufferBuilderPack, CallbackInfoReturnable<Results>, @Local(name="startedLayers") Map, @Share..., @Share...)`.
     The other option is to drop all target args and keep `(CallbackInfoReturnable, @Local(name="startedLayers") Map, @Local(argsOnly=true) SectionBufferBuilderPack, @Share, @Share)`.
     `startedLayers` exists in the port (LVT name kept, slot 11).
  2. `tesselateBlockProxy`: `method="web263Compile"`, with the same INVOKE target (the port calls `ModelBlockRenderer.tesselateBlock` once, right after the `ShaderBlockIds.current` set,
     so block IDs are still set before FRAPI emits). `@Share` works because both handlers are in the same target method.
  3. Apply the same `method="compile"` -> `"web263Compile"` change to obe `SectionCompilerMixin` (getBlockEntity / getRenderShape / wrapRenderModel), polydium `skipEnclosedFluid` and
     modernfix `fastBetweenClosed`. All of their targets (`getBlockEntity`, `getRenderShape`, `tesselateBlock`, `FluidRenderer.tesselate`, `betweenClosed`) exist once in `web263Compile`.
     If any of them uses `@Local` by index on the method args, shift it by 1 for the leading `Results` param.
  4. Remaining gap after the port: FRAPI's `QuadEmitter` lambda writes quads without `results.addAnimatedSprite`, so FRAPI-rendered animated sprites still are not tracked.
     This is a separate small gap, which exists even with the port body.

## 5. Evidence
- `work\diff\SectionCompiler.txt` (PORT compile, `(absent)` port lambdas); `work\h\SectionCompiler-client.txt` `[FB1 culprit]`.
- `javap -p work\h\SectionCompiler-client-out.class` (woven handler list above; `web263Compile` is still present but unreachable).
- `findings\tmp\sc-diff.txt` (Dump of Mojang `compile` against port `web263Compile`, labels normalised).
- Source of the port: `webcraft-b93src\patches\twins\net\minecraft\client\renderer\chunk\SectionCompiler.json` and the built
  `webcraft-b93src\target_teavm_263\src\main\java\net\minecraft\client\renderer\chunk\SectionCompiler.java`. The `port263\java\...\SectionCompiler.java` copy is older and has no ShaderBlockIds.
- `port263\java\net\minecraft\client\renderer\chunk\SectionRenderDispatcher.java:795-815`, `Web263MeshOffload.java:586-720, 2200-2260`,
  `CompiledSectionMesh.java:62, 126`, `texture\SpriteContents.java:49-58, 472-499`, `Web263RenderFlags.java:12`.
- `javap -v net/fabricmc/fabric/mixin/client/renderer/block/render/SectionCompilerMixin` (from `work\modcp-noplugin.zip`).
