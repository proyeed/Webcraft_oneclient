# FPS1: b93-23 lobby at 15-22 FPS - cause and fix (item it_b3fddf3d)

Written 2026-12-27, updated about 9:45 PM PST. `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FPS1-b93-23-lobby-fps`, `H` = `...\webcraft-goal\handover`.

## 0. Summary

- **Cause:** the translator gives every `java.lang.Thread` it builds the same id, `2n`. All 9 `Thread.<init>` variants set `this._id=2n`, and `_startBgThread` only replaces an id that is missing or `1n`. Each background fiber is keyed by `Number(a._id)`, and `java.lang.ThreadLocal` stores values per fiber id. So every started background thread shares one ThreadLocal slot: kotlinx `DefaultExecutor`, PolyPlus's shaded `DefaultExecutor`, the `DefaultDispatcher-worker-N` threads, `PolyCompose Warmup`, `OneConfig Class Preloader` and others.
- **Effect:** kotlinx's `ThreadLocalEventLoop` then hands one `EventLoop`, and its unconfined `ArrayDeque`, to several fibers. The scheduler preempts fibers by step count, so two of them can interleave inside `removeFirst` (between its `isEmpty()` check and its `size--`). The deque's size then goes negative, and every later `addLast` throws `Deque is too big.` The PolyCompose lobby scene cancels, gets discarded and is rebuilt about 2.3 times a second for the rest of the stay. That gives 15-22 FPS and lobby buttons that do not react.
- **Why b93-23 shows it:** patch 190 starts faster (one resource load), so OneConfig Search's third corpus rebuild and the lobby's Compose coroutines now overlap (section 3). The bug is in the release translator, and it is timing-dependent. b93-24, which starts faster still, hit it on the plain page too (T24 VERDICT).
- **Fix:** recipe 440 gives each started thread its own id, as a JVM does. No mod, mixin, OneConfig Search rebuild or PolyPlus task is switched off, delayed or skipped. All three corpus rebuilds still run in proof run p2, the third one inside the live lobby at 300.5 s.
- **Proof p2** (b93-23-lithium + 440, cold start, 140 jars + stand-ins, 10 min lobby): **0** scene failures, **0** CompletionHandlerException, **0** CoroutinesInternalError. Lobby FPS 35.2-55.4 (average 47.9; 45-55 after the first 3 min). Cold lobby at 161.3 s, with **1** `Reloading ResourceManager`.
- **Proof p3** (plain b93-23 + 440, cold start): the lobby Settings button (800,20) **opened `OptionsScreen`** at 255.5 s, and Escape returned to the lobby. 0 scene failures over the 5-minute lobby.

## 1. Recipe 440 (the fix)

`F\recipes\440-FPS1-unique-thread-ids.json` (sha256 `69AA076D1D1F8155A3D2606EE8F5F7F59F5060C05DDE4426512E1CCB685D055B`). Two entries, both target `jvm:js_translator.js`, both `exact x1`:

| id | anchor | change |
|---|---|---|
| `FPS1-440a-thread-unique-id-at-start` | `a._bgStarted=!0,a._id&&1n!==a._id\|\|(a._id=BigInt(this._bgNextId++));` in `_startBgThread` | The constructor's `2n` placeholder now also counts as "no id yet". The thread gets the next unique id when it starts, as `1n` and missing ids already did. |
| `FPS1-440b-thread-ids-from-3` | `_bgThreads:[],_bgNextId:2,_bgActiveFiber:null` | The id counter starts at 3, so no new thread or pool worker gets 2, the constructor's placeholder (1 is the render thread). |

Pool workers from `_runBgRunnable` already took `_bgNextId++` and are unchanged, apart from starting at 3.

