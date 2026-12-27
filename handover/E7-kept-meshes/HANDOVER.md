# E7: PolyCompose kept-mesh mixins (world-loading task E, item it_132f2fba)

Started 02:12 Dec 26, budget 150 min (due ~04:45). Status at writing: see "Status" at the end.
Paths: ET = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, WORK = `\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`,
OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, HO = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`.

## 1. Why Mixin "silently" dropped Mixin_GuiRendererKeptMeshes, LegacyTarget and Stacking (found, E7-k6)

- Probe `ET\probe-kept4.js` reads Mixin's own config objects through `net/minecraft/client/web/mixin/WebMixin.CONFIGS`
  (not `Mixins.getConfigs()`, which only holds configs not yet processed and returned 1).
- In E-c14 (070 + 034, no 071) `mixins.polycompose.json` had: `pendingMixins` = all 18 plugin mixins, but only the first 6
  (Mixin_HostReload, Mixin_HostTick, host.Mixin_HostKeyboard, host.Mixin_HostMouse, render.Mixin_FramePresentHooks,
  blaze3d.GpuDeviceAccessor) had targets. From `blaze3d.GlDeviceAccessor` on, every mixin had **no targets** and was never
  in `getMixinsFor(GuiRenderer)` / `getMixinsFor(GuiRenderState)`. The config's 5 `client` mixins were not prepared either.
- Cause: the config is `"required": true`. Mixin prepares a config's mixins in order and, for a required config, the first
  prepare failure ends the config's prepare. That failure is
  `InvalidMixinException: @Mixin target com.mojang.blaze3d.opengl.GlDevice was not found mixins.polycompose.json:blaze3d.GlDeviceAccessor`.
  Webcraft's error handler (`WebMixin.Errors.onPrepareError` -> WARN) logs only GlDeviceAccessor as left out, so the other
  12 + 5 mixins vanish without a line of their own. That is the "silent" drop. No injector of KeptMeshes ever ran, so there
  was no InjectionError to read; defaultRequire 1 was not the cause.
- 26.3 moved the OpenGL backend: `com/mojang/blaze3d/opengl/*` -> `com/mojang/renderpearl/backend/opengl/*` (GlDevice,
  DirectStateAccess, FrameBufferCache, FrameBufferAttachment, GlTexture, GlStateManager all exist there; javap on
  `webcraft-A\engine-all`).
- Confirmation E7-k7 (E-c15 = E-c14 with webcraft-C's global `gpu-relocations-C.json`, diagnosis only, not a pass build per
  the 02:38 ruling): KeptMeshes applied, probe-kept frame/pass 43 -> 182.

## 2. The port (real, PolyCompose's own classes only)

- `ET\mkport-gldevice.py` writes `ET\ports-extra\E7-GlDeviceAccessor.json` and `ET\ports-extra\E7-RenderTargetFbo.json`
  (source-port format `{original, ported, length, name}`; original = the class as shipped in polycompose-26.2-fabric-3.0.10.jar,
  checked equal to `webcraft-A2\x\pc`).
- It renames exactly the five class names GlDevice, DirectStateAccess, FrameBufferCache, FrameBufferAttachment, GlTexture
  from `com/mojang/blaze3d/opengl/` (and the dotted form used by `@Mixin(targets=...)`) to `com/mojang/renderpearl/backend/opengl/`
  in the constant pools of these two classes. Nothing else moves; no other mod's references change; D's global relocation
  file is used unchanged.
  - GlDeviceAccessor: `@Mixin(targets="com.mojang.renderpearl.backend.opengl.GlDevice")`, invokers `directStateAccess()`
    and `frameBufferCache()` now return the 26.3 types. Both methods exist in 26.3 GlDevice with those names.
  - RenderTargetFbo (the one caller): `FrameBufferCache.getFbo(DirectStateAccess, List, FrameBufferAttachment)I` and
    `GlTexture.glId()I` exist unchanged in 26.3.
  - GpuBackend (A2's port) still classifies the RenderPearl device as non-GL (`isGl` = instanceof GlDeviceAccessor on the
    GpuDevice, which is not a GlDevice), so the raw-GL path stays off as before.
- No defaultRequire change, no injector removed, nothing pruned or switched off.

## 3. Runs

| Run | Build | Result |
|---|---|---|
| E7-k5/k6 | E-c14 (`OUT\E-c14.html`) | k6: cause above (`ET\E7-k6-console.log`, `[E7-kept4]`). left out 64. probe-kept frame 0. |
| E7-k7 | E-c15 = E-c14 + gpu-relocations-C.json (diagnosis) | KeptMeshes applied, frame 182, left out 58. Not a pass build. |
| E7-k8 | E-c16 = E-c14 + my 2 port entries, D's relocations (`ET\stepc32.ps1`) | probe-kept3: Mixin's GuiRenderer output has beginFrame/drawKept/noteKept. probe-kept frame 46 -> 109 (pass 48 -> 111). left out **58** (E-c14: 64; GlDeviceAccessor no longer left out). No new NPE kinds except network/lobby-cat timing lines also seen in other runs. Card not drawn, but E-c14's base never drew it either. |
| E7-k9 | E-c17 (`ET\mkc17.py`): the Polydium task's c6a set from `HO\C6-polydium-scoped\ready-scoped-relocations.txt` with A2's 071 replaced by my 070, plus my 2 port entries first, D's relocations | KeptMeshes, LegacyTarget, Stacking applied (probe-kept3 true). probe-kept frame 57 -> 198. left out **121** (c6a: 122). NPE lines 71 (c6a: 71). **Card blank** (`OUT\E7-k9-lobby2.png`, `-lobby3.png`); c6a draws it (`OUT\C2-c6a-all-s2-t3.png`). |
| E7-k10 | E-c17 + `ET\probe-engmix.js` | Engine: GuiRenderer `executeDraw`, `draw`, `addElementToMesh`, ... installed `whole`; `unhooked` none, `dormant` none. So the cancellable executeDraw HEAD (drawKept) is installed. |
| E7-k11 | E-c17 + `ET\probe-nobuf.js` | New in E-c17 vs c6a: `WebGL: INVALID_OPERATION: bufferSubData: no buffer` (252 console lines from 68 s, when KeptMeshes' port is first applied). The watch counts ~28 such writes per second (426 of 5947 bufferSubData calls); the JS stack is inside the wasm GPU backend, no Java frame names. |

## 4. Card blank once the kept-mesh mixins apply (open)

What changes when Mixin applies the 12 plugin mixins (all seen in E-c17 vs c6a; c6a has them held back by 071 + the
GlDeviceAccessor prepare stop):
- `render()` HEAD/TAIL now run every frame (probe-kept frame advances). TAIL calls `KeptMeshes.endFrame`,
  `BitmapTextures.endFrame`, `LiquidGlass.endFrame` -> `BlazeBackdrop.endFrame` (A's ported BlazeBackdrop) ->
  `UniformSlots.rewind()`. Without these calls (c6a) PolyCompose's uniform slots are never rewound, so each use creates a
  new uniform buffer with its data (`EffectUniformsKt.uniformBuffer` -> `GpuDevice.createBuffer(label, 136, ByteBuffer)`).
  With them, slots are reused and rewritten through `CommandEncoder.writeToBuffer` (`UniformSlots.write`), and
  `KeptMeshes$Arena.upload` also writes through `writeToBuffer`. Usage bits match 26.3 (136 = COPY_DST|UNIFORM,
  40 = COPY_DST|VERTEX).
- The new console warnings are WebGL `bufferSubData: no buffer` (~28/s). A write to an existing buffer is the common
  factor, so the leads are, in order:
  1. Polydium's `client/perf/GlSubData` port (Polydium task, C2 table: "`dsa.bufferSubData` -> same call, or 26.3
     `DirectStateAccess$Emulated` sequence when Webcraft does not expose `GlBuffer$Direct.dsa`"). If its emulated
     sequence binds the wrong target for a buffer written after creation, PolyCompose's rewritten uniform/arena
     buffers get "no buffer" and the card's backdrop/text uniforms stay wrong. Not checked; Polydium's file, not mine.
  2. Webcraft's own GL buffer path for buffers created with initial data and later rewritten.
  3. Something in LegacyTarget / Stacking (GuiTargetRedirect.target stays null in these runs, so LegacyTarget passes through).
- **E7-k12 (03:53-03:58, `ET\stepc35.ps1`):** every failing write is `UNIFORM_BUFFER`, offset 0, 48 or 64 bytes (12 or 16
  floats), in pairs, from two source buffers (354 failing of 4953 bufferSubData calls in 15 s). Those are PolyCompose's
  backdrop/effect uniform slots being rewritten (`UniformSlots.write`), not the kept-mesh vertex arena. Polydium's
  `GlSubData.write` port (`webcraft-C\src\org\polyfrost\polydium\client\perf\GlSubData.java`) takes such writes when the
  buffer is `GlBuffer.Direct` and not persistently mapped. Webcraft does not hand it the buffer's DSA, so it binds
  `gl.handle()` to `GlUtil.selectBufferBindTarget(usage)` (UNIFORM for usage 136) through `GlStateManager._glBindBuffer` and
  calls `_glBufferSubData`. "no buffer" means that bind left no WebGL buffer on UNIFORM_BUFFER. So lead 1 is the likely
  source. In c6a the same port is there, but PolyCompose never rewrites a uniform slot (no `render()` TAIL, no `rewind`).
- E7-k13 (04:15-04:22, `ET\stepc36.ps1`, `ET\probe-slots.js`): `BlazeBackdrop.slots` exists but holds **no** buffers
  (`next 0`), so the failing 48/64-byte UNIFORM writes come from another PolyCompose uniform writer, not BlazeBackdrop's
  slots (other `UniformSlots`/`EffectUniforms` users: UiBlur, LiquidGlass, effect shaders). Same no-buffer rate as k12
  (416 of 5812 writes). Not narrowed further.
- Checked against 26.3 itself: Mojang's `DirectStateAccess$Emulated.bufferSubData` does exactly what Polydium's port does
  (bind handle to `selectBufferBindTarget(usage)`, `_glBufferSubData`, unbind). So the port follows 26.3, and the
  "no buffer" is more likely below it, in how Webcraft's GL layer serves `_glBindBuffer(GL_UNIFORM_BUFFER, handle)` for a
  buffer created with data, or a write to a handle that is already deleted. That moves lead 2 ahead of lead 1.

## 5. Pass marks (conductor 02:12) and where they stand

| Mark | E-c17 (c6a set + 070, no 071, + port) |
|---|---|
| probe-kept frame/pass advance at 140 jars | **yes**: 57 -> 198 (k9), 106 -> 260 (k11) |
| card draws its content | **no**: blank (k9, k10, k11 shots) |
| no new NPEs | NPE lines 71 = c6a's 71; no new NPE kind tied to PolyCompose |
| left out <= E-c14 (64) | E-c16 (E-c14 base): 58. E-c17: 121, c6a (its base, which draws the card): 122 |

`ready-kept-meshes.txt` is **not** written: the card does not draw. The OneClient task keeps 071.

## 6. Files

- `ET\probe-kept4.js` (Mixin config state), `ET\probe-nobuf.js` (WebGL no-buffer watch), `ET\cmplogs.py`, `ET\newlines.py` (log diffs)
- `ET\mkport-gldevice.py` -> `ET\ports-extra\E7-GlDeviceAccessor.json`, `ET\ports-extra\E7-RenderTargetFbo.json`
- `ET\mkc17.py` (E-c17 build from the C6 ready set; copies other tasks' files into `ET\stage-c17`, reads only), `ET\stepc30-35.ps1`
- Builds: `OUT\E-c15.html` (diagnosis only), `OUT\E-c16.html`, `OUT\E-c17.html`; logs `ET\E7-k5..k12-console.log`, outputs `ET\E7-k*.out`; shots `OUT\E7-k*-lobby*.png`

## 7. Step (2), 60 s in the joined server

Not started: it waits on the kept-mesh pass (conductor 03:30). M1 reports joins work with Relays ws://127.0.0.1:8765/socket/
and address localhost:25599 (`HO\M1-multiplayer\HANDOVER.md`).

## Status
Cause of the silent drop found and ported for real (GlDeviceAccessor). Kept-mesh mixins now apply and their counter
advances on a 140-jar build with 070 and no 071. The card is blank on that build, so the pass is not met. Next: find which PolyCompose
uniform writer issues the 48/64-byte UNIFORM rewrites, then whether its GL handle is live when written (lead 2) or the bind is
lost in Webcraft's GL layer. Skipped / not checked: E-c17 has no 034 (E6's early injectors); no run on beta.84.
