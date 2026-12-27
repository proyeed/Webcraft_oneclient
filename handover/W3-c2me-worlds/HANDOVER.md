# Task W3 hand-over: C2ME worlds in the browser (item it_010e0e94)

Status: **parked** by the conductor at 8:26 PM PST (JJ plays multiplayer first; C2ME's world generation runs only on
the side that makes the world). This hand-over is current as of 8:35 PM PST, 2026-12-25. Base: Webcraft v30
(beta.70) via `D-beta70\tools\reapply.py`. `H` = this folder; `H2` = `handover\W2-worldgen-compilers`;
`OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`. Earlier hand-overs: `handover\W-worldgen`, `H2`.

## Result

**For the integrator, what ships from W3:**
- `entries\all-entries.json`: 56 entries in `{original, ported, length, name}` form, covering W, W2 and W3 (written
  by `tools\port3.py`). The W3 entries are:
  - `c2me-dfc-BytecodeGen` (replaces W2's entry of the same class);
  - `c2me-flowsched-WorkerThread` (new);
  - `c2me-natives-ISATarget` (new).
- Recipe `recipes\w3-java-lang-foreign.json` (W3's own, D `reapply.py` format; built by
  `natives\ffm\make-recipe.py`). It provides java.lang.foreign on WebAssembly and the wasm build of C2ME's natives.
- Test-only items never ship: `ports\src-probe*`, `ports\src-bench`, `entries-build\*`, `recipes-test\900-*`.
- E's `030` / `031` / `032` recipes are used by path and read-only. They belong to the world-loading task.

**Step 1, the C2ME world stop: not met.**
- One C2ME-side culprit is ported: flowsched `WorkerThread` spun on a no-op `Thread.onSpinWait()`. It now also
  calls `Thread.yield()`, which yields Webcraft's fiber.
- The remaining cause is engine-side and is reported (repro `repro-c2me-sched-fiber.md`). C2ME's `c2me-sched` fiber
  is RUNNABLE but never runs past its first statement, so the spawn-chunk tasks it holds never run. The
  world-loading task owns the scheduler fix (6:37 PM ruling).
- Field initializers: E's 032 recipe replaces W3's test recipe 900.
- The 60 s full-C2ME world was not reached.

**Step 2, zmatcomp's compiled path: not met.**
- The test config never reached zconfig: the s2c probe shows `MAX_INVOCATIONS_BEFORE_COMPILE=256`. Webcraft keeps
  `/config` files in IndexedDB `files` ("\x01/config/<file>\x010"); s3's key listing found this.
- `tools\w-drive.py` now seeds SEED_FILES there as well. The rerun (`tools\s2d-inner.ps1`) is ready but was not run,
  per the 8:26 PM ruling.
- The interpreter path's same-seed check passed: 0 terrain-pass mismatches in s2b and s2c.

**Step 3, the density-function compiler: done in this item's scope.**
- 46 sampler types are fused bit-exact on the desktop JVM. DfcTest: ALL EQUAL, 3,533,600 checks.
- A browser per-op bench ran. Fusion is kept where it wins; 9 ops went back to 26.3's records. Lerp also differed in
  the browser and does not ship fused.
- sampleVolume fusion part 1 (element-wise root chains) is bit-exact with 26.3's volume code.
- Browser timing is in the Steps 2-5 section below.

**Step 4, natives-math: GENERIC works in the browser.**
- In browser run s4b, `[W3-FFM] java.lang.foreign (WebAssembly) installed` was logged, then
  `Applied ... c2me-natives-ISATarget`, then `[mod:NativeLoader] Detected maximum supported ISA target: GENERIC`.
  C2ME's own check gave `natives-math enabled=true`, so `NativeLoader.lookup` is non-null because the wasm really
  loaded.
- Bit-exact check in the browser: C2ME's native biome-access kernel against 26.3's Java path, **20,000 cases, 0
  mismatches**.
- Speed in the browser: native (wasm via java.lang.foreign) **16.7 ms** vs 26.3's Java loop **275 ms**. The Java side
  goes through reflection on the private getFiddledDistance, so this ratio favours the native side.
- Offline check: 200,000 cases, 0 mismatches.
- Three natives-math mixins now run against 26.3 and are left out, because they were written for 26.2's classes
  (`logs\s4-natives-leftout.txt`): MixinBiomeAccess, MixinDoublePerlinNoiseSampler and
  MixinInterpolatedNoiseSampler.
- s4b world: 0 terrain-pass mismatches against vanilla (`logs\s4b-terrain-shape.txt`; only 1 chunk overlaps).

**Step 5:** C2ME's `MixinChunkRenderingDataPreparer` is listed as never running in Webcraft (ruling); no port.

**Done line, 140-jar run s3** (`OUT\W3-s3-slot2.html`, all 140 jars, shipping entries; every console line is in
`logs\drive-s3-slot2.out.console`):
- Records: 97 active / 40 partial / 4 error. The mod-errors screen shot is `logs\shots\W3-s3-slot2-s3-moderrors.png`.
- zmatcomp, zfastnoise and zfastsurface: no left-out, Pruned or translation-error line.
- **C2ME: 13 distinct left-out mixins**, each logged twice (`logs\s3-c2me-leftout.txt`). All are 26.2-shaped DFC
  pieces whose 26.3 rebuild is in "Left": 7 c2me-base noise / NoiseChunk accessors, 4 opts-dfc equality mixins,
  MixinChunkNoiseSampler and MixinNoiseRouter.
- s3 ran before the natives recipe, so the 3 natives-math left-outs above are not in it.

**Audit rows:** `logs\audit-rows-status.tsv` has every one of the 363 rows with a status:
- 204 open (step 5 follow-up);
- 68 ported (W2);
- 65 superseded;
- 20 not applicable;
- 3 static false positive;
- 2 already in 26.3;
- 1 never runs in Webcraft (ruling).

## Step 1: the C2ME stop after "Selecting global world spawn..."

### Engine-side cause found statically: engine-class objects never get mixin instance-field initializers

Webcraft's translator (`jvm/js_translator.js` of beta.70, offsets from task D's `x-b70` copy):