Recipes 440a/440b are the only change to b93-23. Diagnostic recipes 449d/449e/449f (`F\diag\`) and the earlier 440 drafts were for diagnosis only. They are not in the fixed pages and must not ship.

## 2. Builds (fixed b93-23)

Built from `H` with SRC3's script and stock, plus one recipe dir:

```
$env:SRC3_STOCK = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;F\recipes"
$env:SRC3_TAG = "FPS1-440"
$env:SRC3_OUT = "F\build\webcraft-v31-preview-b93-23-fps1%s.html"
python H\SRC3-b93-source-190\tools\build22.py lithium  > F\p440L\build.log
python H\SRC3-b93-source-190\tools\build22.py plain    > F\p440\build.log
```

| | lithium | plain |
|---|---|---|
| file | `F\build\webcraft-v31-preview-b93-23-fps1-lithium.html` | `F\build\webcraft-v31-preview-b93-23-fps1.html` |
| bytes | 134,726,830 | 134,726,830 |
| sha256 | `FD98A13732CA2AF78117EEBF3013E4E8D0201C3BE8DB140093FF8275F0C189A3` | `4C63651F6A9409338635A1E05B95429CD74BD2390E5229442F74A8DCE827050E` |
| recipes | 243, `FPS1-440a/b exact x1`, `syntax check: ok 11 scripts` | same |

## 3. Evidence

**The symptom appears on b93-23 only** (count of `Compose scene for PolyPlusLobbyScreen failed and has been discarded` lines):

| run | page | lines | stay FPS |
|---|---|---|---|
| T23 t23L | b93-23-lithium | 1518 | 17.1-22.3 |
| T23 t23P | b93-23 plain | 1321 | 39.0 before the first failure, then 14.5-21.3 |
| FPS1 d1 | b93-23-lithium + diag | 473 | 18.0-28.6 |
| FPS1 p1 | b93-23-lithium + an earlier wrong 440 draft (it never fired) | 1404 | 18.7-26.4 |
| T22 t22L/t22P, T21 t21b | b93-22 / b93-21 | 0 | 41-56 / 52-56 |
| **FPS1 p2** | **b93-23-lithium + 440** | **0** | **35.2-55.4 (avg 47.9)** |

**Cause chain.** In d1 and d2, diag 449d prints each throwable's cause and `_stackTrace`. From `F\logs\d2.console.log`, line at 216.7 s:

```
CompletionHandlerException ... for StandaloneCoroutine{Cancelling}
  at JobSupport.notifyCancelling < ... < CancellableContinuationImpl.resumeUndispatched < EventLoopImplBase$DelayedResumeTask.run
     < EventLoopImplBase.processNextEvent < kotlinx.coroutines.DefaultExecutor.run
caused by IllegalStateException: Deque is too big.
  at kotlin.collections.ArrayDeque.ensureCapacity < addLast < kotlinx.coroutines.EventLoop.dispatchUnconfined < resumeUnconfined < ...
```

`javap` output (`F\work\ad.txt`, `el.txt`, `de.txt`; kotlin-stdlib 2.4.21 and kotlinx-coroutines-core 1.11.0 from fabric-language-kotlin-1.14.2) shows the following:
- `ensureCapacity` throws only when `size()+1 < 0`.
- `size` drops only in `removeFirst`, behind an `isEmpty()` check, so the size can only go negative through two loops interleaving on one deque.
- `DefaultExecutor.run` starts with `ThreadLocalEventLoop.setEventLoop(this)`.

**Shared thread id.** In d3, diag 449f logs each thread start and end (`F\logs\d3.console.log`):

```
36.7 [FPS1T] fiber "DefaultDispatcher-worker-1" target=org/polyfrost/polyplus/libs/coroutines/scheduling/CoroutineScheduler$Worker id=2
36.8 [FPS1T] fiber "DefaultDispatcher-worker-1" target=kotlinx/coroutines/scheduling/CoroutineScheduler$Worker id=2
38.5 [FPS1T] fiber "kotlinx.coroutines.DefaultExecutor" target=kotlinx/coroutines/DefaultExecutor id=2
38.8 [FPS1T] fiber "org.polyfrost.polyplus.libs.coroutines.DefaultExecutor" ... id=2 liveDefaultExecutorFibers=1
```

- Every started thread had `id=2`.
- The release translator (copy in `H\SRC3-b93-source-190\diff\translator.stock.js`, used by b93-22, b93-23 and b93-24) has `this._id=2n` in all 9 `Thread.<init>` variants.
- `ThreadLocal.get/set` key on `p._bgActiveFiber.id`.
- d3 itself showed no failures, because its logging changed the timing. That is expected for a race, and it is why I did not use d3 as proof.

**Timing (why b93-22 hid it).** The third corpus rebuild against the time the lobby was ready:
- t22L: 191.7 s / 224.2 s (behind the loading screen)
- t23L: 218.2 / 177.7
- d1: 195.9 / 157.8
- p2: 300.5 / 161.3 (in the lobby, with no failure after 440)

**Earlier wrong leads, ruled out by data:**
- The source engine's code generation: b93-23's server FPS after F5 was 36-50, against b93-22's 35-40.
- Executor-drain re-entry: 449e showed that `fa` never ran.
- Inline thread start: the first 440 draft never fired in p1.

## 4. Proof run p2: b93-23-lithium + 440 (cold start, 10 min lobby)

- **Page:** `F\build\webcraft-v31-preview-b93-23-fps1-lithium.html`.
- **Mods:** all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`).
- **Browser:** headed Chrome with its own profile `F\prof-p2`, clean at the start and deleted after (`Test-Path` False).
- **Gate:** >=7 GB free, at most 1 other test browser, at most 1 held lock, plus the locked.py 10 s recount.
- **Logs:** `F\logs\p2.stdout`, `p2.console.log`, `p2.mem.tsv`. Shots: `F\shots\p2-lobby.png`, `p2-lobby5.png`, `p2-lobby10.png`.

