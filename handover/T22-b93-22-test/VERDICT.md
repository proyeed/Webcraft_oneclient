verdict: pass

# T22: independent browser test of b93-22 (item it_ef174f92)

Tested 2026-12-27, 5:57-6:43 PM PST, by kirocrew-worker (not the author). The Desktop files were not edited. `T` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T22-b93-22-test`.

Pass conditions: no reload to WebGL2 without a GPU error, all three settings kept after F5 in both builds, and no crash in the stays. All three were met in the valid runs t22L (Lithium) and t22P (plain).

**Two findings that do not fail the bar but matter:**
1. **The font fix only works when the old stand-ins jar is not in storage.** My first run (t22x-oldjar, voided) seeded `handover\P1-preview\webcraft-awt-standins.jar` (73,592 bytes, sha256 2DEB14B3...), as T21's harness does. The build then used that old jar, not FRZ1's embedded one: `stbtt_GetGlyphSDF` looped 33.6 s, hit `JVM loop time budget exceeded` (3 lines by 286 s) and `Resource reload failed`. Anyone (JJ included) who still has the old stand-ins jar in their mods storage gets no font speed-up. The valid runs seeded `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (80,414 bytes, sha256 7850A4123C501BFC...).
2. **The first-start font step is ~17 s, not "well under a second"** as the WHAT-TO-TEST says. `[FRZ1] ... computed 282 (1947360 px, 17201 ms)` (Lithium), `16932 ms` (plain). The cached reads are fast: 282 glyphs in 32-40 ms, both later in the same start and after F5.

## Setup
- Builds: `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22-lithium.html` (135,206,253 bytes, sha256 `1BD24A85D92E3D99E0BDCDDB42930CC4DD4485F56A8C05FB80A1F08A8292E37F`), `webcraft-v31-preview-b93-22.html` (135,206,253 bytes, sha256 `F9FECC1445F2D5F4C56B50E577C868BF2CF8384B7CFC80CAB2C2686CF6ED3F02`).
- Jars: all 140 in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus FRZ1's stand-ins jar (stdout: `seeded 141 jars`).
- Harness: T21's tools copied unchanged to `T\tools` (p4go.py -> watch.py -> locked.py -> p4-run.py). Headed Chrome on the real GPU (`T21_HEADED=1`), own `--user-data-dir` `T\prof-<tag>`, deleted before and after each run (clean storage). Full Console over CDP (`page.on('console')` + `Log.entryAdded`) to `T\logs\<tag>.console.log`. Watcher: exit, crash, or 300 s of log silence; all three runs ended `WATCHER exit rc=0`.
- Lock (`locks\lock-events.log`): t22x slot 3 at 9.63 GB free; `18:03:29 t22L` slot 2 (RAM 15.3 GB) released 18:31:11; `18:33:23 took browser2.lock ... t22P pid=15080 (RAM 14.1 GB)`. One of my runs at a time. Only my harness Chrome was closed (by the harness itself).
- Server: 26.3 test server on 127.0.0.1:25599 (java pid 28728) and relay `m1relay.py --port 8765` (python pid 21764), both already running. MSA1 relay python pid 31528 left running and not used.

## Commands (PowerShell)
```
$H="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"; $T="$H\T22-b93-22-test\tools"; $L="$H\T22-b93-22-test\logs"
$env:E_LOCK_FIRST=""; $env:EXTRA_JARS="$H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar"; $env:T21_HEADED="1"; $env:M1_RELAY="ws://127.0.0.1:8765/socket/"
$env:P4_MAX="5000"; python "$T\p4go.py" t22L "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22-lithium.html" --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" "probe:$T\probe-options.js" shot:lobby0 "repl:$L\t22L.repl.txt"
$env:P4_MAX="2400"; python "$T\p4go.py" t22P "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22.html" --all ... "repl:$L\t22P.repl.txt"
```
(t22x-oldjar: same as t22L but `EXTRA_JARS=$H\P1-preview\webcraft-awt-standins.jar`.) The exact step lists are `T\logs\t22L.repl.txt` and `t22P.repl.txt`: Agree (499,418), Skip setup (142,547), Skip tour (574,646); gear (800,20); FOV slider (420,77); Video Settings (341,249); Render Distance slider (720,501); GUI Scale (659,229); Done (579,663); Escape; localStorage read; `reload` (F5); options probe. t22L then: `stay:300` x2, `__cr1.save()`, Got it (590,547), Multiplayer (500,403), Direct Connection (498,637), type `127.0.0.1:25599`, Enter, `soak:300` (walking and looking), `__cr1.save()`. t22P: `stay:60` after F5.

## 1. Cold start
| | Lithium t22L | plain t22P |
|---|---|---|
| lobby (PolyPlusLobbyScreen, no overlay) | **224.2 s** | **223.9 s** |
| page reloads during cold start (`navigated` lines) | 0 (only the first open at 1.7 s) | 0 |
| `?webgl=1` / `WebGPU failed` / `Render Frame` / `parkedWorkersStackPop` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| backend | WebGPU (`graphics: WebGPU - WebGPU adapter and device ready (nvidia\|WebGPU\|blackwell)`) whole run, F5 included | WebGPU whole run |
| `[RLD1] engine wasm: ... patched at byte 26812671` | yes (3.9 s and 406.5 s) | yes |
| FRZ1 first compute | 282 glyphs, 17,201 ms | 282 glyphs, 16,932 ms |
| FRZ1 cached read (same start / after F5) | 282 in 32 ms / 282 in 40 ms, 0 computed | 282 in 31 ms / 282 in 32 ms, 0 computed |
| `JVM loop time budget exceeded` | 0 | 0 |
| `Resource reload failed` | 0 | 0 |
| F5 to lobby | 135.3 s (407.6 -> 542.9) | 116.3 s (300.1 -> 416.4) |

