# E8: PolyCompose card with the kept-mesh mixins applied (world-loading task E, item it_a47fb70b)

Started 04:26 Dec 26, budget 150 min (due ~06:55). Follows E7 (`HO\E7-kept-meshes\HANDOVER.md`, left as it is).
Paths: ET = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, WORK = `\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`,
OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, HO = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`.

## Starting point (from E7)

- Build `OUT\E-c17.html` (`ET\mkc17.py`): the Polydium task's C6 c6a set
  (`HO\C6-polydium-scoped\ready-scoped-relocations.txt`) with A2's 071 replaced by my 070
  (`WORK\recipes\070-plugin-mixins-config.json`), plus my two PolyCompose port entries first
  (`ET\ports-extra\E7-GlDeviceAccessor.json`, `E7-RenderTargetFbo.json`), D's GPU relocations.
- On it Mixin applies Mixin_GuiRendererKeptMeshes, LegacyTarget and Stacking; probe-kept frame/pass advance; NPE lines = c6a;
  left out 121 (c6a 122). The OneClient card is blank (E7-k9..k13 shots), while c6a draws it.
- New with the mixins applied: WebGL `INVALID_OPERATION: bufferSubData: no buffer`, about 28 per second. E7-k12: all are
  `UNIFORM_BUFFER`, offset 0, 48 or 64 bytes, from the same staging address in pairs. E7-k13: `BlazeBackdrop.slots`
  (PolyCompose's UniformSlots) held no buffers at probe time.

## 1. Who writes (static)

- PolyCompose classes that rewrite an existing GPU buffer (`CommandEncoder.writeToBuffer`), in the shipped jar and in every
  A2 port entry: only `KeptMeshes$Arena.upload` (vertex arena, usage 40, not UNIFORM) and `UniformSlots.write` (usage 136,
  COPY_DST|UNIFORM; used by `BlazeBackdrop` through its `slots` field and `BlazeBackdrop$Ctx`). `OwnedUniforms` (used by
  `LayerOp`) creates a new buffer with its data for every use and never rewrites. UiBlur and LiquidGlass have no uniform
  buffer of their own (no EffectUniforms/UniformSlots reference); LiquidGlass ends its frame through `BlazeBackdrop.endFrame`.
  A2's ported classes: only `A-LobbySky` (PolyPlus) calls writeToBuffer.
- So a 48/64-byte UNIFORM rewrite that is PolyCompose's own can only be `UniformSlots.write`. If the slots list stays empty
  in the running game, the failing writes come from another writer (26.3's own uniform uploads, e.g. the projection
  matrix = 16 floats = 64 bytes), and the run below names it by the floats it writes.

## 2. Runs

| Run | Build | What |
|---|---|---|
| E8-m1 (04:34-04:42) | E-c17, `ET\stepc40.ps1`, `ET\probe-nobuf2.js` | 432 failing of 6029 bufferSubData calls in 20 s. **Every** failing write follows `bindBuffer(UNIFORM_BUFFER, null)`: Webcraft's GL layer found no WebGL buffer for the handle it was asked to bind (`nullBinds` 413 of 6452 binds). Floats written: 64 B = `[3.27,0,0,0, 0,3.27,0,0, 0,0,1,-1, 0,0,0.1,0]` (a perspective projection, near 0.1); 48 B = `[NaN,0,NaN,0.75, -0.37,-0.09,-0.82,0.01, 1000,680,0,0]` (a view direction and the 1000x680 window). Shot `OUT\E8-m1-lobby2.png` blank. |
| E8-m2 (04:37-04:47) | E-c17, `ET\stepc41.ps1`, init probe `ET\e8-glwatch.js` (harness `E_INIT`, added to `WORK\tools\kiro-D-run.py`) + `ET\probe-glwatch.js` | From page start: 406 WebGL buffers created, 76 deleted. First null UNIFORM bind 69.138 s, first failing write 69.139 s; 411 failing writes by 182 s (217 x 48 B, 194 x 64 B; the "28/s" in E7 was the console rate, not the write rate). Just before the first failure, 67.1-68.4 s: **19 UNIFORM-target buffers of 57,344,000 and 58,261,504 bytes (~57 MB each) are created and deleted within 1-15 ms each**, one after another. No deleted buffer is bound later (`deadBinds 0`); the failing binds pass null, so the handle has no WebGL buffer at all. |

## 3. The writer (named, E8-m1 + static check)

- The data is not PolyCompose's. It is **PolyPlus's lobby sky**: `org.polyfrost.polyplus.client.lobby.LobbySky.upload` (A2 port
  `webcraft-A2\ports\A-LobbySky.json`) puts camera, fog and window values into its `data` ByteBuffer, takes the lobby
  PostChain (`ShaderManager.getPostChain(POST_EFFECT, MAIN_TARGETS)`), and for each PostPass reads
  `customUniforms.get("LobbySky")`. If that buffer is missing or lacks the usage it needs it closes it and creates a new
  one (`GpuDevice.createBuffer(label, usage, size)`, no initial data), puts it in the map, then
  `createCommandEncoder().writeToBuffer(buffer.slice(), data)` every frame. `uploadGlass` does the same for the glass uniforms.
- So "a buffer created with initial data" is not the case here (lead 2 as phrased): these buffers are made by size and
  written each frame; the writes work in c6a and fail in E-c17 because the GL handle no longer maps to a WebGL buffer.
- (Superseded by m2, see section 4.) Which PolyCompose change breaks the handle was the open question: a WebGL-level delete of that buffer (some
  code closes or deletes a GL name it does not own), or a lost handle mapping without a delete.
- Not the cause, checked statically: `RenderTargetFbo` (my E7 port) is reached only through `OffscreenTarget.resolve`, and it
  casts the device to `GpuDeviceAccessor`, which is left out in both c6a and E-c17 (`No candidates were found matching
  backend`), so its behaviour does not change with my port. PolyCompose's raw-GL renderer (`render\gl\*`: GlProgram and
  GlGlass call `glDeleteBuffers`) runs only for GpuBackend kind OPENGL, and A2's GpuBackend port classifies the RenderPearl
  device as non-GL.

## 4. What m2 shows

- 57 MB UNIFORM buffers are not anything PolyCompose or PolyPlus make (their uniform buffers are 48-256 bytes). In 26.3 the
  only UNIFORM-usage buffers of that size come from the transient allocator: `GlTransientMemory$Fallback.allocateGlBlock(size)`
  (Webcraft has no persistent mapping, so the Fallback path is used; normal block 512 KiB = `GlTransientMemory.BLOCK_SIZE`,
  a larger request gets its own block). So at 67-68 s something asks the transient allocator for ~57 MB of uniform space,
  each block is freed again at once, and from 69 s some uniform slices point at handles with no WebGL buffer.
- 48 B / 64 B writes then are 26.3's own per-frame uniform uploads (64 B = a projection matrix, 48 B = a block with the
  1000x680 window size), not PolyPlus's LobbySky buffers (128 and 256 bytes, `LobbySky.bufferSize`).
- E7's "BlazeBackdrop slots empty" fits: PolyCompose's own uniform writer is not involved.
- Next (running): diagnosis-only bisect builds E-dh1/dh2/dh3 hold back one of KeptMeshes / Stacking / LegacyTarget from 070
  (`ET\mkrecipe-070d.py`, `ET\070d-h*.json`, never handed over) to see which mixin's code path makes the 57 MB request and
  blanks the card. The fix then goes into that path for real, with all mixins applied.
## 5. Control on c6a: the "no buffer" writes are NOT the cause (05:20-05:39)

- E8-c1 (`ET\stepc43.ps1`): the Polydium task's own `OUT\C2-c6a.html` (071, no 070, kept-mesh mixins not applied), same
  harness, profile copy, init watch. **The card draws** (`OUT\E8-c1-lobby2.png`, Welcome to ONECLIENT with Decline/Agree),
  and it has the same failures: 416 failing UNIFORM writes, first at 61.9 s, and the same 12 x 57,344,000 + 7 x 58,261,504
  byte UNIFORM buffers created and deleted just before. So the 48/64-byte "no buffer" writes and the 57 MB buffers exist
  with and without the kept-mesh mixins; they do not blank the card. (E7's diff that called them new compared against the
  Polydium task's log, which is written by another harness; with one harness on both builds they are in both.)
- Console diff c1 vs E-c17 (same harness, `ET\newlines.py`, PolyCompose/PolyPlus lines): besides the expected Mixin lines
  (GlDeviceAccessor and the accessor IllegalClassLoad entries gone, GpuDeviceAccessor left out in both), the only new line
  is a WebGL "GPU stall due to ReadPixels" (3x). Nothing is logged for the card.
- Bisect attempt E-dh1/dh2/dh3 (hold back one plugin mixin in 070) is **void**: Mixin itself also adds the plugin's
  getMixins() names (E7-k6 showed every plugin mixin twice in `mixins`), so holding a name back in 070 does not hold the
  mixin back (all three still had frame/pass advancing, cards blank). Builds `OUT\E-dh1..3.html`, diagnosis only.
- Separate, pre-existing in both builds (not in my item): 26.3's own uniform uploads fail ~3/s after ~62 s because their
  handle has no WebGL buffer. Worth a look by whoever owns Webcraft's GL layer; not touched here.

## 6. Where the kept path loses the card (static, 05:40)

- `BlazeRenderer$Mesh.buildVertices` (PolyCompose's Compose mesh, i.e. the card's text and shapes): sets
  `KeptMeshes.submitted = true`, and **returns without writing any vertex when the mesh already has GPU vertices
  (`gpu != null`)**. The first time, it writes its vertices and `KeptMeshes.capture` copies them into a kept arena
  (`gpu` set). From then on the mesh is meant to be drawn only by `KeptMeshes.execute`, called from the kept-mesh mixin's
  `executeDraw` HEAD handler (`drawKept`, cancellable), which finds the Draw in `KeptMeshes.byDraw` (filled by `noteKept`
  at `addElementToMesh` TAIL) and draws the arena with `setVertexBuffer(arena.whole)` + `drawIndexed`.
- So if `noteKept` never maps the Draw, or `drawKept` never runs or never finds it, the card's meshes emit nothing and the
  Draw that vanilla `executeDraw` then runs is empty: a blank card with the backdrop still there. That matches every shot.
- In every E-c17 run the probe saw `byDraw 0`, `submitted 0` between frames (both are reset at frame end, so that is not
  proof). The next run (E8-m5, `ET\stepc44.ps1`, `ET\probe-kept5.js`) puts read-only engine watches on
  `GuiRenderer.addElementToMesh` (TAIL) and `executeDraw` (HEAD) and counts: calls, `submitted` seen, `byDraw` non-empty,
  and Draw found in `byDraw`. Held until the multiplayer task's m1b holds a browser slot (conductor 05:40).
## 7. Watch results (E8-m5/m6 on E-c17, E8-c2 on c6a; 05:56-06:30)

Engine watches from `ET\probe-kept5.js`, counted over 5 s on the lobby:

| | E-c17 (kept mixins on) | c6a (kept mixins held back) |
|---|---|---|
| `GuiRenderer.addElementToMesh` TAIL calls | 52-53 | 53 |
| ... with `KeptMeshes.submitted` true | 52 | 53 |
| ... with `KeptMeshes.byDraw` non-empty (noteKept mapped a Draw) | **52** | 0 |
| `GuiRenderer.draw()` HEAD calls | 52 | 53 |
| `executeDrawRange` / `executeDraw` HEAD calls | 0 | 0 |
| Webcraft's own replacement in GuiRenderer's method table | `web$own$executeDrawRange` | `web$own$draw` |
| GuiRenderer methods from Mixin | `handler$...$polycompose$drawKept`, `wrapMethod$...$polycompose$splitForGlass`, `executeDrawRange$mixinextras$wrapped$100`, its bridge | none of these |

What this says:
- In E-c17 the kept-mesh capture side works: every element mesh is captured, `noteKept` maps its Draw in `byDraw`, and
  (section 6) the captured meshes stop emitting vertices. So the card's content now depends on `drawKept`
  (executeDraw HEAD) drawing the kept arena.
- Neither build's watch on `executeDraw` or `executeDrawRange` fires, while `draw()` does. So those two are not called
  through GuiRenderer's method table. Webcraft draws the GUI through its own replacement (`web$own$draw` in c6a; with
  PolyCompose's WrapOperation on draw()'s `executeDrawRange` call it becomes `web$own$executeDrawRange`).
- **Most likely cause (next step to confirm):** Webcraft's own GUI draw path (`web$own$executeDrawRange` and whatever it
  runs per Draw) does not call the Mixin-merged `executeDraw`, so `handler$...$polycompose$drawKept` never runs. The
  captured meshes then are never drawn, and the vanilla Draws they belong to are empty: a blank card over the backdrop.
  In c6a nothing is captured, so the same own path draws the card's vertices normally.
- This is the engine side: the fix is to make Webcraft's own GUI draw path run `executeDraw`'s merged HEAD handler
  (cancellable, CallbackInfo) for each Draw, i.e. the executeDraw hook slot from `ET\beta84-patch\E5-hook-points.patch`,
  which the beta.84 source build has and beta.70 (E-c17's base) lacks. On beta.70 that needs a recipe that makes
  Webcraft's own executeDrawRange/executeDraw path call the merged method (a real hook point, nothing switched off).
  Not written yet (out of time).

How to confirm in one run: a `postWatch`/`preWatch` on `web$own$executeDrawRange` and a call count on
`handler$foh000$polycompose$drawKept` (patch-free: read `KeptMeshes.byDraw` at `web$own$executeDrawRange` entry and
whether any Draw handed to Webcraft's own executeDraw path is in it).

## 8. Pass marks (conductor 04:26) and where they stand at 06:35

| Mark | Status |
|---|---|
| (1) name the uniform writer | done: 26.3's own per-frame uniform uploads (projection + window block), not PolyCompose's; same in c6a |
| (2) handle live? Webcraft bind? | the handle has no WebGL buffer (bind null); pre-existing in c6a, not the card's cause; not fixed (not mine, and not the card) |
| (3) card draws on C6 set + 070, no 071 | **no**; cause narrowed to Webcraft's own GUI draw path not running PolyCompose's executeDraw HEAD handler (section 7) |

`ready-kept-meshes.txt` not written. Files of this item: `ET\probe-nobuf2.js`, `ET\e8-glwatch.js`, `ET\probe-glwatch.js`,
`ET\probe-api.js`, `ET\probe-slots.js`, `ET\probe-kept5.js`, `ET\mkrecipe-070d.py` + `ET\070d-h*.json` (diagnosis only),
`ET\stepc40-45.ps1`, `ET\stepd-h*.ps1`; harness option `E_INIT` in `WORK\tools\kiro-D-run.py`; logs `ET\E8-*-console.log`,
outputs `ET\E8-*.out`, shots `OUT\E8-*-lobby*.png`. Not checked: whether `handler$...drawKept` runs at all (next run above).
## 9. E8-m7 (06:43-06:48): the confirm run is inconclusive

- Same watches plus pre-watches on `web$own$executeDrawRange`, `executeDrawRange$mixinextras$wrapped$100`,
  `wrapMethod$foh000$polycompose$splitForGlass` and `handler$foh000$polycompose$drawKept`: all attach (`true`), and in 5 s
  `addElementToMesh` 54 (54 with `byDraw` mapped), `draw()` 54, **every other one 0**.
- So nothing that `draw()` calls is reached through the method table: the merged `draw()` body calls these methods
  directly, and the engine watch only sees method-table entries. Whether `drawKept` runs therefore cannot be read with
  watches. Section 7's cause is still the leading one, not a proven one.
- Next probe that can tell: read `KeptMeshes.byDraw` from inside a draw. One way is a JS counter around the WebGL
  `drawElements` calls between `draw()` entry and exit, comparing E-c17 with c6a (does E-c17 issue fewer GUI draws, and none
  with the kept arena buffer bound). Another is a `postWatch` on `draw()` that reads `KeptMeshes.byDraw` before endFrame
  clears it, together with the WebGL draw count for that frame.

## Status at 06:50 (budget end 06:55)

Pass not met; `ready-kept-meshes.txt` not written. Found: the "no buffer" uniform writes are pre-existing and are not the
card's cause (same in c6a, which draws the card). With the kept-mesh mixins on, capture and mapping work (byDraw filled for
every element), and the captured meshes stop emitting vertices, so the card depends on `drawKept` drawing the kept arena
inside Webcraft's own GUI draw path. That this draw does not happen is the leading cause; the probe that proves it
(WebGL draw count per GUI draw, E-c17 vs c6a) and the fix (a real hook point so Webcraft's own GUI draw runs
executeDraw's merged HEAD handler, as `ET\beta84-patch\E5-hook-points.patch` gives beta.84) are the next steps.