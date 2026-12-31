# BLK2: a black screen always explains itself (recipe 790, item it_77b537e3)

Written 2026-12-28, about 2:20 PM PST (PC clock). `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\BLK2-black-screen-message`, `H` = `...\webcraft-goal\handover`.

**Offline only, check build, NOT delivered.** No browser, CDP, test Chrome, InitTest or engine build; nothing copied to the Desktop; JJ's Chrome not touched. No other hand-over's recipe, port, tool or ENG1 file was edited (B34S's and INT1's builders are read and run as patched copies in `D\tools`). Check-built on **both b93-34s and b93-35s** (INT1, after the steering message), both pages each.

## 1. The silent paths (engine source `H\B93-7\WebMain93.java.txt`, `WebMods93.java.txt`; same text as BLK1 found)

| path | what the engine does | Console line 790 reads | what was on screen before 790 |
|---|---|---|---|
| A. frame loop stops (JS/WASM traps) | `wrapFrameCallback` (WebMain93 541-556): after the 6th trap in a row it stops calling requestAnimationFrame | `[26.3-web] FRAME LOOP STOPPED after N consecutive JS/WASM traps; reload to recover.` | black/frozen canvas, nothing else |
| A2. frame loop stops (Java failure window) | `pumpFrame` (WebMain93 851) returns without scheduling | `FRAME LOOP STOPPED — the client is no longer rendering. ...` | same |
| B. WebGPU fails, reload with WebGL2 | `reloadWithWebGl` -> `reloadForGpuRecovery`; `pumpFrame` returns while `isReloading()` | `[26.3-web] graphics: WebGPU failed after start (...); reloading with WebGL2` | black until the page reloads; black for good if `WebAccountVault.prepareForReload` never calls back |
| B2. reload held | `Reload.fail` (WebMods93 5673): prints the line and shows its own full-screen box `jsReloadError` (role=alert, "Retry save and reload") | `[26.3-web] Reload paused. Keep this tab open. <detail>` | **the engine's box already explains it**; 790 adds its own text only if that box is not on the page |
| C. WebGL context lost | `installGlContextLossGuard` (WebMain93 1030-1053): `pumpFrame` skips while `glContextLost`; on restore (or 3 s visible without restore) it calls `reloadForGpuRecovery` | `webglcontextlost` event on `#game_frame` and `[26.3-web] WebGL2 context lost (background tab / GPU reset); awaiting restore` | black until restore + reload; black for good if that reload is held as in B |

All of these are reachable from the page side (Console lines and DOM events), so **no engine change is needed** and nothing was staged for ENG1. Engine-only idea left for later, not written: BLK1 section 4 "2" (call `jsReloadPage` itself when a GPU reload hangs) changes when reloads happen, which this item must not do.

## 2. Recipe 790

