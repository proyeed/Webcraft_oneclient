# B93-18: Polydium's level projection ring and MAP_WRITE uploads on Webcraft's WebGPU backend (item it_79bd0cb6)

Written 2026-12-27, about 3:55 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-18-webgpu`. Static only. **Neither failure mode is proven, so no fix was ported and nothing was built** (brief step 4). The b93-13 to b93-16 files were not touched.

Sources:
- beta.93 git `ace3e3b`: `B\WebGpuResources93.java.txt` (`target_teavm_263/src/main/java/com/mojang/blaze3d/webgpu/WebGpuResources.java`) and `B\WebGpuDevice93.java.txt` (`.../webgpu/WebGpuDevice.java`);
- Polydium 1.4.25 decompiled (`UniformRing`, `MixinLevelProjectionRing`, `MixinLevelProjectionRingOwner`, `MixinProjectionUploadSkip`);
- our port `Polydium: original projection ring initialization deferred to first level-buffer write` (javap in `B93-17-squish2\tmp`).

## 1. The write path, traced

1. **Polydium side.** `MixinLevelProjectionRing.writeBuffer` HEAD (our port enables it on the first level write via `MixinLevelProjectionRingOwner.polydium$getLevelProjectionBuffer() == this`) calls `UniformRing.write(ring, std140(matrix))` and returns that slot's slice.
2. **`UniformRing.write`.** It calls `ring.rotate()` on **every** write, then picks the first matching branch:
   - the persistent-map branch (only for `GlBuffer.Direct`, GL);
   - `GlSubData` (GL);
   - otherwise `target.map(false, true)`, put, `close()`. **This last branch is the one taken on WebGPU.**
3. **Webcraft `WebGpuBuffer.map(offset, len, read=false, write=true)`** (WebGpuResources.java 632-700): **no `mapAsync`, no promise, no wait.**
   - It returns a CPU view of the buffer's own `cpu` memory or `shadow` array straight away.
   - The unmap, `MapUnmap` or `finishMapWrite`, queues the upload:
     - `WebGpuDevice.prepareMapWrite` (710-735) decides whether to stage;
     - `finishMapWrite` (737-765) then either records an **in-order staged copy into the frame's command encoder** (`enc.stagedWriteLinear` / `enc.stagedWrite`, when no pass is open), marks a dirty range flushed before the next use, or calls `queue.writeBuffer` (`WebGpuNatives.writeBuffer[Mem]`).

## 2. (a) A GPU wait per map that serialises CPU and GPU: ruled out by code

- `map` never waits: no `mapAsync`, no `onSubmittedWorkDone`, no fence in `map`, `prepareMapWrite` or `finishMapWrite`.
- The only GPU wait in the frame is WebMain's pacer (`paceGpuFrame`, beta.93 diff lines 571-614). With 3 frames in flight it waits for `queue.onSubmittedWorkDone`, or at most 250 ms.
- So the 1-2 s frames with 79 ms of script are GPU time per submit, or the pacer waiting on that GPU time. They are not a per-map stall. Polydium's ring writes are tiny: one 64-byte mat4 (`PROJECTION_MATRIX_UBO_SIZE`) per write.

## 3. (b) A slot rewritten in one frame after draws that use it were recorded: not proven, and only one narrow path allows it

- Each `rotate()` moves to the next buffer of the ring, so consecutive level projection writes go to different buffers.
- Webcraft's backend guards a rewrite of a buffer already read this frame:
  - `prepareMapWrite` sees `buf.lastReadFrame == frame` with an overlapping range (or `frameHasGpuWork && overlap`), flushes the pending dirty data and returns `stage=true`;
  - `finishMapWrite` then records the new data as a **staged copy in the command stream, after the draws already recorded**. Earlier draws keep the old matrix, exactly like GL's ordered `glBufferSubData`.
- **The one path that is not ordered:** `stage=true` while a render pass is open (`enc.passOpen()`, or a buffer that is not `owned`). `finishMapWrite` then falls back to `queue.writeBuffer`, which WebGPU runs before the submit that holds the open pass. Draws recorded earlier in that pass would then read the new matrix.
- For this to squish the world, all four must hold:
  1. the level projection ring wraps within one frame (more level projection writes than ring buffers);
  2. the reused slot was read earlier in the same frame;
  3. the rewrite happens while a render pass is open;
  4. the new matrix has a different shape.
- **Not shown statically:**
  - how many level projection writes one frame makes in the lobby and in-world (main level, PolyPlus's lobby scene, Polydium's `SkyFarPlane` borrowed pass, previews);
  - the ring's buffer count (`MappableRingBuffer` constructor) against that number;
  - whether any of those writes happens inside an open pass. Polydium's `SkyFarPlane` port "carries the level's open RenderPass while the deferred sky draws" is the one place that might.
- I did not port a guess. Changing the fallback to always stage, or to give Polydium's ring a slot-per-write allocator, would change Webcraft's backend for every buffer, without evidence that this path is taken.

## 4. The 7 "26.3 split projection and dynamic transforms bindings" ports

- They are binding renames: the pipeline layouts get the 26.3 separate `Projection` and `DynamicTransforms` UBO bindings. They do not write buffers, so the in-pass rewrite pattern of section 3 does not apply to them.
- Their buffers come from the same `RenderSystem` projection and transform uniforms, which go through the same guarded `map` path above.

## 5. What would decide it, and the line asked for in item 3

- The `[B93-18] gpu: maps N, map waits N (total ms), writeBuffer N, frame GPU wait ms` line needs counters inside `WebGpuDevice.prepareMapWrite` and `finishMapWrite` and in the pacer. These are Java methods compiled into the engine wasm and its JS glue. Translator and boot recipes cannot reach them, and the WebGPU natives (`writeBuffer`, `onSubmittedWorkDone`) are called from that glue.
- A JS-side counter would see only `GPUQueue.writeBuffer`, `submit` and `onSubmittedWorkDone`, by wrapping the prototypes the way LAG1 already wraps `GPUQueue.submit`. That counts writes and the GPU wait, but not "maps", which are CPU-only here. Item 4 asks for a build only with a fix, so I did not ship it alone.
- **What would prove (b):** one run with that JS counter plus a per-frame count of level projection writes. Better, a WebGL2 run in the same tab (`sessionStorage minecraft-web.webgpuFailed`): if WebGL2 is not squished, it is the WebGPU path, and section 3's open-pass fallback is the place to port.
- **What would prove the 1-FPS cause:** GPU time per submit (`onSubmittedWorkDone` minus submit time), which a JS-only counter can measure. It points at heavy GPU work per frame on WebGPU (draw count and pipeline switches), not at Polydium's ring.

## 6. Not done

- No recipe, no build, no browser run.
- `B\recipes` is empty on purpose.
