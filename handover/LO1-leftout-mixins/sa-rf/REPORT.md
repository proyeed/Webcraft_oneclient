# LO1 sa-rf: mixins that name Minecraft.renderFrame / Minecraft.run (Webcraft beta.90)

Written 2026-12-27 about 4:20 AM PST. `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-rf`.
Static work only (javap, FitCheck, own matcher). No HTML built, no browser run.

## What Webcraft's Minecraft looks like (eng90 `port\net\minecraft\client\Minecraft.class`, javap in `S\scan\eng90-port-Minecraft.txt`)

- `renderFrame(Z)V` = `invokevirtual web263RenderFrame(Z)V` inside a try/catch. Only the **catch handlers** call
  `GpuSurface.blitFromTexture` (1x) and `GpuSurface.present()` (2x): Webcraft's own "present what we have" error path.
  It has no `CommandEncoder.submit`, no `ldc "present"`, no `windowSurfaceNeedsReconfiguring`, no `GpuSurface.configure`.
- `web263RenderFrame(Z)V` = the real 26.3 frame body: `getfield windowSurfaceNeedsReconfiguring` (off 42), `GpuSurface.configure` (143),
  `blitFromTexture` (630), `CommandEncoder.submit` (710), `ldc "present"` (716), `GpuSurface.present()` (740), all on the normal path.
- `run()V` loops `runFrame()V`; `runFrame()V` holds the 26.3 loop body: `RenderSystem.pollEvents(Lcom/mojang/blaze3d/platform/SDLEventHandler;)V` (off 62),
  then `runTick(Z)V`. `RenderSystem.pollEvents()V` (the 26.2 GLFW one) does not exist in 26.3 (`RenderSystem` has only `pollEvents(SDLEventHandler)`);
  Mojang's 26.3 `run()` calls `pollEvents(SDLEventHandler)` too.
- `runTick(Z)V` calls `renderFrame(Z)V` every frame (off 604), so `renderFrame` HEAD still runs once per frame, just before `web263RenderFrame`.
- Why Webcraft's prune pass let these through: its 26.3 check (`function Ve` in the translator) merges the method refs of Webcraft's class
  **and** Mojang's official class, and Mojang's `renderFrame` has all these calls. Mixin itself applies to Webcraft's class.

Per-injector match counts with location (normal path vs catch handler): `S\scan\rfcount-orig.txt` (jar bytes) and `S\scan\rfcount-ported.txt`
(ports), made by `S\tools\RfCount.java` (uses FitCheck's own matcher). FitCheck (`webcraft-C\tools\FitCheck.java`, eng90, 26.3 jar,
`D-beta70\gpu-relocations.json`): `S\scan\fitcheck.txt`.

## Table

