# S10: per-device "about M:SS left" start-up countdown; b93-8 + Lithium (item it_2fb80443)

Written 2026-12-27, about 12:25 PM PST (Get-Date). `S10` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S10-countdown`.
**Static only. No browser run** (JJ is online and the only tester; he is testing b93-7-lithium, whose files are untouched: sha256 unchanged, `36E0B0F2...017D` and `018BF5D8...AA7F`).

## 1. What JJ sees

One more line in S7-210's note box at the top of the page, from page open to the title screen, repainted once per second:

```
Loading resources, pass 1 (started 58 s after page open)      <- S7-210's line, unchanged
Start-up: about 4:11 left · now: Loading resources, pass 1    <- new (S10-215)
```

- Step names: `Compiling mods`, `Starting Minecraft`, `Loading resources, pass 1`, `Building the menu`, `Loading resources, pass 2` (only when pass 2 is expected), `Opening the title screen`.
- No data yet: `Start-up: estimating time left… · now: Compiling mods`.
- Estimate used up but step not done: `almost done`, after 30 s at zero `a bit longer`. Never a negative time.
- At the end: `Start-up took M:SS` for 8 s, then the line goes away. The box hides as before when S7's line is also empty.

## 2. How the estimate works (`S10\tools\s10.js`, recipe `S10\recipes\215-S10-startup-countdown.json`)

**Steps and their ends.** All from Console lines the page already sees through the console hook S7-210 uses (`[mods] client mixin timing:`, `Reloading ResourceManager:` #1/#2, `Resource reload finished` #1/#2, `[26.3-web] frame ... overlay=- ` after pass 2), plus `C.titleSeen`, which Webcraft's own `W()` sets. Start = `performance.now()` 0 = page open.
- compile: page open -> `client mixin timing` (download, engine, Mixin weave). Cold/warm is read from that line (`reused 0/` = cold).
- start: -> first `Reloading ResourceManager`. pass1: -> first `Resource reload finished`. menu: -> title.
- pass2 (when expected): -> second `Resource reload finished`. finish: -> first frame with no overlay after it (chk1: 266 s -> 299 s, the 33 s S7 counted inside "to the lobby").
- If pass 2 was expected but has not started 30 s after the title, the start is counted as finished at the title and recorded as "no pass 2".

**Will pass 2 happen?** (S8/S9's findings.) Pass 2 runs when options.txt does not yet hold the mods' extracted packs (fresh profile, or Options.save failing as on b90 before C8-102). So: expected when localStorage `mc:/options.txt` is missing or has no `__mcweb_mod_`; otherwise only when the last start of this build on this device, also with packs saved, still had pass 2. A pass 2 that was not expected adds its two steps when its `Reloading ResourceManager` line comes; the shown number then rises at most 3 s per second.

**Per-device history.** localStorage `webcraft.s10.eta`: per build cache key (`meta minecraft-cache-key`), one `cold` and one `warm` record; plus `cold` (last cold start of any build) and `any`. A record holds each step's ms, its Console line count, a 9-point "time at 10..90% of its lines" curve, and the pass-2 flags. Newest 4 builds kept (a few KB). Choice: this build's warm record, else its cold record, else the device's last cold start (a new build is a cold compile), else the device's last start, else none.

**Estimate, re-made every second.**
- Base per step `B[s]` = the record's ms. A step the record lacks (for example pass 2 after a no-pass-2 start) gets our PC's shape for that step times this device's ratio to it.
- Speed factor `k` = (this start's finished steps) / (their `B`), clamped 0.15..6. So the device's speed *now* rescales all later steps.
- Current step: `max(0, B*k - elapsed)`. When the step's history line curve is smooth (no gap > 35% between deciles) and under 90% of its lines have arrived, it blends in the rate so far: `p` = time fraction for the lines seen, remaining `elapsed*(1-p)/p`, weight `p`. In our logs pass 2 and the menu put ~all lines in their first 5-70%, so the curve test drops them there; compile/start/pass1 use it.
- If the current step runs past its estimate, later steps use `(done + elapsed) / (their B + this B)` instead of `k`.
- **No history at all:** `estimating…` until compile ends. Then our PC's step shape (CHK-b90-4 chk1: cold 34/22/39/97/72/33 s, warm 26/17/37/62/67/21 s) scaled by `this device's compile time / 34 s`. These are ratios only; no number is shown before the device has measured something.
- **Display:** `shown` moves 1 s down per real second (real `dt`, so it catches up after the weave freeze), then 35% of the way to the new estimate; upward moves are capped at 3 s per tick.

