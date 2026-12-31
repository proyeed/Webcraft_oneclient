# Web263MeshOffload verification (read-only, offline)

Paths: J = port263\java\net\minecraft\client\renderer\chunk\Web263MeshOffload.java; D = ...\SectionRenderDispatcher.java (same dir);
S = target_teavm_263\src\main\java\net\minecraft\client\renderer\chunk\SectionCompiler.java;
M = target_teavm_263\wasm-gc\minecraft-web-mesh.js (page host); W = target_teavm_263\wasm-gc\minecraft-web-mesh-worker.js; WM = target_teavm_263\src\main\java\net\minecraft\client\web\WebMeshWorker.java.
All under C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src.

## 1. Is there verification?
Yes, but only behind the URL flag `?meshverify`. Default: OFF.
- M:14 `var verify = flag("meshverify");` M:369 `return caps | CAP_ACTIVE | (verify ? CAP_VERIFY : 0);` J:1268 `boolean verify = (caps & CAP_VERIFY) != 0;`
- With verify on, every submitted job is sent to the worker AND meshed by Java: J:1277 puts flag bit 2 in the job; J:1292-1302 `if (!verify) pendingPut(...)`; `if (verify) { sendReference(...); return false; }`. trySubmit returns false, so the Java mesh (reference) is what is displayed; the worker result is only compared. M:385 `if (verify) return 1<<20` (capacity never saturates).
- Reference = `compiler.compile(sectionPos, region, VertexSorting.byDistance(0,0,0), verifyPack)` J:2205 (the Java path, SectionCompiler.compile). Sent via MSG_REFERENCE J:2233 and `b.reference` J:2266 -> WM:131 -> `__twitMesh.reference`.
- Compare = M:299 `compare(jobId, job, refBuf, gotBuf)`, called M:143 when worker result arrives (if reference already there; otherwise when the reference arrives). Also worker file header W:16 "Parity target is byte-identical vertex streams (?meshverify checks it against ...".
- Compared: (a) kernel declined (g[3] != 0) M:302; (b) visibility bits M:303; (c) animated sprite id lists, sorted, M:304-306; (d) per layer (solid, cutout, translucent) byte length then every int32 of the vertex stream M:309-315 (28 ints/quad = x y z colour u v packed-light x4, so packed light/UV2 incl. ShaderBlockIds bits, and quad ORDER, are compared; reference translucent mesh is built with a fixed distance-0 sort and not re-sorted, no sort-state compare). On difference it classifies as "same quads, different order" or "N not in the reference, M missing" (M:316-329). Block entity count is sent (J:2240) but not compared in compare().
- On mismatch: only `stats.verifyBad++` and a console.warn, first 12 mismatches (M:341-343):
  `[meshverify] section X,Y,Z job N differs:\n <problem lines>`; problem texts: `visibility a/b != c/d`, `animated sprites [got] != [ref]`, `solid|cutout|translucent: G quads vs R expected, E not in the reference, M missing[ (same quads, different order)]\n  near block ...\n  worker: ...\n  main  : ...`.
  Kernel decline: `[meshverify] job N declined by the kernel` (first 20, M:302). Match: `stats.verifyOk++` M:340. Counters exposed M:550/560 (verifyOk, verifyBad).
- Verify mode never disables the worker and never falls back (no `broken = true`, no decline push: M:414, M:434 skip declineResult when verify). `broken` (J:617-618) is only set on snapshot exceptions: `[26.3-web] mesh worker disabled, snapshot failed: ...`.
- Boot log with verify: M:193 `[minecraft-web] mesh worker N ready, caps 0x.. (verify mode)`.

