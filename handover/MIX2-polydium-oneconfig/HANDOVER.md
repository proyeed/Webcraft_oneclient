# MIX2: Polydium's 4 left-out mixins ported for beta.93, and the server-side "Needs oneconfigv1" fixed for every dependent (item it_11efe91a)

Written 2026-12-27, from 3:28 to about 3:50 PM PST. `M` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MIX2-polydium-oneconfig`.
**Static only.** JJ is online and is the only tester, so nothing was opened in a browser. Both scratch builds are in `M\build`, not on the Desktop.
Nothing is switched off, filtered, forced or replaced by a no-op. Every handler keeps Polydium's own logic. Only the 26.3 names, types and members it reads were changed.

## 1. Outputs

| what | path |
|---|---|
| ports (6 entries, LO1/P6 format `{name, original, ported, length}`, `original` = bytes from `polydium-1.4.25+26.2.jar`) | `M\ports\MIX2-*.json` |
| recipe 350 (4 entries, `jvm:js_translator.js`) | `M\recipes\350-MIX2-server-sends-client-deps.json` (generator `M\tools\mk350.py`) |
| ported classes / javap inputs | `M\work\out\...` (ported), `M\work\orig` (jar), `M\work\c6` (the shipped C6 bytes), `M\work\remapped` |
| tools | `M\tools\Remap.java` (map + missing-reference check), `Edit.java` (the hand edits, each commented with its evidence), `LocalCheck.java` (@Local argsOnly check + ASM CheckClassAdapter verify), `mkjar.py`, `mkports.py`, `build_mix2.py`, `chkbuild.py`, `t350prep.py`, `test\SkipClearTest.java` |
| evidence | `M\work\prune-before.txt` / `prune-after.txt`, `fit-before.txt` / `fit-after.txt`, `local-before.txt` / `local-after.txt`, `portcheck.txt`, `skipclear-test.txt`, `t350.txt`, `chkbuild.txt` |

**Builder note.** reapply keeps the **first** entry for each original class. So `M\ports` must come **before** `B93-3\ports\50-c6-final`. `M\tools\build_mix2.py` is `B93-11\tools\build93_11.py` with `--ports M\ports` passed first.
The 6 entries replace these entries of `C6-polydium-relocated.final-0416.json`: #6 (VulkanDeferral$Host), #7 (VulkanDeferral), #61 (MixinVulkanDeferral), #75 (MixinVulkanLegacyDevice) and #78 (MixinVulkanLegacyPipeline). MixinSkipFirstMainClear had no entry before.
`M\work\chkbuild.txt` shows that in both scratch builds the first table entry for each of the 6 originals is the MIX2 one.

## 2. The four Polydium mixins

All four target the beta.93 classes in `B8-b93\eng93\engine-classes`. The API names come from `B90-beta90\gpu-relocations.json`. `M\tools\map.txt` adds `com/mojang/blaze3d/vulkan/` -> `com/mojang/renderpearl/backend/vulkan/`, `.../opengl/` likewise, and `blaze3d/systems/RenderPassBackend` -> `renderpearl/backend/api/RenderPassBackend`. These names are applied to every descriptor and every injector target string.

| mixin | JJ's error | cause (javap, `M\work\*.txt`) | port |
|---|---|---|---|
| perf.MixinSkipFirstMainClear -> GameRenderer | `polydium$skipClearBeforeLevel(... LocalBooleanRef)V (0/1) succeeded. Scanned 0 target(s)` | 26.2 `render(DeltaTracker, boolean advanceGameTime)`: the handler took `advanceGameTime` with `@Local(argsOnly)` and checked `minecraft.isGameLoadFinished() && advanceGameTime && minecraft.level != null && !MainClearCompat.worldClearReplaced()`. 26.3 `render()V` has no arguments. 26.3 `extract(DeltaTracker, boolean)` @0-35 stores exactly `isGameLoadFinished && advanceGameTime && level != null` into `GameRenderState.shouldRenderLevel`. `render()` reads that field @125/149/220 to decide `renderLevel()`. The first main clear is still `CommandEncoder.clearColorAndDepthTextures` @94 (renderpearl types). The level pass clears the main target itself (`LevelRenderer.lambda$render$0` -> `clearColorAndDepthTextures`). | `@WrapOperation(method="render()V", INVOKE renderpearl CommandEncoder.clearColorAndDepthTextures(GpuTexture,Vector4fc,GpuTexture,D)V)`. The `@Local` boolean is dropped, and `@Shadow @Final GameRenderState gameRenderState` replaces `@Shadow minecraft`. The handler skips the clear when `gameRenderState.shouldRenderLevel && !MainClearCompat.worldClearReplaced()`, which is Polydium's own condition. Otherwise it calls `original` with the same 5 arguments. |
| perf.vulkan.MixinVulkanDeferral -> VulkanCommandEncoder | `@Shadow field checkpointStorage was not located` | The C6 relocation left `com/mojang/blaze3d/vulkan/checkpoints/CheckpointExtension$CheckpointStorage` and the API types in `clear*Unsynced` and the injector strings unrelocated. In beta.93 the field is `private final com.mojang.renderpearl.backend.vulkan.checkpoints.CheckpointExtension$CheckpointStorage checkpointStorage`. PruneCheck before: 3 `MISSING` shadows and 6 `PRUNE` injectors. | The names are remapped (`Remap.java`), with no other change. The helper `VulkanDeferral` (and `$Host`) is ported with it. In `VulkanDeferral.replaced()`, 26.2 built a descriptor with `RenderPassDescriptor.create(label)` plus 3 field writes. 26.3 `RenderPassDescriptor` is a record, so this becomes `new RenderPassDescriptor(label(), colorAttachments, depthAttachment, renderArea)`, the same value. All of the 9 shadows and 20 injectors match beta.93. |
| perf.vulkan.MixinVulkanLegacyDevice -> VulkanDevice | `polydium$detectExtensions(CallbackInfo, Set) (0/1) succeeded` | 26.2's constructor had a `Set<String>` of enabled device extensions (`@Local(argsOnly)`). The 26.3 constructor is `(VulkanInstance, VulkanPhysicalDevice, FeatureSet, VkDevice, long, CheckpointExtension)`, and the enabled extensions are `FeatureSet.extensions()` (`Set<String>`). That FeatureSet is stored in `private final FeatureSet enabledFeatures` (@22). `close()` still calls `Vma.vmaDestroyAllocator`. | `polydium$detectExtensions(CallbackInfo)` at TAIL `<init>` reads `@Shadow @Final enabledFeatures.extensions()`. It then runs Polydium's unchanged detection of `VK_KHR_dynamic_rendering`, `VK_KHR_push_descriptor` and `VK_KHR_synchronization2`, and its log line. `destroyRenderPasses` is unchanged. |
| perf.vulkan.MixinVulkanLegacyPipeline -> VulkanRenderPipeline | `@Shadow method layout()Lcom/mojang/blaze3d/vulkan/VulkanBindGroupLayout; was not located` | beta.93 has no `VulkanBindGroupLayout`. `VulkanRenderPipeline` keeps the handle itself in `private final long descriptorSetLayout`. `compile` still makes 2 `VK12.vkCreateGraphicsPipelines` calls (@1632, @1704), which matches `require=2`. | `@Shadow @Final long descriptorSetLayout`. `polydium$descriptorSetLayout()` returns it (26.2 returned `layout().handle()`, the same handle). `useRenderPass` is unchanged. |

### Why these 3 attach to Webcraft's Vulkan classes, not WebGPU

- On JJ's PC Webcraft renders through WebGPU. That backend is Webcraft's own `com.mojang.blaze3d.webgpu.WebGpuDevice` / `WebGpuResources` (`B93-18-webgpu\*.java.txt`, `target_teavm_263`). TeaVM compiles it to JavaScript.
- It is **not** in the JVM class set that mods are woven into: `eng93\engine-classes` has no `WebGpu*` class. So no mixin can target it.
- The 26.3 renderpearl Vulkan classes are in that set. That is where Polydium's Vulkan mixins attach, as the conductor ruled for the other 11 (sa-vk1..3). They stay dormant because Webcraft never creates a Vulkan device ("Vulkan is not available in a browser").
- Nothing Vulkan-specific has a WebGPU form to move to:
  - **Extension detection:** WebGPU has no `VK_KHR_*` extensions.
  - **Legacy render-pass objects for pipelines:** WebGPU pipelines take no render-pass object.
  - **Explicit barriers:** WebGPU has none.
- Polydium's clear deferral (fold a clear into the next pass's load) already exists in Webcraft's WebGPU backend: `WebGpuResources.java` keeps `pendingClear` / `pendingClearIsDepth` / `clearR..` per texture (lines 52-55), and `WebGpuDevice.flushPendingClears()` (line 162) calls `encoder.flushPendingClears()`.
- This is the same split as on desktop, where Polydium's Vulkan mixins are dormant whenever the OpenGL backend is in use.

### Static checks (all on beta.93 `eng93`)

| check | before | after |
|---|---|---|
| PruneCheck (P6's copy: `P6-polydium-superseded\tools\pc`) | Deferral: `MISSING` checkpointStorage + 2 shadow methods, `PRUNE` x6. Pipeline: `MISSING @Shadow layout()`. SkipClear / Device: KEEP, but PruneCheck does not check `@Local`. | **all `OK` / `KEEP`**. SkipClear `KEEP render()V sites=2` (port + plain body). Deferral 9 shadows OK, 20 injectors KEEP. Device `OK enabledFeatures`, 2 KEEP. Pipeline `OK descriptorSetLayout J`, `KEEP compile sites=2`. |
| FitCheck (`C11-c2me-dfc\tools\fc`, jar = Polydium + every shipped port, `M\work\fc-*.jar`) | Deferral `NEITHER` (checkpointStorage), Pipeline `NEITHER` (layout) | **4/4 `OK`** |
| LocalCheck (new, `M\tools\LocalCheck.java`): `@Local(argsOnly)` type present in each target | SkipClear `MISSING Z in render()V` x2. Device `MISSING Ljava/util/Set; in <init>(...)` | no argsOnly locals left in either. Deferral's 9 and Pipeline's 1 are `OK` |
| ASM `CheckClassAdapter` verify (SimpleVerifier over eng93 + Polydium + lwjgl 3.4.3 + mixin/mixinextras) | n/a | **ok** for all 6 ported classes (2, 38, 6, 3, 45 and 13 methods) |
| portcheck (`LO1-leftout-mixins\tools\portcheck.py M\ports`) | n/a | **6/6 OK, 0 no match** |

**Offline test of the clear-skip logic:** `M\tools\test\SkipClearTest.java`, output in `M\work\skipclear-test.txt`.
- The test runs the **real ported bytes** on a plain JVM, with a real beta.93 `GameRenderState` and Polydium's own `MainClearCompat`. FabricLoader and IrisApi are test stubs, driven by `-Dmix2.iris` / `-Dmix2.pack`. A counting `Operation` stands in for the clear.
- There are 6 cases, all **PASS**:

| Iris loaded | pack in use | `shouldRenderLevel` false | `shouldRenderLevel` true |
|---|---|---|---|
| no | no | clear called once, with the same 5 arguments | first main clear skipped |
| yes | no | clear called once, with the same 5 arguments | first main clear skipped |
| yes | yes | clear called once, with the same 5 arguments | clear called once, with the same 5 arguments |

- Limit: the two GpuTexture arguments are abstract classes, so the test passes them as null. The argument identity check is real only for CommandEncoder and Vector4fc.

## 3. EvergreenHUD / PolySprint "Needs oneconfigv1, which is not installed" (server)

**The B93-3 cause was incomplete.**
- B93-3 blamed the engine's server-side client-only detector `d()`. That is only half of it.
- The engine already has a rule for a client-env dependency on the server. Planner `c()` drops OneConfig (`environment: client`) on side `server`, but still does `N.add(s.id)` and adds its `provides` (`oneconfigv1`, `oneconfigbootstrap`). Then `b()` counts `N` as installed.
- Our own v29 recipe 010 `tr-server-jars` (`webcraftServerJars`) breaks that rule. It sends the in-browser server only the JARs whose mods the server plan **kept**. OneConfig is dropped, so its JAR never reaches the worker. The worker's own plan then has no `oneconfigv1` anywhere.
- EvergreenHUD and PolySprint (`environment: *`, client entrypoint only, mixins only under `client`) are kept on the server by the class scan, because their classes reference `net/minecraft/world/...`. So they report "Needs oneconfigv1, which is not installed". CrashPatch only escaped through B93-3's id rule.

**Scan of all 140 jars and their nested jars:** `M\tools\t350prep.py` + `M\test350\mods140.json`, plus the scan in this session's log.
- Every `*` mod with a dependency on a client-env mod: **crashpatch** (oneconfigv1, polycompose), **evergreenhud** (oneconfigv1, polycompose) and **polysprint** (oneconfigv1).
- No other mod in the pack depends on oneconfigv1 or on any other client-only mod while being loaded on the server side.

**Recipe 350** (`M\recipes\350-MIX2-server-sends-client-deps.json`, all 4 entries `exact x1` in both builds):
- `MIX2-350-plan-record-provides`: the server plan's `elsewhere` records also carry the mod's `provides`.
- `MIX2-350-remember-client-deps`: `webcraftRememberServerRoots(jars, loader, planned)` now also sends any `elsewhere` (client-only) JAR whose id or `provides` satisfies a dependency of a kept server mod. It logs `[MIX2] server plan also transfers N client-only JAR(s) ...`.
- `MIX2-350-pass-plan-1/2`: both callers (`webcraftServerJars` and `ys`) pass the plan result in.
- The worker still drops those JARs for their environment, so OneConfig does **not** load on the server, the same as on desktop. Their ids and provides satisfy the dependents through the engine's own `N` rule.
- EvergreenHUD and PolySprint then load on the server as the real mods. Their entrypoint and mixins are client-only, so nothing of theirs runs there, which is also as on desktop.
- The rule is general, so any future client-dep mod is covered.
- B93-3's CrashPatch id rule stays. CrashPatch has common mixins on client-only targets (`DisconnectedScreen`, `Gui`, ...), so it still needs to be planned as client-only on the server.

**Node test** `M\test350\t350.js` (output in `M\work\t350.txt`; it runs the patched functions as cut out of B93-15's translator with 350 applied, over the pack's real metadata): **ALL PASS**.
- Before 350, the server is sent 40 JARs and OneConfig is not among them.
- After 350, it is sent 42: `OneConfig-26.2-fabric-1.9.5.jar (oneconfigv1)` and `polycompose-26.2-fabric-3.0.10.jar (polycompose)` are added.
- Every EvergreenHUD and PolySprint dependency is then in a sent JAR.
- The 96 client-only JARs nobody on the server needs are still not sent.

## 4. Scratch builds (b93-15's two lines + `MIX2-polydium-oneconfig\recipes` at the end, `REAPPLY_TAG_MODE=jvm`, `B93_EXTRA_PORTS=P1;NET1`, via `M\tools\build_mix2.py`)

| | plain | Lithium |
|---|---|---|
| file | `M\build\mix2-b93-15-scratch.html` | `M\build\mix2-b93-15L-scratch.html` |
| bytes / sha256 | 135,164,341 / `A95A0FFD6801AF9DDC4FAB34BD593A599B604AE36F03AEED12DAB0DB3403F3CE` | 135,164,341 / `E2E4F1C2AFBB54AEF5F35CB4423D9FA3005D04262B51F7A9EE58F3326DE6BCE5` |
| recipes ok / FAIL / skip | **203 / 0 / 1** (b93-15's 199 + 350's 4; skip = S1-023, as before) | **203 / 0 / 1** |
| ports | 646 (b93-15's 645 - 5 superseded C6 + 6 MIX2) | 646 |
| syntax check | **ok 10 scripts** | **ok 10 scripts** |
| cache tag | `wc-b6f8cc16f0` | `wc-67f54fc9d4` |
| logs | `M\build\buildP.log` | `M\build\buildL.log` |

- The tags changed from b93-15's, because jvm recipes and ports changed, so the first start of a preview with MIX2 is cold. This is correct.
- Free memory before the builds was 10.9-12.6 GB.
- The first Lithium build left out `L3-b93-6\recipes` (202 recipes). It was rebuilt with it, and the table shows the rebuild.

## 5. Not checked / risks

- **No browser run.** Not seen live:
  - Polydium's Console lines for the 4 mixins (expected: `Applied source compatibility port: Polydium MIX2: ...` and no `left out`);
  - the `[MIX2] server plan also transfers` line;
  - EvergreenHUD and PolySprint showing as loaded on the Server rows of the mod list.
- The 3 Vulkan handlers can never run in a browser, because no Vulkan device exists there. Only static checks cover them. SkipFirstMainClear runs every frame that renders the world. If the world shows last frame's pixels at the edges, the level pass is not clearing on Webcraft's backend, and this mixin is the first suspect.
- **Not in my item, found while scanning:** `perf.vulkan.MixinVulkanLegacyBindGroupLayout` (in `mixins.polydium.json`) targets `com/mojang/blaze3d/vulkan/VulkanBindGroupLayout` in its C6 bytes. beta.93 has no such class under either package, and JJ's pasted list did not show it. It should get the same treatment as MixinVulkanLegacyPipeline, as its own item.
- MIX2 ports must stay ahead of `50-c6-final` in any later build line (section 1).
