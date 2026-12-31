verdict: pass

# T29: independent browser test of B29's b93-29 (b93-28 + recipe 540 S21 hooked-method wrapper)

Tester: T29 (item it_bb18d2d2), 2026-12-28 about 4:47-5:55 AM PST. I did not build b93-29 and changed none of its recipes or pages. InitTest was not run.

## Builds under test (sha256 checked before the first run; both match the conductor's message)

```
Get-FileHash ...\B29-b93-29-build\build\*.html
webcraft-v31-preview-b93-29-lithium.html  A8F224220250AA53BDB9A451DC619F35309DD68EEBD85AE1046AA9F0284486AF
webcraft-v31-preview-b93-29.html          403FD3D6691CFF24B0295A79B47DEBDEC35A4634521782940CDB30158E1A80C8
```

## Setup and commands

- Harness: `T29-b93-29-test\tools` = copy of `T28-b93-28-test\tools`. Step files `logs\t29L.repl.txt` / `logs\t29P.repl.txt` = T28's with `T28-b93-28-test` replaced by `T29-b93-29-test`, nothing else changed.
- Changes to the copied tools (test-side only): `count.py` gained the patterns `[S21] hooked-method wrapper`, `Immutable`, `copyOf`, `ClassCastException`; `errdiff.py` gained an `ERRDIFF_EXC=1` mode whose line filter is `Immutable|copyOf|ClassCastException` (same normalising and warn/error/exception filter); new `tools\ngate.ps1` = nocdp gate (0 other `browser*.lock` and >= 7 GB free, recounted after 10 s, then `locked.py` + `nocdp.py`).
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`; `[STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar is the same as this build's copy` in t29L and t29P). Clean own profiles `T29-b93-29-test\prof-<tag>`, deleted after (`dir prof-*` empty; nocdp prints `profile deleted True` for all three). Only browsers I started were closed; 0 chrome.exe with `T29-b93-29` in the command line at the end.
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were already up and reused.
- At most two test browsers were on the PC at any time; free RAM never went below 5.9 GB.

```
powershell -File tools\gate.ps1 -tag t29L -html <lithium page> -extra <FRZ1 stand-ins jar> -max 2700 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t29L.repl.txt"
powershell -File tools\gate.ps1 -tag t29P -html <plain page>   -extra <FRZ1 stand-ins jar> -max 2100 -steps "...|repl:logs\t29P.repl.txt"
powershell -File tools\ngate.ps1 -tag t29NL  -html <lithium page> -secs 240
powershell -File tools\ngate.ps1 -tag t29NP  -html <plain page>   -secs 240
powershell -File tools\ngate.ps1 -tag t29NP2 -html <plain page>   -secs 240     (repeat of t29NP, see check 6)
python tools\count.py t29L ; python tools\count.py t29P ; python tools\lobbytime.py t29NL t29NP t29NP2
python tools\errdiff.py logs\t29L.console.log ..\T28-b93-28-test\logs\t28L.console.log   (and t29P/t28P, t29NL/t28NL, t29NP/t28NP2, t29NP2/t28NP2; each again with ERRDIFF_EXC=1)
```

| run | page | slot (lock-events.log) | other test browsers during the run |
|---|---|---|---|
| t29NL | Lithium, no DevTools | browser.lock 04:48:41-04:52:59, Chrome 04:48:56 (pid 15724), 240 s | gate 0 locks at 04:48:40; another task held browser2.lock for 10 s (04:48:56-04:49:06, pid 10052), otherwise **none** |
| t29L | Lithium, DevTools | browser2.lock 04:56:02-05:17:54 (pid 23228) | 1 at times (another task's ~3-min runs: 04:55:00, 04:59:50, 05:04:41, 05:09:42, 05:14:42) |
| t29P | plain, DevTools | browser.lock 05:20:22-05:36:45 (pid 28120) | 1 at times (05:20:44-05:23:43, 05:25:44-05:28:43, 05:34:10-05:37:09) |
| t29NP | plain, no DevTools | browser.lock 05:39:35-05:43:54, Chrome 05:39:50 (pid 39424) | 1: S22's `s22N0c` nocdp run (browser2.lock 05:39:42-05:42:41, pid 25984), although my gate saw 0 at 05:39:03 |
| t29NP2 | plain, no DevTools | browser.lock 05:46:10-05:50:28, Chrome 05:46:25 (pid 10112) | **none** (gate `0 locks (recount after 10 s)` at 05:45:06, no other lock event until after release) |

## Check 1: cold start, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens (s) | Reloading ResourceManager before F5 | navigated before F5 | WebGPU before / after F5 |
|---|---|---|---|---|---|
| t29L Lithium | **120.4** | GenericMessageScreen 63.5, Screen 102.8 | **1** | **1** | `webgpu-ok`, `webgpuFailed` null (165.8) / the same (952.4) |
| t29P plain | **118.3** | 59.7 / 99.9 | **1** | **1** | `webgpu-ok` (162.6) / `webgpu-ok` (after F5) |

```
t29L  120.4 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t29L  120.4 STARTUP first first-screens(s)={"GenericMessageScreen": 63.5, "Screen": 102.8} peak_tree_MB=6867 peak_renderer_MB=5957
t29L  165.8 EVAL {"url": "ft-goal/handover/B29-b93-29-build/build/webcraft-v31-preview-b93-29-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t29L  952.4 EVAL {"url": "ft-goal/handover/B29-b93-29-build/build/webcraft-v31-preview-b93-29-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t29L  count.py: reload step at 818.8 ; before F5: Reloading ResourceManager 1 | navigated 1 ; whole run 2 | 2 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
t29P  118.3 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t29P  118.3 STARTUP first first-screens(s)={"GenericMessageScreen": 59.7, "Screen": 99.9} peak_tree_MB=6912 peak_renderer_MB=5985
t29P  162.6 EVAL {"url": "e/webcraft-goal/handover/B29-b93-29-build/build/webcraft-v31-preview-b93-29.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t29P  count.py: reload step at 822.6 ; before F5: Reloading ResourceManager 1 | navigated 1 ; whole run 2 | 2 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
```
(`device lost` 3 in both is RLD1's own info text, as in T25-T28.) T28 b93-28: 126.6 / 119.6 s. Pass on both pages.

## Check 2: settings survive F5, OneConfig before and after F5, lobby Settings button

```
t29L 186.8 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0 screen net/minecraft/client/gui/screens/options/OptionsScreen   <- lobby Settings button
t29L 195.5 CLICKTO ok want VideoSettingsScreen tries 1 last point 341.0 249.0
t29L 182.1 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 204.4 / 214.4 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t29L 214.4 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t29L 952.3 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}   <- after F5
t29L 952.3 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t29L 176.7 NEED ok OneConfigUIScreen (before F5) ; 964.0 NEED ok OneConfigUIScreen (after F5) ; Escape -> 182.1 / 969.4 NEED ok PolyPlusLobbyScreen
t29P 188.7 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0   <- lobby Settings button, plain page
t29P 197.3 CLICKTO ok want VideoSettingsScreen tries 1
t29P 183.9 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 206.2 / 216.4 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t29P 216.4 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t29P 955.3 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t29P 178.6 NEED ok OneConfigUIScreen (before F5) ; 967.5 NEED ok OneConfigUIScreen (after F5) ; Escape -> 183.9 / 972.8 NEED ok PolyPlusLobbyScreen
```
Pass on both pages; the Settings button worked on the first click in both runs. (The probe's `err:options.txt FileNotFoundException` field is the probe's own Java-path attempt, as in T27/T28.)

## Check 2b / 5a: saved settings and mod data unchanged by F5 (probe-snap)

```
t29L  818.8 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t29L  952.3 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t29P  822.6 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t29P  955.3 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t29L/t29P  A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt) -> after F5: (0 added to options.txt)
t29L/t29P  [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 ... -> after F5: computed 0, read from config/webcraft-stbsdf-v1 282
```
All 569 stored entries (same count as T28) came back identical after F5. Pass.

## Check 3: lobby 10 minutes (FPS and memory every 30 s)

- t29L Lithium, stay 214.4-814.6 s (`STAY completed` x2): rAF-FPS **47.7-57.1** (n=20), renderer **5,176-5,308 MB**.
- t29P plain, stay 216.4-816.6 s: rAF-FPS **48.4-56.6** (n=20), renderer **5,175-5,317 MB**.
- No `PAGE GONE`, `RENDERER CRASH` 0, memory flat. Shots `shots\t29L-lobby5.png`, `t29L-lobby10.png`, `t29P-lobby5.png`, `t29P-lobby10.png` (OneClient lobby with textures; the PolyPlus FPS widget shows 55 FPS in t29P-lobby10).
- `Compose scene for PolyPlusLobbyScreen failed` **0** in both; `without a good frame in between; closing it` 0, `The UI hit a rendering error` 0, `CoroutinesInternalError` 0.

T28 b93-28: 49.8-56.6 / 48.7-57.3 FPS. Pass.

## Check 4: join 127.0.0.1:25599, stay 5 minutes (t29L)

```
 991.7 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
 998.2 UNTIL {"ready": true, "level": true, "connection": true}
1000.0 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 FPS 26.3 / 41.1 / 47.9 / 41.5 / 42.3 ; renderer 5,491-5,617 MB
1301.2 SOAK completed screen -
1301.4 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
count.py: Ticking entity 0 ; lost connection 0 ; JVM loop time budget exceeded 0
```
Pass (301 s in the world, still connected at the end; `shots\t29L-mp5.png` shows the world with stone/dirt textures, the hand and the HUD hearts). Joined through OneClient's All servers -> Direct connect, as in T26-T28. The 31 `[PP2] relay forward not reachable at :8766` NETLINEs are the same count as T28's t28L (31). The first soak FPS sample (26.3) is taken right after the join while chunks load; T28's samples were 37.4-62.6.

## PolyPlus counts

| count | t29L | t29P |
|---|---|---|
| `Failed to authenticate with Mojang` | **0** | **0** |
| `Reconnecting to PolyPlus WebSocket` | **0** | **0** |
| `was started on the render thread` | **0** | **0** |
| `Mojang rejected this session` (PP3's offline answer) | 2 | 2 |

Same as T28.

## Check 5b: [S19], [S20] and the new [S21] lines

| run | `[S19] x_fsKind` | `[S19] engine answered` warning | `[S20] path chain` | `[S21] hooked-method wrapper` |
|---|---|---|---|---|
| t29L | 2 | **0** | 6 | **6** |
| t29P | 2 | **0** | 6 | **6** |
| t29NL | 1 | **0** | 2 | **2** |
| t29NP | 1 | **0** | 2 | **2** |
| t29NP2 | 1 | **0** | 2 | **2** |

The [S21] line appears exactly once in each realm, in the same realms as [S20] (per page load: page, second page realm, worker):
```
t29L   12.0 info [S21] hooked-method wrapper: the per-call method-def lookup for Immutable* args runs only for methods whose key names an Immutable* type
t29L   69.4 info [S21] hooked-method wrapper: ...
t29L   69.5 log-info [worker] [S21] hooked-method wrapper: ...
t29L  827.8 info [S21] ... ; 875.3 info [S21] ... ; 906.5 log-info [worker] [S21] ...       <- after F5
t29L  [S20] at 6.4, 66.1, 67.0 worker ; 822.6, 872.4, 872.9 worker
t29P   11.1 / 65.8 / 66.0 worker ; 832.2 / 878.8 / 910.0 worker
t29NL [15724:20196:1228/044906.707:INFO:CONSOLE:74] "[S21] hooked-method wrapper: the per-call method-def lookup for Immutable* args runs only for methods whose key names an Immutable* type"
t29NL [15724:20196:1228/044957.425:INFO:CONSOLE:429] "[S21] hooked-method wrapper: ..."   (second realm)
```
Pass.

## Check 5c: errdiff versus T28 (missing resource / texture / sound / file lines)

```
python tools\errdiff.py logs\t29L.console.log ..\T28-b93-28-test\logs\t28L.console.log
matching lines: new 6726 distinct 468 | old 6726 distinct 468
only in new (0 distinct):
only in old (0 distinct):
python tools\errdiff.py logs\t29P.console.log ..\T28-b93-28-test\logs\t28P.console.log
matching lines: new 6710 distinct 457 | old 6711 distinct 458
only in new (0 distinct):
only in old (1 distinct):
     1  [S#] stall # ms at #.# s (long task), step: Building the menu; Console lines during it: #, first: "[mod:OneConfig/ClassPreloader] Preloaded # classes (# missing) in #ms", ...
python tools\errdiff.py logs\t29NL.chrome_debug.log  ..\T28-b93-28-test\logs\t28NL.chrome_debug.log   -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29NP.chrome_debug.log  ..\T28-b93-28-test\logs\t28NP2.chrome_debug.log  -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29NP2.chrome_debug.log ..\T28-b93-28-test\logs\t28NP2.chrome_debug.log  -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
```
The one t28P-only line is T28's `[S11]` long-task timer line that T28 already explained (a one-off quoted window, not an error). **New missing-resource or error lines versus T28: none.** Pass.

## Check 5d: Immutable / copyOf / ClassCastException versus T28

```
$env:ERRDIFF_EXC='1'
python tools\errdiff.py logs\t29L.console.log  ..\T28-b93-28-test\logs\t28L.console.log    -> new 2 distinct 1 | old 2 distinct 1 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29P.console.log  ..\T28-b93-28-test\logs\t28P.console.log    -> new 2 distinct 1 | old 2 distinct 1 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29NL.chrome_debug.log  ..\T28-b93-28-test\logs\t28NL.chrome_debug.log   -> new 1 distinct 1 | old 1 distinct 1 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29NP.chrome_debug.log  ..\T28-b93-28-test\logs\t28NP2.chrome_debug.log  -> new 1 distinct 1 | old 1 distinct 1 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t29NP2.chrome_debug.log ..\T28-b93-28-test\logs\t28NP2.chrome_debug.log  -> new 1 distinct 1 | old 1 distinct 1 ; only in new 0 ; only in old 0
raw counts (Select-String -SimpleMatch), t29L vs t28L and t29P vs t28P: Immutable 18 vs 12, copyOf 0 vs 0, ClassCastException 2 vs 2
```
The only ClassCastException lines are WalksyLib's existing one, present in T28 too:
```
t29L 126.2 error [mod:Minecraft] [WalksyLib] Could not read vanilla tags for offline editing (java.lang.ClassCastException); enchantment filtering will not work ...
t29L 929.8 (same, after F5)
```
The 6 extra `Immutable` lines per run are exactly the 6 `[S21]` info lines. Excluding them, both runs have 12 `Immutable` lines like T28, all info/warning lines of the same kinds (Skyboxify port note, StateDefinition mixin-fit warning, `[S15]` long-task lines naming `ImmutableCollection$Builder.addAll`); `Compare-Object` finds 8 differing lines, all of them `[S15]` lines differing only in their timing numbers. **New exceptions mentioning Immutable, copyOf or ClassCastException: none.** Pass.

## Check 6: cold start with no DevTools client (nocdp)

| | t29NL Lithium (alone except a 10 s lock blip) | t29NP plain (S22 run for ~3 of 4 min) | t29NP2 plain (alone) | T28 t28NL / t28NP2 | B29 b29L / b29P |
|---|---|---|---|---|---|
| lobby screen, s after Chrome start | **105.7** | **111.0** | **112.1** | 100.7 / 120.3 | 107.5 / 114.8 |
| [S15] lobby-build task (`naiveInitializeData`) | 23.4 s from 61.8 s | 25.3 s from 64.7 s | 25.2 s from 63.6 s | 22.2 / 28.2 s | 22.1 / 26.6 s |
| `Reloading ResourceManager` | 1 | 1 | 1 | 1 / 1 | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | **0** | 0 / 0 | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| log lines | 5,903 | 5,903 | 5,903 | 5,904 / 5,894 | |

```
t29NL  gate 04:48:40 0 locks (recount after 10 s) free=16.9 (waiting since 04:48:29) ; lock held: slot 1, free 16.88 GB ; started chrome pid 15724 at 04:48:56
t29NL    lobby screen 105.7 s after chrome start | lobby-build task 23.4 s from 61.8 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t29NP  gate 05:39:03 0 locks (recount after 10 s) free=16.6 ; other tasks waiting for a slot (pids ['39132']); letting them go first ; lock held: slot 1 ; started chrome pid 39424 at 05:39:50
t29NP    lobby screen 111.0 s after chrome start | lobby-build task 25.3 s from 64.7 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t29NP2 gate 05:45:06 0 locks (recount after 10 s) free=16.6 (waiting since 05:44:56) ; lock held: slot 1, free 16.52 GB ; started chrome pid 10112 at 05:46:25
t29NP2   lobby screen 112.1 s after chrome start | lobby-build task 25.2 s from 63.6 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
t29NP's slot overlapped S22's `s22N0c` run (it took browser2.lock 7 s after my lock), so I repeated the plain page as t29NP2, which ran with no other test browser. During t29NL another task's locked.py held browser2.lock for 10 s at 04:48:56-04:49:06 (pid 10052, gone afterwards; too short for a full browser run). All three runs print the `[S17]` and `[S18]` lines (2 each). Pass on the checks. Timing: single samples vary 5 s or more run to run on this PC, so these numbers do not measure 540's speed effect either way.

## Other numbers (count.py)

- `minecraft - Resource reload failed` 0 and `JVM loop time budget exceeded` 0 in t29L and t29P.
- Console lines: t29L 13,664 (T28 13,682), t29P 13,225 (T28 13,221); nocdp log lines 5,903 each (T28 5,894-5,904).

## Not checked, risks

- The old stand-ins jar run (T25's t25X) was not repeated; it was not in this item's list.
- The server join ran only on the Lithium page, through OneClient's All servers -> Direct connect, as in T26-T28.
- t29L, t29P and t29NP shared the PC with one other task's test browser for part of their runs; t29NL (except a 10 s lock) and t29NP2 ran alone. One run per check (two for the plain nocdp); timings are single samples.
- errdiff compares normalised line sets; a changed count of an already-present message would only show in the totals (they match within 1 line).
- Memory sampled every 30 s. One PC, headed 1016x780 window.

## Desktop copies (made after verdict: pass)


```
A8F224220250AA53BDB9A451DC619F35309DD68EEBD85AE1046AA9F0284486AF  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-29-lithium.html
403FD3D6691CFF24B0295A79B47DEBDEC35A4634521782940CDB30158E1A80C8  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-29.html
873BCB39AC9AED588C461A0545FAEBA5C445E704DAB2C6D3F583252E2A515795  C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-29-WHAT-TO-TEST.txt
```
Both page hashes equal the brief's; the WHAT-TO-TEST copy equals `T29-b93-29-test\v31-preview-b93-29-WHAT-TO-TEST.txt` (873BCB39AC9AED588C461A0545FAEBA5C445E704DAB2C6D3F583252E2A515795).
