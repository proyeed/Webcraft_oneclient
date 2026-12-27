# S11: start-up freezes in b93-12 (the S10 countdown stops counting) (item it_183dde93)

Written 2026-12-27, about 1:36 PM PST (Get-Date). `S11` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S11-startup-freezes`.
**Static work only. No browser run** (JJ is online and the only tester). No Desktop file was written or changed.
Recipe numbers start at 290 (conductor correction: 270-272 and 280 are taken). The only recipe, 290, targets `boot:4` only, so it cannot overlap NET1-280 (`jvm:js_translator.js`, `function ia(e,t)`) or B93-12's 271/272 (both `jvm:js_translator.js`).

## 1. Short answer

- JJ is right: the timer stops because the page's main thread is blocked. S10's countdown is a `setInterval(1000)` on that thread, so it cannot run while the thread is busy. Nothing else queued on the page can run either (worker messages, IndexedDB callbacks, the canvas present).
- **The biggest freeze, by far, is one block of about 100 s on our PC that covers the end of resource pass 1 and all of "Building the menu".** After F5 it lasts about 70 s. At Chromebook speed (S6's 4x), that is about 6-7 minutes cold and 4-5 minutes after F5 with a frozen timer.
- The second is the Mixin weave during "Compiling mods". It is one synchronous job of about 27 s cold and 20 s after F5 (S7 section 4 found it has no `await`).
- **Both blocks run inside the game's own Java code paths**: the TeaVM-compiled Webcraft main loop and the translated Minecraft and mod code, and the translator's synchronous weave. A recipe cannot split them safely without a browser run (section 4). So this round cuts no start-up seconds. Its changes are these:
  - **Recipe 290, clock part:** the countdown now keeps ticking through any freeze. Its digits are CSS transform animations, which the browser's compositor thread runs while the main thread is blocked. During "estimating" it shows the time since page open in the same way.
  - **Recipe 290, logger part:** a `[S11] stall` Console line for every main-thread block over 200 ms, with its step and the Console lines inside it. At the lobby, a `[S11] stall summary` line gives the total and the top 5. One run of JJ's then gives exact, ranked numbers, including on his own hardware.

## 2. Ranked stalls, with evidence (our 140-jar runs, full CPU speed, this PC)

**How the blocks were measured.** No old log has a main-thread heartbeat. The CDP driver (`CHK-b90-4\tools\p4-run.py`) stamps every message with the time it arrives. The server worker's Console messages arrive twice:
- once directly from the worker's own DevTools target, on time;
- once as a `log-info [worker] ...` Log entry. Chrome hands that copy to the page's main thread as a task.

When the page copy arrives D seconds after the direct copy, the page's main thread ran no task for about D seconds. The tool is `S11\tools\relay_stalls.py`: it matches each relayed line with the most recent identical line before it. `S11\tools\gaps.py` lists the largest gaps between Console lines and between logged frames.

| rank | where (S10 step) | cold start | after F5 | evidence |
|---|---|---|---|---|
| 1 | end of "Loading resources, pass 1" + all of "Building the menu" | **103-106 s** (from about 90 s to the title at 190-196 s) | **68-78 s** | `relay_stalls.py` on 4 runs: chk1 (`CHK-b90-4`) 103.4 / 68.1 s, chk5 (`CHK-b90-5`) 106.2 / 68.2 s, lo6 (`LO1-leftout-mixins`) 103.9 / 77.7 s, r10 (`R010-v29-switchoffs`) 106.0 / 75.1 s. Each held worker line (e.g. `[mods] Mixins into net/minecraft/server/MinecraftServer fit Mojang's bodies` at 90.1 s, `[mods] server mixin timing` at 97.6 s, E-033 at 101.7/107.0/153.9 s) reaches the page in one burst at the title frame (chk1: 193.5 s, frame 15). Frames: `frame 0` at 82.7 s, `frame 15` at 193.5 s, so 15 frames in 111 s. |
| 2 | "Compiling mods" (client Mixin weave) | **26.5 s** (setup 7.2 s + apply 19.4 s, chk1) | **20.0 s** (8.3 + 11.7 s) | `[mods] client mixin timing:` lines. S7 section 4: setup and apply loops run with no `await`. S10 section 6 already notes the box freezes here. |
| 3 | "Loading resources, pass 2" | not one block: no held relays over 1 s | same | 160 frames in about 104 s (frames 17-176, 195.4-298.9 s), so about 0.65 s per frame on average. Some single frames are likely over 200 ms; their sizes are not in any old log. 290's logger will list them. |
| 4 | "Starting Minecraft" (constructor, bootstrap, 36-56 s) | not measured | not measured | No worker line was in flight then, so the relay method sees nothing. 290 will measure it. |

**What runs inside block 1** (chk1, page Console lines between 90 and 193 s; `gaps.py`):
- pass 1 ends at 96.9 s (`Resource reload finished after 38819 ms`);
- OneConfig search corpus (2 s);
- SmartSearch indexing 2440 docs, which ends at 143.4 s after `43362ms`;
- Lithium's BlockStateBaseMixin failure burst, then a 21.6 s silence (166.6 to 188 s, the S6 NPE item);
- PolyPlus lobby screen setup until the title.

