# RLD1: Lithium cold start reloads at 127 s (kotlinx loop budget read as a WebGPU failure)

Written 2026-12-27, about 5:31 PM PST. `R` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload`. No Desktop file was edited and no Desktop preview was built. The test copy is only `R\build\webcraft-rld1-test-b93-21-lithium.html` (sha256 `69F54377...4449`). It is the Desktop b93-21-lithium page with recipes 395 and 396 applied on top.

## 1. Cause of the loop (root)
- **What spins.** `CoroutineScheduler.parkedWorkersStackPop` (kotlinx-coroutines-core-jvm 1.11.0, bundled in fabric-language-kotlin) retries while the stack top points at a worker whose `nextParkedWorker == NOT_IN_STACK` (`parkedWorkersStackNextIndex` returns -1). The javap of the jar (`R\work\CoroutineScheduler.javap.txt`) shows `iflt 8` / `goto 8`: each retry re-reads the top. So the loop only ends when another thread changes the state. In T21's t21a it ran 12,005 ms (6,994,604 back-edges) with no change, which means the state was **persistently inconsistent**: the top pointed at a worker that is not parked.
- **Why Webcraft gets there.** Background Java threads (the kotlinx `Worker`s) are interpreted fibers in the translator (`function Sa(l,t,F,V)` in `js_translator.js`). A fiber is preempted after `F` steps or at the deadline `V`, at **any bytecode instruction**. Java monitors are only counters (`_monEnter`/`_monExit` raise or lower `_monCnt0`/`_monitorLocks`, with no owner and no blocking). So `synchronized` gives **no mutual exclusion** between a fiber preempted inside the block and the main thread.
- **kotlinx relies on exactly that lock.** `createNewWorker()` (bytecode offset 21: monitorenter) runs on the main or render thread, from `dispatch` -> `signalCpuWork`. `Worker.tryTerminateWorker()` (offset 27: monitorenter) runs in a fiber after the idle keep-alive, and the translator's sleep-clock skipping makes that come early. Both edit `workers[]`, `indexInArray`, `createdWorkers` and the parked-stack top under `synchronized(workers)`. If the main thread runs while a fiber is preempted halfway through termination, a new worker can be moved into, or overwritten at, the index the stack top names. The top then names a running worker with `NOT_IN_STACK`, and every later pop spins until the 12 s budget throws. That throw lands inside `Render Frame` (19 Render Frame lines, 31 budget lines in t21a).
- **Why only Lithium.** The same code runs in both builds. Whether a fiber is preempted inside that block depends on timing. The Lithium build has more background work and longer frames during resource loading, so it hit the window. The plain t21b did not, but it is open to the same race.

## 2. Fix 1, recipe 395: a fiber is not preempted while it holds a monitor (real port)
File: `R\recipes\395-RLD1-fiber-monitor-slices.json`, target `jvm:js_translator.js`. Two entries:
- `RLD1-395-fiber-monitor-count`: interpreted `monitorenter`/`monitorexit` (case 194/195 in `Sa`) also count `t._monHeld` on the running fiber.
- `RLD1-395-fiber-no-preempt-in-monitor`: the slice loop `for(;0<t.frames.length&&a<F;){if(0==(1023&a)&&0<a&&Sn()>=V)return a;` keeps running while `t._monHeld>0`. The limit is at most 4,000,000 extra steps or 200 ms past the deadline. After that the fiber is preempted as before and counted in `globalThis.__rld1m.forced`.

Blocking calls (`wait`, `park`, `sleep`, `yield`) still leave the fiber at once through the existing `oh` path, so `wait()` inside `synchronized` works as before. A synchronized block now runs as a unit, as Java's mutual exclusion requires. kotlinx's scheduler code runs unchanged, as on desktop: no mixin was turned off, no call was skipped and no value was forced.

## 3. Fix 2, recipe 396: only GPU evidence triggers the WebGL2 fallback
File: `R\recipes\396-RLD1-gpu-evidence-fallback.json`.
- **Where the check is.** `WebMain` frame catch (beta.93 source `handover\S8-b93-one-reload\src93\WebMain.java` lines 835-839):
  `live() && (deviceLost() || (frames < STARTUP_FRAMES(300) && consecutiveFrameFailures >= 2))` -> `reloadWithWebGl("frames failing: " + e)`. The second half fires on **any** Throwable. This check is compiled into the engine wasm (`p-engine-wasm`), not into JS. In the beta.93 wasm it is these 19 bytes at byte 26812671: `23 ed 94 0a 41 ac 02 4e 0d 01 23 86 93 05 41 02 48 0d 01` (global.get frames; i32.const 300; i32.ge_s; br_if 1; global.get failures; i32.const 2; i32.lt_s; br_if 1). The taken branches skip the reload. `R\tools\wasmscan3.py` finds it as the only match.
- `RLD1-396-engine-wasm-frame-check` (target `boot:6`, put before the boot6 script). It wraps `WebAssembly.compile`, `instantiate`, `compileStreaming` and `instantiateStreaming`. On the engine wasm (more than 40 MB, `\0asm`) it rewrites `i32.const 300` as `i32.const 0` in padded LEB (`80 00`, same length, valid). So `frames >= 0` always skips, and a failing frame reloads only when `deviceLost()` is true. The patch runs only if the signature is found exactly once. Otherwise it logs a warning and leaves the bytes alone, so another engine build is not touched. It prints `[RLD1] engine wasm: ... patched at byte N`.
- `RLD1-396-healthflags-gpu-evidence` (target `js_all:runtime.js`, inside `repairOfflineAssetBody0`, the hook every JSBody passes through). `deviceLost()` is `WebGpuNatives.healthFlags() < 0`. During start-up (`__mcgpu.frames < 300`), its body now also returns -1 when **new WebGPU errors** have arrived since the last presented frame. That covers uncapturederror, shader or pipeline compile errors, readback, swapchain and device lost, which all raise `__mcgpu.errors`. So a start-up frame that fails with the GPU at fault still falls back to WebGL2, and it logs `[RLD1] start-up frame failing with N new WebGPU error(s) ...`. A frame that fails from a JVM-side exception with no GPU error goes through the normal `recordFailure`/`recoverAfterFrameFailure` path. On a presented frame, and after 300 GPU frames, it returns the plain error count as before, so `startupHealthy` is unchanged.

## 4. Apply and syntax checks
`python R\tools\mkrecipes.py`, then `python R\tools\apply_test.py` (reapply.apply_recipe on the Desktop b93-21-lithium page, which is only read):
```
ok  RLD1-395-fiber-monitor-count               anchor x1 (exact) -> exact x1 renamed {}
ok  RLD1-395-fiber-no-preempt-in-monitor       anchor x1 (exact) -> exact x1 renamed {}
ok  RLD1-396-engine-wasm-frame-check           anchor x1 (exact) -> exact x1 renamed {}
ok  RLD1-396-healthflags-gpu-evidence          anchor x1 (exact) -> exact x1 renamed {}
node --check translator.js  rc 0
node --check runtime.js     rc 0
node --check boot6.js       rc 0
wrote R\build\webcraft-rld1-test-b93-21-lithium.html 135196633
```
Offline test `R\tools\t396.js` -> `R\work\t396.txt`: **14 pass, 0 fail**. The cases are:
- the real beta.93 wasm is patched once, 2 bytes, in a 46 ms scan;
- `WebAssembly.validate` is true for both the original and the patched wasm;
- a second pass sees the patch already applied, and small modules are untouched;
- with the healthFlags body taken from the wasm and the rewrite taken from the built runtime.js: no new errors on a failing frame gives 0, new errors give -1, device lost gives -1, a presented frame gives the error count, and after 300 frames behaviour is unchanged.

## 5. Browser proof: run rld1a, PASS
Setup:
- Cold start, clean storage (profile `R\prof-rld1a`, deleted before and after the run).
- Headed Chrome on the real GPU (`T21_HEADED=1`).
- All 140 jars plus `P1-preview\webcraft-awt-standins.jar` (`seeded 141 jars`).
- Harness copied from T21 to `R\tools`, run under `watch.py` (exit, crash, 300 s silence).
- Lock: `17:23:39 P4 took browser2.lock ... rld1a pid=16988 (RAM 14.6 GB)`, `17:28:37 released`. No RLD1 Chrome is left running.

Logs: `R\logs\rld1a.console.log` (full Console through CDP) and `R\logs\rld1a.stdout`. Shots: `R\shots\rld1a-lobby0.png` and `R\shots\rld1a-lobby1.png`.
```
    1.7 navigated file:///.../RLD1-false-webgpu-reload/build/webcraft-rld1-test-b93-21-lithium.html
    3.9 info [RLD1] engine wasm: a failing frame now reloads with WebGL2 only on GPU evidence (...); patched at byte 26812671
   32.8 log [26.3-web] graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)
  223.5 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  236.9 EVAL {"wasm":{"patched":1,...},"mon":{"held":281960,"forced":68},"fallbackFlag":null,"gpuState":"ready","gpuErrors":0,"gpuFrames":145}
  297.0 EVAL {... "fallbackFlag":null,"gpuState":"ready","gpuErrors":0,"gpuFrames":608, "url": ".../webcraft-rld1-test-b93-21-lithium.html"}