| # | mixin | verdict | port file | 26.2 -> 26.3 change | evidence | risks |
|---|---|---|---|---|---|---|
| 1 | Ixeris `me/decce/ixeris/mixins/MinecraftMixin` (5 injectors) | **ported**, but **not applied in b90-4 at all** until the parent changes recipe 010 (see note A) | `S\ports\LO1-rf-Ixeris-MinecraftMixin.json` (3114 -> 3170 bytes) | Utf8 `renderFrame` -> `web263RenderFrame` (pollEvents@submit, updateTextInputArea@"present", reconfigureSurfaceWhenNeeded@FIELD getfield, postSurfaceConfiguration@configure AFTER); `run` -> `runFrame` and target `RenderSystem;pollEvents()V` -> `RenderSystem;pollEvents(Lcom/mojang/blaze3d/platform/SDLEventHandler;)V` (replayQueue) | jar bytes vs port: all 5 = 0 matches (FitCheck NEITHER). Ported: each = 1 match, normal path (submit insn#359, "present" #361, getfield #21, configure #66; runFrame pollEvents #35); FitCheck `OK`. Handler params `(Z,CI)` fit `web263RenderFrame(Z)V`; `(CI)` fits `runFrame()V`. Log: `37.4 Pruned 1 incompatible 26.3 injector(s) from compat mixin me/decce/ixeris/mixins/MinecraftMixin: ixeris$replayQueue` | config has `defaultRequire: 1`, so without this port enabling the mixin would fail it. Handlers call Ixeris' threading (`MainThreadDispatcher.requestPollEvents` sets a flag + notify; `RenderThreadDispatcher.replayQueue` drains its queue; `SdlEventHandler.updateTextInputArea` calls `SDLKeyboard.nSDL_SetTextInputArea` when IME text input moved). Webcraft's browser SDL layer must answer `nSDL_SetTextInputArea`; not checked. Needs a browser run |
| 1b | Ixeris `me/decce/ixeris/mixins/macos/MinecraftMixin` | **not loaded, by the mod's own rule**; no port | none | - | Ixeris' `MixinHelper.shouldApply` applies `macos` mixins only when `PlatformHelper.isMacOs()`; D's port "Ixeris: browser platform classification" makes `isMacOs()` return false in the browser. Also filtered by recipe 010 (note A). Its `afterRender` target `Window.updateDisplay(TracyFrameCapture)V` is gone in 26.3 (0 matches in port and Mojang; X2 found it fails on vanilla 26.2 too); `beforeRender` (runTick CONSTANT "Render") does match (insn#280) | none: macOS-only by design |
| 2 | PolyCompose `org/polyfrost/compose/minecraft/mixin/Mixin_HostFrame` (optional config) | **ported** | `S\ports\LO1-rf-PolyCompose-Mixin_HostFrame.json` (1429 -> 1435) | Utf8 `renderFrame` -> `web263RenderFrame`; target `GpuSurface.present()V` and handlers (`HostEvents.postFrameStart/End`) unchanged | jar bytes: 2 matches each, **both in renderFrame's catch handlers** (insn#18, #54), so it applies (no left-out line in `CHK-b90-4\logs\chk1.console.log`) but fires only when a frame throws. Ported: 1 match each, `web263RenderFrame` insn#369 normal path; FitCheck `OK` | `postFrameStart` calls `org/polyfrost/compose/state/TickStates.onFrame()` and fires frame-start listeners; `postFrameEnd` increments `HostEvents.frame` and runs due `afterFrames` tasks (javap `S\scan\HostEvents.class`). So `HostEvents` drives PolyCompose's frame counter and `afterFrames` tasks (GpuWarmup steps, `McScreens.display`). These start running every frame again on beta.90; E4 saw warm-up step errors on beta.70 (`polycompose_gui_blend_2` pipeline, `PostChainAccessor` cast), which may come back. Needs a browser run |
| 3 | PolyCompose `org/polyfrost/compose/minecraft/mixin/render/Mixin_FramePresentHooks` | **ported** | `S\ports\LO1-rf-PolyCompose-Mixin_FramePresentHooks.json` (1207 -> 1213) | Utf8 `renderFrame` -> `web263RenderFrame`; `@At INVOKE GpuSurface.blitFromTexture(CommandEncoder,GpuTextureView)V` and handler (`FramePresentHooks.run`) unchanged | jar bytes: 1 match, catch handler (insn#51). Ported: 1 match, `web263RenderFrame` insn#322 normal path; FitCheck `OK` | `FramePresentHooks` callbacks and `later(n, ...)` tasks start running each frame; same note as #2 |
| 4 | Polydium `org/polyfrost/polydium/mixin/client/perf/gpuprofile/MixinGpuProfileFrame` | **already runs, no port needed** | none | - | `@Inject(method="renderFrame", at=HEAD)` -> `GpuProfiler.frame()`. HEAD of Webcraft's `renderFrame` matches (1) and runs on every frame because `runTick` calls `renderFrame` (off 604) and `renderFrame` immediately calls `web263RenderFrame`. No left-out line for it in chk1 (Polydium's `defaultRequire: 1` would log one). Not in `C6-polydium-scoped\ports\C6-polydium-relocated.json` (94 entries, none for this class); it names only `Minecraft`, so no relocation applies | none |
| 5 | WalksyLib `main/walksy/lib/core/mixin/core/render/toast/PresentMixin` | **ported** | `S\ports\LO1-rf-WalksyLib-PresentMixin.json` (2077 -> 2083) | Utf8 `renderFrame` -> `web263RenderFrame`; `@WrapOperation` on `GpuSurface.blitFromTexture` and handler (`WLRenderSystem.takeDeferredTop` / `renderGlassTop`, then `original.call`) unchanged | jar bytes: 1 match, catch handler (insn#51). Ported: 1 match, `web263RenderFrame` insn#322 normal path; FitCheck `OK`. Handler takes only the call's own args + `Operation`, no target-method args | WalksyLib's deferred top glass layer (toasts) now composites every frame; if anything else drew it to make up for the gap, it could draw twice. Needs a browser run |

### Note A: Ixeris MinecraftMixin is filtered out before Mixin sees it

Recipe `P90-3-zipentry\p3\recipes\01__010-v29-hooks-C.json`, edit `tr-mixin-config-filter` (D's v29 hooks), rewrites Webcraft's mixin-config
loader so that `ixeris.mixins.json` keeps only `MouseHandlerMixin` (`if(s==="ixeris.mixins.json"&&i==="me/decce/ixeris/mixins"&&n!=="MouseHandlerMixin"){l=!0;continue}`)
and `ixeris.core.mixins.json` loses its plugin and lists. Stock beta.90 (`B90-beta90\build\b90-translator.js`) has no such filter; the built
translator `B90-beta90\p1\x-out\jvm\js_translator.js` has it once. So in b90-4 none of `MinecraftMixin`, `WindowMixin`, `RenderSystemMixin`,
`MainMixin`, `TitleScreenMixin`, `enhanced_fps_limiter.RenderSystemMixin`, `macos.*`, `workarounds.WindowAccessor` reach Mixin. That fits the log: with
`defaultRequire: 1`, the 4 renderFrame injectors (0 matches in Webcraft's renderFrame) would give a "left out" line, and chk1 has none. The
`Pruned ... ixeris$replayQueue` line comes from Webcraft's class-byte pass, not from Mixin applying the class.

For the port to take effect, the parent has to let `MinecraftMixin` through that filter (for example `n!=="MouseHandlerMixin"&&n!=="MinecraftMixin"`).
That is a recipe change outside this folder, and it touches D's v29 switch-off of Ixeris' render-thread hooks, so it is the parent's decision.
The rest of `ixeris.mixins.json` (WindowMixin GLFW callbacks, macOS natives, RenderSystemMixin) was not checked here.

## Files

- Ports: `S\ports\LO1-rf-Ixeris-MinecraftMixin.json`, `S\ports\LO1-rf-PolyCompose-Mixin_HostFrame.json`,
  `S\ports\LO1-rf-PolyCompose-Mixin_FramePresentHooks.json`, `S\ports\LO1-rf-WalksyLib-PresentMixin.json`
  (each `{name, original, ported, length}`; `original` = exact jar entry bytes).
- Generator: `python S\tools\mk-rf-ports.py S\ports` (constant-pool Utf8 rewrite, asserts each string is hit exactly once; each renamed
  Utf8 is referenced only by the mixin annotations, checked with javap -v). Ported class files: `S\src\ported\...`; jar originals: `S\src\orig\...`.
- Checks: `S\tools\RfCount.java` (compiled to `S\tools\cls`, classpath ASM 9.10.1 + `webcraft-C\tools\fc`), outputs `S\scan\rfcount-*.txt`,
  `S\scan\fitcheck.txt`; javap dumps `S\scan\*.txt`.

## Not done / risks

- No browser run: none of the 4 ports has been seen in a Console. Expected Console line per port: `[mods] Applied source compatibility port: <name>`.
- Ixeris port does nothing until recipe 010's filter lets `MinecraftMixin` through (note A).
- Webcraft's SDL emulation answering `SDLKeyboard.nSDL_SetTextInputArea` (Ixeris updateTextInputArea) was not checked.
- PolyCompose `HostEvents`/`FramePresentHooks` and WalksyLib top-glass work will start running every frame on beta.90; any other port that
  worked around their silence could now double up. Suggested probe for the parent: `HostEvents.getFrame()` should rise each frame with the
  port and stay flat without it.