The page draws no frame and runs no other task in that time. So the game's main loop does not hand control back to the browser between frames while the loading overlay is up. It keeps going until the title screen.

**Not a cause:** IndexedDB and localStorage writes. S10's history and S8/S9's options hooks are single small writes. The Mixin cache save (`Ie(!0)`) runs once after the weave, and the old logs show no gap after `client mixin timing` that exceeds the next step's own work. The logger will show whether that holds on JJ's PC.

**Caveat on the relay method:** a few worker lines from 8-14 s reach the page only at 84-88 s. But the page ran an idle callback at 44.6 s (`[S3-131] ... 1 time(s)`), which a blocked thread could not do. So relays during the early worker start-up are not a clean measure. I used only the 90-193 s block, whose held lines are server-only text sent after the worker was fully up.

## 3. Recipe 290 (`S11\recipes\290-S11-stall-log-and-live-clock.json`, boot:4, 3 entries)

Source: `S11\tools\s11.js`. Generator: `S11\tools\mk_s11.py`, which drops comment lines, as `mk_s10.py` does. It must come after S7-210 and S10-215, because it anchors on their text.

| id | anchor (count in b93-12's slot 4) | change |
|---|---|---|
| `S11-290-funcs` | `function W(e){var t;` (x1) | inserts s11.js just before it, after S10's code |
| `S11-290-hook` | `(__s10h(e),__s7(e),e.length<400)&&W(e)` (x2, S10's hook) | `(__s11h(e),__s10h(e),__s7(e),e.length<400)&&W(e)` |
| `S11-290-note` | `d.style.whiteSpace="pre-line",d.textContent=t,d.hidden=!1` (x1, in `__s7note` after S10) | `__s11paint(d,t)` in place of `d.textContent=t` |

**Clock that cannot be starved:**
- The note box keeps 3 child spans: text before the time, the clock, and text after it.
- The clock is one digit wheel per place (minutes tens when 10 min or more, minutes, tens of seconds, seconds). Each wheel is a column of digits moved by `transform: translateY` with `steps(n)`. The browser's compositor runs transform animations on its own thread, so they keep moving while the main thread is blocked.
- **Countdown ("about M:SS left"):** each wheel gets a finite iteration count that ends exactly at 0:00 and holds there (`forwards`), so it never wraps to 9:59. When the main thread is free, S10's 1 s tick repaints as before. The wheel is rebuilt only when S10's shown value differs by more than 1.5 s from what the wheel shows (S10's 35% corrections), or when the step type or digit count changes. In the usual 1 s/s case nothing is rebuilt.
- **"estimating time left…" (first start, compile step):** the line gets ` · M:SS since page open`, counting up the same way, so the weave freeze also shows a moving clock.
- **"almost done", "a bit longer", "Start-up took", and S7-only text:** shown as plain text, clock hidden.
- **Accessibility:** the box gets `aria-label` = the full text, and the wheel is `aria-hidden`, so screen readers get "about 4:11 left", not columns of digits.

**Stall logger:**
- **Detection:** `PerformanceObserver` `longtask` (buffered) where supported, which covers Chrome and Chromebooks. Elsewhere, a `requestAnimationFrame` gap check that skips hidden tabs.
- **Per stall over 200 ms:** `[S11] stall <ms> ms at <s> s (long task), step: <S10 step>; Console lines during it: N, first: "...", last: "..."; line before it: "..."`.
  - The step comes from S10's step boundaries.
  - The lines come from a ring of the last 16,384 Console lines with their `performance.now()` times, filled by the hook. Lines starting `[S11]` are not kept.
- **Summary** 3 s after S10 marks the start finished (lobby or title): `[S11] stall summary at the lobby (M:SS after page open, long task): N stall(s) over 200 ms, X s stalled in all (P% of the time); top 5: ...; by step: ...`. Without a lobby, it prints after 30 minutes. The observer and timer then stop.
- **Cost:** 1 `performance.now()` plus 1 short string per Console line (about 25k lines per start). It adds one observer, a 1 s check that stops at the summary, and compositor-only animations. Nothing is turned off, skipped or reordered. It only reads lines the loader already prints and repaints the box S7 already has.

**Offline test (`S11\tools\t_s11.js`, run with `KiroCrew.exe` as Node):**
- Countdown: simulates each wheel's CSS animation and compares the clock text with the true remaining time at 22,151 sample times, for 13 start values (0 s to 50 min, across the 9:59/10:00 change) and for 5 count-up starts.
- Logger: stall line contents and step names (compile, menu, pass 2), the 200 ms threshold, the `[S11]` filter, the summary ranking and totals, and nothing logged after the summary.
- Note box: the text split, no rebuild while the wheel is on time, a rebuild on a jump, the elapsed clock, plain text hiding the clock, and the aria attributes.
- **Result: ALL PASS (22165 checks)** on the source (`S11\t_s11-src.txt`), and on slot 4 from the scratch build (section 5).

## 4. Fixes that would cut the stall seconds (not done: not reachable by a recipe without a browser run)

1. **Block 1 (about 100 s cold, 70 s F5): let the main loop yield every frame while the loading overlay is up.**
   - The frame loop lives in Webcraft's Java (`WebMain`, TeaVM wasm-gc). The `[26.3-web] frame` print is not in any JS script of the build.
   - The fix is to return to the browser (a `setTimeout 0` / `MessageChannel` continuation) after each `runFrame` during `LoadingOverlay`, as it already does on normal screens (pass 2 draws 160 frames).
   - It needs Webcraft's Java source and a source build. Expected effect: the screen and the timer stay live, and worker messages and IndexedDB callbacks flow. Total time stays about the same or drops slightly, because the server worker's messages are no longer held for 100 s.
   - Then the work inside the block becomes visible as separate stalls in 290's log: SmartSearch's 43 s index, Lithium's NPE burst (S6), and the PolyPlus lobby build.
2. **Block 2 (27 s / 20 s): split the client weave** (`ye()` per target class in the translator's Mixin apply loop) into slices of about 50 ms with `await` between them. The order of classes is kept, because each slice continues the same loop.
   - The caller chain from the loader into the weave is synchronous, and the weave's result is read right after (`Ie(!0)`, `restoreCallers()`). So every caller up to the boot promise must become async.
   - S7 already rated this as an engine change. It cannot be checked statically: a wrong `await` gives a half-woven class set, which shows up only in a browser.
   - Expected: no seconds saved (about +1-2% for the yields). The clock and a live "N/1348 classes" would show, and a mid-weave reload could keep the classes saved so far.
3. **Pure work to a Web Worker:** jar inflate and hashing run before the weave and take 0-7 s (`boot: assets 0.9s, engine 6.0s`). After F5 they come from IndexedDB (`warm-boot mod engine hit`). That is not where JJ's freezes are, so it is not worth it before 1 and 2.

The next step is for JJ's next run of b93-13 to send its `[S11] stall summary` line (and the top `[S11] stall` lines). That ranks blocks 1-4 on his own PC, and shows whether the menu block breaks into the parts listed above.

## 5. Check on the b93-12 recipe set (scratch build, not the Desktop)

Command, run from `handover`:
`B90_TAG=S11 B93_EXTRA_PORTS=P1-pruned-injectors\ports python B93-11\tools\build93_11.py B93-3\recipes S11-startup-freezes\scratch\b93-12-s11.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes P1-pruned-injectors\recipes B93-12-lobby-avatar\recipes S11-startup-freezes\recipes`
(b93-12's plain line plus `S11-startup-freezes\recipes` at the end. The Lithium line is the same plus `L1-lithium-blockinfo\recipes`. 290 touches slot 4 only, which both copies share.)

| check | result |
|---|---|
| build rc | 0 (`S11\scratch\build.log`, about 1:13 to run) |
| recipe entries ok / FAIL / skip | **181 / 0 / 1** (`S1-023`, as in b93-12: 178 + 290's 3) |
| S11-290 | funcs `exact x1`, hook `exact x2`, note `exact x1` |
| B93-12's 271 / 272 | both still `exact x1` |
| ports | 644 (same as b93-12) |
| syntax check | `ok 10 scripts` |
| scripts vs b93-12 (all extracted, `S11\scratch\x` vs `B93-12-lobby-avatar\x12`) | only `boot\slot4.bin` (290) and `jvm\js_translator.js` (cache tag `S11-..` only) differ |
| `t_s11.js` on the BUILT slot 4 | ALL PASS (22165 checks), `S11\t_s11-built.txt` |
| recipe file | `S11\recipes\290-S11-stall-log-and-live-clock.json`, sha256 `1EF3FE20840F3BB54A41C7B6D2BFFF931F044346A991C8A7981967AC5004F106` |
| scratch file | `S11\scratch\b93-12-s11.html` (135,120,057 bytes), for checks only. Not a preview: no Desktop copy |

## 6. Untested / limits

- No browser run. Not shown in a real page:
  - the wheels moving during a freeze;
  - the wheels lining up with the text (font metrics: the 1.35em line height of S7's box);
  - the longtask entries' sizes.
- Chrome may hand out longtask entries late, at the next idle moment. The summary waits 3 s for them.
- `shortcut:` during a freeze, the count-up clock shows one minute digit below 10 minutes and wraps from 9:59 to 0:00 if the freeze crosses 10:00 during "estimating". It is corrected at the next free tick. Upgrade: show two minute digits from the start, if JJ's compile ever runs that long.
- `shortcut:` the line ring keeps 16,384 lines. A stall with more lines than that (none so far: about 25k lines in a whole start) reports no "line before it".
- The ranking rests on 4 runs of b90-4/b90-5/LO1/R010 builds on one PC. There is no b93 run with a full log, because JJ is testing. b93's pass-2 changes (S8/S9) may shorten block 1's end on b93.
- No start-up seconds are cut this round (section 4 says why and what would).