```
Counts in the whole Console: `Render Frame` 0, `parkedWorkersStackPop` 0, `kotlinx` budget lines 0, `WebGPU failed` 0, `WebGL2 forced` 0, `frame attempt` 0, `navigated` 1 (the first open only, so no reload). The URL has no `webgl=1`, and `minecraft-web.webgpuFailed` is null. The lobby was reached at **223.5 s** on WebGPU (T21's t21a: 328.8 s with the reload). After a 60 s lobby stay, the backend was still WebGPU with 608 GPU frames and 0 GPU errors.

## Not mine, seen in the run
10 budget lines from `org.lwjgl.stb.STBTruetype.stbtt_GetGlyphSDF` (awt stand-ins, walksy MSDF font), at 108.2, 199.0, 255.0 and 286.3 s. Each one makes `Resource reload failed, restoring` happen. That is FRZ1's item (`handover\FRZ1-msdf-glyph-sdf`). None of them became a Render Frame failure or a reload.

## Limits and risks
- `forced: 68` means fibers hit the 4M-step / 200 ms cap 68 times while holding a monitor and were preempted inside it as before. The race window is much smaller but not closed for very long synchronized sections. `shortcut: bounded hold, upgrade to real per-owner monitors (block the entering thread, step the owner) if a race shows up again`.
- The main thread can still step fibers (stepTrip/`Ol`) while it is itself inside a synchronized block, so a fiber could enter that block. This is not covered.
- One run proves the start was clean, not that the race can never happen. The plain build was not rerun.
- 396a matches only this engine wasm (beta.93 global indices). On another engine it logs `not found exactly once` and changes nothing. That needs a new signature, or the same change in WebMain.java on a source build.
- A WebGPU call that throws synchronously, with no `uncapturederror`, is not counted as GPU evidence.
- The recipes are not yet in a build line (for example CR1's build21.py dirs). Adding `RLD1-false-webgpu-reload` after `CR1-lobby-crash` is the conductor's call.