- File: `D\recipes\790-BLK2-black-screen-message.json` (sha256 `DF427177005379BA75FE1E90170D156CCC7EC029FC04DBF885C3E4F94D50C5EE`), one entry `BLK2-790-black-screen-message`, target `inline:webcraft-auth-vault-v1`, anchor `/* CR1 crash-safe Console log (recipe 370).` (x1 on all four pages), count 1. It **prepends** BLK2's block just before CR1's, so BLK2's console wrapper is the innermost one (CR1 and the auth guard wrap on top as before). Source `D\tools\blk2.js` (sha256 `91C24BDE...F086`); generator `D\tools\mk790.py`.
- What it reads (all pass-through, same `this`, arguments and return value): `console.log/info/warn/error/debug` first string argument tested with one regex; `webglcontextlost/restored` on `#game_frame` (window capture, like CR1/B93-9); a counter of frames drawn on `#game_frame` from `GPUCanvasContext.prototype.getCurrentTexture` and `WebGL2RenderingContext.prototype.clear` (other canvases are not counted). A 500 ms timer runs only while a message is up.
- What it shows: a centred dark card over the canvas (`role=status`, z-index just below the engine's own reload box), with a heading and one sentence:
  - A/A2 "Graphics stopped": press Reload; if it happens again open the page with `?webgl=1`. Buttons: Reload, Save its log (CR1's `__cr1.save("now")`).
  - B "Graphics failed, reloading": WebGPU failed, saving and reloading with WebGL2, keep this tab open. After 15 s with no reload: "The reload has not started ... Saving is already done at this point. Press Reload; it opens with WebGL2." (sessionStorage `minecraft-web.webgpuFailed` is already set by the engine, so a plain reload opens on WebGL2.)
  - B2 "Reload paused" + the engine's detail, only when the engine box is absent; removed as soon as the engine box is there.
  - C "Graphics paused by Chrome": keep this tab in front, Webcraft restores or reloads by itself. After restore: "Reloading graphics" (the engine reloads on restore), with the same 15 s hint and Reload button if that reload hangs. After 20 s lost with the tab visible: a Reload button.
- It goes away when 5 or more frames are drawn on `#game_frame` after it appeared, or on context restore. It never reloads, saves, requests frames or changes any value by itself: Reload is a button the person presses. No text mentions clearing site data.

## 3. Check builds

Builder: `D\tools\build790.py b34|b35 lithium|plain` runs a copy of `B34S\tools\split.py` or `INT1\tools\split-int1.py` with `D\recipes` appended as the last recipe dir and output to `D\build`. Logs `D\logs\build-*.log`, `build35-*.log` (empty `.err`).

| base | page | ok / FAIL / skip | 790 | syntax | cache tag | sha256 |
|---|---|---|---|---|---|---|
| b93-34s | lithium | 357 / 0 / 1 (base 356/0/1) | `ok ... exact x1 renamed {}` | ok 12 scripts | `wc-e2dffaff55` (unchanged) | `1F9CA950...C471` |
| b93-34s | plain | 357 / 0 / 1 | exact x1 | ok 12 | `wc-c59a2ec6b6` (unchanged) | `7856E333...86C6` |
| b93-35s | lithium | 361 / 0 / 1 (base 360/0/1) | exact x1, after CD1-780a-d | ok 12 | `wc-e2dffaff55` | `32BE99E7...AE` |
| b93-35s | plain | 361 / 0 / 1 | exact x1 | ok 12 | `wc-c59a2ec6b6` | `B4805EB6...1E82` |

The only skip is `S1-023-remap-scan-indexof`, as in the bases. `D\tools\cut790.py` on each pair (extracts `D\x34L/x34P/x35L/x35P` = base, `D\n34*/n35*` = with 790): **only `inline\0.js` differs**, new == old with the 790 replacement, the block is there once and directly before CR1. The weave cache tag is unchanged, so 790 does not force a cold weave. `node --check` (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`) on the built vault script of all four pages: exit 0; a control file with a syntax error: exit 1.

## 4. Offline harness

`D\tools\h790.js <code.js> <out.txt> --mutants`. A vm with a fake DOM, virtual clock and stand-in GPU/GL prototypes runs a model of the engine paths: `wrapFrameCallback`'s JS text and `jsReloadError`'s body **verbatim** from the Java source, `pumpFrame`'s early returns, the reload and context-loss lines, restore -> reload, a held reload (prepareForReload never calls back), plus a second canvas that keeps drawing. Each of 11 scenarios runs without and with 790; the engine-visible trace (rAF, timers, GPU/GL calls and their return values as the engine sees them, reload calls, every console line in order) must be identical, and the message must appear and go away at the checkpoints.

Scenarios: 6 traps -> stopped (message stays 30 s, Reload button, nothing reloads until pressed); 3 traps then frames (no message); Java STOPPED; device loss with held reload (message, then the 15 s hint, 0 automatic reloads); device loss with a normal reload; Reload paused with the engine box (790 adds nothing); Reload paused without the box (790 shows the detail); context lost in a hidden tab then frames resume (message, then gone); context lost then restore-reload held (lost -> reloading -> hint); context lost 21 s visible (Reload button); normal play (no message).

Results, identical on all five inputs (source, and the block cut from each of the four built pages): `shipped: 11 pass, 0 fail`, `mutants caught 9 of 9`, `RESULT PASS` (`D\logs\h790-src.txt`, `h790-b34L.txt`, `h790-b34P.txt`, `h790-b35L.txt`, `h790-b35P.txt`). Mutants: drops the getCurrentTexture return (7 failed), counts every canvas (8), no STOPPED message (2), reloads by itself (3), never hides (1), swallows console lines (9), duplicates the engine box (1), no hint for a held reload (2), adds a frame request (9).

## 5. Fold-in for the next build (after b93-35s)

1. Copy `D\recipes\790-BLK2-black-screen-message.json` byte for byte (check the sha256 above) into the build's inputs, e.g. `inputs\r790`.
2. Add that dir as the **last** recipe dir, after INT1's `r780` (any place after CR1-lobby-crash works, since the anchor is CR1's own first line).
3. Expect: `ok BLK2-790-black-screen-message inline:webcraft-auth-vault-v1 exact x1 renamed {}`, ok count +1, 0 FAIL, the same cache tags, `syntax check: ok 12 scripts`.
4. Optional rerun: `python D\tools\cut790.py <base extract> <new extract> cut.js` then `KiroCrew.exe D\tools\h790.js cut.js out.txt --mutants` (expect the same lines as section 4).

**Checklist line for JJ:** "If the screen ever goes black, a dark box in the middle now says why and what to do (press Reload, keep the tab in front, or add ?webgl=1). If you see one, tell us its heading; Save its log keeps the Console for us."

## 6. Not checked, risks

- No browser run: the card's look, the real engine's Console text reaching the wrapper, and real context-loss events were tested only against the model and stand-ins. The line texts were taken from the beta.93 Java source; the engine JS in the page is compressed and was not dumped, so a reworded engine line would leave that path silent again (no harm, just no message).
- `getCurrentTexture` and `clear` get one more pass-through wrapper each (one counter increment per call). Not timed.
- A slf4j error whose first Console argument is not a string (e.g. an object) would not be seen; the traps path prints a string.
- Disk: `D\build` holds four check pages (about 135 MB each) and `D\x3*`, `D\n3*` extracts (about 20 MB each); all can be deleted once this item is closed.

Files: `D\recipes\790-BLK2-black-screen-message.json`, `D\tools\blk2.js`, `mk790.py`, `build790.py`, `cut790.py`, `h790.js`, `g.py`, `D\logs\*`.
