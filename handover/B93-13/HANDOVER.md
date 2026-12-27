# B93-13: b93-12 + NET1 browser-fetch + LAG1 frame logger and debug log (item it_8d46afac)

Written 2026-12-27, about 1:45 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-13`. Code checks only: no browser run. The b93-12 files were not touched; their timestamps are still 1:20 PM. S11 is left out, as asked.

## 1. What was folded in

| input | how | build log |
|---|---|---|
| `NET1-polyplus-connection\recipes\280-NET1-browser-fetch.json` (sha256 `65F974C4992F440827F90B8CA17F30C405FC80CDD1E8EA5510FB6F4C6ABA6BFB`) | extra recipe dir after `B93-12-lobby-avatar\recipes` (NET1 section 5) | `NET1-280-browser-fetch-native exact x1` (both copies) |
| `NET1-polyplus-connection\ports\NET1-CIOEngine-browser-fetch.json` | added to `B93_EXTRA_PORTS` with P1's ports | ports 644 -> **645** |
| `LAG1-lobby-lag\recipes\280-LAG1-frame-time-logger.json` | copied as `B\recipes\282-LAG1-frame-time-logger.json`, id `LAG1-282-frame-time-logger` | `LAG1-282-frame-time-logger boot:4 exact x1` |
| `LAG1-lobby-lag\recipes\281-LAG1-mod-debug-to-debug-log.json` | copied as `B\recipes\283-LAG1-mod-debug-to-debug-log.json`, id `LAG1-283-mod-debug-to-debug-log` | `LAG1-283-mod-debug-to-debug-log jvm:js_bridge.js exact x1` |

- The copies differ from LAG1's files only in the file name and the `id` field (python JSON compare with the ids swapped back: equal). LAG1's originals are unchanged.
- `B\recipes` is the last recipe dir, as LAG1's section 4 asks.
- **NET1 check:** `python NET1-polyplus-connection\tools\mk280.py` was re-run after the build and printed `t280 ALL PASS` and `ALL OK`. It rewrote NET1's recipe with the same bytes: the sha256 before and after is `65F974C4...6ABA6BFB`.
- Recipe 272 (`webcraft-xml-dom.jar`, which JJ confirmed draws the icons) is unchanged in b93-13. `B93-12-lobby-avatar\tools\t27x.js` on the built b93-13-lithium translator: ALL PASS (271 and 272 present x1, jar bytes match).

## 2. LAG1's logger and my 271: no conflict

Both wrap the same `WebGL2RenderingContext.prototype` methods (`bindFramebuffer`, `drawArrays`, `drawElements`, `drawArraysInstanced`, `drawElementsInstanced`, `drawRangeElements`, `clear`, `blitFramebuffer`) and `GPUCanvasContext.prototype.getCurrentTexture`.

- **Order:** LAG1 (boot slot 4) wraps first, at page start. My 271 (translator, title hook) wraps later. So a call runs 271's wrapper, then LAG1's, then the original. Each wrapper calls the next with the same `this` and arguments and returns its result.
- **No double wrapping:** each guards against wrapping twice with its own flag (`__lag1`, `__b9312`).
- **Separate state:** each keeps the bound framebuffer in its own field on the context (`__lag1fb`, `__b9312fb`), so neither changes what the other counts.
- **Lines:** both work. `[LAG1] ... canvas updates` and `[B93-12] view: ... frames that drew to the canvas` count the same thing in two ways and should agree.
- **Cost:** two small JS wrappers per GL draw/clear call. LAG1 also wraps `GPUQueue.submit`; 271 does not.

## 3. Builds (about 1:42 PM PST)

From `handover`, with `B93_EXTRA_PORTS=<P1>\ports;<NET1>\ports`:
- plain: `B90_TAG=B93-13 python B93-11\tools\build93_11.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-13.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes <P1>\recipes B93-12-lobby-avatar\recipes <NET1>\recipes B93-13\recipes`
- Lithium: the same with `B93-3\recipesL`, `L1-lithium-blockinfo\recipes` in place of `L2-early-ctor-plain\recipes` (after S7), and `B90_TAG=B93-13L`.

| | b93-13 | b93-13-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-13.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-13-lithium.html` |
| bytes | 135,144,693 | 135,144,693 |
| sha256 | `223A5ED70F6B21A4F571D3577A70072253BC0E9D15DB4C3696F3B0B153ACDC13` | `B522136F8A63E52FC5800661F627B3D8748ADD0350942913A8BF250CB5CA7697` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 181 / 0 / 1 (`S1-023`, as before) | 181 / 0 / 1 |
| ports | 645 | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p13\build.log` | `B\p13L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-13-WHAT-TO-TEST.txt` (87,117 bytes, sha256 `C5272B3D521C03F1BFB29B5EAC355970BD596D824D79A8D0115A802C7152BC77`, generator `B\mkcheck13.py`).
1. Picture and speed: 3 `[B93-12] view` lines, a resize, 1 more line, the `[LAG1]` lines, and the optional `?spikelog=50&frameprobe`.
2. NET1's PolyPlus lines: `NET1 BrowserFetch ... -> HTTP 200` for status.polyfrost.org and the cdn.modrinth.com panorama; the expected tos.json CORS failure; no `Closeable.close()V on null`.
3. Icons, Right Shift (OneConfig), F5.
4. Then b93-12's checklist and the older ones.

## 4. Untested

- No browser run of b93-13. Not seen live:
  - NET1's fetch from translated mod code;
  - LAG1's numbers;
  - the two loggers agreeing on JJ's GPU.
- The squish and 1-FPS cause is still open until JJ sends the `[B93-12] view` and `[LAG1]` lines.
