# B93-17: tracing the squish and the 1-FPS feel (item it_eb141a4f)

Written 2026-12-27, about 3:45 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-17-squish2`. Static only. **No fix is proven, so nothing was built** (brief step 4). The b93-13 to b93-16 files were not touched. Sources:
- JJ's new b93-15-lithium log, `uploads\e1a2e3ac...-1798413400883.log` (118,642 lines);
- the b93-7 log `uploads\da07fe8c...log`;
- the 140 jars, Polydium/PolyPlus decompiles, our ports, and beta.93 engine classes `B8-b93\eng93\engine-classes`.

## 1. What the new log settles

- **Sizes:** buffer = CSS = Minecraft window framebuffer = 1332x911, aspect 1.462, GUI scale 3, dpr 1 (`[B93-12] view` lines 84570-92502). So the squish comes after the window size: projection, viewport or a matrix.
- **Renderer:** WebGPU (line 222: `graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)`; line 610: `device up ... WGSL pipelines in bundle: 133`). Our earlier 140-jar runs that drew the lobby were all WebGL2 (headless SwiftShader), and JJ's b93-7 tab was forced to WebGL2 after a WebGPU failure. **So JJ's squish and 1-FPS runs are the first full-pack runs on Webcraft's WebGPU path.** That is the main fact this round adds.
- **Start size:** the first `[LAG1]` line (line 1326, 48.5 s) shows `canvas 300x911 css 300x911`, so the page itself was 300 CSS px wide at start. The next lines show 1332x911. The window later followed (1332x911 above), so this does not explain the squish.
- **Frame rate, visible periods only:** the `[LAG1]` lines at 2741 and 92516 show 2-3 frames/s:
  - `long frames 12 worst 3065 ms (blocking 79 ms, top script no script)`;
  - the frame gap (about 1-2 s per frame) is **not script time**: blocking is only 79 ms, and the top script is "no script".
  - Many `[B93-12]` and `[LAG1]` lines in between are `(tab hidden)` (0 frames is normal there). They must not be read as the in-game rate.
  - The stack traces in that span end in `gpu.paceDone` -> `gpu.paceResume` (WebMain's WebGPU pacer). So frames wait for `queue.onSubmittedWorkDone`: **the GPU work of each frame takes about 1 s, or a frame waits for the GPU to go idle.**
- **The "60 FPS" counter:** PolyPlus's HUD counter disagrees with Minecraft's own `fps` (game 0-1 FPS in `[B93-12]`). I did not find which number the HUD reads.

## 2. Projection, aspect and viewport scan (all 140 jars plus nested jars, `B93-9-alttab\tools\findtgt.py`)

- **No mod mixin touches the projection matrix.** 0 classes reference `getProjectionMatrix` or `perspective`.
- **FOV only** (scales both axes equally, cannot squish): BehindYouV3 `Mixin_AdjustFov`, Noxesium `CameraZoomMixin`/`CameraExt`, PolyHitbox `FovAccessor`.
- **View bobbing** (a translate/rotate, not an aspect): OverflowAnimations `MixinGameRenderer_ModifyViewBobbing`, PolyPlus `MixinPauseRenderer`, ShakeTweaks `GameRendererMixin`.
- **GUI scale and window size readers** (GUI only, not the world): Gnetum `GuiRendererScissorMixin`, Better Screens `GuiMixin`, Noxesium `WindowExt`, Polydium `MixinHideReloadOverlay`, TCDCommons `MixinGui`, VanillaHUD `WindowScaleMixin`/`GuiMixinStatBars`.
- **Our ports touching projection** (`B\tools\portnames.py` over the 630 port names):
  - Polydium's level projection ring (`original projection ring initialization deferred to first level-buffer write`, `level projection buffer accessor avoids replacing GameRenderer constructor`);
  - `26.3 split projection and dynamic transforms bindings` for 7 pipelines (GuiContext, SkyStorage, URenderPipeline, PolytoneRenderTypes, SkyFarPlane, OverflowAnimationsPipelines, FramebufferBlitter).

**Ranked candidates (evidence for each, none proven):**

1. **Polydium's level projection ring on WebGPU** (`MixinLevelProjectionRing` + our port, javap of the ported class in `B\tmp`).
   - On the first level write, the port enables the ring and writes every level projection through `UniformRing.write` into a `MappableRingBuffer`, returning that slice.
   - Our Polydium port `GlSubData uploads ... MAP_WRITE buffers (uniform rings, level projection ring) through GpuBufferSlice.map(false, true)` routes these writes through a buffer **map**.
   - On WebGPU, mapping a buffer the GPU still uses waits for the GPU (mapAsync). Several such maps per frame would serialise CPU and GPU, which fits about 1 s per frame with "no script".
   - A slot written twice in one frame and read by draws recorded earlier would also draw them with the later matrix. WebGPU's `writeBuffer` runs before the frame's submit, unlike GL's ordered `glBufferSubData`. A later matrix of another shape (PolyPlus's lobby scene, hand or preview) would squish the world.
   - **Not proven:** UniformRing's slot rotation and Webcraft's WebGPU `map` were not traced.
2. **Webcraft's WebGPU path itself**, any pipeline whose projection or "dynamic transforms" binding is split by the `26.3 split projection and dynamic transforms bindings` ports (7 pipelines above). A binding that receives the wrong buffer would draw with a wrong matrix, but only those pipelines (sky, GUI, Polytone, OverflowAnimations, blitter), not "everything". This ranks below 1.
3. **Polydium `MixinProjectionUploadSkip`** skips `writeToBuffer` when the matrix bits did not change. The vanilla 26.3 `ProjectionMatrixBuffer` (javap) is a single buffer, so this skip is correct for it. Ruled out unless the buffer is shared.

## 3. The empty option values (lines 490-546 of the new log, 2827-2865 of the old one)

- **Where:** they appear while `net/minecraft/client/Options` is constructed: just after `[E-032] engine view of net/minecraft/client/Options runs 3 mixin field init(s)` and PolyCompose's key-mapping lines (old log 2823-2826). So it is `Options.load` in the constructor.
- **Not seen before:** 0 such lines in CHK-b90-5 chk5 and R010 r10. Those started from a clean profile with no options.txt, so `load` had nothing to read.
- **The file exists in JJ's profile:** S8-213 at page open reports it (`6 resource pack(s)`). The errors list only codec-backed options (booleans and numbers via `OptionInstance` codecs) and keep defaults, so FOV 70, no aspect effect.
- **Most likely cause, not proven:** the stored options.txt holds `key:` lines with empty values that an earlier save wrote, which C8's 102 fix made possible to save at all. The next step is to read JJ's options.txt (IndexedDB `/config/options.txt` or localStorage `mc:/options.txt`) or the save path. I did not trace the writer.
- **Not a squish cause:** none of these options feeds the projection aspect. FOV and GUI scale fall back to defaults, and GUI scale reads 3 in `[B93-12]`.

## 4. Recommendation

The squish and the 1-FPS feel both appear only on the WebGPU path, which no earlier test of ours ran.
- **First step:** one run in the same tab with WebGL2 (beta.93's own fallback, `minecraft-web.webgpuFailed` in sessionStorage, the way b93-7's tab ran), compared with WebGPU. If WebGL2 is not squished and runs at 60, candidate 1 (Polydium's MAP_WRITE uniform rings on WebGPU) is the place for the real port: map writes on WebGPU become `queue.writeBuffer` into per-use slices.
- **Without a run:** trace `UniformRing.write` and Webcraft's WebGPU `GpuBufferSlice.map` to confirm the GPU wait (about 1-2 hours of static work).
- **For the options:** trace `Options.save` on Webcraft to find who writes empty values.

## 5. Not done

- No build, because nothing was proven.
- No browser run.
- `[B93-16]`, `[B93-12]` and `[LAG1]` stay in b93-16 unchanged.