- `_getAllocFn(i)` (@2996891) first asks the engine: `if(null!==this._engine){var e=this._engine.allocFor(i);if(null!==e)return i._allocFn=e,...}`.
  Only when that returns null does it walk the class chain and collect each class's `_mixinFieldInits` (@2997785),
  which the allocator then runs after the field defaults (`c[e](o,t)`, logged as `mixinInit:<class>`).
- `allocFor` (@3292170) returns an allocator for every non-native, non-interface class the engine owns
  (`new n(null)` + `__e` engine handle) and never looks at `_mixinFieldInits`.
- `js_bridge.js` (@561284) is where a class mixin's `<init>()V` is turned into a field-init function and pushed onto
  the target's `_mixinFieldInits`; it runs them itself only in `Wt.makeObj` (@96896), i.e. for bridge-made objects.

So for a mixin on an engine class (ChunkHolder, ChunkMap, ServerChunkCache, ProtoChunk, StructureStart, MaterialSystem,
...), fields like `private final AtomicBoolean x = new AtomicBoolean()` stay null/0. Seen directly in W2 run c2:
zmatcomp's `@Unique` cache field of its MaterialSystem mixin was null (NPE, "Parent chunk missing").

C2ME mixins with such initializers (`tools\mixinfields.py` -> `logs\c2me-mixin-fields.tsv`, 26 mixins), in the
modules d1-d13 point at:

| Module (group) | Mixin -> target | Field(s) left null |
|---|---|---|
| fixes-worldgen-threading (A) | MixinStructureStart -> StructureStart | referencesAtomic (AtomicInteger) |
| fixes-worldgen-threading (A) | MixinStructureChecker -> StructureCheck | mapMutex (synchronized on null throws) |
| fixes-worldgen-threading (A) | Desert/Jungle temple, Fortress/Stronghold PieceWeight | AtomicBoolean / AtomicReferenceArray / ThreadLocal |
| opts-scheduling (B) | task_scheduling.MixinChunkHolder -> ChunkHolder | c2me$scheduledLightUndirty (AtomicBoolean) |
| opts-scheduling (B) | mid_tick_chunk_tasks.MixinMinecraftServer | midTickChunkTasksLastRun (long, init value lost) |
| rewrites-chunk-system (B) | MixinServerChunkManager -> ServerChunkCache | c2me$mainThreadConsolidatorPool |
| rewrites-chunk-system (B) | async_serialization.MixinProtoChunk -> ProtoChunk | blendingComputeFuture, initialMainThreadComputeFuture |
| threading-lighting (B) | MixinThreadedAnvilChunkStorage -> ChunkMap | lightThread (ExecutorService) |
| base (always on) | scheduler.MixinThreadedAnvilChunkStorage -> ChunkMap | c2me$schedulingManager |
| fixes-general-threading (B) | shutdown.MixinMinecraftServer | c2me$finishedSaving |

This matches d1-d13: a culprit in each group, and every single-module removal still stops. It is the world-loading
task's engine gap (reported as `question` with this repro). Repro: build W2-e (54 entries) or any v30 build, jars
`c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar` + `zconfig-1.0.0+26.x.jar`, create a world with seed -896190203255285755:
the log stops after `Selecting global world spawn...` (`H2\logs\drive-d4.out*`); zmatcomp (+ zfastnoise, zfastsurface, zconfig) showed
the null field in W2 run c2 (`H2\logs\drive-c2.out.console` line 560 on: `zmatcomp: surface rule compile failed
[java/lang/NullPointerException ...]`, traced in W2 to the mixin's `@Unique` cache field being null; W2 fixed zmatcomp
by moving that cache to a static).

Test-only bisect recipe (never shipped): `recipes-test\900-TEST-engine-alloc-mixin-field-inits.json` wraps the engine
allocator so it runs the same `_mixinFieldInits` the non-engine path runs (same filter, same error log) and logs
`[W3-TEST] engine alloc runs N mixin field init(s) for <class>`. It does not cover objects the Wasm engine allocates
inside its own code. Next run (s1b): W2-e + this recipe + full C2ME; if the world then generates, the remaining
C2ME-side culprits are what is left in its stack.

### Runs s1b, s1c (full C2ME + zconfig, seed world)

