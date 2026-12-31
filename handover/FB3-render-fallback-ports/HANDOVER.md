# FB3: EntityRenderDispatcher, SectionCompiler, ParticleGroup and ClientLevel mixins now fit Webcraft's 26.3 port bodies

Written 2026-12-28, PST. `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB3-render-fallback-ports`, `H` = `...\webcraft-goal\handover`, `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.
Offline only (JJ online): no browser, no CDP, no test Chrome, no InitTest, no engine source build. I wrote only inside `F` and only read other folders. I did not touch LivingEntity, ServerLevel, ChunkMap, NoiseBasedChunkGenerator or ModelManager. No mixin or option is switched off, no `require=0` was added, and no handler was emptied. FB1's suggestion to switch off modernfix `dynamic_entity_renderers` is not used.

## 0. Result

| class | FB1 fallback ("fit Mojang's bodies") | FB3 harness: restored set | handlers applied (woven, reached from the target's own code) | Webcraft port code still in the woven body |
|---|---|---|---|---|
| EntityRenderDispatcher | `onResourceManagerReload` | **null** (no fallback) | **15 / 15** | yes: lazy load (`WEB263_LAZY`, `web263DeferredManager`), `web263LoadRenderers` with `webDynamicEntityRenderersHook` and `web263LastContext`, `web263GetOrRefreshRenderer` |
| SectionCompiler | `compile` + 3 lambdas | **null** | **7 / 7** | yes: `compile` sets `ShaderBlockIds.compiling` and calls `web263Compile`; `web263Compile` keeps `ShaderBlockIds.bitsFor`, `web263SortTranslucent` (SIMD sort), `clearCache` in `finally`; lambdas keep `addAnimatedSprite` |
| ParticleGroup | `<init>` | **null** | **7 / 9** (the 2 left are polytone `add()` constants, `require=0`, dormant before FB3 too, see section 6) | yes: `WEB263_LOW_MEM ? 256 : 1024`, `add()` keeps `WEB263_MAX_PARTICLES` and the reservoir |
| ClientLevel | `doAnimateTick` | **null** | **57 / 57** | yes: `isOutsideBuildHeight` early return, `LevelChunkSection.getBlockState`, `web263AmbientBase`, `web263AmbientParticlesFromSection` |

The deliberately broken ports were caught. In `broken-sc`, beforeLoopCompile is retargeted without the `Results` parameter, and the harness reports `Invalid descriptor ... Expected (Lnet/minecraft/client/renderer/chunk/SectionCompiler$Results;...` with `failures=1`. In `broken-pg`, the constant is changed to 1025, and the harness reports `(0/1) succeeded. Scanned 0 target(s)` with `failures=1`.

Check builds of both b93-32 pages with all 6 entries: **310 ok / 0 FAIL / 1 skip** (the only skip is the known `S1-023`), with the same recipe lines as B32 (`only in new:` and `only in old:` are both empty). Ports: 652 = B32's 646 (all unchanged) + 6 FB3. The only changed member is `js_translator`. `node --check` exits 0 for `jvm_js_translator.js` and `jvm_js_bridge.js` on both pages, and the builder reports `syntax check: ok 11 scripts`.

**The fold-in has two parts:**
- SectionCompiler, ParticleGroup and ClientLevel (`F\ports`) fit the current b93 engine and can go into the next build now.
- EntityRenderDispatcher (`F\ports-erd`) needs a 2-line engine port change (`F\engine\EntityRenderDispatcher.port263.json`), so it waits for the next engine source build. Without that change, modernfix's handler would get a `HashMap` and throw a ClassCastException (section 1).

## 1. EntityRenderDispatcher (FB1 plan 3)

**What changed and why:**
- fabric-rendering-v1 `EntityRenderDispatcherMixin.createArmorRenderers`: `method` changes from `onResourceManagerReload` to `web263LoadRenderers`. TAIL and `@Local(name="context")` are unchanged, and `context` is in slot 2 of the port method. Armor renderers are now built whenever renderers really load, both on the eager path and on the lazy path (first `getRenderer`).
- modernfix `dynamic_entity_renderers.EntityRenderDispatcherMixin.setRendererField`: `method` changes to `web263LoadRenderers`, with the same `@Redirect` on PUTFIELD `renderers`. That PUTFIELD occurs once in that method. The refresh method's PUTFIELD is not targeted, matching desktop, where only the reload sets the field.
- **Engine port change (port-side, keeps the browser hook):**
  - Old: `web263LoadRenderers` did `new HashMap<>(createEntityRenderers(ctx))`. ModernFix's `EntityRendererMap.entrySet()` returns only renderers already built, so that copy was empty, and the handler's `checkcast EntityRendererMap` would fail on a `HashMap`.
  - New: the port keeps the returned map and copies only an `ImmutableMap` (Mojang's own return type), so `webDynamicEntityRenderersHook` can still add mod boats. `EntityRendererMap.put` writes into its cache.
  - `web263GetOrRefreshRenderer` gets the same rule, so a late refresh writes into the live map instead of replacing modernfix's lazy map.
  - `onResourceManagerReload`'s lazy check `renderers.isEmpty()` still works: `EntityRendererMap.isEmpty()` asks the providers map, so it is false after the first load.
- polydium `MixinEntityRendererCache` (b93 port entry `50-c6-final`) already targeted the port methods and stays as it is.

Files:

| file | sha256 |
|---|---|
| `F\ports-erd\FB3-erd-ports.json` (2 entries, 16,623 bytes) | `D7A4FF2BEB5639EA2C3D35FE5327CA58DF6DEBDA421E7F30FF5200A758176CE3` |
| fabric-rendering original / ported | `34DCB365E0FF...0A0206` / `67CA9ECB866F...C09AF3` |
| modernfix original / ported | `7BF0D1AE818D...493FFA` / `196448F2D4DE...892836` |
| `F\engine\EntityRenderDispatcher.port263.json` (drop-in for `S\patches\port263\net\minecraft\client\renderer\entity\EntityRenderDispatcher.json`, made with the repo's own `scripts\source_edits.make_edits` against `build\raw`) | `BA0AA14CA7F2DDBBCC39EAAD7E1AE10754C8B1374A5AF913426171001C0F145C` |
| `F\engine\EntityRenderDispatcher.java` (new port source) / `.diff` (against `S\port263\java`) | `746B3899...F6A0E8` / `B8822A15...3FE4C7D` |
| `F\engine\port\...\EntityRenderDispatcher.class` (harness-only bytecode version of the same change; the original port class is `2A5A5939...543C05`, equal to `engine-classes.zip`) | `F2DC788EBBB0346E0899A40AF17B31D7D3622587FB3C02E9D081437931551C96` |

`tools\mkpatch.py` confirms that the existing patch reproduces `port263\java` (`True`) and that the new edits reproduce the new source.

Woven `web263LoadRenderers`, javap (`F\evidence\javap-woven-fb3-EntityRenderDispatcher.txt`):
```
59: aload_2 / 60: invokestatic EntityRenderers.createEntityRenderers / 63: astore_3
64: aload_3 / 65: instanceof com/google/common/collect/ImmutableMap / 68: ifeq 80 / 71: new HashMap ... 79: astore_3
80: getstatic webDynamicEntityRenderersHook ... 91: invokeinterface BiConsumer.accept
104: invokevirtual redirect$zzd000$modernfix$setRendererField
109/117: createAvatarRenderers x2
127: invokevirtual "handler$zza000$fabric-rendering-v1$createArmorRenderers"(rm, null, context)
```

## 2. SectionCompiler (FB1 plan 4)

**What changed and why:**
- fabric-renderer-api-v1 `SectionCompilerMixin.beforeLoopCompile`: `method` changes to `web263Compile`, with the same `at` (INVOKE `BlockPos.betweenClosed`, 1 in `web263Compile`). The handler gets `web263Compile`'s leading `SectionCompiler$Results` parameter. Every local slot ≥ 1 moves up by one, the LVT, Signature and parameter annotations (`@Local startedLayers`, `@Share` x2) move with it, and the instructions are otherwise unchanged.
- fabric-renderer-api-v1 `tesselateBlockProxy`: `method` changes to `web263Compile`, with the same INVOKE target. The port sets `ShaderBlockIds.current` right before this call, so FRAPI emits with block IDs.
- modernfix `RebuildTaskMixin.fastBetweenClosed`: `method` changes to `web263Compile`. Its `require=0` is the mod's own. Before FB3 it applied nowhere on the port, and now it applies.
- obe `SectionCompilerMixin` (3 handlers) and polydium `MixinEnclosedFluid` were already ported to `web263Compile` by b93 entries (`11-U1-40-X3`, `50-c6-final`). They are unchanged and all apply.

Woven `web263Compile` order (`F\evidence\woven-excerpts.txt`): `193 handler beforeLoopCompile` → `205 redirect modernfix fastBetweenClosed` → `286 obe getBlockEntity` → `329/332 ShaderBlockIds.bitsFor/current` → `373 polydium skipEnclosedFluid` → `428 obe getRenderShape` → `454/457 ShaderBlockIds` → `632 obe wrapRenderModel`, whose original operation is the MixinExtras bridge that calls `redirect$...$tesselateBlockProxy` (`F\evidence\javap-woven-fb3-SectionCompiler.txt` line 1090) → `773 web263SortTranslucent` → `799/807 clearCache`.

Files: `F\ports\FB3-ports.json` holds entries 1 and 2. fabric-renderer original `68CE1CE8...66E0E1` → ported `484CD30F...E20EEE`; modernfix `F83E15FE...DD284E` → `9166CAA5...11ED47`.

**FB1's open question, Web263MeshOffload verification** (answered by a read-only sub-agent; full answer in `F\work\meshoffload-verification.md` with file:line):
- The verification exists but runs only with the URL flag `?meshverify`, which is off by default.
- `Web263MeshOffload.sendReference` (`Web263MeshOffload.java:2200`) builds a reference with the Java `compiler.compile`. `minecraft-web-mesh.js:299 compare()` compares visibility, the sorted animated-sprite ids, and every int of the vertex stream per layer, including the UV2 bits and quad order.
- A mismatch only increments `verifyBad` and logs `[meshverify] section X,Y,Z job N differs:` for the first 12. The worker is never disabled.
- With FB1's fallback (Mojang's `compile`), `?meshverify` would therefore log false mismatches: `animated sprites [..] != []`, and with a shader pack also every quad as `... not in the reference`. With FB3 the Java path builds through `web263Compile` again, so those false mismatches go away.
- The worker sets the same tag bits (`minecraft-web-mesh-worker.js:454-455`) and sprite ids (line 452), so the Java path must keep them, which it now does.
- Sections still meshed in Java: `compileSync` and `fixedBuffers`, no bridge or `?nomeshworker`, worker not ready, a shader pack the kernel cannot tag, AO the kernel lacks, `NOTE_FALLBACK` palettes, worker decline or epoch mismatch, publish throw, and every section in verify mode.

## 3. ParticleGroup (FB1 plan 6)

- particle_core `ParticleGroupCountMixin.particle_core_modifyParticleMaxCount`: `@Constant(intValue=16384)` becomes `constant = {@Constant(intValue=1024), @Constant(intValue=16384)}`.
- 1024 is the port's normal-mode `SIPUSH 1024`. The port `<init>` has no 16384, so 1 target is hit. Mojang's 16384 is kept as a second constant, so the handler still fits if another mixin makes Webcraft restore Mojang's `<init>`. The harness confirms this: `fb3-official` ParticleGroup gives `failures=0`.
- Same handler. Original `6B1F038F...00CAC43` → ported `E1872D87EA56C78FAA87B2FAF8FF6BD685A52D263BF3B561B01386B215263CC5`.

Woven `<init>`: `9 getstatic WEB263_LOW_MEM; 12 ifeq 21; 15 sipush 256; 18 goto 28; 21 aload_0; 22 sipush 1024; 25 invokevirtual constant$zzd000$particle_core$modifyParticleMaxCount; 28 istore_2; ... 31 modify$...polytone$increaseEvictingQueueSize; 34 ArrayDeque.<init>(I)`.

**How this compares to a PC:**
- On desktop 26.3, particle_core changes only `<init>`'s starting queue size: 16384 → config `maxParticlesPerSheet` (default 16384), then polytone x50. Mojang's `add()` cap (16384) is untouched by particle_core.
- Normal mode with FB3: 1024 → config value → x50, the **same starting size as a PC**. The `add()` cap is the port's `WEB263_MAX_PARTICLES` = 16384, the same as Mojang's.
- **Low-memory path** (`minecraft.lowmem` or `web263.lowmemCull`): the port's `256` is not a particle_core target, so it stays 256 (then polytone x50). The port also caps `add()` at 1024 in this mode, so a bigger starting size could never be filled. Applying the mod value there would only re-add the roughly 3-6 MB per group that FB1 measured.
- Under FB1's fallback, by contrast, low-memory mode got the full 819,200-slot preallocation.

## 4. ClientLevel.doAnimateTick (FB1 plan 7)

- polydium `MixinAnimateTickFluid.polydium$fluidFromState`: the `@WrapOperation` target changes from `ClientLevel.getFluidState(BlockPos)` to `BlockState.getFluidState()`. That is the port's single call (offset 404, receiver `state`, slot 14). The port already does what Polydium does there.
- The handler takes the call's shape, `(BlockState receiver, Operation<FluidState> original, @Local(ordinal=0) BlockState state)`, with the same logic: `((ClientLevel)this).isDebug() ? original.call(receiver) : state.getFluidState()`.
- `@Local(ordinal=0)` resolves to slot 14 (`state`, the only BlockState live there).
- This is a retarget, not `require=0`.
- Original `B67F75F0...57F7E09` → ported `10F21320E54C483D276F2B9BD040E0A05C55FF2EECA15C4F803311D0E59F21DA`.

Woven: `492 invokevirtual wrapOperation$zbb000$polydium$fluidFromState$mixinextras$bridge$222(BlockState, Operation, LocalRef)`. The handler is `0 aload_0; 1 invokevirtual isDebug; 4 ifeq 25; ... Operation.call; 25 aload_3; 26 BlockState.getFluidState; 29 areturn`. Polytone `extraParticles` (459) and lithium `evaluateChanceEarly` (660) also apply on the port body.

## 5. Raw proof output

Harness: FB1's tools copied to `F\tools`. `src\Harness.java` changes only to read `;`-separated mod zips (the FB3 overlay first) and to take `-Dfb3.engine=<dir>` for the port-class override. FB1's `WebMixin.java` copy and `mixin-classes-mf.jar` are unchanged. `tools\run_fb3.py <scenario>` runs it; logs are in `F\logs\run-*.txt` and `F\work\h-<scenario>\`. Counts come from `tools\count.py` + `tools\Refs.java` (ASM call graph: a handler counts only when the target's own code reaches it); output is in `F\work\h-*\count.txt` and `F\logs\count-summary.txt`.
```
base  ERD  [FB1 culprit] fabric-rendering-v1 EntityRenderDispatcherMixin ... createArmorRenderers ... (0/1) succeeded. Scanned 0 target(s).
           [result] transformed=true failures=0 restored=[onResourceManagerReload(...)V]
base  SC   [FB1 culprit] fabric-renderer-api-v1 block.render.SectionCompilerMixin ... beforeLoopCompile ... -> restored=[compile(...), lambda$compile$2 ...]
base  PG   [FB1 culprit] particle_core ParticleGroupCountMixin ... (0/1) succeeded -> restored=[<init>(...)V]
base  CL   [FB1 culprit] polydium MixinAnimateTickFluid ... fluidFromState ... (0/1) succeeded -> restored=[doAnimateTick(...)V]
fb3   ERD  [FB3 engine override] port/net/minecraft/client/renderer/entity/EntityRenderDispatcher
           [result] transformed=true failures=0 restored=null
fb3   SC   [result] transformed=true failures=0 restored=null
fb3   PG   [result] transformed=true failures=0 restored=null
fb3   CL   [result] transformed=true failures=0 restored=null
count fb3: ERD 15/15, SC 7/7, PG 7/9 (polytone increaseParticleLimit/Band merged, not reached), CL 57/57; every PORT CHECK ok
count base: same handler counts but PORT CHECK MISSING in onResourceManagerReload / compile / <init> / doAnimateTick (Mojang bodies)
broken-sc  [FB1 cause] InvalidInjectionException: Invalid descriptor ... beforeLoopCompile(...SectionPos;...)V! Expected (...SectionCompiler$Results;...  -> failures=1
broken-pg  [FB1 cause] ... particle_core_modifyParticleMaxCount ... (0/1) succeeded. Scanned 0 target(s). -> failures=1
fb3-official (Mojang-only bytes, no web263* methods): PG failures=0; ERD/SC/CL fail on the missing web263* methods or port call (expected, see section 7)
check build lithium: ok 310 FAIL 0 skip 1; syntax check: ok 11 scripts; source ports 652 (646 b93-32 unchanged + 6 FB3); only js_translator differs
check build plain:   same; node --check jvm_js_translator.js / jvm_js_bridge.js exit 0 on both (F\logs\nodecheck.txt)
```
In the ClientLevel runs the harness also prints `polytime Mixin_ClientLevel ... Class version 69 required`. That line comes from the harness's Mixin compatibility level, and it appears in base too. It is not caused by FB3.

Check-build pages: `F\build\webcraft-v31-preview-b93-32-fb3check-lithium.html` `A2E1FBD8A506892F017CB8BB447CFCBB0B0DDE93764D4B6E3E974151164913DD`, and `...-fb3check.html` `BD0E1F521E52FE91717DF29400680781683F6CB4E86F7FC20ADD9E43BB378648`, each 134,755,155 bytes. **These are check builds, not for testing.** They contain the ERD entries but not the engine change, so modernfix's `checkcast` would fail in the browser. Build logs: `F\logs\build-*.log`, `cmplog-*.txt`, `check-*.txt`. All hashes: `F\logs\sha256.txt`.

## 6. Console lines a browser test must check later (FB1 section 4)

Client page start (lobby), then join a world:
- `[mods] Applied source compatibility port: ` followed by each FB3 entry name that ends in `(FB3)`. That is 4 lines with `F\ports` only, or 6 when the ERD part is folded in.
- **0** lines `Mixins into net/minecraft/client/renderer/chunk/SectionCompiler fit Mojang's bodies`, and the same for `net/minecraft/client/particle/ParticleGroup` and `net/minecraft/client/multiplayer/ClientLevel`. After the engine and ERD fold-in, also 0 for `net/minecraft/client/renderer/entity/EntityRenderDispatcher`.
- 0 `left out` or `Critical injection failure` lines for `SectionCompilerMixin`, `RebuildTaskMixin`, `ParticleGroupCountMixin`, `MixinAnimateTickFluid`, and with ERD also `EntityRenderDispatcherMixin`.
- With ERD: modernfix logs `Dynamic entity renderer hook setup` once, and there is no `ClassCastException` naming `EntityRendererMap`.
- Function checks:
  - Water, lava and fire animate in sections the worker refuses (modded or FRAPI blocks).
  - With a shader pack, plants wave in those sections.
  - With `?meshverify`, there are no `animated sprites [..] != []` lines.
  - Entities, armour (Fabric armor renderers) and a runtime-registered mod boat render.
  - Particles look normal.
  - Low-memory mode (`?lowmem` route, if used) still has no big heap jump.

## 7. Fold-in steps for the next build

1. **Now (no engine change needed):** add `H\FB3-render-fallback-ports\ports` to `B93_EXTRA_PORTS` in the build's `build22*.py`, as `F\tools\build22-fb3.py` does. None of the 4 originals has an older entry, so order does not matter. Expected result: 650 ports with the b93-32 line.
2. **With the next engine source build:**
   - Copy `F\engine\EntityRenderDispatcher.port263.json` over `S\patches\port263\net\minecraft\client\renderer\entity\EntityRenderDispatcher.json`, or apply `F\engine\EntityRenderDispatcher.diff` to the port source. Then rebuild the engine (SRC3 flow).
   - Check that the new `port/net/minecraft/client/renderer/entity/EntityRenderDispatcher.class` contains `instanceof com/google/common/collect/ImmutableMap` in `web263LoadRenderers` and in `web263GetOrRefreshRenderer`.
   - Add `H\FB3-render-fallback-ports\ports-erd` to `B93_EXTRA_PORTS` in that same build, **never without the engine change**.
3. Rerun `python F\tools\run_fb3.py fb3` against the new `engine-classes.zip`. Leave out `-Dfb3.engine`, or point `ENGINE` at the new zip. Expect `restored=null` for all 4 classes.

## 8. Not checked, risks

- No browser run. The harness runs Webcraft's own WebMixin on the JVM, not in the translator. Config plugins are removed as in FB1, and particle_core's conditional-mixin tester did not run.
- The engine Java change was not compiled with javac (a full engine classpath would be needed). The same change was made in bytecode on the real port class and proven in the harness. The source uses the `ImmutableMap` import the file already has.
- On Mojang-only bytes (`fb3-official`), the ERD, SC and CL ports do not fit. In the page, a restored class keeps the port-added `web263*` methods, so ERD and SC would still find their targets. CL's retarget only fits the port's call. The b93 obe and polydium SectionCompiler entries behave the same way.
- Two dormant handlers predate FB3 and are out of scope: polytone `add()` ModifyConstants (`require=0`, the port turned the constants into statics). They are HOOK1's area.
- The remaining FRAPI gap that FB1 noted is unchanged: FRAPI's QuadEmitter writes quads without `results.addAnimatedSprite`, so FRAPI-rendered animated sprites are still not tracked.
