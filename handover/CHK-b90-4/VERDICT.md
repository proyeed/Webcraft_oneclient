verdict: pass

# CHK-b90-4: independent check of webcraft-v31-preview-b90-4.html (item it_5401df85)

Checked 2026-12-27 by kirocrew-worker (not the author). One run, tag `chk1`, from a clean profile. `C` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CHK-b90-4`.

- Build: `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-4.html`, 134,666,144 bytes, sha256 `63A1060F28D57C8FE8CCE0A47687FE48D9AF077D6C5AE378C613A6B2C594DFC0` (matches the author's HANDOVER). Not edited.
- Jars: all 140 in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `handover\P1-preview\webcraft-awt-standins.jar` (Console: `2.3 seeded 141 jars`).
- Harness: the author's `P90-4-b90-start\tools` copied unchanged into `C\tools`, so logs, shots and the profile (`C\prof-chk1`, deleted before and after) are mine and the author's folder was not written. I added only `C\tools\chk-summary.py` and `C\tools\chk-leftout.py`, which read the log after the run.
- Slot: `lock held: slot 1, free 18.01 GB, commit free 110.13 GB`; released at the end. The run took about 15 min (watcher `exit rc=0 after 859 s`), under the 40 min cap. Only the harness's own Chrome (its own `--user-data-dir`) was started and closed.
- Logs: `C\logs\chk1.console.log` (25,906 lines; every CDP console/Log/page-error/navigation line), `C\logs\chk1.stdout`, `C\logs\chk1.outer.log`, `C\logs\chk1.cmd.json`, `C\logs\chk1.mem.tsv`, grouped errors `C\logs\chk1.errors.txt`, left-out list `C\logs\chk1.leftout.txt`.

## Command (PowerShell)

```
$T="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CHK-b90-4\tools"; $env:E_LOCK_FIRST=""; $env:EXTRA_JARS="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar"; $env:P4_MAX="2400"
python "$T\p4go.py" chk1 "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-4.html" --all "until:$T\probe-ready.js:600" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" sleep:5 click:499,418 sleep:8 click:142,547 sleep:8 click:574,646 sleep:5 shot:lobby "probe:$T\probe-screen.js" key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc key:Escape sleep:5 "probe:$T\probe-screen.js" shot:esc sleep:30 reload "until:$T\probe-ready.js:600" startup:reload "probe:$T\probe-consent.js" "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" sleep:5 shot:l2a click:590,547 sleep:5 click:590,547 sleep:5 shot:l2c "probe:$T\probe-screen.js" key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc2 key:Escape sleep:5 "probe:$T\probe-screen.js" shot:esc2
```

This is the author's step list plus extra screen probes before each Right Shift, and Escape after the second one. Clicks are on the 1000x680 window: Agree (499,418), Skip setup (142,547), Skip tour (574,646), and Got it after F5 (590,547).

## Check 1: OneClient lobby, no "failed to load - restarting", no restart, no held-back mod: PASS

```
  298.9 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
  298.9 STARTUP first first-screens(s)={"GenericMessageScreen": 80.4, "Screen": 191.2} peak_tree_MB=6537 peak_renderer_MB=5867
  300.2 PROBE "nbtac:partial iris:error modernfix:partial polycompose:partial polydium:partial polyplus:partial sodium-extra:error sodium:error sspb:error"
```

- Navigations in the whole Console log: only the first open and my own F5:
  `2.3 navigated .../webcraft-v31-preview-b90-4.html`, `4.4 load ...`, `375.7 navigated ...`, `377.1 load ...` (F5 sent at 377.1 `reloaded`).
- I searched for `failed to load|restarting without|held back|construction failed|Repeated startup|RENDERER CRASH`. None of the restart, held-back, construction or crash strings matched. The only `Failed to load` matches are mod warnings, and none of them skips a mod: the cloudflare beacon (network blocked), SmartSearch's native onnx library (`Unsupported arch:wasm`), LambdaBetterGrass layer types (6), a PolyCompose skin, and PolyPlus news, account and friends (network blocked by the harness).
- Records: 142 records. Every one not listed above is `active`. The 4 `error` records are Sodium, Sodium Extra, Iris and SSPB, which Webcraft refuses (allowed). The same 9 non-active records appear after F5 (`608.8 PROBE`, identical string).
- Lobby screenshot: `C\shots\chk1-lobby.png`.

## Check 2: after Agree and Skip setup, Right Shift opens OneConfig, Escape closes it: PASS

```
  306.7 clicked 499.0 418.0
  315.4 clicked 142.0 547.0
  324.1 clicked 574.0 646.0
  329.5 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "level": false, "connection": false, "lt": null}
  329.5 key ShiftRight
  333.5 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  339.5 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  339.8 SHOT ...\CHK-b90-4\shots\chk1-oc.png
  339.8 key Escape
  344.8 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
