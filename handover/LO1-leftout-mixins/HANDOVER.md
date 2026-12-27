# LO1: b90-4's left-out and pruned mixins (not C2ME, not Sodium/Iris/SSPB/Realms) -> preview b90-5 (item it_2f45c318)

Written 2026-12-27 from about 3:30 AM PST. `L` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins`.
Start list: `handover\CHK-b90-4\logs\chk1.leftout.txt` (30 left out, 22 pruned mixins).

## Result

- **Files (Desktop, new; b90-1..b90-4 untouched):**
  - `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5.html` (134,778,560 bytes, sha256 `3168D6E11CFB5AEF...`): 144 recipes, 595 ports, `syntax check: ok 9 scripts`, build log `L\p6\build.log`. **Ran in lo6 (140 jars + stand-ins): pass.**
  - `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5-lithium.html` (134,779,964 bytes, sha256 `ABE6B18D041CBCC3...`): same + E10's 097 (145 recipes), log `L\p6L\build.log`. Not run in a browser.
  - Notes for JJ: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-5-WHAT-TO-TEST.txt`.
  - Fallback (pre-R010 b90-5 that passed lo5): `L\p5\webcraft-v31-preview-b90-5.html`, `L\p5L\webcraft-v31-preview-b90-5-lithium.html`.
- **b90-4 -> b90-5 (non-C2ME, non-refused):** left out 14 -> 3, mixins with pruned injectors 22 -> 11. Every one of the remaining 14 is listed below
  with its reason: 6 jobs 26.3 now does itself (code evidence), 4 whose handlers already run by recipes 092/094 (log evidence), 2 compat hooks for
  mods not in the pack (Bobby, Cirrus), 2 compat hooks for refused mods (Iris, Sodium; out of scope).
- Records: PolyCompose, PolyPlus and ModernFix went from `partial` (b90-4) to `active`; non-active now only nbtac (Realms, allowed), polydium
  (the 3 + pruned rows below), and the four refused mods.
- In-world / singleplayer handlers (IntegratedServer, CreateWorldScreen, NBTac suggestions) applied but were not exercised: no run entered a world.

## Three open decisions for the conductor

1. **Polydium jobs that 26.3 already does (rows 2, 3, 4, 23, 24, 25).** Their 26.2 targets are gone because 26.3 contains the fix itself
   (javap of beta.90's engine in the table). A port that only makes them apply would be a no-op, which the rule forbids, so they stay "left out" /
   "Pruned". Recommendation: accept them as "job 26.3 already does" under done-criterion 2 (listed with the code). Alternative: a Webcraft recipe
   that logs these six as "superseded by 26.3: <reason>" instead of "left out/Pruned", so the log is clean without touching Polydium.
2. **The four "Pruned" lines whose handlers run natively (rows 15-18: Overlay Tweaks keepHand, Shake Tweaks x2, PolyPlus hideLobbyHand,
   PolyPlus MixinConnectScreen x3).** A6/A3's design: the original injectors are retargeted to `webcraft$notInBrowser` and recipes 094/092 run
   the same handlers on Webcraft's native `GameRenderer.renderItemInHand` / `ConnectScreen.startConnecting` (log lines `[mods] A6: ...`,
   `[mods] A3: ...` list every handler). The "Pruned" line is the retargeted copy, not a lost hook. Recommendation: accept; optional follow-up:
   make the pruner print "runs natively through recipe 092/094" for injectors whose handler a recipe attaches.
