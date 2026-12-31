# B93-19: diagnostic build that one run can settle the squish from (item it_d? see work_brief)

Written 2026-12-27, about 4:05 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-19-gpudiag`. Static checks only: no browser run. The b93-13 to b93-18 files were not touched. Read-only: no ordering or value changes.

## 1. Recipe 320 (`B\recipes\320-B93-19-gpu-line.json`, `jvm:js_translator.js`, 1 entry, generator `B\tools\mk320.py`)

It installs at page start, at B93-16's size-line anchor (x1 in b93-16). Every wrapper calls the original with the same `this` and arguments and returns its result.

**Wrapped:**
- `GPUQueue.writeBuffer`, `GPUQueue.submit`, `GPUQueue.onSubmittedWorkDone`;
- `GPUCommandEncoder.beginRenderPass`, `GPURenderPassEncoder.end`;
- `WebGL2RenderingContext.bufferSubData`, as the WebGL2 equivalent.

**Squish test.** Every 64-byte upload whose 16 floats form a perspective matrix (column-major `m23 = -1`, `m33 = 0`, `m00 > 0`, `m11 > 0`) is a projection. For JOML `perspective(fovy, aspect, ...)`, `m00 = f/aspect` and `m11 = f`, so `m11/m00` is the aspect the matrix draws with. It is compared with the canvas `width/height`.
- **Once**, at the first projection: `[B93-19] first projection matrix seen: m11/m00 = A, canvas width/height = C -> same: no squish` or `-> DIFFERENT: the picture is squished by A/C`.
- **Every 10 s** (90 lines, 15 min): `[B93-19] gpu T s: backend WebGPU|WebGL2 | canvas aspect C | projection uploads N (aspects m11/m00: a1 xN, a2 xN, ...; K differ from the canvas by >2%) | buffer writes N (KB), submits N, submit->GPU done avg/max ms | pacer/other GPU waits N (ms) | browser frames N | top passes by record time: label Nx ms; ...` (plus `(tab hidden)` when hidden).

**Reading a run:**
- If a projection aspect that differs from the canvas shows up, often and in-world, that matrix is the squish. Its value says by how much (for example 0.329 = 300/911, the start-up size).
- If all aspects equal the canvas, the squish is not in the projection matrix but after it: viewport, blit or a mod's own matrix.
- The submit-to-GPU-done time and the pacer waits tell whether the 1-FPS feel is GPU time.

**Asked for but not possible from a recipe** (B93-18 section 5): Polydium ring writes against the ring's buffer count, rewrites through `prepareMapWrite stage=true + passOpen`, and the caller names. These live in Webcraft's Java WebGPU code, compiled into the engine wasm and glue, which recipes cannot reach. The projection-aspect histogram above replaces them for the squish question: whatever slot or caller wrote it, a wrongly shaped matrix shows as a second aspect value. Timestamp queries need a device feature and pipeline changes, which would not be read-only, so GPU time is submit to `onSubmittedWorkDone`. Pass ranking is by CPU record time (begin to end), named by pass label.

## 2. Checks

- Offline test `B\tools\t320.js` with fake WebGPU objects: **ALL PASS** (`B\t320.txt`):
  - writeBuffer and submit pass through with the same return and the original called once;
  - the first-matrix line for the right aspect (1.462) and for a squished one (2.200 against 1.462 -> "squished by 1.505");
  - the 10 s line counts 2 projections at 1.462 and 0.329 (= 300/911), with 1 flagged;
  - non-perspective and 256-byte uploads are ignored;
  - submits are counted;
  - passes are ranked by time ("main level 1x 5 ms; lobby scene 1x 2 ms").
- Build (free memory 9.8 GB before it): b93-16's two lines plus `B93-19-gpudiag\recipes`, `REAPPLY_TAG_MODE=jvm`. Logs: `B\p19\build.log`, `B\p19L\build.log`.

| | b93-19 | b93-19-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-19.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-19-lithium.html` |
| bytes | 135,153,653 | 135,153,653 |
| sha256 | `D5F791BC1FAE9626FC6E0F57B996013EBB26F255DF62394BAC2D5E8E1334931E` | `D57477E3B421FB25E92FE6590A07DB5F161A6E15022FDE1F849B9989ED8286EE` |
| recipes ok / FAIL / skip | 201 / 0 / 1 (`S1-023`) | 201 / 0 / 1 |
| `B93-19-gpu-line` | `exact x1` | `exact x1` |
| ports | 645, all loaded | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| cache tag | `wc-003d3c582e` | `wc-18391147a8` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-19-WHAT-TO-TEST.txt` (2 lines: still squished? copy the `[B93-19]` lines).

## 3. Untested

- No browser run.
- If Webcraft packs the projection into a larger upload than 64 bytes, the matrix is not seen and the line says `projection uploads 0`. That is itself a result, and the next round would then match on offsets.
- The wrappers add one JS call per GPU write, submit and pass.