## 2. If Java compile() ran Mojang's original body (no ShaderBlockIds bits, empty animatedSprites)
- It would produce false mismatches, never a disable. Because the reference is what J:2205 calls, the worker results are compared against it.
- UV2/light bits: the worker writes `tag = tagOn ? (curTag | (dir+1) << 8) : 0` into packed light (W:454-455; layout W:487-488 bits 8..10 face, 11..15, 24..31). tagOn is only true while a shader pack is active (`ShaderBlockIds.active`, WM:81, readTags W:490-496). Java sets bits via `ShaderBlockIds.current = bitsFor(state)` only when `ShaderBlockIds.compiling` S:93,151-152,158-159. Original body -> light ints differ -> each layer reports `solid: N quads vs N expected, N not in the reference, N missing` (equal count, all differ) plus the `worker:`/`main  :` quad dumps. With no shader pack active (tagOn false) the bits are 0 on both sides, so no light mismatch.
- animatedSprites: worker adds every animated sprite id it meshes (W:452 `if (sprite !== 0) sprites.add(sprite)`, emitted W:1097,1117 `oh[9] = animated`; id is 0 for non-animated, J:2760/2796 `sprite.isAnimated() ? spriteId(...) : 0`). Reference list comes from `reference.animatedSprites` J:2208, 2248. Empty reference list -> `[meshverify] ... differs:\n animated sprites [3,7] != []` on any section with animated blocks (water, lava, fire, etc.). Note the port's `Results.addAnimatedSprite` is gated on `Web263RenderFlags.VISIBLE_ANIMATIONS && sprite.isAnimated()` S:222, so if that flag is off the reference list is empty even with web263Compile, while the worker is NOT gated, so the same false mismatch occurs. (Java consumer of worker sprites is gated, J:2157.)
- Without ?meshverify none of these strings appear (no comparison); the displayed mesh simply would be missing shader bits/animations on the Java path.

## 3. Sections that go the Java compile path in the browser
Entry: D:801-811 `if (buffers != fixedBuffers && Web263MeshOffload.trySubmit(...)) return SUCCESSFUL;` else `sectionCompiler.compile(...)`.
- `compileSync` uses fixedBuffers: D:646 `task.doTask(SectionRenderDispatcher.this.fixedBuffers)` -> always Java; D:801 excludes fixedBuffers.
- Bridge absent or broken: J:588 `if (b == null || broken) return false`. Absent: `?nomeshworker` WM:55 `mesh worker: off (?nomeshworker)`; M:9 returns if nomeshworker or no `Worker`; WM:59 `page script missing`.
- caps lacks CAP_ACTIVE (workers not ready: M:366 `ready === 0 -> 0`): J:593. Shader pack active but kernel cannot tag: WM:90-93 caps()=0.
- AO needed but kernel lacks CAP_AO: J:598.
- Center section empty or debug: J:604 `!center.web263HasBlocks() || center.web263Debug()`.
- Center palette size 0 J:674-675; unpack fails J:718-720.
- NOTE_FALLBACK (need bits not in caps, or NEVER / NEVER_NEIGHBOUR blocks): J:683-688, 704-711 (palette paths), J:1002-1003 and J:1228-1229 (full scans). Need bits: NEED_NONCUBE, TINT, SHAPES, FLUID, TRANSLUCENT, OFFSET, SEED, CUTOUT, DYNAMIC_NEIGHBOUR, NEVER_NEIGHBOUR (off-grid occlusion), NEVER (unsupported block, e.g. "cannot flatten" J:2535-2536). Missing caps = `~caps & NEED_MASK` J:662; `?meshcaps=cube|hex` masks caps M:16-17,367.
- snapshot() throws: J:616-621 sets `broken = true` -> everything Java afterwards.
- No worker slot: M:434 declines (status != 0) -> J:540-543 NOTE_DECLINED -> `web263Complete(0L)` -> Java compile D:843-845. Also worker kernel/epoch decline (`resultEpoch != epoch`, J:540), and a throw while publishing: J:550-559 retries with `web263Complete(0L)` (Java compile).
- Saturation: D:255-256 `if (Web263MeshOffload.saturated()) park(...)` just delays tasks (J:387-390, M:383-391); but when web263Complete finds no pooled buffer it uses fixedBuffers (D:830-834) with Java compile only if resultAddress == 0.
- Job cancelled: J:535 -> dropped, no compile.
- `?meshverify`: J:1301 always returns false after sending reference -> Java mesh shown for every submitted section.
- lowEnd (<=4 cores, <=4 GB, CrOS) only reduces worker count/queue (M:22-24, 30), not eligibility.

## 4. Does the worker set ShaderBlockIds bits and collect animated sprites?
Yes, both, and Java must match.
- Bits: W:454-455 (above); tag tables received from Java blob `ShaderBlockIds.workerBlob(on)` WM:72-73,97 -> M:372 setTags -> W:490 readTags (header kind 4). Java side per-block bits `ShaderBlockIds.bitsFor` S:152,159 (same table `ShaderBlockIds.table`).
- Sprites: W:452 collect, W:1097/1117 header count + ids; J:2156-2163 maps ids back via `sprites.get(id - 1)` into `results.animatedSprites` (only if `VISIBLE_ANIMATIONS`).