- t22L long task: `[S15] long browser task: at least 78.9 s from 66.0 s ... Lithium RandomTickingSectionDataHelper.naiveInitializeData 46.1 s, STBTruetype.sdfPixels 17.5 s, ...`. So the start-up freeze is still there; Lithium's section init is now its largest part.
- t22L `[S11] stall summary at the lobby (3:46 ...): 34 stall(s), 207.0 s stalled (92%)`; after F5 `(2:19 ...): 23 stalls, 131.0 s`. t22P: `(3:45 ...): 36 stalls, 206.1 s (91%)`; after F5 `(1:59 ...): 22 stalls, 111.9 s`.
- Records: `nbtac:partial iris:error sodium-extra:error sodium:error sspb:error` (the refused mods).
- Comparison, voided t22x-oldjar (old stand-ins jar): lobby 251.3 s, SDF loop 33.6 s with 3 loop-budget errors and `Resource reload failed` at 286 s; the Agree card was still up after the scripted clicks.

## 2. Settings before / after F5: PASS in both builds
| | default | live after change | saved `mc:/options.txt` before F5 | live after F5 | saved after F5 |
|---|---|---|---|---|---|
| t22L FOV | 70 | 92 | `fov:0.55` | **92** | `fov:0.55` |
| t22L GUI Scale | 0 (Auto) | 1 | `guiScale:1` | **1** | `guiScale:1` |
| t22L Render Distance | 4 | 24 | `renderDistance:24` | **24** | `renderDistance:24` |
| t22P FOV | 70 | 92 | `fov:0.55` | **92** | `fov:0.55` |
| t22P GUI Scale | 0 | 1 | `guiScale:1` | **1** | `guiScale:1` |
| t22P Render Distance | 4 | 24 | `renderDistance:24` | **24** | `renderDistance:24` |

options.txt: 252 lines, **1 empty value** (T21: 110 empty). `fov:0.55` is the stored form of 92 ((92-70)/40). Lithium after-F5 probe: `{"live": {"fov": "92", "guiScale": "1", "renderDistance": "24"}}` at 544.1 s. Consent after F5: `state: ACCEPTED`, no Agree card. Screens: `T\shots\t22L-set1/3/4/6.png`, `t22L-f5.png`, same for t22P.

## 3. Lobby stay, 10 min (t22L, 594-1195 s, after F5): no crash, no black screen
- rAF FPS every 30 s: 41.3, 41.4, 54.0, 55.2, 52.8, 56.2, 50.9, 56.2, 53.1, 52.1, 52.7, 53.8, 55.0, 53.8, 52.9, 53.8, 52.9, 55.1, 53.5, 53.5.
- Renderer private MB: 5536, 5276, 5236, 5030, 5033, 5066, 5092, 5095, 5099, 5122, 5114, 5106, 5083, 5087, 5035, 5061, 5052, 5058, 5049, 5077 (flat). Chrome tree 5839-6370 MB.
- From the saved log's `[CR1]` lines (549-1175 s): WebAssembly memory 196 MB flat; WebGPU textures 186 MB live, buffers 38 MB live, flat. CR1 JS heap read 10 MB until `__cr1.save()`, then 2823 MB and unchanged after that (Chrome's coarse `performance.memory`; not usable as a trend).
- 0 `RENDERER CRASH`, 0 `PAGE GONE`, 0 `webglcontextlost`, 0 navigations. Screenshot `T\shots\t22L-lobby10.png` draws normally.
- Plain t22P 60 s after F5: rAF 41.1, 47.4; no crash.

## 4. Server join and 5-min stay (t22L): PASS
```
 1306.7 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
 1336.6 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 1352.6 REPL soak:300
 1653.5 SOAK completed screen -
 1653.7 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, ...}
```
- Counts in the whole t22L Console (case-sensitive): `Ticking entity` 0, `Disconnected from` 0, `Lost connection` 0, `kicked` 0. No `WEBSOCKET closed`. Console errors rose 234 -> 241 during the soak.
- FPS per minute in the world: 36.5, 40.5, 35.5, 38.3, 40.7. Renderer 5250 -> 5647 MB over 5 min (+400 MB, while new chunks loaded); WebGPU buffers 70 -> 107 MB live, then flat from 1475 s.
- Screens: `T\shots\t22L-j1..j4.png`, `t22L-soak-*.png`.

## Logs (all in `T\logs`)
- t22L: `t22L.console.log` (full Console), `t22L.stdout`, `t22L.mem.tsv`, `t22L.repl.txt`, `t22L.cmd.json`; CR1 saves `t22L-webcraft-console-webcraft-v31-preview-b93-22-lithium-20261227-1823-now.log` (after the lobby stay) and `...-1831-now.log` (after the server stay).
- t22P: `t22P.console.log`, `t22P.stdout`, `t22P.mem.tsv`, `t22P.repl.txt`, `t22P-webcraft-console-webcraft-v31-preview-b93-22-20261227-1841-now.log`.
- Voided: `t22x-oldjar.*` and `t22x-oldjar-webcraft-console-...-1800-now.log` (old stand-ins jar seeded).
- Screenshots: `T\shots\t22L-*.png`, `t22P-*.png`, `t22x-oldjar-*.png`.

## Not checked, and risks
- Text appearance with the FRZ1 SDFs was only looked at in screenshots, not compared pixel by pixel with b93-21.
- The plain build had no 10-min lobby stay or server join (not asked).
- DevTools was not open (CDP attached instead), as in T21.
- The server's own log was not read; the connection came from the client probe and the relay socket.
