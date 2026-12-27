# B93-14: b93-13 + S11 recipe 290 (live countdown + [S11] stall logger) (item it_b9a47117)

Written 2026-12-27, about 1:55 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-14`. Code checks only: no browser run. The b93-13 files were not touched.

## 1. Fold-in

- `S11-startup-freezes\recipes\290-S11-stall-log-and-live-clock.json`, sha256 `1EF3FE20840F3BB54A41C7B6D2BFFF931F044346A991C8A7981967AC5004F106` (matches S11's hand-over), was added as the last extra recipe dir on both b93-13 command lines. No new ports.
- Build log, both copies: `S11-290-funcs boot:4 exact x1`, `S11-290-hook boot:4 exact x2`, `S11-290-note boot:4 exact x1`, as S11's section 5 expects. All of b93-13's entries are still `ok`:
  - S10-215 funcs x1, hook x2, note x1;
  - NET1-280 x1, LAG1-282 x1, LAG1-283 x1;
  - B93-12-271 and 272 x1.
- S11's own test, `t_s11.js`, on the BUILT b93-14-lithium slot 4 (`B\t_s11-x14L.txt`): **ALL PASS (22165 checks)**. My `t27x.js` (271/272) on the built b93-14-lithium translator: ALL PASS.

## 2. Overlap checks asked for

- **290's countdown and S10's label: one box, drawn once.**
  - 290 does not add a second box. `S11-290-note` replaces S10's `d.textContent=t` inside S7/S10's own note function (`__s7note`) with `__s11paint(d,t)`.
  - So the same element `d` gets the text, split into 3 spans (before the time, the time wheel, after it).
  - In the built slot 4: `d.textContent=t,d.hidden` x0, `__s11paint(` x2 (its definition and the one call).
  - `S11-290-hook` puts `__s11h(e)` in front of S10's `__s10h(e)` in the same loader-line hook. It reads lines and draws nothing.
- **[S11] stall logger and LAG1's long-frame logger: independent.**
  - Each makes its own `PerformanceObserver`: S11 observes `longtask`, falling back to a `requestAnimationFrame` gap check only where longtask is missing; LAG1 observes `long-animation-frame` where supported. Chrome delivers entries to every observer.
  - Each keeps its own `setInterval` and state (`__s11`, LAG1's closure).
  - Neither replaces `console.*` or `window.requestAnimationFrame`. LAG1 calls the browser's raw rAF; S11 calls `requestAnimationFrame` only in its fallback.
  - Both are in the built slot 4: `[LAG1] frame-time logger on` x1, `function __s11init` x1.
  - B93-13 section 2 already covered LAG1 and my 271 wrapping the same GL calls without conflict.

## 3. Builds (about 1:52 PM PST)

From `handover`, `B93_EXTRA_PORTS=<P1>\ports;<NET1>\ports`. These are b93-13's two lines plus `S11-startup-freezes\recipes` at the end:
- plain: `B90_TAG=B93-14 python B93-11\tools\build93_11.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-14.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes <P1>\recipes B93-12-lobby-avatar\recipes <NET1>\recipes B93-13\recipes S11-startup-freezes\recipes`
- Lithium: the same with `B93-3\recipesL`, `L1-lithium-blockinfo\recipes` in place of `L2-early-ctor-plain\recipes`, and `B90_TAG=B93-14L`.

| | b93-14 | b93-14-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-14.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-14-lithium.html` |
| bytes | 135,147,341 | 135,147,341 |
| sha256 | `108B3B9AE6771233DB46AECA43F24BCBA29790EFA14EA55D3C51FE3029E40984` | `E61B247ACE46EAF98DFB7C3296AE00F0E4813375E5253667832240BD8024BFD4` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 184 / 0 / 1 (`S1-023`, as before; b93-13's 181 + 290's 3) | 184 / 0 / 1 |
| ports | 645 | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p14\build.log` | `B\p14L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-14-WHAT-TO-TEST.txt` (88,851 bytes, sha256 `E683E908ADBBBA0D3D51FFD2BF3B2E7CC2C44D630FA5904A722A0583A181FE3F`, generator `B\mkcheck14.py`).
1. Does the countdown keep ticking through the whole start, with only one box and one time?
2. Copy the `[S11] stall summary` line from the lobby, plus the 5 longest `[S11] stall` lines.
3. The `[B93-12] view` lines (3, plus 1 after a resize) and the `[LAG1]` lines, and whether it is still squished or feels like 1 FPS.
4. Then b93-13's checks (NET1 lines, icons, Right Shift, F5).

## 4. Untested

- No browser run of b93-14. Not seen live:
  - the compositor-driven wheel during a freeze;
  - the longtask and long-animation-frame observers together on JJ's Chrome;
  - the squish and 1-FPS numbers.
