# S3 hand-over: start-up speed round 3 (written as I go)

Previous round: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S2-startup-speed\HANDOVER.md` (fixes 050-081, 4x medians, design notes). Not repeated here.

Paths: `S1W` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Base (03:45)
- New combined inputs pinned in `S1W\pinned3\`. They are A4's all24 set from `handover\A4-oneclient-v31\ready-lobby-140.txt`: the Polydium C6 scoped set (ready-scoped-relocations.txt), E 030 (pinned E4-1838, sha DFDD9291), E 032, A2 040/050/060/071/080, A3 092, A4 093, C6/C5/D ports and D gpu-relocations.json.
- Build script `S1W\s3-build.py TAG`: pinned3 recipes and ports, then S1 010-040, then S2 050-081, then the S3 recipes.
- `OUT\S1-c0.html` = base + S1 + S2. Every S1/S2 recipe applies exactly.

## Design 1: compiled background calls by receiver class (recipe `S1W\recipes3\100-S3-compiled-calls-by-receiver.json`, generator `S1W\tools\mkrecipes2.py`)
- Replaces S2 060's rule. A background fiber's call into a compiled method runs as compiled JS only when class-hierarchy analysis proves that every call it can make cannot suspend. The analysis covers virtual and interface calls: all overriders found among `definedClasses` and `nativeClasses`, indexed by direct supertype and re-checked whenever the class count changes. A call on an engine or JS-native owner is accepted only when the target cannot be overridden. JS natives must not be `__waits` and may take no callback parameters. invokedynamic is refused. Results are versioned by the defined-class count, so a newly loaded overrider forces a re-check.
- Compiled code is entered with `_bgNativeDepth` 0, never under native depth (the S2 060 native-depth line is replaced). If a suspension token ever unwinds through such a call, the call logs `[S3-leaf] SUSPEND reached in compiled path ...` and that method is never entered compiled again. The harness counts these lines as `s3_violations`.
- **Test** `S1W\s3test\s3test.jar` (source `S1W\s3test\src\s3test\S3Test.java`). A background thread calls `sum(Base, n)` through virtual targets that do `CompletableFuture.join` on a future completed 300 ms later, take a contended `ReentrantLock`, or `Object.wait()` until notified, plus pure targets. Each result must be exact. It prints `[S3TEST] PASS`/`FAIL`.
  - The test needs background threads stepped while the title screen is idle, so it runs on test builds with E's 033 timer step (`S1W\pinned\033-bg-threads-progress.json`): `OUT\S1-c1t.html` (with 100) and `OUT\S1-c0t.html` (without).
  - Results: c1t `[S3TEST] PASS`, 0 `[S3-leaf]` lines; c0t `PASS`. The 100,000 pure virtual calls took about 0.3 s with 100 and about 4.7 s without (from the line timestamps).
- 140 jars, unthrottled, `OUT\S1-c1.html` (base + S1 + S2 + 100): cold menu 130.6 s; 0 violations; records 96/42/4, 456 left-out lines (the new base keeps Polydium in full: 61 Pruned lines). In the new base the lobby runs a second resource reload right after the menu (`screen=Screen overlay=LoadingOverlay` again). The harness now counts "usable" only once that overlay has closed, and the first c1 numbers measured before that change are not used.

## Design 2 (generator fibers): plan only, not started
Goal: background Java threads run at compiled speed and still suspend. Each method that a fiber can reach gets a second translation as a JS generator (`function*`). Every point that can suspend becomes `yield*`/`yield`, so the fiber resumes where it stopped instead of re-running an invoke.
Files and functions (beta.84 source, `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js`, 87,541 lines):
1. **Codegen**, around line 5859 (`new Function("H","C",...)` in the method compiler) and `_compileMethodBody` around 53574: add a generator variant. Invokes whose target is not proven non-suspending (reuse S3 100's analysis) become `yield* callG(...)`. Calls proven non-suspending stay plain calls. `monitorenter`, `Object.wait`, `park`, `sleep` and `Future.get` sites `yield` a wait request. Exception tables already compile to the `_exLoop`/`try` structure, which works inside a generator unchanged. Both translations share constant hoisting (`C` array). Estimate: 2-3 days.
2. **Scheduler**: `stepBgFiber` (around 7058) and `stepBackgroundThreads` (around 51907 and 58367). A fiber holds a generator stack instead of interpreted frames; `next()` runs until the next yield or the budget check. The budget check needs a counter in loop back-edges (the step-limit code already emits one) that yields when the time slice is used up. Estimate: 1 day.
3. **Wait primitives**: `_bgYieldWait` (around 51814), `_bgYieldQueue`/`_bgYieldPark`/`_bgYieldNow`, the lock helpers (around 15911-15994) and the CompletableFuture wait `W`. They return a wait descriptor to the generator instead of throwing the `Gc` token. The interpreter stays as the fallback for methods the generator translator cannot handle (jsr/ret, very large methods). Estimate: 1 day.
4. **Thread start**: `_startBgThread` (around 51727) and `_runBgRunnable` (around 51766). Start from the generator translation of `run()` when one exists, otherwise from the interpreter. Estimate: half a day.
5. **Tests**: S3's `s3test.jar` (suspension through virtual calls, exact results), plus a 140-jar run that compares records and left-out lines, and a fiber-heavy world-generation run (C2ME) for interleaving. Estimate: 1 day.
Total: about 5-7 working days for one person, with risk in exception-table/stack-map edge cases and in the size of the generated code (two translations per reachable method). Memory: estimate +10-20% of translated-code heap.

## 2b: parent-config Mixin reuse (recipe `S1W\recipes3\110-S3-mixin-reuse-parent-configs.json`)
- Which parent configs exist (from the 140 jars): adventure-platform (OneConfig's and noxesium's copies, 6 configs, parent `adventure-platform-mod-shared.parent.mixins.json`) and C2ME's 20 module configs (parent `c2me.mixins.json`). Both parents hold only settings (required, minVersion, compatibilityLevel, injectors.defaultRequire, mixinPriority, overwrites). Neither has a plugin or a parent of its own. They are read from jars whose hashes are in the cache key.
- Rule: a child config is now treated like any other config when its parent config can be read and has no plugin and no parent. The child's own plugin still goes through the unchanged preApply/postApply check (C2ME's MixinPlugins with real pre/postApply stay excluded). Plugin configs stay excluded.
- Result (140 jars, unthrottled, `OUT\S1-c2.html` = c1 + 110): warm reuse **client 933/1290** (was 817/1290 in c1) and **server 475/578** (was 381/578). Records 96/42/4, 456 left-out lines, 0 violations, the same as without it. Unthrottled c2: cold usable 167.2 s, warm 188.3 s (single runs, noisy; the second lobby reload overlay takes 60-72 s of that).

## Design 3: caller-runs while the render thread waits (recipe `S1W\recipes3\120-S3-render-thread-helps-queued.json`) -> no effect, not shipped
- In the main-thread future wait (`z`), a task still queued in an executor's pending queue (not started, because the executor was at its worker maximum) runs on the waiting thread. Each helped task logs `[S3-help]`.
- 140 jars unthrottled (`OUT\S1-c3.html`): **0 `[S3-help]` lines** in cold and warm. While the render thread waits, no task is ever left queued: `Executor.execute` starts a fiber at once below the worker maximum, and this pack never reaches the maximum. Records unchanged. Making it help would need a queue-first policy for every task, which would change which thread runs mod code. I did not do that.

## 4x results: `OUT\S1-c2.html` (base + S1 + S2 + 100 + 110), 140 jars + AWT stand-ins, THROTTLE=4
Every start was its own lock hold with a 2-minute gap after the release. Logs: `S1W\logs\t4c2-N.summary.txt`.

| Start | Kind | Profile | Usable (s) | Menu (s) | Records | Left out | Violations | Peak renderer |
|---|---|---|---|---|---|---|---|---|
| t4c2-1 | cold | t4c2a | void (my chain restart broke its output pipe) | | | | | |
| t4c2-1r | cold | t4c2d | 1152.8 | 693.8 | 96/42/4 | 456 | 0 | |
| t4c2-2 | warm | t4c2a | 1064.0 | 670.0 | 96/42/4 | 456 | 0 | 4727 MB |
| t4c2-3 | warm | t4c2a | 992.1 | 573.1 | 96/42/4 | 456 | 0 | |
| t4c2-4 | cold | t4c2b | 1104.2 | 663.2 | 96/42/4 | 456 | 0 | 4818 MB |
| t4c2-5 | warm | t4c2b | 1158.7 | 596.6 | 96/42/4 | 456 | 0 | 4743 MB |
| t4c2-6 | cold | t4c2c | 1172.5 | 673.2 | 96/42/4 | 456 | 0 | 5009 MB |

| Median | Usable | Menu | S2 a14 (usable / menu) | S1 a8 (usable) |
|---|---|---|---|---|
| warm (3) | 1064.0 s | 596.6 s | 743 / 557 s | 792 s |
| cold (3) | 1152.8 s | 673.2 s | 851 / 670 s | 911 s |

How to read this:
- "Usable" is not comparable with S1/S2. Since this round it waits for the second resource reload that the new base runs right after the menu, when ModPackResourcesUtil auto-enables every mod's pack. At 4x that reload is the gap between menu and usable: 400 to 560 s.
- Up to the menu, c2 is level with S2 a14 cold (673 vs 670 s) and about 40 s slower warm (597 vs 557 s). That is on the heavier all24 base, with 456 left-out lines against S1-a8's 456 and the same records 96/42/4.
- Unthrottled, 100 + 110 brought the cold menu from 130.6 s to 103.7 s (table above). At 4x that gain is hidden by the noise of the single slots; warm menu times spread from 573 to 670 s.
- The next target is the second reload. Its owner is the resource-pack path (ModPackResourcesUtil, then `Reloading ResourceManager`). It looks mod-driven, and I have not changed it.

## Background-thread fairness (added 04:40, recipe `S1W\recipes3\130-S3-bg-fair-least-used-first.json`, generator `S1W\tools\mk130.py`)
The problem came from the OneClient task (`handover\A5-oneclient-v31b\HANDOVER.md` section 1 and `bg-starvation-for-S3.txt`). With 140 jars, OneConfig's save fiber (`pool-worker-9`, `ConfigManager.saveAll`) was still running 5 minutes after the screen closed, so a changed setting was lost on reload.

**Cause (beta.70 `js_translator.js`, `stepBackgroundThreads`).** Each call has a wall budget of 2.5 ms (1 ms on weak-GPU or Chromebook). It walks the fibers in round-robin order from `_bgRoundRobinIdx`, and that index moves only one place per call, however many fibers were served. A busy fiber (spark metrics, c2me `pollTasks`, the class preloaders) uses a whole 15k/40k-step slice and spends the wall budget on its own. Each fiber after it is checked against the deadline every 64 steps, so it gets almost nothing. In effect one fiber ran per frame, and any given fiber got its full turn only when the rotating index reached it, about once per 57 frames.

**The kotlinx workers do park.** The 38 to 45 `DefaultDispatcher-worker-N` fibers sit in `Worker.park` > `LockSupport.parkNanos(60 s)`, which Webcraft turns into PARKED for at most 5 s of virtual time. They show RUNNABLE because they woke and are waiting for a turn, and the same starvation keeps them waiting. Each re-park costs only a few hundred steps. The 5 s cap is a spurious wake-up, which Java allows, so I kept it.

**Fix (130).**
- One pass wakes every fiber whose wake condition holds. The wake rules are the same as before.
- The scheduler then runs the RUNNABLE fibers in order of least recent wall time used. Each fiber's `_bgUse` (ms) halves every second, and ties keep the rotating order.
- The rotating index now moves by the number of fibers served.

The result is that a fiber that slept (a save, an executor task, a re-parking worker) runs before the fibers that have been using the CPU. A busy fiber still gets its turn once others have used more than it. No fiber is skipped, and the step and wall budgets are unchanged. `rt._bgS3Served` counts the fibers served.

**What the 140-jar runs showed (steps: A5's toggle path `S1W\steps-s3*.json`, run with `S1W\s3-atest.py`, which uses A5's a-test.py under the S1 lock).**
- s3f2 (`OUT\S1-f1.html` = A2-all24 + 130): the save had not landed after 180 s, and 130 served 0 fibers.
- s3d1 (same build, `S1W\probe-s3step.js` wraps `rt.stepBackgroundThreads`) shows why. At the lobby and after OneConfig closed there were **0 calls** in 70 s, and `_bgVirtualNowMs` was **0**: the background scheduler was never run in that session. A fiber got only the first slice it runs when it is started (`_runBgRunnable`), then nothing more. That is why the save stopped inside `FancyJsonWriter.writeObject` and the kotlinx workers stayed "RUNNABLE" forever.
- Why nothing calls it: in this build the client stepper hangs on `watchCall("net/minecraft/client/Minecraft","runTick(Z)V")`. With 140 jars the runTick compat-mixin code (`T._engine.replace(i,s,...)`) owns runTick. The bridge's frameStart and prepareTick steppers never fired either. With 6 jars none of that applies, which is why A3's save worked there.
- So the cause is a scheduler that never runs, and the round robin is a second problem behind it. The fix needs a stepper that does not depend on any Java method hook. E's `033` (`S1W\pinned\033-bg-threads-progress.json`) is that: a page timer that steps for 4 ms whenever nothing has stepped for 50 ms. It is in the S1/S2 timing builds through E's set, but not in A2-all24.
- s3g1 (`OUT\S1-f2.html` = A2-all24 + 033 + 130):
  - Stepping runs now: 9899 fibers served and the virtual clock at 191 s.
  - The kotlinx workers park: 33 to 36 PARKED, against 2 before.
  - The 7 or 8 RUNNABLE fibers share time evenly (`_bgUse` about 9 to 13 ms each).
  - The save fiber moves (depth 18 > 16 > 15 > 13 > 11) but had not finished at +120 s. The total budget (4 ms per 50 ms) is too small.
- `131` (`S1W\recipes3\131-S3-bg-idle-time-steps.json`, on top of 033) also steps background threads in the browser's idle time. It uses `requestIdleCallback`, takes up to 10 ms a call within `timeRemaining()`, and has a 100 ms timeout so it still runs on busy frames. Frames are not delayed, because it only uses time the browser reports as idle. Test s3h1: `OUT\S1-f3.html` = A2-all24 + 033 + 130 + 131.
- **s3h1 result: the save lands.**
  - About 6 s after the close, the file still had `customSettings:false` and the save fiber was at depth 17.
  - 5 s later the fiber was done, and IndexedDB and the Java-side file had `"customSettings": true`. It stayed true at every read up to +230 s.
  - At the end, 36 fibers were PARKED and 3 RUNNABLE (59 RUNNABLE before the fix).
  - Hand-off: `ready-bg-fairness.txt`.
- Left open: c2me-urgent, c2me-worker-0 and one DefaultDispatcher worker stay RUNNABLE and take most of the background time. They look like polling loops that do not park. That is the next step for background speed. Start-up timing with 033 + 130 + 131 is not measured yet.

## Shipped in S3 (ready files in this folder)
- `100` (design 1) and `110` (2b): `ready-compiled-calls-and-parent-reuse.txt`.
- `033` + `130` + `131` (background threads; the OneConfig save lands at 140 jars): `ready-bg-fairness.txt`.
- Not shipped: `120` (no effect).