| count over the whole run | p2 |
|---|---|
| `Compose scene for PolyPlusLobbyScreen failed and has been discarded` | **0** |
| `failed 3 times without a good frame in between; closing it` | **0** |
| `Deque is too big` / `CompletionHandlerException` / `CoroutinesInternalError` | **0 / 0 / 0** |
| `Reloading ResourceManager` | **1** (44.2 s); `A11/S8: 4 extracted resource pack(s) in the first resource load` at 34.3 s |
| page navigations / `WebGPU failed` / renderer crash | 1 / 0 / 0 |
| cold start to the PolyPlus lobby | **161.3 s** |
| lobby RAF-FPS every 30 s (229-830 s) | 35.6, 37.7, 38.1, 38.8, 35.2, 45.5, 53.7, 51.8, 54.5, 51.2, 51.9, 55.4, 48.3, 48.8, 52.9, 47.4, 53.8, 50.9, 50.9, 55.2 |

The first 2.5 min after the lobby appears (35-39 FPS) overlap the second and third OneConfig Search rebuilds (212.4 s and 300.5 s, the third taking 7 s). Those rebuilds are the mod's real start-up work and were left alone.

Comparison (same PC, headed, real GPU):
- b93-21 plain, before F5: 52-56
- b93-22 lithium, after F5: 41-56
- b93-23 lithium, before F5: 17-22
- **b93-23 + 440 lithium, before F5: 35-55, and 45-55 once start-up work ends**

## 5. Fold-in for b93-24 / b93-25

Add `H\FPS1-b93-23-lobby-fps\recipes` as the **last** extra recipe dir, after the build's own dir:

```
b93-24:  $env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B24-b93-24-build\recipes;H\FPS1-b93-23-lobby-fps\recipes"
b93-25:  $env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes"
```

- The only file is `440-FPS1-unique-thread-ids.json`. Expected build log lines: `ok   FPS1-440a-thread-unique-id-at-start jvm:js_translator.js exact x1` and `ok   FPS1-440b-thread-ids-from-3 jvm:js_translator.js exact x1`.
- Overlap check: no recipe in `B25-b93-25-build\recipes` (385, 411, 420, 430, 450), in `SRC3\recipes` or in any other `handover\*\recipes` dir contains `_bgStarted`, `_bgNextId` or `_startBgThread`, so the anchors stay unique. I have not built b93-25 + 440 myself.
- Do **not** copy `F\diag\*.json` (449d/449e/449f).

## 6. Proof run p3: plain b93-23 + 440 (cold start, Settings click, 5 min lobby)

- **Page:** `F\build\webcraft-v31-preview-b93-23-fps1.html`. Same jars, stand-ins and gate as p2, profile `F\prof-p3` (deleted after).
- **Logs:** `F\logs\p3.stdout`, `p3.console.log`. Shots: `F\shots\p3-lobby.png`, `p3-set1.png`, `p3-lobby5.png`.
- **Cold start to the lobby:** 195.4 s.
- **Settings click:** after consent, setup and tour were cleared, `clicked 800.0 20.0` at 249.2 s. At 255.5 s `PROBE {"screen": "net/minecraft/client/gui/screens/options/OptionsScreen", ...}`, so **Options opened**. Escape returned to `PolyPlusLobbyScreen` at 260.5 s.
- **5-minute lobby (260-561 s) and whole-run counts:** `Compose scene ... failed and has been discarded` **0**, `failed 3 times without a good frame` **0**, `Deque is too big` / `CompletionHandlerException` / `CoroutinesInternalError` **0 / 0 / 0**, `Reloading ResourceManager` **1**, navigations 1, renderer crash 0. Lobby RAF-FPS every 30 s: 36.3, 36.6, 38.0, 33.4, 39.0, 53.6, 52.7, 48.2, 49.1, 52.8. The stay ended on PolyPlusLobbyScreen.

## 7. Tools

- `F\tools\p4-run.py`: T23's harness plus a `cpuprof:<s>:<name>` step and the diag hooks, which are active only with env `FPS1_CAUSE=1`.
- `F\tools\locked.py`: T23's, plus the gate-race fix. After taking a lock it waits 10 s and recounts the held `browser*.lock` files. If more than 2 are held, it gives its lock back and waits.
- Each run's gate log is in `F\logs\gate-*.txt`.

Not checked: F5 and a second start with 440, a server join with 440, and a b93-25 + 440 build or run.

Risk: a mod that reads `Thread.getId()` before `start()` still sees 2. A JVM gives a unique id at construction. If that matters, the next step is to move the id to `Thread.<init>`.
