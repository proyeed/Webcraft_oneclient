# LAG1: why b93-11-lithium feels very laggy in the OneClient lobby (item it_32e037d0)

Written 2026-12-27, about 1:30 PM PST. `L` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LAG1-lobby-lag`. Static only: no browser run, no preview built, nothing under `C:\Users\JJ\Desktop\Webcraft` touched, no other task's recipe edited.

JJ's report: the counter reads 59 FPS / 16.9 ms, but "it feels like 1 fps". The screen updates about once a second and the picture is squished, in the lobby and on a server. The conductor's steering: the lobby chat owns the present/output path (frame to canvas, `end_of_frame`, output targets, `OutputTargets` in `webcraft-awt-standins.jar`) and fixes it in b93-12. So I wrote no recipe for that path. My recipes cover the rest, plus a logger that tells game frames and presented frames apart.

## 1. Ranked causes

| # | cause | evidence | owner / fix |
|---|---|---|---|
| 1 | **Frames reach the canvas about once a second while the game itself runs at ~60 FPS; picture squished.** | The 59 FPS / 16.9 ms counter is the game's own frame count, so the game loop runs. What JJ sees (1 update/s, squished in the lobby and on a server) is the step after the game frame: frame to canvas. | **Lobby chat (b93-12)**, not me. Recipe 280's `[LAG1]` line separates it: `GPU tasks` ~60/s with `canvas updates` ~1/s means the frames are made but not shown. The `canvas WxH css WxH` part shows a squish as a size mismatch. |
| 2 | **Heavy lobby frames in our own earlier 140-jar runs: about 8-9 lobby frames a second.** | Blur logs `onRender` once per screen render. Counts per 10 s in the lobby after the reload finished: `CHK-b90-5\logs\chk5.console.log` 310-370 s: 80, 81, 69, 76, 85, 85, 87; `R010-v29-switchoffs\logs\r10.console.log` 310-330 s: 82, 85. That is ~115 ms per frame on the test PC (3 test slots, CDP Console capture on). No earlier run used `?spikelog`, so no per-phase split exists (I searched every `*.log`/`*.txt` under `handover` and the workspace: 0 `[26.3-web] spike` lines). | Unknown split. **Next test gives it:** recipe 280's Long Animation Frame entry names the script that ran longest, and the stock engine flag `?spikelog=50&frameprobe` (see section 4) prints the phase split of every frame over 50 ms. |
| 3 | **The second resource reload running under the lobby (first start in a fresh profile only).** | chk5: `Lobby reveal` at 194.8 s while the status line still says `overlay=LoadingOverlay` (196.1 s, 198.2 s). `Resource reload finished after 78272 ms` at 275.7 s. Presented frames went from 17 (198.2 s) to 183 (307.2 s), about 1.5 frames/s. Same pattern after F5 (522-597 s). | **S8/A11** (`S8-b93-one-reload\190-S8-fold-mod-packs-into-first-load.beta93.patch`, needs a source build). **Probably not JJ's case:** JJ's b93-7 log line 2 is `[S8-213] options.txt at page open: 6 resource pack(s), 4 of them extracted mod pack(s)`, and its only `Resource reload finished` (line 3970) comes before `Lobby reveal` (line 4121). His next log shows it either way: a `Resource reload finished` after `Lobby reveal` means this cause applies. |
| 4 | **Mod DEBUG lines printed to the Console from inside the frame.** | Webcraft's bridge logger (`js_bridge.js`, function `tr`, the `"debug"===e||"trace"===e?console.debug(...)` branch) formats every DEBUG line (the mod's `{}` arguments plus `toString()` calls) and prints it inside the mod's call. In the lobby: chk5 has 5,284 DEBUG lines after the reveal (11.3/s), r10 has 3,968 (9.3/s), lo6 has 4,664 (10.2/s). Blur prints 3 lines on every lobby frame (`onRender`, `onRenderEnd`, `processed render pass ... PolyPlusLobbyScreen@...`). ModPackResourcesUtil prints a 1,149-line burst during each reload. Each Console message costs more when DevTools is open, which is how JJ copies logs. On a PC, Fabric sends DEBUG to `logs/debug.log` only; the console and `latest.log` start at INFO. | **Fixed: recipe 281.** This is a small, real per-frame cost (3 formatted lines and 3 Console calls per frame). It does not explain a 1-second stall alone. |
| 5 | **OSHI `Failed retrieving info for group hardware/software` warnings with stack traces.** | JJ's b93-7 log: 967 of each warning, 1,934 `UnsupportedOperationException: oshi unavailable in browser`, 17,431 `Throwable$FakeClass.fakeMethod` stack lines. That is exactly one set per crash report, and one crash report per failed frame (965 `frame attempt ... failed`). chk5, a run with a working lobby, has 30 `oshi` lines in total, all from start-up crash scans. | **Gone with b93-10's fix** (no failed frames, so no crash reports). They do not fire in normal frames. No recipe needed: changing them would mean changing the crash report path. |
| 6 | **Missing-music warnings (`File minecraft:sounds/music/... does not exist`).** | About 540 lines per resource reload (chk5: 128 + 32 + 112 `subwoofer_lullaby` lines around 160-200 s), all in reload bursts, none per frame. | Not a frame cost. No change. |
| 7 | **The first run of every new preview starts with a cold mixin cache.** | The translator's mixin cache key includes the build tag: `"B93-11L-437bf86ca1-v15:"+...` in the built `js_translator.js`. Each new preview build has a new tag, so its first start re-applies every mixin. | Start-up, not lobby frames. Owned by the start-up chats. Not changed: sharing cached output across translator changes is unsafe. |
| 8 | **Input delay.** | Webcraft reads input once per game frame (the Debugify port mentions "Webcraft's per-frame event poll"). So input lag equals frame delay plus present delay, and with cause 1 it shows up about 1 s late. No separate input-path cost found in the code. | Measured by recipe 280 (`input->game` vs `input->canvas`). |

For the lobby chat (not acted on, their path): chk5 has 246 `WebGL: INVALID_OPERATION: bufferSubData: no buffer` warnings while the lobby is open. They come in bursts of about 10 a second (223-237 s, 306-313 s, 545-558 s, 622-630 s). Each one is a failed GL call and a Console warning on the render path.

## 2. Fixes

### 2a. `L\recipes\280-LAG1-frame-time-logger.json`: the frame-time logger (asked for in item 4)
- sha256 `53E19924695C4832228BE7B35C6016680DE3AA530F8124D89232EFFC76ACEA43`, 7,477 bytes, 1 entry, target `boot:4`. Source: `L\tools\lag1-frame-logger.js`. Generator: `L\tools\mk_lag1.py`.
- **Anchor:** the start of boot slot 4, `(()=>{"use strict";var e,d,s,l,t;"undefined"!=typeof WebGL2RenderingContext&&(d=(e=WebGL2RenderingContext.prototype).bindBufferRange`. It is `exact x1` in the built b93-11 and b93-11-lithium slot 4. The logger is put in front of it, so it runs before Webcraft's WebGL2 std140 patch and before the start-up `requestAnimationFrame` wrapper in the same slot.
- **What it measures.** It only measures; every wrapped call passes its arguments and return value through.
  - Browser frames: its own `requestAnimationFrame` loop, using the browser's function taken before Webcraft's start-up wrapper.
  - Canvas updates: browser frames in which the game drew to the visible canvas. For WebGL2 that is a draw, clear or blit with no framebuffer bound; for WebGPU it is `getCurrentTexture`.
  - GPU tasks: tasks that sent GPU work, about one per game frame.
  - Worst frame gap and worst canvas gap, and the number of browser frame gaps over 50 ms.
  - Long Animation Frames (Chrome): the count, the worst frame, its blocking time and the script that ran longest in it. On older Chrome it falls back to Long Tasks.
  - Input delay from `pointerdown/pointermove/mousedown/keydown/wheel`: input to the next GPU task (the game got it) and input to the next canvas update (the screen showed it).
  - Canvas backing size vs on-screen size and the device pixel ratio (a squished picture shows as a mismatch), and the graphics API.
- **Output:** one Console line every 10 s, for example (from the offline test of JJ's symptom):
  `[LAG1] 10s: browser frames 600 (60/s), canvas updates 10 (1/s), GPU tasks 600 (60/s); worst gap: frame 17 ms, canvas 1000 ms; frames >50ms 0; long frames 1 worst 120 ms (blocking 70 ms, top script 90 ms MessagePort.onmessage); input->game 2 avg/2 max ms (n=20), input->canvas 502 avg/502 max ms (n=9); canvas 1568x882 css 1568x882 dpr 1.00; webgl2`
  It also logs `[LAG1] frame-time logger on: ...` once at page open. `window.__lag1.line()` prints a line on demand. `?nolag1` in the URL turns the logger off.
- **Cost:** one extra JS call per WebGL draw/clear/blit/bind call, plus one promise per GPU task. That is tens of microseconds per frame.

### 2b. `L\recipes\281-LAG1-mod-debug-to-debug-log.json`: mod DEBUG lines off the frame (cause 4)
- sha256 `514B6D8D79EDE42AA119C14361AB5685FCF032D8E7F6564A712FED30D0238FB3`, 5,178 bytes, 1 entry, target `jvm:js_bridge.js`. Source of the buffer: `L\tools\lag1-debuglog.js`.
- **Anchor:** the 996-character call site inside the bridge's mod logger `tr` (offset 1,180,522 in the built b93-11-lithium bridge), from `((e,t,a,r)=>{var n=t._logName||"mod",t="function"==typeof qe._l4jLine` to `...console.info?console.info(r):console.log(r)})(r,this,e,t)}`. It is `exact x1` in both b93-11 bridges, and the region is byte-identical between them.
- **What changes:**
  - INFO, WARN, ERROR and FATAL run exactly as before, inside the call.
  - DEBUG and TRACE calls queue the same formatting function with the same arguments. It runs in idle time (`requestIdleCallback`, 250 ms timeout; `setTimeout` 50 ms in the worker), in slices of 4-12 ms.
  - The line text is unchanged. It goes to `globalThis.__webcraftDebugLog`, Webcraft's equivalent of Fabric's `logs/debug.log`: `__webcraftDebugLog.lines()` returns it and `__webcraftDebugLog.dump()` prints it.
  - `?moddebugconsole` in the URL, or localStorage `webcraft.modDebugConsole=1`, also prints DEBUG lines to the Console, as now.
- **Why this is a real port and not a switch-off:**
  - No mod call is skipped. `isDebugEnabled()` stays `true`, as on a PC with Fabric's root logger at `all`.
  - Every DEBUG line is still built with the mod's own arguments and `toString()`, in the same order. It only runs later and goes where Fabric sends DEBUG on a PC.
  - A `toString()` that throws is written as a line (`[debug.log] a mod debug line could not be formatted: ...`). It is not thrown into the mod, where the original would have thrown.
  - Limits: arguments are turned to text in idle time, usually within one frame. An object a mod changes in that window prints its newer state. If more than 5,000 lines are waiting, they are formatted at once, so the queue stays bounded. `shortcut:` the buffer keeps the newest 20,000 lines; raise `CAP` if a longer history is needed.

## 3. Static checks (`L\work\t_lag1.txt`, from `python L\tools\t_lag1.py`)
Both recipes are applied with `reapply.py`'s own `apply_recipe` to the **built** b93-11 and b93-11-lithium scripts (`B93-11\x11`, `B93-11\x11L`). All checks pass:

```
x11   slot4     LAG1-280-frame-time-logger         exact x1 renamed {}, +6293 chars, node --check ok
x11   js_bridge LAG1-281-mod-debug-to-debug-log    exact x1 renamed {}, +2472 chars, node --check ok
x11L  slot4     LAG1-280-frame-time-logger         exact x1 renamed {}, +6293 chars, node --check ok
x11L  js_bridge LAG1-281-mod-debug-to-debug-log    exact x1 renamed {}, +2472 chars, node --check ok
t280 x11: ALL PASS   t280 x11L: ALL PASS   (16 checks each)
t281 x11: ALL PASS   t281 x11L: ALL PASS   (12 checks each)
RESULT ALL PASS
```

- **`L\tools\t280.js`** runs the logger cut from the patched slot 4 in a VM with stand-in WebGL2, WebGPU, PerformanceObserver and requestAnimationFrame. It checks:
  - the logger is the first code in slot 4 and the anchor is kept once;
  - wrapped calls pass arguments and return values through;
  - the page's `requestAnimationFrame` is not replaced;
  - JJ's symptom (60 Hz browser, GPU work every frame into an offscreen framebuffer, canvas reached once a second, input every 500 ms) gives `browser frames 600`, `canvas updates 10`, `GPU tasks 600`, a canvas gap of about 1000 ms, input->game under one frame and input->canvas over 200 ms;
  - the Long Animation Frame top script is reported;
  - a 784-wide backing store under a 1568-wide canvas shows as `canvas 784x882 css 1568x882`.
- **`L\tools\t281.js`** cuts the patched call site from the patched bridge and the original from `B93-11\<x>\jvm\js_bridge.js`. It runs both with the same stand-ins for the bridge helpers and checks:
  - nothing else in `js_bridge.js` changed;
  - INFO, WARN and ERROR give the same Console lines, right away;
  - DEBUG gives no Console line and no `toString()` inside the call;
  - after idle, the same text in the same order is in `__webcraftDebugLog`;
  - a throwing `toString()` is recorded;
  - a backlog of 6,000 lines loses none and keeps the order;
  - `?moddebugconsole` prints to the Console again.
- Other recipe dirs do not collide. The 270/271/272 numbers are taken by NET1 and B93-12-lobby-avatar, so mine are 280/281. Those two recipes target `js_translator.js` only; mine target `boot:4` and `js_bridge.js`. `__lag1` and `__webcraftDebugLog` appear nowhere in the built b93-11 scripts.

## 4. How to fold it in (for the lobby chat's b93-12/b93-13)
- Add `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LAG1-lobby-lag\recipes` as the **last** extra recipe dir on both command lines (plain and Lithium), after `B93-10-lobby-render\recipes` and `P1-pruned-injectors\recipes` and after the lobby chat's own dirs. Files: `280-LAG1-frame-time-logger.json`, `281-LAG1-mod-debug-to-debug-log.json`.
- No ports to add.
- Expected build log lines: `ok   LAG1-280-frame-time-logger  boot:4  exact x1` and `ok   LAG1-281-mod-debug-to-debug-log  jvm:js_bridge.js  exact x1`.
- **For JJ's test checklist:**
  1. Copy the `[LAG1]` lines from the Console (one every 10 s) from the lobby, a menu and a server. In particular, `canvas updates` vs `GPU tasks` shows whether the present fix works, and `long frames ... top script` names the slowest script.
  2. For the phase split, open the file with `?spikelog=50&frameprobe` after `.html`, for example `...webcraft-v31-preview-b93-12-lithium.html?spikelog=50&frameprobe`. This is a stock Webcraft engine flag (`WebMain.afterContext`: `queryInt("spikelog")`, `WebFrameProbe.spikeLogMs`). Each frame over 50 ms then prints `[26.3-web] spike N ms: deferred=.. chunks=.. runFrame=.. postFrameChunks=.. saves=.. | inner: ...`.
  3. Report whether a `Resource reload finished` line comes after `Lobby reveal` (cause 3).
  4. Mod DEBUG lines no longer appear in the Console. `__webcraftDebugLog.dump()` in the Console prints them.

## 5. Not done / not checked
- No browser run. JJ is online and the only tester, so nothing here is shown live.
- `requestIdleCallback` timing on JJ's PC and the logger's real overhead are not measured.
- No full `reapply.py` chain run, because no preview build was allowed. The anchors were checked on the built b93-11 scripts, which already contain every earlier recipe.
- Causes 2 and 8 have no fix yet. They need the numbers from recipe 280 and `?spikelog`.
- Cause 1 is the lobby chat's. Causes 3 and 7 belong to S8/A11 and the start-up chats.