| Run | Build | Result |
|---|---|---|
| s1b | `OUT\W3-s1b.html` = W2-e entries + E 030/031 + test recipe 900 | Same stop after `Selecting global world spawn...` (`logs\drive-s1b.out*`). No `[W3-TEST]` line: 900 never wrapped anything (the objects are made inside the Wasm engine, not by `_getAllocFn`). Stack `logs\s1b-stack1.json`. |
| s1c | `OUT\W3-s1c.html` = W2-e entries + E 030/031/**032** (900 dropped, per the 3:20 / 3:29 PM rulings) | Same stop (`logs\drive-s1c.out*`). Frame probe (`logs\s1c-stack1.json`, `probe`): with 032 the C2ME fields are set: ServerChunkCache `c2me$mainThreadConsolidatorPool` = SimpleObjectPool, `c2me$lastHolderUpdate` set; ChunkMap `c2me$schedulingManager` = SchedulingManager, `lightThread` = ThreadPoolExecutor. So 032 works for these, and the stop has another cause. The second stack dump hung (CDP), so the driver was stopped at 3:50 PM and the lock released; the next runs take one dump only. |

Server state at the stop (s1b and s1c alike): the server main thread is in `MinecraftServer.createLevels` >
`ServerChunkCache.getChunk` (C2ME base `instrumentGetChunk` / `instrumentAwaitChunk` wraps) > `managedBlock` >
`runDistanceManagerUpdates`, i.e. waiting for the spawn chunk. C2ME's threads, all fibers in the server realm:
`c2me-worker-0` RUNNABLE in flowsched `WorkerThread.pollTasks` > `BucketTaskPriorityQueue.dequeue` (its
`while (!pollTasks()) Thread.onSpinWait();` loop after taking a `waitObj` permit), `c2me-urgent` and `c2me-sched`
RUNNABLE in their run loops, `C2ME Storage #1-3` WAITING on their `sync` object (idle). Only one flowsched worker
exists. Next run s1d dumps the queue objects of those fibers (task counts per priority, pending storage tasks) to
see whether the spawn chunk's task is queued and not taken, or never queued.

s1d (`OUT\W3-s1c.html`, one dump with the fibers' top-frame objects, `logs\s1d-stack1.json`):
- `c2me-sched` (C2ME base `SingleThreadExecutor`): `size` = 3 and 3 Runnables in its queue, frame at pc 60 (after
  `sync.wait()` returned), state RUNNABLE, yet it never runs them.
- `c2me-worker-0` (flowsched `WorkerThread`): spinning in `BucketTaskPriorityQueue.dequeue` (taskCount[15] = 1,
  one SimpleTask in queue 15).
- Storage threads idle (`taskSize` 0, empty backlog).

### Run s1e (after the 16:52 restart)

| Run | Build, jars | Result |
|---|---|---|
| s1e | `OUT\W3-s1e-slot2.html` = all W3 entries (flowsched port, DFC core with selects) + E 030/031/032; full C2ME + zconfig; slot 2, 17:10-17:21 | Both W3 ports applied (`Applied source compatibility port: c2me-flowsched-WorkerThread`, `c2me-dfc-BytecodeGen`). `Compiled 1 density function trees (3 ops fused, 3 leaves)`; first browser DFC timing: 26.3 tree 74.9 ms vs compiled 75.6 ms per 2000 sampleValue calls (leaf-bound tree, no gain). **Still stops after `Selecting global world spawn...`**: LevelLoadingScreen for 420 s, save dump 0 parts (`logs\drive-s1e-slot2.out*`, `logs\shots\W3-s1e-slot2-*`). So the flowsched spin was one culprit, not the only one. Next: s1f, two Java stack dumps 30 s apart on the same HTML. |

### Run s1f (stack dump on the s1e HTML, slot 3, 17:46-18:00)

`logs\s1f-stack1.json` (the second dump, `s1f-stack2.json`, caught no paused worker). Server thread:
`MinecraftServer.createLevels -> ServerChunkCache.getChunk (c2me-base instrumentGetChunk / instrumentAwaitChunk) ->
managedBlock -> runDistanceManagerUpdates -> c2me rewrites-chunk-system consolidateSchedules -> c2me-base
consolidatePriorityUpdates -> DistanceManager.runAllUpdates`, i.e. the spawn-chunk wait loop. C2ME fibers:
`c2me-worker-0` RUNNABLE in `WorkerThread.pollTasks` (flowsched queue count 1 at priority 15), `c2me-urgent` RUNNABLE,
**`c2me-sched` RUNNABLE at `SingleThreadExecutor.run()` pc 60, the instruction right after `sync.wait()` returns, with
`size` 3 and 3 Runnables in its queue** (the same state as s1d, before the flowsched port), the three
`C2ME Storage` threads WAITING on their own monitor with empty backlogs. So after the flowsched fix the work still
sits in c2me-sched's queue: the fiber has been woken but does not get back into its loop to poll. Webcraft's
scheduler (`stepBackgroundThreads`, js_translator.js @2933542) runs RUNNABLE fibers round-robin within a 1-2.5 ms
budget; `wait()` / `notify()` are `_bgYieldWait` / `_bgNotifyObject` (@2931404).

Next, run s1g: a test-only probe copy of `SingleThreadExecutor` (`ports\src-probe`, `tools\probe-build.py`,
`entries-build\s1g`; same logic, `[W3-PROBE]` counters on stdout: loops, waits, wakes, tasks run, null polls while
size > 0, the queue class). It tells apart "the fiber never runs again", "poll() returns null with items queued"
(engine-side queue) and "a task it runs blocks".

### Run s1g (test-only probe, slot 2, 18:29-18:32): engine-side, reported as a question at 18:37

`OUT\W3-s1g-slot2.html`, log `logs\drive-s1g-slot2.out.console`, repro `repro-c2me-sched-fiber.md`. The probe
copy of `SingleThreadExecutor` printed `run start` (3.7 s and again 16.4 s after the mod reload), then the server
queued two tasks at 98.5 s from the "Render thread" (`execute wasEmpty=true`, `size=2`), reporting `loops=1 waits=0
ran=0`. The `loop` line that `loops == 1` must print never came, nor any wait / wake / task line, for the next 100 s.
So the c2me-sched fiber does not get past its first statement after `loops++`, although its state is RUNNABLE, and
the spawn-chunk work it holds never runs. Webcraft's monitors are counters that never block (`_monEnter` /
`_monExit`, js_translator.js @2926852), so the remaining suspects are the fiber stepper not resuming a RUNNABLE
fiber or resuming it wrong after a preemption. That is engine work (world-loading task); W3 keeps the C2ME class
unchanged (no stand-in). An earlier s1g attempt (18:15-18:16, `logs\drive-s1g-slot3.out.killed`) is void: its
browser closed 7 s after load, the same second task A released slot 2; the second attempt's browser also closed when
A released slot 1 (18:32:04), after the data above was logged.

### C2ME-side culprits (ported, the browser's own way)

| # | Culprit | Port (entry) | Status |
|---|---|---|---|
| 1 | flowsched `WorkerThread.run`: after a permit it loops `while (!shutdown && !pollTasks()) Thread.onSpinWait();`. Webcraft's `Thread.onSpinWait()` is a no-op (`js_translator.js` @1011579 `"onSpinWait()V":dc`, `dc=function(){}` @22803) while `Thread.yield()` yields the fiber (`de=Ko(function(){Z._bgActiveFiber&&0===Z._bgNativeDepth?Z._bgYieldNow():jl(2)})` @1010026). All server-realm Java threads are fibers on one JS thread, so the spinning worker never lets `c2me-sched` run, and the tasks that would feed the worker stay queued. | `c2me-flowsched-WorkerThread` (`ports\src\com\ishland\flowsched\executor\WorkerThread.java`): the same loop, `Thread.onSpinWait()` kept and followed by `Thread.yield()`, the browser realm's equivalent of a spin hint. Nothing removed. | s1e (W3-s1e.html) | Candidates from the code: threading-lighting's own ThreadPoolExecutor for the
light engine, rewrites-chunkio's `C2MEStorageThread` loop, fixes-general-threading's server-thread identity checks
(Webcraft's server runs in a worker realm), the scheduling module's executors.

## Steps 2-5

- Step 2 (zmatcomp compiled path): **not met yet.** Runs s2b and s2c (C2ME worldgen-only test jar + zmatcomp +
  zconfig, seed world, 90 s / 180 s in the world) used the test config `subsets\zmatcomp-test.mixin.toml`
  (`[perf.compiler] invocations = 2`), seeded by w-drive as `localStorage["eagler.jvmfs./config/zmatcomp.mixin.toml"]`.
  No `Compiled ... surface rule programs` line. The test-only probe run s2c (`ports\src-probe2`, W2's cache entry plus
  `[W3-PROBE]` lines, `logs\drive-s2c-slot3.out.console`) shows why: **`MAX_INVOCATIONS_BEFORE_COMPILE=256`**, so the
  test config was not the file zconfig read. Shapes do repeat (one shape reached use 64 by 403 s; 242 accesses over
  about 20 shapes), so with the config read the compile would trigger. zconfig reads and re-saves
  `FabricLoader.getConfigDir()/zmatcomp.mixin.toml`; the s3 run lists localStorage and the IndexedDB `files` keys to
  find where Webcraft keeps that file, then step 2 reruns with the config seeded there. The interpreter path itself
  ran in both worlds: same-seed terrain against the vanilla reference `H2\saves\v-vanilla-reopen-b`: s2b 0 mismatches
  (`logs\s2-terrain-shape.txt`), s2c 0 mismatches (`logs\s2c-terrain-shape.txt`), 185,452 terrain-pass positions in
  the 2 chunks each save shares with the reference.
- Step 3 (DFC): browser per-op bench is in `BytecodeGen` behind `BENCH` (false in what ships; `tools\bench-src.py`
  writes the test copy `ports\src-bench` -> `ports\classes-bench` -> `entries-build\s2bench`); not run in a browser yet
  (queued as s2 after s1e).
  - **Next ops done: 26.3's selects.** `BytecodeGen` now fuses `RangeChoiceFunction$Sampler`, `$ConstSampler`,
    `$ConstInSampler`, `$ConstOutSampler`, `IntervalSelectFunction$SingleThresholdSampler`, `LerpFunction$Sampler`,
    `$ConstFirstSampler`, `$ConstSecondSampler`. Their records are package-private, so they are matched by class name
    and read through their record accessors at compile time. The emitted code is each record's own `sampleValue`
    (checked against `javap -c` of v30's classes): RangeChoice `fcmpl/iflt` on minInclusive then `fcmpg/ifge` on
    maxExclusive; SingleThreshold `fcmpg/ifge` on threshold (NaN goes to ifAbove); Lerp `alpha==0 -> first`,
    `alpha==1 -> second`, else `Mth.lerp(alpha, first, second)`. Only the taken branch is evaluated, as in 26.3.
  - **DfcTest** (`ports\test\DfcTest.java`, run by `tools\dfc-test.ps1`, log `logs\W3-dfc-test-selects.log`): 32 op
    types (W2's 24 + the 8 selects, built through their canonical constructors), 60 random trees each, 400 points per
    tree, plus sampleVolume over a 4x24x4 volume and 200 non-fused-root trees: **ALL EQUAL, 2,315,400 checks**
    (`Float.floatToIntBits`, -0 and +0 distinct; leaf-call counts equal, so the same branches run).
    The sampleVolume check now compares like sampleValue: with more trees in the run, HotSpot gave two runs of 26.3's
    own `sampleVolume` on the same tree NaNs of opposite sign bit (49 such cells; both sides are 26.3's code), so raw
    bits were the wrong measure. NaN results with differing raw bits are counted (2,478), not hidden.
  - Desktop timing (HotSpot, not the browser): compiled/26.3 ratio 0.61-0.71 for the selects (RangeChoice 0.71,
    RCConst 0.69, RCConstIn 0.67, RCConstOut 0.70, SingleThreshold 0.61, Lerp 0.65, LerpConstFirst 0.67,
    LerpConstSecond 0.69); all 32 ops 0.59-0.76; mixed trees 183.1 ms vs 79.6 ms per 2M calls.
  - **Next ops done: Pow, Round, clamped gradient.** `PowFunction$Sampler` / `$ConstBaseSampler` /
    `$ConstExponentSampler` (`(float)Math.pow((double)base, (double)exponent)`, double constants as `ldc2`),
    `RoundFunction$Sampler` (`m == 0 ? v : roundToInteger(v / m, type) * m`, both sides always sampled) and
    `$IntegerMultipleSampler`, with `roundToInteger` inlined for the type fixed at compile time (FLOOR / ROUND / CEIL /
    TRUNCATE, the same `Math.floor` / `Math.round(F)` / `Math.ceil` calls and `v > 0` test as v30's tableswitch), and
    `GradientFunction$ClampedSampler` (C2ME's YClampedGradientNode: `fromValue + (float)(Mth.clamp(c, min, max) -
    from) * factor`, c = the x / y / z argument for its axis). The gradient has no children, so it is fused only
    under another fused op.
  - DfcTest with them (`logs\W3-dfc-test-ops2.log`): 38 op types, **ALL EQUAL, 2,742,000 checks**. RoundFunction$Type
    cannot initialise without a Minecraft bootstrap (its constructor builds DFC codecs), so the test loads v30's two
    Round sampler classes, byte for byte, in a child loader with `RoundFunction$Type` remapped to `TRoundType` (same
    constants, same order) and `RoundFunction` to a copy holding only its static methods (roundToInteger unchanged).
    Desktop ratios: Pow 0.77, PowConstBase 0.73, PowConstExp 0.75, Round 0.74, RoundInt 0.72, GradClamped 0.70.
  - The browser bench now also covers RangeChoice, SingleThreshold, Lerp (ternary depth-3 trees, 13 nodes), Pow and
    Round (FLOOR) (binary depth-3 trees); fusion is kept per op only where the browser number wins (to be filled from
    s2).
  - **Third batch done: Slice, the other gradients, IntervalSelect.** `SliceFunction$XSampler` / `$YSampler` /
    `$ZSampler` / `$XzSampler` (the generator keeps the int local each coordinate is read from; a fused Slice points
    the sliced one(s) at a constant for its whole subtree, leaves included), `GradientFunction$RepeatSampler`
    (`fromValue + (float)Math.floorMod(c - from, range) * factor`) and `$MirroredRepeatSampler` (floorDiv, the
    `(p & 1) == 0` branch, `range - r` on odd periods), `IntervalSelectFunction$Sampler` (thresholds unrolled into a
    compare chain, `fcmpg / ifge` per threshold as in `selectSamplerIndex`, last sampler otherwise; only the chosen
    sampler runs). DfcTest (`logs\W3-dfc-test-ops3.log`): 45 op types, **ALL EQUAL, 3,239,700 checks**; Slice trees
    hold gradients and leaves that read the coordinates, so a wrong coordinate would show. Desktop ratios: SliceY 0.41,
    SliceX 0.51, SliceZ 0.57, SliceXz 0.58, GradClamped 0.59, GradMirrored 0.60, GradRepeat 0.62, IntervalSelect 0.65.
  - **DistanceToPoint** fused too: `DistanceMetric` is an enum, so the generated code loads the record's metric
    constant (`getstatic DistanceMetric.<NAME>`) and makes 26.3's own `compute((float)(px - x), (float)(py - y),
    (float)(pz - z))` call. DfcTest (`logs\W3-dfc-test-ops4.log`): 46 op types, **ALL EQUAL, 3,310,800 checks**;
    desktop ratio 0.58.
  - **Browser timing, run s2** (`logs\drive-s2-void.out.console`, W3-s2.html, C2ME worldgen-only test jar + zmatcomp +
    zconfig): the in-place timing of the first five compiled world trees, 2000 sampleValue calls each, 26.3 tree vs
    C2ME class: 8.2 vs 4.8 ms (2 ops, 1 leaf; 0.59), 67.9 vs 69.1 ms (4 ops, 3 leaves; 1.02), 70.4 vs 66.9 ms
    (3 ops, 1 leaf; 0.95), 18.3 vs 16.7 ms (8 ops, 2 leaves; 0.91), 65.3 vs 64.9 ms (2 ops, 2 leaves; 0.99). The
    world's leaves (noise, about 0.02 ms per call each: 0.15 ms per call of the 8-leaf Add tree) dominate, so fusion saves only the per-node calls: a clear win
    on small trees, within noise on leaf-heavy ones. The per-op bench ran one op (Add: 598.4 vs 602.7 ms per 4000
    calls over 8 noise leaves, ratio 1.007) and then hit Webcraft's 12 s JVM loop limit in `benchOps()`, which took the
    world down (AlertScreen at 108.8 s): **run s2 is void for the zmatcomp check**. The test-only bench now runs one op
    per compiled tree, 1000 calls, best of 3 (re-run as s2b).
  - **sampleVolume fusion, part 1 (element-wise root chains).** When a compiled tree's root is a chain of 2 or more
    element-wise ops (Abs, Square, Cube, Sqrt, LeakyReLU, Reciprocal, Negate, Squeeze, Log, Sign, ConstAdd / Sub /
    Mul / Div / Min / Max, Clamp) over one child, the generated `sampleVolume` calls that child's own 26.3
    `sampleVolume` (so every slice decision and cache below it is 26.3's) and then runs one loop applying the whole
    chain per element. Each op is the loop body of that record's 26.3 `sampleVolume` (javap -c), which in places
    differs from its `sampleValue` (Clamp, ConstMin and ConstMax compare inline instead of calling Mth.clamp /
    Math.min / Math.max, which differ for -0 / +0), so the fused volume matches 26.3's volume bit for bit, not its
    point path. Roots that are not such chains keep 26.3's own batched tree (Mul / Div / Min / Max keep 26.3's Y-slice
    logic). DfcTest (`logs\W3-dfc-test-vol1.log`): 400 random chains (2-7 ops over a leaf or an Add / Mul subtree),
    all 400 compiled with a fused volume, 222,800 cells on three volume shapes (4x24x4, 1x48x1, 5x5x5) compared by raw
    bits (NaN payloads counted, -0 / +0 distinct): **ALL EQUAL** (3,533,600 checks in the run). Desktop timing:
    26.3 20.6 ms vs fused 19.9 ms for 4000 volumes of 384 cells (0.97; the child's sampling dominates). The log line
    `Compiled N density function trees (...; K with a fused sampleVolume chain)` shows how often it applies in a world.
  - **Browser per-op bench, run s2b** (`logs\drive-s2-slot3.out.console`, `OUT\W3-s2-slot3.html`, 19:05-19:13,
    C2ME worldgen-only test jar + zmatcomp + zconfig; one op per compiled tree, 1000 sampleValue calls, best of 3;
    leaves are the world's own samplers; compiled / 26.3 time ratio, value diffs over 256 points):

    | Op | ratio | diffs | | Op | ratio | diffs |
    |---|---|---|---|---|---|---|
    | Add | 1.036 | 0 | | Abs | 0.967 | 0 |
    | Sub | 1.094 | 0 | | Square | 1.304 | 0 |
    | Mul | 0.868 | 0 | | Cube | 0.970 | 0 |
    | Div | 0.986 | 0 | | Sqrt | 0.867 | 0 |
    | Min | 0.982 | 0 | | LeakyReLU | 1.074 | 0 |
    | Max | 0.950 | 0 | | Reciprocal | 0.969 | 0 |
    | ConstAdd | 0.939 | 0 | | Negate | 1.154 | 0 |
    | ConstSub | 0.969 | 0 | | Squeeze | 1.000 | 0 |
    | ConstMul | 0.931 | 0 | | Log | 1.067 | 0 |
    | ConstDiv | 1.000 | 0 | | Sign | 0.846 | 0 |
    | ConstMin | 0.958 | 0 | | Clamp | 1.091 | 0 |
    | ConstMax | 0.969 | 0 | | Constant | 0.968 | 0 |
    | Round | 0.981 | 0 | | Pow | 0.940 | 0 |
    | Lerp | 1.092 | **149** | | SingleThreshold | 1.096 | 0 |
    | RangeChoice | 1.117 | 0 | | | | |

    **Kept where it wins (ratio <= 1.05)**; fused sampleValue code is switched back to 26.3's own record (called as
    a leaf, its children still compiled) for Sub, Square, LeakyReLU, Negate, Log, Clamp, SingleThreshold, RangeChoice
    (with its three constant forms) and Lerp (with its two constant forms). Lerp also gave **149 of 256 values that
    differ** from 26.3's in the browser (0 on the desktop JVM, same bytecode: both call `Mth.lerp(FFF)F`); its cause is
    not found yet, and it must not ship fused. Ops not in the bench (Slice, gradients, IntervalSelect,
    DistanceToPoint, Pow / Round forms) stay fused; their browser check is the same-seed terrain pass. One run only:
    the cheap-leaf ratios move by a few percent between runs, so the line is rough. `BytecodeGen.fusionKeptInBrowser`
    holds the list. The volume chain fusion is separate and covers all 17 element-wise ops; a chain whose root is
    one of the dropped ops is still compiled for its fused volume (its sampleValue then calls 26.3's record).
    DfcTest after the change (`logs\W3-dfc-test-kept.log`): ALL EQUAL, 3,533,600 checks; 711 fused volume chains.
  - In-world use (s2b log): `Compiled 16 density function trees (...; 20 with a fused sampleVolume chain)`, and the
    largest world tree fused 43 ops over 2 leaves (129.6 vs 131.3 ms per 2000 calls).
  - Still leaves: EndIsland (natives-math, step 4), FindTopSurface, Spline, Blend,
    Interpolated / cache samplers and the noises (Webcraft's SIMD path). Then sampleVolume fusion.
- **Step 4 (natives-math), W3 pieces (rulings 19:40 and 19:50):**
  - **Recipe `recipes\w3-java-lang-foreign.json`** (built by `natives\ffm\make-recipe.py` from
    `natives\ffm\w3-ffm.js` + the wasm; 3 entries, all `jvm:js_translator.js`, each anchor checked to occur once in
    beta.70): java.lang.foreign on the browser's WebAssembly, the subset C2ME calls (`logs\ffm-refs.txt`, from
    `tools\ffmrefs.py` over every C2ME class): Arena (ofAuto / allocate), MemorySegment (ofArray, copy, get / set,
    asSlice, address, byteSize), MemoryLayout (value, struct, union, sequence layouts, withName,
    withByteAlignment, byteSize, byteOffset, varHandle), PathElement.groupElement, FunctionDescriptor,
    Linker.nativeLinker().downcallHandle (both forms; Webcraft's `_jsFn` MethodHandle, so `bindTo` and
    `invokeExact` work as for any handle), Linker.Option.critical, SymbolLookup.libraryLookup / find,
    SegmentAllocator.slicingAllocator, VarHandle fences; plus two one-line hooks so layout VarHandles read and write
    segments. A library is a WebAssembly module; its linear memory is the native memory. The recipe also serves the
    resource NativeLoader asks for on this platform, `unknown-unknown-libc2me-opts-natives-math.so` (run s3:
    `Cannot find native library unknown-unknown-libc2me-opts-natives-math.so`; netty's SystemPropertyUtil gives os and
    arch "unknown" here), from the wasm build below, so `load0` copies it to a temp file and `libraryLookup` loads it.
  - **wasm build of C2ME's own native sources:** `natives\wasm\build.ps1` (Zig 0.17.1 clang, wasm32-freestanding,
    -O3 -ffp-contract=off -fno-math-errno, C2ME's flibc.c, exports.c, ext_math.h, FastNoiseLite.h unchanged) ->
    `natives\wasm\c2me-opts-natives-math.wasm` (139,495 bytes, no imports; exports the 8 `*_generic` kernels and
    `c2me_natives_get_system_isa`). Two small W3 C files: `system_isa_wasm32.c` (C2ME's ISA query for wasm, returns
    0 = GENERIC, as its aarch64 file does) and `wasm32_libm.c` (fminf / fmaxf with C semantics, which clang
    inlines on x86 / aarch64 but calls on wasm32). GENERIC only; SIMD128 not built yet.
  - **Source port `c2me-natives-ISATarget`** (`ports\src\com\ishland\c2me\opts\natives_math\common\ISATarget.java`):
    arch "unknown" with `System.getProperty("os.arch")` "wasm" returns C2ME's single-target enum (GENERIC,
    "_generic"). A source port cannot add a class, so the existing `ISA_aarch64` enum (one GENERIC constant)
    stands for wasm32. The global os.arch stays "wasm".
  - **Bit-exact check, offline** (`natives\ffm\BiomeCases.java` on Webcraft v30's classes +
    `natives\ffm\ffm-node-test.mjs` running the recipe's JS and the wasm in KiroCrew's Node): C2ME's
    `c2me_natives_biome_access_sample` through the recipe's Linker / downcall path vs the corner index 26.3's own
    `BiomeManager.getFiddledDistance` picks in the vanilla 8-corner loop that C2ME's MixinBiomeAccess replaces:
    **200,000 cases (random zoom seeds, |x|,|z| up to 30,000,000, y -64..383), 0 mismatches**
    (`natives\ffm\biome-java.json` vs `biome-wasm.json`). The same test checks ISA = GENERIC, symbol lookup, a
    64-byte-aligned Arena allocation, struct sizes / offsets and a layout VarHandle round trip. Node timing: 200,000
    native calls in 55 ms (0.28 us per call, including the carrier conversion).
  - Earlier groundwork: C2ME's native sources in `natives\src` and the Zig toolchain in `toolchain\` (96 MB zip, no
    admin rights, SHA-256 in `toolchain\zig.sha256`).
- Step 5 (ruling): C2ME base `client.taskredir.MixinChunkRenderingDataPreparer` never runs in Webcraft: v30's
  SectionOcclusionGraph runs the full update incrementally on the render thread (startFullUpdate / PendingFullUpdate);
  there is no `CompletableFuture.runAsync` or pool task to redirect. No port.

## Entries

`entries\all-entries.json` (W+W2+W3, 56 entries since the ISATarget port at 19:55) is written by `tools\port3.py`; W3 also adds `c2me-natives-ISATarget`; W3 so far adds
`c2me-dfc-BytecodeGen` (supersedes the W2 entry of the same class; now with selects, Pow, Round and the clamped
gradient) and `c2me-flowsched-WorkerThread` (new). s1e runs with the select version (entries-build\s1e, refreshed
17:07 before its take); Pow / Round / gradients / Slice / IntervalSelect are in `entries\all-entries.json` and
`entries-build\s2bench`.

## Lock tooling (conductor rules of 17:00 and 17:45)

`tools\lock.py` + `tools\heavy.ps1` + `tools\run-heavy.ps1`. After the 16:52 PC restart, `lock.py` (mid-edit then) was
checked: it parsed, and it was brought to the 17:00 rule. Backups: `tools\lock.py.bak-1652`, `tools\heavy.ps1.bak-1652`.
- Slot 1 `locks\browser.lock` taken at >= 6 GB RAM and >= 8 GB commit free; the run stops below 2 GB commit free.
- Slot 2 `locks\browser2.lock` taken at >= 9 GB RAM and >= 12 GB commit free (measured as is, with slot 1's run going);
  the run stops below 2 GB RAM or 3 GB commit free. A stopped run is void; its process tree (browser included) is killed.
- Both: `W <time> <tag> pid=<heavy.ps1 pid>` line, create-if-absent (`O_EXCL`), dead-pid removal only (tasklist asked
  twice), earlier waiters first across both slots (waiter list taken when queuing), 2-minute gap after any release
  logged in `locks\lock-events.log` or after the slot goes free, take and release logged. One heavy.ps1 takes one
  slot, so W never holds both, and W runs one test at a time. 10 minutes off the locks after each W release.
- A slot-2 run gets env `W_SFX=-slot2`; s1e/s2 inner scripts put it in their HTML, shot and drive-output names. Each
  run's Chrome is a fresh Playwright launch, so it has its own temporary profile dir.

## Left (in order, for when this lane is given back)

1. **Step 1, the C2ME world stop:**
   - When the world-loading task's fiber-scheduler fix lands, rebuild s1e with it. That is
     `tools\s1e-inner.ps1` plus the new recipe path.
   - Then create the same-seed world with all C2ME modules, keep it running 60 s, and dump it.
   - Run `tools\terrain_shape.py` against `H2\saves\v-vanilla-reopen-b`.
   - If the world still stops, take a stack dump (`logs\drive-s1f.cmd`) and port the next C2ME-side culprit.
     The candidates already read are threading-lighting's ThreadPoolExecutor, the C2MEStorageThread loop and the
     server-thread checks.
2. **Step 2, zmatcomp's compiled path:**
   - Run `tools\s2d-inner.ps1`. It is test-only: probe entries `entries-build\s2c`, and the config is now seeded into
     IndexedDB as well.
   - The step is met when `Compiled ... surface rule programs` is logged and the probe shows
     MAX_INVOCATIONS_BEFORE_COMPILE=2.
   - Then run the same-seed check.
3. **Step 3, the density-function compiler, next parts:**
   - Find why fused Lerp differs from 26.3 in the browser only (149/256 values; both sides call `Mth.lerp`).
     Re-enable it only when it is equal.
   - Fuse EndIsland, FindTopSurface, Spline and Blend.
   - sampleVolume fusion part 2: binary ops, keeping 26.3's Y-slice decisions (`web263SliceY`) for Mul/Div/Min/Max.
   - Rebuild the 26.2 pieces still listed as left out (s3) for 26.3 code:
     - the c2me-base noise / NoiseChunk / BlendingData accessors;
     - the opts-dfc equality mixins. In 26.3, NormalNoise already compares by Parameters and BlendedNoise is a
       record; the 26.3 GradientNoise subclasses need value equality on perms and offsets;
     - MixinChunkNoiseSampler / MixinNoiseRouter, against 26.3's NoiseChunk and DensityFunctionCompiler.
   - Close the 204 "open (step 5 follow-up)" audit rows as these parts land.
4. **Step 4, natives-math, next parts:**
   - Port the three left-out natives mixins to 26.3:
     - MixinBiomeAccess: native corner selection inside Webcraft's `BiomeManager.computeBiome` fiddle step.
       noiseBiomeSource is a BiomeResolver in 26.3, and the kernel is already bit-exact.
     - MixinDoublePerlinNoiseSampler and MixinInterpolatedNoiseSampler: 26.3's noise is float NoiseStack /
       GradientNoise, and C2ME's kernels compute 26.2's double noise. Only a kernel that matches 26.3 bit for bit may
       ship.
   - Check the other natives mixins (DFT Noise / Shift, EndIslands, Aquifer, MultiNoise, lithostitched): their 26.2
     targets have no 26.3 class.
   - Add a SIMD128 second target once GENERIC is the baseline (allowed by the 19:50 ruling).
   - Make Arena.ofAuto memory reclaimable (today it is a bump allocator; see the shortcut note in `w3-ffm.js`).
5. **Done line:** rerun the 140-jar run (`tools\s3-inner.ps1`) with the natives recipe. The aim is no left-out line
   for c2me once 3 and 4 are done.

Not checked: the natives recipe in a 140-jar run, and the s1e, s2 and s4 builds with a world beyond about 90 s. The
lock tools were last changed for the 17:45 three-slot rule.

