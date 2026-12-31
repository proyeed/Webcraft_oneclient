# S16: Lithium `RandomTickingSectionDataHelper.naiveInitializeData` in the b93-22 start-up freeze (item it_9de777b0)

Worker: kirocrew-worker, 2026-12-27, 6:45-7:30 PM PST. `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S16-lithium-section-init`.
No Desktop file and no other task's folder was edited. Lithium and every other mod run unchanged; nothing is skipped, stubbed or switched off.

## 1. Result

| | s16b: b93-22-lithium as shipped | s16d: b93-22-lithium + recipe 420 |
|---|---|---|
| page | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22-lithium.html` (read only) | `S\build\webcraft-v31-preview-b93-22-lithium-s16.html` |
| PolyPlus lobby (`PolyPlusLobbyScreen`, no overlay, `showing: 1`), cold | **296.8 s** | **215.6 s** |
| the lobby-build long task ([S15]) | `at least 87.1 s from 75.1 s ... background threads 44.1 s` | `at least 44.4 s from 72.6 s ... background threads 4.0 s` |
| [S15] label `naiveInitializeData` | 33.2 s | 30.2 s (see 2c: the label is not the method's own time) |
| **naiveInitializeData's own code** (CPU profile, outside background stepping) | **0.53 s** | **0.48 s** |
| background threads run from inside naiveInitializeData's loop | **19.8 s** | **2.9 s** |
| all background stepping from loop trips in the lobby-build task | 43.1 s | 4.1 s |
| `sdfPixels` in the task (walksy SDF runs on a background thread) | 21.6 s | 4.3 s |
| Console `error` lines | 1138 | 103 |

The new [S15] line (s16d, `S\logs\s16d.console.log` at 119.4 s):
`[S15] long browser task: at least 44.4 s from 72.6 s after page open (4650 loop checks; background threads 4.0 s; sleepers' clock moved ahead 7.6 s); time by looping method: ...RandomTickingSectionDataHelper.naiveInitializeData(...) (mod lithium) 30.2 s, org.lwjgl.stb.STBTruetype.sdfPixels(...) 4.3 s, ...FontSet...quick-pack$fastSelectProviders 3.7 s, ...ModMenuCompat.postLoad$lambda$0 3.1 s, ...`

T22's t22L (another time, other load on the PC) had `at least 78.9 s from 66.0 s ... naiveInitializeData 46.1 s`. Both S16 runs were on this PC within 25 minutes, with the CPU profiler on (2 ms sampling) in both, so s16b vs s16d is the fair comparison.

## 2. Cause, measured

### 2a. What Lithium does
Lithium 0.25.3 (`decompiled_src\lithium-fabric-0.25.3+mc26.2\src\...\RandomTickingSectionDataHelper.java`): for each `LevelChunkSection` it loops over 4096 blocks, `states.get(x,y,z)`, `lithium$getAllFlags() & RANDOM_TICKING_FLAG_MASK`. PolyPlus's `LobbyScene.populate` builds one `LevelChunkSection` per snapshot section (stack in t22L: `naiveInitializeData < LevelChunkSection$1BlockCounter.lithium$handleAfterCounting < ...recalcBlockCounts < LevelChunkSection.<init> < LobbyScene.populate`). So the method is called thousands of times in a row, each call with 4096 back-edges.

### 2b. What Webcraft did with it
The translator puts a back-edge counter in every compiled loop. At the first trip of each call (1024 back-edges, `H.stepFirst`) it calls `H.stepTrip` (`S\src\jvm_js_translator.js`, b93-22-lithium). `stepTrip` runs `n.stepBackgroundThreads(4)`, about 4 ms of the interpreted background threads (other mods' threads: OneConfig, walksy fonts, SmartSearch, ...), whenever background work exists. The trip counter restarts with every call. So **every naiveInitializeData call ran ~4 ms of other mods' background work**, and the 4096-block loop itself takes well under 0.1 ms.

Profile evidence (`S\logs\s16b-start.cpuprofile`, tools `S\tools\prof_under.py`, `prof_win.py`):
- naiveInitializeData's compiled function (`jvm__34003` in that run; caller chain `jvm__33987` = handleAfterCounting, `jvm__33986` = the wrapOperation) had **20,339 ms** on the stack: **19,806 ms under `stepTrip` -> `stepBackgroundThreads` -> `Sa`** (the background interpreter), and **534 ms** of its own (523 ms self, the rest array allocs). The block lookups are inlined into it by V8.
- Starlight's `handleEmptySectionChanges` loop (`jvm__36032`, 4-arg virtual call) had the same shape: 19.4 s, nearly all under `stepTrip`.
- In the 75-160 s window, 43.1 s of the 85 s on the main thread was background stepping from loop trips.

### 2c. Why [S15] still says "naiveInitializeData 30.2 s" after the fix
S15 (recipe 320) charges the time between two loop checks to the method that made the later check. In the lobby build, naiveInitializeData makes nearly all checks, so the rest of the lobby build between them (NBT/codec decode of the snapshot, section and light setup, engine exceptions: `takeStackTrace` + `decorateException` about 7 s in s16b) is charged to it. The profile shows its own code at 0.48 s in s16d. The remaining ~40 s of that task is the lobby build's other main-thread work; it is not Lithium.

## 3. The fix: `S\recipes\420-S16-trip-bg-step-pacing.json` (1 entry, `jvm:js_translator.js`)

sha256 `FBCF79F910364FD0DE2ADC8826C45A93BF405F4966D97749C5EC3A3B8DECF4D1`; generator `S\tools\mk420.py`.

| id | anchor (b93-22, x1) | change |
|---|---|---|
| `S16-420-trip-bg-step-pacing` | `if(!n._bgActiveFiber&&!n._bgSteppingFromMain&&!n._bgSteppingInSpin&&n.hasBackgroundWork()){var s=kc.nowMs()-t;n._bgSteppingInSpin=!0;` in `stepTrip` | A loop trip still steps background threads when **this call's loop has run 2 ms or more** (long loops and spin-waits behave exactly as before), or when **16 ms have passed since the last trip that stepped them**. Otherwise the trip skips the stepping. Prints once: `[S16] background threads are stepped from short main-thread loops at most once per 16 ms (a loop running 2 ms or more steps them as before)`. |

- Nothing else in `stepTrip` changes: the S15 `trip(a)` call, the step limit, the loop time budget and the next-trip arithmetic are as before.
- Background threads keep running: in every main-thread wait (`Ol`), between frames, and from loop trips at up to about 4 ms per 16 ms (about a quarter of the main thread) instead of 4 ms per short call. On desktop those threads run on other cores; here they share one thread, and the main thread no longer gives them almost all of its time during a burst of short calls.
- Scope: shared code, so it applies to every short loop called many times in a row (Starlight's included), not only Lithium's.

## 4. Build

- Command (from `handover`): `SRC3_OUT=S\build\webcraft-v31-preview-b93-22%s-s16.html`, `SRC3_EXTRA_DIRS=S\recipes`, `SRC3_TAG=S16-B93-22`, `python SRC3-b93-source-190\tools\build22.py lithium` (the b93-22 Lithium line: stock `B8-b93\build\stock-b93-ota.html`, the same recipe dirs, + `S\recipes`).
- Log: `S\build\build.log`. **recipes ok 238 / FAIL 0 / skip 1** (`S1-023`, as b93-22). b93-22-lithium was 237/0/1; the one new entry is `S16-420-trip-bg-step-pacing ... exact x1`. Ports 646. `syntax check: ok 11 scripts`.
- Output: `S\build\webcraft-v31-preview-b93-22-lithium-s16.html`, 135,206,473 bytes, sha256 `82B821EEE0515E13ECEAE57C074BE420537CCBD312C5DEEBCF10B28A1E23F159`, cache key `d2761b10ba84c599df30e1b76011d7c0_6afbb67084a3ec67_sound` (a different key from b93-22-lithium's, so it starts cold).
- For the conductor's next build: add `S16-lithium-section-init\recipes` after the b93-22 line (both plain and Lithium; the anchor is translator code, in both copies). Not built for plain here.

## 5. Runs (T22's harness copied to `S\tools`; own headed Chrome, own `--user-data-dir` `S\prof-<tag>`, clean storage, deleted after; watcher on every run)

| run | page | result | logs |
|---|---|---|---|
| s16a | b93-22-lithium | **void**: stopped by the conductor at 6:48 PM (1.2 GB free, newest of 3 browsers) | `S\logs\s16a-stopped.*` |
| s16b | b93-22-lithium (baseline) + CPU profile | lobby 296.8 s, watcher rc 0 | `S\logs\s16b.stdout`, `s16b.console.log`, `s16b-start.cpuprofile`, `S\shots\s16b-lobby0.png` |
| s16c | S16 build | **void**: locked.py RAM floor at 19:10 (1.1 GB, 3 browsers). Partial: the lobby-build task was 44.1 s with 3.7 s background (vs 87.1 / 44.1) | `S\logs\s16c-stopped.*` |
| s16d | S16 build + CPU profile, 141 jars (`seeded 141 jars`), cold | **lobby 215.6 s**, watcher rc 0 | `S\logs\s16d.stdout`, `s16d.console.log`, `s16d-start.cpuprofile`, `S\shots\s16d-lobby0.png` |

s16c and s16d started only with at most one other test browser running and 7 GB or more free (my own wait loop before `p4go.py`), per the 6:54 PM rule. All profile folders are deleted (`Test-Path` False).

## 6. Not fixed here, seen in both runs

- **quick-pack's font loops hit the 12 s JVM loop time budget** (`JVM loop time budget exceeded in ...FontManager...quick-pack$fastFinalizeProviderLoading` / `FontSet...fastSelectProviders`), followed by one `Resource reload failed, restoring` in pass 2. s16b: 214 such lines, reload failed at 248.3 s. s16d: 34 lines, reload failed at 170.6 s. T22's t22L had none, so it depends on how loaded the PC is.
- Likely cause, from the code (not proven by a run): `stepTrip` measures the loop's elapsed time including the background-thread time stepped inside its own trips. So a long mod loop is charged for other mods' work against its 12 s budget. This is a separate line (quick-pack, the loop budget). Recommendation: a follow-up item that leaves the background-step time out of the budget clock (recipe 421 or the quick-pack owner's number).
- The lobby build's other ~40 s of main-thread work (2c) is not Lithium's and is not touched here.

## 7. Not checked / risks

- No offline unit test of the recipe. The two browser runs are its test. The skip branch only lowers how often background threads are stepped from short calls; it does not touch waits.
- Risk: a main-thread loop that spins on work done by a background thread, in calls shorter than 2 ms each, now gets that thread stepped about every 16 ms instead of every call. No such stall or hang showed in s16d (lobby reached, nothing new in the error lines).
- Plain b93-22 + 420 was not built or run. F5 / warm start was not run.