**Cost.** One `setInterval(1000)` that does arithmetic on ≤6 steps and sets one `textContent` (through S7's `__s7note`); it stops at the end. Per Console line: a counter and up to 4 `indexOf`, the same work S7's hook already does. Nothing else runs, nothing is turned off, skipped or stubbed; it only reads lines the loader already prints.

## 3. Recipe 215 (boot:4, 3 entries, all `exact`; generator `S10\tools\mk_s10.py`, sha256 `F2D42C68EE20C4A7DDA4D71682BAE48E04B89235DC4BCDE7D8A19878116DFAFF`)

| id | anchor | change |
|---|---|---|
| `S10-215-countdown-funcs` | `function W(e){var t;` (x1) | inserts s10.js (comment lines dropped) before it, after S7/S8/S9's code |
| `S10-215-countdown-hook` | `(__s7(e),e.length<400)&&W(e)` (x2, S7-210's hook) | `(__s10h(e),__s7(e),e.length<400)&&W(e)` |
| `S10-215-countdown-note` | `d&&(t?(d.textContent=t,d.hidden=!1):d.hidden=!0)` (x1, in S7's `__s7note`) | `t=__s10txt(t);` first (S7's text + "\n" + countdown line), and `white-space:pre-line` on the box |

Must come after S7-210 (it anchors on 210's text). Placed last in both command lines.

## 4. Offline test (`S10\tools\t_s10.js`, `S10\tools\t_note.js`)

`t_s10.js` replays the real 140-jar Console logs `handover\CHK-b90-4\logs\chk1.console.log` and `handover\CHK-b90-5\logs\chk5.console.log` (first start + F5 each) through the estimator, with log time x1 (our PC, ~5 min to the lobby) and x4 (Chromebook), a fake localStorage per simulated device, 1 s ticks, and **no ticks during the weave** (setup+apply from the timing line), as in a real page. "No pass 2" pages are the F5 logs cut at the title. Error = |shown − true left| / max(30 s, true left), median over the part after 25% of the start.

Results on the BUILT slot 4 of both copies (`S10\t_s10-b93-8.txt`, `S10\t_s10-b93-8L.txt`, same as on the source, `S10\t_s10-src.txt`). **ALL PASS** on the safety checks (20 runs: never negative, never up more than 3 s in one tick):

| case | PC x1: true time / median err / first number at | Chromebook x4 |
|---|---|---|
| empty device, chk5 first start (shape from chk1, fair) | 5:05 / 5% / 35 s | 20:20 / 5% / 140 s |
| empty device, chk1 first start (circular: shape is this log) | 4:57 / 1% / 34 s | 19:46 / 1% / 136 s |
| F5 after that (history: a cold start) | 3:51 / 16% / 1 s | 15:22 / 17% |
| second F5 (warm history; replays chk5's F5) | 3:59 / 16% | 15:55 / 18% |
| new build, history from the other build | 5:05 / 5% | 20:20 / 5% |
| that build's F5 | 3:59 / 7% | 15:55 / 11% |
| b93-style F5, options saved, no pass 2 (history had pass 2) | 2:22 / 39% (reads high in the menu step: 0:56 shown at 0:35 true, 0:24 at 0:03; ends right at the title, "took 2:23") | 9:29 / 39% |
| b93-style second F5, no pass 2, warm no-pass-2 history | 2:22 / 4% | 9:29 / 5% |
| Chromebook x4 history, F5 at x6 (device got slower) | | 23:03 / 17% |
| x6 history, F5 at x3 (device got faster) | | 11:32 / 17% |

Read: on the same kind of start it is within ~5%. The 16-18% cases are chk5's F5 run being 8 s slower in pass 2 than chk1's while its first steps were faster (k < 1), so it reads low late in pass 2 (e.g. 0:45 shown, 1:00 true at 75%) and then holds. Speed changes between starts (x4 -> x6, x6 -> x3) are picked up after the first step: 17%.

Things I changed after the first test round: line progress alone underestimated pass 2 badly (all pass 2 lines arrive in its first 5%), so it now goes through the line-time curve with the smoothness test; and a pass-2 prediction from a start where options.txt was not yet saved no longer carries over (was 205% error).

`t_note.js` runs the built slot 4 from S7's code to `function W` (S7, S8-213, S9-214, S10 together): `estimating` before data, a number after compile, S7's line then the countdown on line 2, `pre-line` set. ALL PASS on both copies (`S10\t_note-b93-8.txt`, `S10\t_note-b93-8L.txt`).

## 5. Builds (done about 12:20 PM PST, run from `handover`)

- plain: `B90_TAG=B93-8 python B93-3\tools\build93_3.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-8.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes`
- Lithium: `B90_TAG=B93-8L python B93-3\tools\build93_3.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-8-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes`

(B93-7's two lines, section 5, plus `S10-countdown\recipes` at the end.)

| | b93-8 | b93-8-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-8.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-8-lithium.html` |
| bytes | 134,973,117 | 134,973,117 |
| sha256 | `64B5A4993247C5973A86CE45D428E013769C47D58B1624F8A4B764AAF093682F` | `4350597EB8E0306A846C0D3EAE88819E407D875A7F18C09CD26404DAAF5A3BD4` |
| cache key | `..._7b322c43188d9e2d_sound` | `..._430235f087b9b01c_sound` |
| build rc | 0 | 0 |
| recipe entries ok / FAIL / skip | 171 / 0 / 1 (`S1-023`, as in b93-7) | 171 / 0 / 1 (same) |
| S10-215 | funcs `exact x1`, hook `exact x2`, note `exact x1` | same |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| scripts vs b93-7 (all extracted, `S10\x8`, `S10\x8L` vs `B93-7\x7`, `x7L`) | only `boot\slot4.bin` (215) and `jvm\js_translator.js` (cache tag `B93-8-..` only, `cmp2.py`: 1 region) | same |
| log | `S10\p8\build.log` | `S10\p8L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-8-WHAT-TO-TEST.txt` (38,433 bytes, sha256 `05E0CD51333570C3A767A2933D452074E149D54DC606D7D5BF63CA1BDF1AB621`): a countdown section first (what it should show, what to report: first number shown and "Start-up took" time, first start and F5), then b93-7's checklist unchanged.

## 6. Untested / limits

- No browser run: not seen in a real page. The note box position/stacking over Webcraft's loader screen is S7-210's, also not yet seen by JJ in a run with both lines.
- The weave is one synchronous job (S7 section 4), so the box freezes for 20-30 s on our PC (minutes on a Chromebook) during compile, then catches up. No done/total exists during compile: the loader's own bar only covers the download.
- `shortcut:` the first start ever on a device uses our PC's step shape, scaled to the device's measured compile time, for the steps after compile. Upgrade: none needed after one start; each device then uses only its own times.
- `shortcut:` the first F5 after a start that had pass 2 can read up to ~40% high (menu step is shorter warm). It corrects on the next start, once a warm record exists.
- Accuracy numbers come from 2 kept runs on one PC, scaled; a real Chromebook may not scale evenly across steps (the speed factor and the per-device record absorb this after one start).
- localStorage is shared by every preview file on `file://`, but records are keyed by cache key, so b93-8 and b93-8-lithium keep separate histories.