```

- Screenshot `C\shots\chk1-oc.png` shows OneConfig's own UI: a "Mods" page with the sidebar (Mods & Options: Mods, Profiles, Keybinds, Screenshots; OneClient: General, Cosmetics, Lobby, Main menu, Party, Pause screen; Edit HUD) and mod cards (Screens (OneClient), Screenshots, Chat Visuals, Overlays, Shake Tweaks, ...).
- After Escape: `C\shots\chk1-esc.png`. The probe shows the screen back on PolyPlusLobbyScreen.
- The port line is in the Console on the client and on the worker: `10.6 info [mods] Applied source compatibility port: OneConfig: Mixin_FramebufferRenderEvent posts FramebufferRenderEvent Start/End around GpuSurface.present in Webcraft's frame body Minecraft.web263RenderFrame ...` (again at 382.7 after F5).

## Check 3: after F5 the Agree card does not come back, and Right Shift opens OneConfig again: PASS

```
  377.1 reloaded
  606.2 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
  606.2 STARTUP reload first-screens(s)={"GenericMessageScreen": 68.1, "Screen": 142.1} peak_tree_MB=6664 peak_renderer_MB=6053
  608.2 PROBE {"allows": 1, "needsPrompt": 0, "state": "ACCEPTED", "file:/polyplus/privacy.json": "{\n    \"state\": \"accepted\",\n    \"terms_version\": 0,\n    \"privacy_version\": 0,\n    \"recorded_at\": 1798370024901\n}"}
  609.5 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  616.0 clicked 590.0 547.0
  621.7 clicked 590.0 547.0
  627.3 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  627.3 key ShiftRight
  631.4 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  637.4 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  637.7 SHOT ...\CHK-b90-4\shots\chk1-oc2.png
  637.7 key Escape
  642.7 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
```

- `C\shots\chk1-l2a.png` (first screen after F5) shows the "Where to change this later / Better Grass" guide card with a "Got it" button. It is not the Agree card. Consent reads `ACCEPTED` and `needsPrompt: 0`.
- `C\shots\chk1-l2c.png`: the lobby after Got it. `C\shots\chk1-oc2.png`: the OneConfig Mods page again. `C\shots\chk1-esc2.png`: the lobby after Escape.

## Check 4: red Console errors and partial or left-out records

The harness tally: `RESULT last=Screen errors=541 pruned=94 leftout=220`. These numbers count lines across both starts and both the client and the worker. Grouped `error`/`log-error` lines: 90 distinct messages, 577 lines, full list in `C\logs\chk1.errors.txt`. The groups are:

- Stack-trace lines `at java.lang.Throwable$FakeClass.fakeMethod` (252) and `java.lang.NullPointerException` (25), which belong to the errors below.
- Network blocked by the harness: `Failed to authenticate with Mojang [SecurityException: net/minecraft/server/Services.sessionService is not for mods]` (28). PolyPlus WebSocket, cosmetics, cosmetic catalog, friends, friend requests and blocked players (`Cannot invoke java/io/Closeable.close()V on null`). OneConfig/Network downloads (`Offline sandbox: unreachable remote URL`). WalksyLib Modrinth update checks. CrashPatch crash-data JSON. The cloudflare beacon `net::ERR_FAILED`.
- `[ERROR] minecraft - Failed to save options` (27).
- `[mod:OneConfig/Config] error with config file watcher ... InterruptedException: WatchService interrupted` (22), then `Too many errors, shutting down file watcher!` (2).
- `[mod:mod] Unsupported logger settings for async appender` (4 on the client, 2 on the worker).
- `[JVM] org.objectweb.asm.tree.analysis.AnalyzerException: Error at instruction #: Cannot invoke org/spongepowered/asm/mixin/transformer/ClassInfo.isInterface()Z on null` (2, at 18.9 s).
- `java.lang.RuntimeException: .for is not iterable` (2, at 56.5 s).
- `Couldn't set icon` / `java.io.FileNotFoundException: icons/icon_#x#.png` (2).
- WalksyLib: `Could not read vanilla tags for offline editing (java.lang.ClassCastException); enchantment filtering will not work` (2).
- `No GUI provider registered for field 'io.github.sjouwer.gammautils.config.ModConfig$GammaSettings.oneconfig$toggle'`, and the same for `NightVisionSettings` (2 each).
- Pride shader: `Couldn't compile fragment shader for pipeline (pride:core/flag_shape_circle): ERROR: '=' : cannot convert from 'highp int' to 'highp float'`, followed by `Couldn't compile program` / `ShaderCompileException` / `Failed to lazily load required shader program: pride:flag_shape/circle`.
- `[mod:OneConfig/Search] Failed to index into org.polyfrost.smartsearch.search.SmartSearchProvider [NullPointerException]` (1, at 353.1 s).
- Every `left out` mixin line below is also printed at error level.

