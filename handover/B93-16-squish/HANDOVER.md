# B93-16: squished picture and "60 FPS feels like 1" (item it_40c682ed)

Written 2026-12-27, about 3:20 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-16-squish`. Static only: no browser run. The b93-13, b93-14 and b93-15 files were not touched.

## 1. Result: neither named cause is supported by the code, so I did not ship a guessed fix

**(a) "The canvas buffer stays at 300 px."** The code shows the buffer is set from the shown size × dpr on start, on every resize, on fullscreen, and checked every 30 frames.
- `SDLBrowser.java` (beta.93, `ace3e3b`, copy in `B\SDLBrowser93.java.txt`):
  - `checkResize()` (lines 294-347) calls `syncCanvasBackingStore`, which sets `canvas.width/height = round(clientWidth/Height × devicePixelRatio or __minecraftWebPixelRatio)`.
  - It then sends SDL `WINDOW_RESIZED`, `PIXEL_SIZE_CHANGED` and `DISPLAY_SCALE_CHANGED` to Minecraft, which resizes the window, framebuffer and projection as on desktop.
  - It runs from window `resize` (459), a `ResizeObserver` on the canvas plus a dpr media watch (`observeResize`, 1268-1281), `replaceCanvas`/`setHighPixelDensity`, and `reconcileGeometry` every 30 frames or whenever the buffer differs from what was reported (279-285).
  - When the size is 0 (canvas not laid out yet) it sets `resizeDirty` and retries on the next frame.
  - A wrong aspect is repaired and logged once as `[sdl-web] repaired canvas aspect ...` (310-315).
- `js_boot_main.js` `It()` does the same from the page side (resize, orientationchange, visualViewport, fullscreenchange).
- **JJ's "canvas 300x911 backing"** (b93-7 log line 2587) is the line `initGl` prints at WebGL context creation (`WebMain.java` 411-412), before the game window exists. The first `checkResize` replaces it. JJ's whole log has **no** `[sdl-web] repaired canvas aspect` line, so the 30-frame check never saw a buffer whose aspect differed from the shown size.
- Offline test `B\tools\tsize.js` on the stock sizing body, copied verbatim: **ALL PASS** (`B\tsize.txt`):
  - a hidden canvas stays 300x150 and is retried;
  - 1920x1080 at dpr 1 gives 1920x1080, and at dpr 1.25 gives 2400x1350;
  - JJ's page size at dpr 1.25 gives 1568x745;
  - resizes to 1000x600 and to 1536x864 follow;
  - low-density mode and a 0.8 Webcraft ratio keep the aspect;
  - JJ's 300x911 is replaced on the first sync;
  - the aspect check flags 300x150 against 1920x1080.

**(b) "b93-10 turned on the AWT stand-ins present path."** The jar has no present path.
- The only render class in `webcraft-awt-standins.jar` is `webcraft/render/OutputTargets` (javap in B93-12 work). Its one method, `renderAllFeatures`, draws PolyPlus's offscreen feature passes (player preview, lobby holograms) into a texture: `OutputTargets.color`, or `GameRenderer.mainRenderTarget` when that is null.
- It never presents, blits or swaps to the canvas.
- **Timeline:** JJ's 300x911 log is from **b93-7**, three builds before b93-10 added the jar, so the jar cannot be its cause.

**Present path ("60 FPS feels like 1"): no gate found.**
- `WebMain.pumpFrame` renders one game frame per scheduled callback.
- The WebGL2 pacer (`createGlPacer`, `WebMain.java` 616-680) waits on a fence at most 250 ms, then always resumes.
- There is no `preserveDrawingBuffer` toggle, no timer-gated copy and no readback in the present path. WebGL presents the drawing buffer when the task that drew it ends.
- So a frame the game counts is presented unless the main thread does not return to the browser between frames. LAG1's and S13's lines measure exactly that (long tasks, main-thread waits), and they are already in b93-15 and b93-16.

**One real anomaly in JJ's log, possibly related, not proven.** Lines 2827-2865: **every** video and option value read as an empty string. Examples:
- `Error parsing option value  for option FOV: Not a number: ""`;
- the same for `GUI Scale`, `Max Framerate`, `VSync`, `Render Distance`, `Fullscreen` and `Reduce fps when`, about 38 options in a row.

Minecraft then keeps its defaults: FOV 70, framerate limit 120, GUI scale auto. That alone does not squish, but it is wrong: some mod or Webcraft layer hands `Options.load` a reader whose values are all `""`. That is the next thing to trace. S8's 213 at page open reports the stored options.txt is read (6 packs), so the empty values come after reading the file.

## 2. What b93-16 adds (diagnostic, as item 3 asks)

`B\recipes\310-B93-16-size-line.json` (`jvm:js_translator.js`, 1 entry, generator `B\tools\mk310.py`). Its anchor is B93-9's page watcher, x1 on b93-15-lithium.
- **When:** at start-up and after every canvas resize (ResizeObserver, window resize, fullscreen), plus a 5 s check that prints only when something changed, for 10 minutes.
- **What:** `[B93-16] size (<why>, T s): buffer WxH, client WxH, dpr D, Webcraft pixel ratio R, Minecraft window WxH (screen WxH)`, with `| buffer and client aspect differ by X` when they differ.
- It reads only; nothing is set. The `[B93-12] view` (271) and `[LAG1]` lines are kept.

## 3. Builds

b93-15's two lines plus `B93-16-squish\recipes` at the end, with `REAPPLY_TAG_MODE=jvm` and `B93_EXTRA_PORTS=<P1>\ports;<NET1>\ports` (B93-15 section 3). Logs: `B\p16\build.log`, `B\p16L\build.log`. Results are in section 5, filled from the build output.

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-16-WHAT-TO-TEST.txt`. It is short: is it still squished, does it still feel like 1 FPS, and (optional) copy the `[B93-16]` lines once.

## 5. Build results (about 3:22 PM PST)

| | b93-16 | b93-16-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-16.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-16-lithium.html` |
| bytes | 135,151,709 | 135,151,709 |
| sha256 | `128D097482A1F6C8E5DBFB77F5ADA011F02E74689FBA404D701DC1F53B4CF197` | `1BBFBC7A10EE8CF0CB078E2C90660696CCB2AB2A0A0FB299E30BD15F52990AE8` |
| recipes ok / FAIL / skip | 200 / 0 / 1 (`S1-023`; b93-15's 199 + 310) | 200 / 0 / 1 |
| `B93-16-size-line` | `exact x1` | `exact x1` |
| ports | 645, all loaded | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| cache tag | `wc-05fae2262c` | `wc-322dbf231b` |

The tag changed from b93-15's, because 310 is a translator recipe, so b93-16's first start is cold. Nothing in b93-16 was tested in a browser.

## 4. Recommendation for the next round

Trace the all-empty option values (lines 2827-2865), which are the first concrete defect in JJ's log. The squish and 1-FPS fixes should wait for one `[B93-16] size` line and one `[LAG1]` line, or a screenshot pair. The sizing code is shown correct offline, so any further sizing change would be a guess.
