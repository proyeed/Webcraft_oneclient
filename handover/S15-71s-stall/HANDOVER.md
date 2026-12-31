# S15: the single 71.3 s frame callback in JJ's b93-15-lithium start (item it_221a86f9)

Static only, because JJ is online. `S15` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S15-71s-stall`. Log = `C:\Users\JJ\.kiro\crew\uploads\e1a2e3ac9657403ca01f842db35d674e_-1798413400883.log` (JJ's Console, one cold start, no F5). Every "line N" below refers to that file.

## 1. Short answer

- The 71.3 s stall is **one `requestAnimationFrame` callback, WebMain frame 19**. Line 2966 `background work drained at frame 19` is printed by `drainDeferredWork` just before `minecraft.runFrame()`. Line 77849 `frame 19 screen=Screen overlay=LoadingOverlay` is printed by `reportStatus()` after that same `runFrame()` returns. Line 77850 is S11's `stall 71324 ms at 122.8 s`. Every synchronous stack in between ends at `run @ VM897:3 < eval @ VM8:131 < requestAnimationFrame`.
- Inside that one `runFrame()`, the `LoadingOverlay` frame finishes pass 1 and builds the menu, in three parts (section 2). The biggest part is a **main-thread Java loop in mod code, under `Gui.lambda$buildInitialScreens$0`**. It runs from line 41249 to at least line 75107 and steps the background threads from the translator's **loop watchdog `stepTrip`**.
- **Why S13's 295 never fired:** 295 hooks only `Ol`, the stepper that blocking waits use (`Object.wait`, `park`, `sleep`, `yield`). This stall's background stepping comes from `stepTrip` (`_bgSteppingInSpin`), which runs inside a compiled loop's back-edge check. The log has 46 `stepTrip @ VM20:1` frames, all inside the stall window (2933-77850), and **0 `Ol @` frames** anywhere. So the main thread was looping (busy) in mod code, not parked in a Java wait.
- **No exact port is provable from code here.** The log names the looping method only by its compiled tag (`jvm__34356 @ VM43547:195`), and no profile exists. As the brief allows, I ship **recipe 320**: a culprit line with the looping method and the Java stack at 5, 15, 30, 60 and 120 s into any browser task, plus a summary when a task of 5 s or more ends. It changes no mod work.

## 2. What runs in the 71 s callback (log evidence)

Tool: `S15\tools\stacks.py <log> 2933 77850`. Output: `S15\stacks-stall.txt` (94 stacked messages). It lists each warning's synchronous stack, the `jvm__` frame that calls `stepTrip`, and the outermost mod frames. `jvm__29685 < jvm__29840` is the outer mod-compiled pair on 86 of the 94 stacks. Its callers are wasm, then `VM1182/VM52`, then the rAF callback. Below it are two branches:

| order | lines | what | branch (outer frames) | logged times |
|---|---|---|---|---|
| A | 2967-8549 | **end of pass 1 resource reload**: Language Reload, Polydium LazyPipelines, Shader Loader eager, ImmediatelyFast font warning (2972), atlases, Respackopts, ETF/PolyPlus/DetailArmorBar ports, Polytone. Ends `Resource reload finished after 59252 ms` (8509), `Total blocking time: 20705 ms` (8549). | `jvm__29869 < 29840 < 29685`. During it, PolyPlus attempts 6-7 run from another loop that steps background threads: `stepTrip < jvm__25378 < 25377 < 25376 < 31225 < 29869` (3856-6587). | apply on the main thread: fonts 11502 ms, entity_render_dispatcher 8732 ms (8510, 8512). The reload began inside the constructor (line 693), so only its tail is in frame 19. How much of the 20.7 s apply is in frame 19 is **not in the log**. |
| B | 8551-37911 | **OneConfig `Running 10 queued config compat(s)`** (8551): HUD registration, 32 `wWaypoints-Compat ... 'singleWaypointDefaults' not found` warnings, 3 `Keybinds ... unsupported keyboard input`. | `jvm__25749 < 25643 < 31626 < 29869 < 29840 < 29685` | none logged |
| C | 38779-77845 | **menu build**: `Gui.lambda$buildInitialScreens$0` (40415 names it: `asked by net/minecraft/client/gui/Gui.lambda$buildInitialScreens$0`). Under it, **one main-thread loop**: `stepTrip < jvm__34356 < 34355 < 34334 < 34333 < 34328 < 34327 < 34326 < jvm__32174 < $t_L_V_28 < jvm__29961 < 29949 < $t__V_8 < 29893 < 29840 < 29685` (41249-75107, 42 stacks). After it come the PolyPlus menu and PolyCompose ports (75933-77845), ICU stubs, and frame 19's status line. | branch `29893 < 29840` | inside the loop, background work runs: OneConfig `Rebuilt corpus ... took 2364ms` (42902), SmartSearch `Added 0 and updated 0 documents in 10044ms` (42903) |

**The loop in part C makes the background clock run fast.** PolyPlus WebSocket reconnect attempts 8 to 28 (21 attempts, lines 42901-75932) all fire inside this one task. Their logged delays add up to **917.5 s** (37479 ... 31130 ms). Each attempt also runs a Mojang auth that fails (`Services.sessionService is not for mods`), with two long warnings.
- `stepTrip` does this on purpose. When no background thread is runnable and the soonest sleeper wakes within 500 ms, it moves `_bgVirtualNowMs` / `_sleepOffsetMs` ahead by up to 250 ms per check (b93 text: `t>a&&t-a<=500&&(e=Math.min(t-a,250),n._bgVirtualNowMs=a+e,...`).
- So the loop spent most of its checks with **no runnable background thread**. That is a spin. Its exit condition is most likely met by time or by a sleeper, not by work. On desktop this code would be parked or sleeping, and PolyPlus would try about once a minute.
- This is an inference from the delays. The `[S15]` line's "sleepers' clock moved ahead" figure will measure it.

**The `[LAG1]` line 92516** (`long frames 4 worst 71416 ms ... FrameRequestCallback`) is most likely the same frame-19 callback, reported late:
- The tab was hidden from 194.1 s (77851) to 355.1 s (92496).
- The LAG1 windows in between show 0 browser frames (81860, 84574, 88213, 88216).
- S11 reports only one stall over 2 s (77850, 78768).

This is an inference: LAG1 does not print the entry's start time.

## 3. The fix shipped: recipe 320 (culprit line)

`S15\recipes\320-S15-long-task-culprit.json` (sha256 `CF67AF3F...9585200E`), generator `S15\tools\mk320.py`. It has 5 entries on `jvm:js_translator.js`, each `exact x1` on the b93-15 text:

| id | anchor | change |
|---|---|---|
| `S15-320-helpers` | `function tu(e){var t=bn;return Vt(Ft(e),e,t?eu(t):null)}` | adds `__s15mk` / `__s15st` before it, at module depth 1. `scope.js` on the built file confirms that `__s15mk`, `__s15st` and `tu` are all visible at `stepTrip` (`S15\scope-built.txt`). |
| `S15-320-trip` | `stepTrip(n,e,t,a,r){var i=n.stepLimit||2e7;` | on a realm's main thread (`!n._bgActiveFiber`), calls `__s15.trip(a)`. `a` is stepTrip's own meta (`cls`, `m`, `modId`), so the looping method is named directly. |
| `S15-320-bg-start` / `-bg-end` | around stepTrip's `stepBackgroundThreads(4)` | adds the ms spent stepping background threads to the current task's total |
| `S15-320-clock` | `n._bgVirtualNowMs=a+e,` | adds stepTrip's sleeper-clock advance to the task's total |

What it prints, at most 200 lines:
- `[S15] one browser task has run 5.0 s (from 122.8 s after page open); looping now in <class.method> (mod <id>); main-thread Java stack: <up to 14 frames>; so far: background threads X s, sleepers' clock moved ahead Y s`. The same line comes again at 15, 30, 60 and 120 s.
- `[S15] long browser task: at least N s from T s (K loop checks; background threads X s; sleepers' clock moved ahead Y s); time by looping method: A.m 40.1 s, B.n 12.0 s, ...`. It is printed from a microtask right after the task's script returns, for tasks of 5 s or more.
- `[worker]` is added in the server worker realm.

How a task is measured:
- A "task" starts at its first loop check and ends when its script returns. So the 5 s mark is "5 s after the first loop check", which can be later than the callback's real start.
- A callback with no compiled mod loop and no loop checks (pure wasm) is not caught. `[S11]` and `[LAG1]` still time those.

Cost and safety:
- **Per loop check:** one `performance.now()` and one `Map` update. The key is cached on the meta object.
- **Per mark:** one `tu(24)` stack walk.
- **Nothing is skipped, reordered, capped or switched off.** stepTrip returns the same limits and moves the clock the same way. The offline test checks both.
- **Saves 0 s by itself.** Its job is to name the loop in part C, so the next item can port it to a real wait.

## 4. Checks

**Scratch build** of b93-15-lithium's line from B93-15 section 3, plus `S15-71s-stall\recipes` at the end:
- Settings: `REAPPLY_TAG_MODE=jvm`, `B90_TAG=S15L`, `B93_EXTRA_PORTS=P1-pruned-injectors\ports;NET1-polyplus-connection\ports`. The free-memory check showed 9.4 GB before the build.
- Log: `S15\scratch\build.log`.
- Results: rc 0, 205 recipes, **204 ok / 0 FAIL / 1 skip** (`S1-023`, the same skip as b93-15), 645 ports, `syntax check: ok 10 scripts`, cache tag `wc-4b3c8a4896`.
- The HTML (135,152,225 bytes, sha256 `AE85E5C9...DCD68843`) and its extract were deleted after the checks. No Desktop file was written.

**Offline tests**, `S15\tools\t320.js` run with KiroCrew.exe as Node:
- On the recipe applied to b93-15's `x15L` translator: **ALL PASS, 25 checks** (`S15\t320-src.txt`). The checks cover:
  - anchors x1, and the whole patched translator parses;
  - the 5 s and 15 s lines name the looping method, mod and Java stack;
  - stepTrip's step limit and clock advance are unchanged;
  - the end line has the total, per-method split, background time and clock advance;
  - a 3 s task prints nothing;
  - background-fiber loops print nothing;
  - a new task starts a new clock.
- On the built translator: **ALL PASS, 20 checks** (`S15\t320-built.txt`).
- S13's `t_s13.js` on the built translator: ALL PASS (8 checks), so 295 is untouched.

## 5. Expected seconds saved on JJ's PC, and what is unproven

- **Recipe 320: 0 s.** It is a log line.
- **The prize, once 320 names the loop:**
  - Part C is the long piece: lines 41249-75107, covering 21 of the 23 stacked reconnect cycles. If the loop is a spin that desktop runs as a park or wait (for example a Kotlin `runBlocking` event loop, or a `while (!done)` poll), a port to a real wait or a yielding fiber gives the same result.
  - That port would stop the 19 or so extra PolyPlus reconnect and auth cycles from running inside the frame. It would also let the browser paint between steps.
  - My estimate is **10-30 s off the freeze**, and the menu screen appears as soon as the waited-for work is done. Unproven, because the log has no timestamps inside the task.
- **Part A (reload apply, up to 20.7 s) and part B (OneConfig compat):** these run on the main thread on desktop too. No port moves them, and I am not proposing one.
- **Unproven:**
  - which Java method `jvm__34356` and the part A loop `jvm__25378` are;
  - how the 71 s splits between parts A, B and C;
  - that LAG1 line 92516 is the same callback;
  - that the clock advance comes only from stepTrip (the engine's future-wait `blockUntil` can also move it, and 320 does not count that).

**Next step:** JJ, or an offline run, copies the `[S15]` lines from one cold start of a build that has 320. The `looping now in` name at 5 s is then the method to port.

Skipped or not checked: no browser run; the timing of 320's per-check cost in a real start was not measured.