Mod records that are not active (identical before and after F5): `nbtac:partial iris:error modernfix:partial polycompose:partial polydium:partial polyplus:partial sodium-extra:error sodium:error sspb:error`.

Java mod translation errors (9 distinct): NBTac `RealmsMainScreenMixin` (no Realms, allowed); Iris, Sodium, Sodium Extra and SSPB (refused, allowed); ModernFix `CreateWorldScreenMixin`; PolyCompose `GpuDeviceAccessor`; Polydium `MixinScissorRenderAreaY` (target type mismatch); PolyPlus `MixinIntegratedServer`.

Left-out mixins (30 distinct, `[mod-loader] Mixin X does not fit Y and is left out`):

- C2ME (16), all worldgen, targeting NoiseChunk, NoiseRouter, NoiseBasedChunkGenerator, BlendingData, BlendedNoise, NormalNoise, PerlinNoise, SimplexNoise and BiomeManager:
  - base accessors IBlendingData, IChunkNoiseSampler, IDoublePerlinNoiseSampler, IInterpolatedNoiseSampler, INoiseChunkGenerator, IOctavePerlinNoiseSampler, ISimplexNoiseSampler;
  - opts-dfc MixinChunkNoiseSampler, MixinNoiseRouter, equality.MixinDoublePerlin, MixinInterpolated, MixinOctavePerlin, MixinSimplex;
  - opts-natives-math MixinBiomeAccess, MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler.
- PolyCompose `blaze3d.GpuDeviceAccessor` -> GpuDevice.
- Polydium (10): MixinCuboidItemSharedQuads, MixinEntityOutlineGate, MixinItemLayerSharedQuads, PipelineCacheAccessor (into GlDevice and into VulkanDevice), vulkan.MixinVulkanClosedTextureSkip, MixinVulkanDeferPipelineDestroy, MixinVulkanDepthBiasEnable, MixinVulkanDescriptorPushSkip, MixinVulkanDescriptorWrite.
- PolyPlus `MixinIntegratedServer` -> IntegratedServer (InvalidInjectionException).
- ModernFix `dedicated_reload_executor.CreateWorldScreenMixin` -> CreateWorldScreen (InjectionError).
- NBTac `fields.DecoratedPotRendererFields` -> DecoratedPotRenderer (InvalidAccessorException).

Pruned injectors (22 distinct mixins, `Pruned N incompatible ... injector(s) from compat mixin`):

- PolyPlus `MixinConnectScreen` (blockWhileConnecting, keepLobbyScene, trackConnectAttempt) and `lobby/MixinGameRenderer` (hideLobbyHand).
- ShakeTweaks `GameRendererMixin` (disableHandBobbing, disableHandDamageTilt).
- OverlayTweaks `GameRendererMixin` (keepHand).
- Ixeris `MinecraftMixin` (ixeris$replayQueue).
- Polydium (17): MixinBobbySkyFog, MixinLazyPipelines, MixinScissorRenderAreaY, cirrus/MixinCirrusSkyRenderer, gpuprofile/MixinGpuProfileFrontendPass, iris/MixinGlCommandEncoder (5), opengl/MixinGlBlendEnableIndexed, MixinGlDrawSetupDedup (6), MixinGlRenderPassDirty, sodium/MixinQuadParticleBatchWrite, vulkan/MixinTransientHeapPlacement, MixinVulkanBlitLayout, MixinVulkanCheckpointsOff, MixinVulkanDeferPipelineDestroy, MixinVulkanDescriptorPushSkip, MixinVulkanLegacyFeatures, MixinVulkanSampledAttachment.

Full lists: `C\logs\chk1.leftout.txt`.

## Limits of this check

- One run, on software rendering (`--use-angle=swiftshader`) with network blocked by the harness, so PolyPlus online features were not tested.
- I did not test the -lithium build or world creation.
- The left-out and pruned mixins in check 4 were recorded, not judged. They do not block the lobby or OneConfig, but under done_criteria (2) they are still open for their own items.