3. **Compat hooks for mods absent from the pack (rows 26, 27: Polydium's Bobby fog, Cirrus sky).** They are `@MixinSquared` handlers on
   Bobby/Cirrus classes; neither jar is in the 140 (`input_mods` has no bobby/cirrus file), so they prune exactly as on a desktop without those
   mods. Recommendation: accept as "never runs" (mod not installed). Iris/Sodium compat hooks (rows 28, 29) are out of scope (refused mods).
   Also decided by the conductor and done: MixinVulkanDeferPipelineDestroy kept on VulkanDevice (row 8: its `close` injector's call site exists
   only there; deferral goes through 26.3 `VulkanRenderPipeline.close()`, which returns early when already closed).


## How b90-5 is built

- `python L\tools\build5.py <recipedir> <out.html> [extra recipe dirs...]` = `B90-beta90\tools\reapply.py` on `B90-beta90\build\stock-b90-ota.html`
  with: recipes from `<recipedir>` (`L\recipes6` for b90-5, `L\recipes6L` for -lithium; `recipes5`/`5L` = the pre-R010 set of lo5), then any extra dirs; ports `L\ports\<dirs, sorted>`
  FIRST, then `B90-beta90\p1\ports\*`, then `P90-4-b90-start\ports\P90-4`. reapply keeps the first entry per original class, so LO1's
  entries replace older ones for the same class (list in "Superseded entries").
- `L\recipes5` = `P90-3-zipentry\p3\recipes` (b90-3/4's set) with ONE edit in `01__010-v29-hooks-C.json`, `tr-mixin-config-filter`:
  `n!=="MouseHandlerMixin"` -> `n!=="MouseHandlerMixin"&&n!=="MinecraftMixin"` (lets Ixeris MinecraftMixin reach Mixin). `L\recipes5L` =
  `p3L\recipes` (b90-4-lithium's set, + E10's 097) with the same edit.
- `L\tools\portcheck.py <dirs>`: every LO1 port's `original` equals a class in the 140 jars (all OK, 0 no match).
- Engine classes of beta.90 for javap/FitCheck: `L\eng90\engine-classes\` (gunzip of `B90-beta90\ota\b90-chunks\p-engine-classes.bin`,
  unpacked with `L\tools\unpack-all.cjs`; 20,430 classes). All earlier tasks' javap evidence was on beta.70's engine; LO1's is on beta.90's.
- Test harness: `L\tools\p4go.py` (P90-4's, logs in `L\logs`, shots in `L\shots`, clean profile per run), left-out list `L\tools\leftout.py <tag>`
  -> `L\logs\<tag>.leftout.txt`.

## Port folders in b90-5 (`L\ports`)

| folder | what | from |
|---|---|---|
| `00-r010` | R010's 14 ports (Ixeris core SDL, plugin, RenderSystem, Window; RSLS) | `handover\R010-v29-switchoffs\HANDOVER.md` |
| `10-sa-sp` | PolyPlus MixinIntegratedServer, ModernFix CreateWorldScreenMixin | sub-task `L\sa-sp\REPORT.md` |
| `11-sa-rf` | Ixeris MinecraftMixin, PolyCompose Mixin_HostFrame + render/Mixin_FramePresentHooks, WalksyLib toast/PresentMixin | `L\sa-rf\REPORT.md` |
| `12-sa-nb` | NBTac DecoratedPotRendererFields (accessor -> 26.3 `@Invoker getSideSprite`) + its caller PotDecorationType | `L\sa-nb\REPORT.md` |
| `13-sa-vk` | 9 Polydium Vulkan mixins (4 from sa-vk1, 5 from sa-vk2) | `L\sa-vk1\REPORT.md`, `L\sa-vk2\REPORT.md` |
| `50-c6-final` | C6's FINAL Polydium entries (`C6-polydium-scoped\ports\C6-C-entries.json` + `C6-polydium-relocated.json`, 4:16 AM Dec 26) | every build since Dec 26 used the 2:51 AM snapshot (310,587 B) from `webcraft-A2\ports-c6\p2`; the final one adds MixinLazyPipelines, PipelineCacheAccessor, MixinGpuProfileFrontendPass, MixinGlDrawSetupDedup |
| `51-a7-held` | PolyCompose GpuDeviceAccessor -> 26.3 `FrontendGpuDevice` backend | `webcraft-A2\ports-a7-hold\A7-PolyCompose-GpuDeviceAccessor.json`, held since Dec 25 for E9, never built |

## Superseded entries (same original class, LO1 entry wins)

- `B90 p1\ports\03-c6-p2\C6-C-entries.json` (older C6) and `06-c6-p5\C6-polydium-relocated.json` (older relocation-only entries) by `50-c6-final`;
  `14-d-nopolydium\000-v29-ports-nopolydium.json` "Polydium: original profile cache optimization" by C6-final's MixinInitialScreensProfile (as in b90-4).
- C6-final `C6-polydium-relocated` entries for MixinVulkanClosedTextureSkip, DepthBiasEnable, DescriptorPushSkip, DescriptorWrite (sa-vk1: #58, #62, #63, #64)
  and MixinTransientHeapPlacement, VulkanBlitLayout, VulkanCheckpointsOff, VulkanLegacyFeatures, VulkanSampledAttachment (sa-vk2: #47, #54, #57, #77, #87)
  by `13-sa-vk` (each starts from the C6 relocated bytes).
- `B90 p1\ports\09-U1-20-B4\20-B4.json` index 20 (NBTac PotDecorationType) by `12-sa-nb`.

### Conductor rulings (about 7:05 AM PST, Dec 27)

1. Decision 1 (rows 2, 3, 4, 23, 24, 25, Polydium jobs 26.3 already does): **not accepted as left out.** A separate new task rebuilds them as real ports on 26.3's code path for b90-6, starting from this hand-over. LO1 does nothing more on them.
2. Decision 2 (rows 15-18, handlers run through recipes 092/094): **accepted.** The pruner-message change is parked.
3. Decision 3 (rows 26, 27, Bobby and Cirrus compat hooks): **accepted as not running**, because those mods are not in the pack. Iris and Sodium (rows 28, 29) stay out of scope.
## Every entry of chk1.leftout.txt (C2ME and refused mods excluded)

"b90-4" = CHK run chk1. "now" = state in b90-5c run lo5c (`L\logs\lo5c.leftout.txt`) unless marked otherwise; b90-5 final run lo5 below.
"Checked" column: **browser** = the mixin's "left out"/"Pruned" line is gone in a 140-jar browser run and the port's "Applied source compatibility port"
line is logged; **code** = javap/FitCheck/PruneCheck against beta.90's engine classes only.

### Left out in b90-4

| # | mixin -> target | b90-4 | what was done | file | now | checked |
|---|---|---|---|---|---|---|
| 1 | PolyCompose blaze3d.GpuDeviceAccessor -> renderpearl api GpuDevice (interface) | left out | A7's port: reads `backend` of 26.3 `com.mojang.renderpearl.frontend.FrontendGpuDevice` as `GpuDeviceBackend` (held since Dec 25, never built) | `L\ports\51-a7-held\A7-PolyCompose-GpuDeviceAccessor.json` | applied (polycompose record now active) | browser (lo5a-lo5c) |
| 2 | Polydium perf.MixinCuboidItemSharedQuads -> CuboidItemModelWrapper | left out | **not ported: 26.3 does the job.** 26.2 `update` copied quads with `prepareQuadList().addAll`; 26.3 builds `ItemQuads` once in the constructor and `update` only calls `setQuads` (no addAll/prepareQuadList; log "Scanned 0 target(s)") | `L\sa-pd\REPORT.md` row 1, javap `L\sa-pd\x\` | left out | code |
| 3 | Polydium perf.MixinEntityOutlineGate -> LevelRenderer | left out | **not ported: 26.3 does the job.** 26.3 `LevelRenderer` keeps one "any entity outline and shown" flag and skips both the outline clear and `blitEntityOutline` (26.2 `doEntityOutline`, absent) when false | `L\sa-pd\REPORT.md` row 3 | left out | code |
| 4 | Polydium perf.MixinItemLayerSharedQuads -> ItemStackRenderState$LayerRenderState | left out | **not ported: 26.3 does the job.** 26.2 `List quads` + `prepareQuadList()` are gone; 26.3 holds an `ItemQuads` reference (`setQuads` stores, `clear` resets to `ItemQuads.EMPTY`) | `L\sa-pd\REPORT.md` row 2 | left out | code |
| 5 | Polydium perf.PipelineCacheAccessor -> renderpearl opengl GlDevice | left out | C6's final port: reads 26.3 `com.mojang.blaze3d.pipeline.PipelineCache.cache` (C6 Dec 26 4:16 AM, never built) | `L\ports\50-c6-final\C6-C-entries.final-0416.json` | applied | browser |
| 6 | Polydium perf.PipelineCacheAccessor -> renderpearl vulkan VulkanDevice | left out | same entry as 5 | same | applied | browser |
| 7 | Polydium vulkan.MixinVulkanClosedTextureSkip -> VulkanRenderPass | left out | ported: 26.2 name-keyed `textures` map -> 26.3 slot list `uniforms` described by `VulkanRenderPipeline.uniforms()`; COMBINED_IMAGE_SAMPLER via `TextureViewAndSampler.view()`; all 7 injectors kept | `L\ports\13-sa-vk\vk1-MixinVulkanClosedTextureSkip.json` (`L\sa-vk1\REPORT.md`) | applied (dormant: no Vulkan device in a browser) | browser |
| 8 | Polydium vulkan.MixinVulkanDeferPipelineDestroy -> VulkanDevice | left out + 1 pruned | ported (sa-vk3): 26.3 has no device pipeline cache; `deferPipelineDestroy` wraps `VulkanRenderPipeline.compile` in `VulkanDevice.compilePipeline` and records each pipeline; `clearPipelineCache()` becomes Polydium's own method calling 26.3 `VulkanRenderPipeline.close()` (-> `queueForDestroy`; `close()` returns early when `closed` is set, so nothing is queued twice); the `close` injector in `VulkanDevice.close()` kept. Stays on VulkanDevice because the `close` injector's call site exists only there (config `defaultRequire: 1`) | `L\ports\13-sa-vk\vk3-MixinVulkanDeferPipelineDestroy.json` (`L\sa-vk3\REPORT.md`) | applied (dormant), no pruned line (lo5) | browser (lo5) |
| 9 | Polydium vulkan.MixinVulkanDepthBiasEnable -> VulkanRenderPipeline | left out | ported: handler takes 26.3 `BackendRenderPipeline$CreateInfo` (26.3 `compile(VulkanDevice, CreateInfo)` has no RenderPipeline arg) and reads `depthStencilState()` | `13-sa-vk\vk1-MixinVulkanDepthBiasEnable.json` | applied (dormant) | browser |
| 10 | Polydium vulkan.MixinVulkanDescriptorPushSkip -> VulkanRenderPass | left out + 2 pruned | ported (sa-vk3, replaces sa-vk1's): skip check on 26.3 `uniforms`; `mirrorSlot` wraps `uniforms.set` in `setUniform(int,Object)`, `clearSlot` wraps `uniforms.clear()` in `setPipeline` (the only two writes of `uniforms`) | `13-sa-vk\vk3-MixinVulkanDescriptorPushSkip.json` | applied (dormant), all 3 injectors, no pruned line (lo5) | browser (lo5) |
| 11 | Polydium vulkan.MixinVulkanDescriptorWrite -> VulkanRenderPass | left out | ported: write loop walks `pipeline.uniforms()` / `uniforms.get(i)` for the three 26.3 types, texel format from `UniformDescription.gpuFormat()`; 26.2 `VALIDATION` -> its source `SharedConstants.IS_RUNNING_IN_IDE` | `13-sa-vk\vk1-MixinVulkanDescriptorWrite.json` | applied (dormant) | browser |
| 12 | PolyPlus client.MixinIntegratedServer -> IntegratedServer | left out | ported (sa-sp): `@WrapMethod` from 26.2 `updatePermissionAndChatAbilities` (gone) to 26.3 `updatePermissions()`; handler logic kept (render thread: call original, else `Minecraft.execute`) | `L\ports\10-sa-sp\SP-polyplus-MixinIntegratedServer.json` | applied (polyplus record now active) | browser (lo5b, lo5c); handler not exercised (needs a singleplayer world) |
| 13 | ModernFix dedicated_reload_executor.CreateWorldScreenMixin -> CreateWorldScreen | left out | ported (sa-sp): Webcraft moved the live `WorldLoader.load` calls into `lambda$applyNewPackConfig$0$port` and `lambda$loadWorldContext$0`; both `@ModifyArg` now target `INVOKE worldLoadExecutor` index 1 (ordinals 1 and 0) | `10-sa-sp\SP-modernfix-CreateWorldScreenMixin.json` | applied (modernfix record now active) | browser; handler not exercised (Create World not clicked) |
| 14 | NBTac fields.DecoratedPotRendererFields -> DecoratedPotRenderer | left out | ported (sa-nb): 26.2 `@Accessor static DECORATED_POT_SPRITES` -> 26.3 `@Invoker getSideSprite(Optional)`; caller `PotDecorationType` rebuilt to read through it (suggests BRICK + items whose side sprite is not blank; before renderers load, by `PROVIDES_POTTERY_PATTERN` as 20-B4 did) | `L\ports\12-sa-nb\nbtac-DecoratedPotRendererFields.json` | applied | browser (lo5c); suggestions not exercised |

### Pruned injectors in b90-4

| # | mixin: injectors | what was done | file | now | checked |
|---|---|---|---|---|---|
| 15 | Overlay Tweaks GameRendererMixin: keepHand | **already runs by another route** (A6, b90-1..5): injector retargeted to `webcraft$notInBrowser`, recipe 094 runs `keepHand` on the native 26.3 `GameRenderer.renderItemInHand` (engine own()/replace()). The "Pruned" line is that retargeted copy | `B90 p1\ports\02-A2-live\A6-OverlayTweaks-GameRendererMixin.json`, recipe 094 | pruned line remains; log `[mods] A6: GameRenderer.renderItemInHand keeps the native body; handlers on it: ... Overlay Tweaks keepHand` | browser (log) |
| 16 | Shake Tweaks GameRendererMixin: disableHandBobbing, disableHandDamageTilt | same (A6 / 094) | `A6-ShakeTweaks-GameRendererMixin.json` | same; A6 line names both | browser (log) |
| 17 | PolyPlus lobby.MixinGameRenderer: hideLobbyHand | same (A6 / 094) | `A6-PolyPlus-lobby-MixinGameRenderer.json` | same | browser (log) |
| 18 | PolyPlus MixinConnectScreen: blockWhileConnecting, keepLobbyScene, trackConnectAttempt | same pattern (A3 / recipe 092 on native `ConnectScreen.startConnecting`) | `02-A2-live\A2-MixinConnectScreen.json`, recipe 092 | same; log `[mods] A3: ConnectScreen.startConnecting keeps the native body; 3 mod HEAD handler(s) run through replace()` | browser (log) |
| 19 | Ixeris MinecraftMixin: replayQueue | ported (sa-rf): 4 injectors `renderFrame` -> `web263RenderFrame`; `replayQueue` `run` -> `runFrame`, `pollEvents()V` -> `pollEvents(SDLEventHandler)V`; **plus recipe 010's filter now lets MinecraftMixin through** (`L\recipes5\01__010-v29-hooks-C.json`) | `L\ports\11-sa-rf\LO1-rf-Ixeris-MinecraftMixin.json` | applied, no pruned line | browser |
| 20 | Polydium MixinLazyPipelines: rememberLazyPipelines, compileLazyPipelines | C6 final port (26.3 `setCurrentPipelineCache` + `ShaderManager$LazyWarmup`) | `50-c6-final\C6-C-entries.final-0416.json` | applied | browser |
| 21 | Polydium gpuprofile.MixinGpuProfileFrontendPass: profilePipeline | C6 final port (26.3 `FrontendRenderPass`) | same | applied | browser |
| 22 | Polydium opengl.MixinGlDrawSetupDedup: 6 | C6 final port (scissor dedup on 26.3 `GlCommandEncoder.setupDraw`) | same | applied | browser |
| 23 | Polydium MixinScissorRenderAreaY: offsetByAreaY (+ left out at prepare: RenderPass is an interface) | **not ported: 26.3 does the job.** 26.3 `FrontendRenderPass.enableScissor(IIII)` already checks `y + height <= renderArea.y() + renderArea.height()` (eng90 javap offsets 68-87); adding `y` again would double it | evidence in this file; C6 HANDOVER | pruned | code |
| 24 | Polydium opengl.MixinGlBlendEnableIndexed: enableIndexed, disableIndexed | **not ported: 26.3 does the job.** eng90 `GlStateManager._enableBlend(int)`: `if (!BLEND_ENABLE[i]) { BLEND_ENABLE[i]=true; GlApi.glEnablei(3042,i) }` = Polydium's per-index cache | javap eng90 `port\...\opengl\GlStateManager.class` | pruned | code |
| 25 | Polydium opengl.MixinGlRenderPassDirty: invalidateBindings | **not ported: 26.3 does the job.** eng90 `GlRenderPass` has no `drawMultipleIndexed`; per-draw uniforms go through `setUniform(int,Object)` -> `dirtyUniforms` (BooleanList); its only reader in 26.2 (trySetup dedup) no longer exists | javap eng90 `GlRenderPass` | pruned | code |
| 26 | Polydium MixinBobbySkyFog: keepFogUnlessUpdated | **compat for a mod not in the pack**: `@MixinSquared` handler of Bobby, which is not among the 140 jars (no jar name matches) | - | pruned (same as on a desktop without Bobby) | code |
| 27 | Polydium cirrus.MixinCirrusSkyRenderer: keepCirrusDepth | same, Cirrus not in the pack | - | pruned | code |
| 28 | Polydium iris.MixinGlCommandEncoder: 5 | compat for Iris, which Webcraft refuses (out of scope) | - | pruned | - |
| 29 | Polydium sodium.MixinQuadParticleBatchWrite: reuseRotatedCorner | compat for Sodium, refused (out of scope) | - | pruned | - |
| 30 | Polydium vulkan.MixinTransientHeapPlacement: forgetFreedBlock | ported (sa-vk2): handler takes `VulkanTransientMemory$VulkanAllocation` (was Object, rejected by the prune check) | `13-sa-vk\vk2-MixinTransientHeapPlacement.json` | applied (dormant) | browser |
| 31 | Polydium vulkan.MixinVulkanBlitLayout: generalForBlit | ported: 26.3 `renderpearl.backend.api.CommandEncoderBackend`, `renderpearl.api.textures.GpuTextureView/GpuTexture` | `13-sa-vk\vk2-MixinVulkanBlitLayout.json` | applied (dormant) | browser |
| 32 | Polydium vulkan.MixinVulkanCheckpointsOff: hideCheckpointExtensions, requireSync2 | ported: `createDevice(GpuDebugOptions)`, `FeatureSet.isSupported(VkPhysicalDevice, Set)`, 6-arg `VulkanDevice` ctor arg 5 | `13-sa-vk\vk2-MixinVulkanCheckpointsOff.json` | applied (dormant; fits Mojang's `createDevice` body, Webcraft's throws UNAVAILABLE) | browser |
| 33 | Polydium vulkan.MixinVulkanDeferPipelineDestroy: deferPipelineDestroy | see row 8 | | | |
| 34 | Polydium vulkan.MixinVulkanDescriptorPushSkip: mirrorSlot, clearSlot | see row 10 | | | |
| 35 | Polydium vulkan.MixinVulkanLegacyFeatures: enableWhenPresent | ported: wraps 26.3 `VulkanFeatureSets.requiredFeatureSets()` (drops dynamic_rendering, push_descriptor, synchronization2) and `optionalFeatureSets()` (adds them back as optional) | `13-sa-vk\vk2-MixinVulkanLegacyFeatures.json` | applied (dormant) | browser |
| 36 | Polydium vulkan.MixinVulkanSampledAttachment: checkSampledAttachment | ported: HEAD of 26.3 `setUniform(int,Object)` (26.2 `bindTexture` gone) | `13-sa-vk\vk2-MixinVulkanSampledAttachment.json` | applied (dormant) | browser |

### Not on the list, found on the way (same cause as P90-4's OneConfig fix: Webcraft's `renderFrame` only wraps `web263RenderFrame`)

| mixin | b90-4 | done | file | checked |
|---|---|---|---|---|
| PolyCompose Mixin_HostFrame | applied, but its `present()` points exist only in Webcraft's catch handlers, so it fired only on a failed frame | -> `web263RenderFrame` (normal-path `present()`) | `11-sa-rf\LO1-rf-PolyCompose-Mixin_HostFrame.json` | browser (port line logged; lobby + OneConfig fine) |
| PolyCompose render/Mixin_FramePresentHooks | same | same (`blitFromTexture`) | `11-sa-rf\LO1-rf-PolyCompose-Mixin_FramePresentHooks.json` | browser |
| WalksyLib toast/PresentMixin | same | same | `11-sa-rf\LO1-rf-WalksyLib-PresentMixin.json` | browser |
| Polydium gpuprofile.MixinGpuProfileFrame | HEAD of `renderFrame` runs every frame | nothing needed | - | code |

Other Polydium classes still naming removed 26.2 classes, not on the list and unused by the ported ones: MixinVulkanBindGroupLayoutSlots, VulkanTextureBindingAccessor (`L\sa-vk1\REPORT.md`).


## Browser runs (140 jars + `handover\P1-preview\webcraft-awt-standins.jar`, clean profile, harness `L\tools\p4go.py`)

Steps for all: lobby probe, records, Agree (499,418), Skip setup (142,547), Skip tour (574,646), Right Shift, Escape, (lo5b on) 30 s, F5, lobby,
Got it (590,547), Right Shift. Exact argv: `L\logs\<tag>.cmd.json`. Left-out lists: `L\logs\<tag>.leftout.txt` next to b90-4's
`handover\CHK-b90-4\logs\chk1.leftout.txt`.

| run | build | result | left out (all / non-C2ME) | pruned mixins |
|---|---|---|---|---|
| chk1 (CHK) | b90-4 | pass | 30 / 14 | 22 |
| lo5a | `L\p5\b90-5a.html` (+ C6 final, A7 GpuDeviceAccessor) | lobby 278 s, OneConfig | 27 / 11 | 19 |
| lo5b | `L\p5\b90-5b.html` (+ sa-sp, sa-rf, Ixeris filter) | lobby 283 s, OneConfig before/after F5 | 25 / 9 | 18 |
| lo5c | `L\p5\b90-5c.html` (+ sa-vk1/2, sa-nb) | lobby 293 s, OneConfig before/after F5 | 20 / 4 | 12 |
| lo5 | `L\p5\webcraft-v31-preview-b90-5.html` (+ sa-vk3) | lobby 283 s, OneConfig before/after F5, 0 failed frames | 19 / 3 | 11 |
| **lo6** | **Desktop b90-5** (+ R010) | **lobby 301 s, OneConfig at 337 s and after F5 at 644 s, 0 failed frames, no restart/crash; same lists as lo5; no Ixeris/RSLS/ImmediatelyFast line left out, pruned or filtered; R010 port lines logged (Ixeris core SDL x7, IxerisMixinPlugin, RenderSystemMixin, WindowMixin, RuntimeBackend, RSLS x3, ImmediatelyFast)** | 19 / 3 | 11 |

Records (`probe-records2.js`) b90-4: nbtac, modernfix, polycompose, polydium, polyplus partial; lo5b-lo6: nbtac (Realms), polydium partial only.
Same 20 classes log "Mixins into X fit Mojang's bodies, not the port's" in chk1 and lo5c (no new ones from LO1's ports).


## Recipes from other tasks

- In-world task C8 (C2ME preparer + client background pump, beta.90 variants in `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\recipes-c8-b90`):
  not folded: C8 had not reported its 140-jar pass when b90-5 was built (6:20 AM). Its beta.90 recipes when it does:
  `100-c8-client-bg-pump.json`, `101-c8-c2me-fullupdate-dispatch.b90.json`, `102-c8-s5-160-class-map.b90.json` (apply after 160) + its b90 ports
  (`scratch-c8\b90-ports`). Fold: copy the recipes into `L\recipes6` / `L\recipes6L`, ports into a new `L\ports\01-c8`, rebuild with build5.py.
  Note for C8 about its `.for is not iterable` frame error: `L\TO-C8.md` (LO1's NBTac port is not on that path and is not in b90-4).
- R010 (recipe 010's other v29 switch-offs: rest of Ixeris incl. ixeris.core, RSLS sound executors, ImmediatelyFast font atlas;
  `handover\R010-v29-switchoffs\`): **folded** (passed 6:05 AM): `R010\recipe\01__010-v29-hooks-C.R010.json` replaces recipe 010 (it contains LO1's MinecraftMixin edit and drops
  no mixin at all), `R010\recipe\10__060-A2-native-nbt-alloc-mixins.R010-anchor.json` replaces 060 (applied exact x1),
  `R010\recipe\R010-201-mixinphase-mathutil-pot.json` added as `55__R010-201-...` (exact x1); its 14 ports in `L\ports\00-r010` (first).

- `L\recipes6` = `L\recipes5` + R010's 010 (replaces), R010's 060 anchor (replaces `10__060-A2-native-nbt-alloc-mixins.json`), `55__R010-201-mixinphase-mathutil-pot.json`; `L\recipes6L` the same on `recipes5L`.

Not checked / risks: no run entered a world (IntegratedServer, CreateWorldScreen, NBTac suggestions, PolyCompose frame hooks in world untested); b90-5-lithium not run; Vulkan ports apply but never execute (no Vulkan device in a browser); ModernFix port depends on Webcraft's lambda names (`lambda$applyNewPackConfig$0$port`, `lambda$loadWorldContext$0`).
