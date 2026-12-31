verdict: pass

# T28: independent browser test of B28's b93-28 (b93-27 + recipe 530 S20 path chain)

Tester: T28 (item it_2ed5f01f), 2026-12-28 about 3:32-4:45 AM PST. I did not build b93-28 and changed none of its recipes or pages.

## Builds under test (sha256 checked before the first run; both match the conductor's message)

```
Get-FileHash ...\B28-b93-28-build\build\*.html
webcraft-v31-preview-b93-28-lithium.html  990A5691E8FCAD581D3D2C6DE402A37CAA99D58A810DB4D628818AE0DEBEC761
webcraft-v31-preview-b93-28.html          A6583DDD1B43B3FF53F174DCDBEF248A4B145B925C8457A328A86DDC52C72ACB
```

## Setup and commands

- Harness: `T28-b93-28-test\tools` = copy of `T27-b93-27-test\tools` (incl. `probe-snap.js`, unchanged, still prints `[T27snap]`). Step files `logs\t28L.repl.txt` / `logs\t28P.repl.txt` = T27's with `T27-b93-27-test` replaced by `T28-b93-28-test`, nothing else changed.
- `count.py`: one pattern added, `[S20] path chain`. New `tools\errdiff.py NEWLOG OLDLOG`: normalises every warning/error line that mentions missing / not found / NoSuchFile / FileNotFound / Unable to / Failed to load / Unknown / texture / sound (time prefix dropped, digits -> #) and prints the distinct lines found only in the new log and only in the old log. Sanity check on T27's own logs: t27NL vs t27NP 0/0 differences.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`; `[STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar is the same as this build's copy`), clean own profiles `T28-b93-28-test\prof-<tag>`, deleted after (`dir prof-*` empty; nocdp prints `profile deleted True`). Only browsers I started were closed (0 chrome.exe with `T28-b93-28` in the command line at the end).
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were already up and reused.
- Gate before every DevTools run: at most 1 other `browser*.lock` and >= 7 GB free, recounted after 10 s (`gate.ps1`), then `locked.py`'s slot lock. nocdp runs: gate on 0 other locks, recount after 10 s. At most two test browsers were on the PC at any time. `gate.txt` files show a PowerShell `NativeCommandError` only for Python's SyntaxWarning on p4go.py's docstring (same as T26/T27).

```
powershell -File tools\gate.ps1 -tag t28L -html <lithium page> -extra <FRZ1 stand-ins jar> -max 2700 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t28L.repl.txt"
powershell -File tools\gate.ps1 -tag t28P -html <plain page>   -extra <FRZ1 stand-ins jar> -max 2100 -steps "...|repl:logs\t28P.repl.txt"
python tools\locked.py python tools\nocdp.py t28NL  <lithium page> 240
python tools\locked.py python tools\nocdp.py t28NP  <plain page> 240
python tools\locked.py python tools\nocdp.py t28NP2 <plain page> 240     (repeat of t28NP, see check 6)
python tools\count.py t28L ; python tools\count.py t28P ; python tools\lobbytime.py t28NL t28NP t28NP2
python tools\errdiff.py logs\t28L.console.log ..\T27-b93-27-test\logs\t27L.console.log   (and t28P/t27P, t28NL/t27NL, t28NP/t27NP, t28NP2/t27NP)
```

| run | page | slot (lock-events.log) | other test browsers during the run |
|---|---|---|---|
| t28NL | Lithium, no DevTools | browser.lock 03:33:28-03:37:47, Chrome 03:33:44 (pid 30056), 240 s | **none** (gate locks=0, no other lock event) |
| t28NP | plain, no DevTools | browser2.lock 03:40:13-03:44:31, Chrome 03:40:28 (pid 32512) | 1 (another task's run 03:40:00-03:42:59), although my gate saw 0 at 03:39:09 |
| t28L | Lithium, DevTools | browser.lock 03:46:32-04:08:36 (pid 17364) | 1 at times (another task's ~3-min runs every 5 min, the first from 03:46:35) |
| t28P | plain, DevTools | browser.lock 04:12:05-04:28:35 (pid 37232) | 1 at times (other task's runs from 04:12:19, 04:17:25, 04:27:52) |
| t28NP2 | plain, no DevTools | browser.lock 04:34:11-04:38:30, Chrome 04:34:27 (pid 20200) | **none** (gate `0 locks (recount after 10 s)` at 04:32:05, no other lock event until after release) |

## Check 1: cold start, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens (s) | Reloading ResourceManager before F5 | navigated before F5 | WebGPU before / after F5 |
|---|---|---|---|---|---|
| t28L Lithium | **126.6** | GenericMessageScreen 66.2, Screen 107.9 | **1** | **1** | `webgpu-ok`, `webgpuFailed` null (171.5) / the same (962.2) |
| t28P plain | **119.6** | 62.9 / 102.2 | **1** | **1** | `webgpu-ok` (163.5) / `webgpu-ok` (961.9) |

```
t28L  126.6 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t28L  126.6 STARTUP first first-screens(s)={"GenericMessageScreen": 66.2, "Screen": 107.9} peak_tree_MB=6056 peak_renderer_MB=5371
t28L  171.5 EVAL {"url": "ft-goal/handover/B28-b93-28-build/build/webcraft-v31-preview-b93-28-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t28L  962.2 EVAL {"url": "ft-goal/handover/B28-b93-28-build/build/webcraft-v31-preview-b93-28-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t28L  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
t28P  119.6 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t28P  119.6 STARTUP first first-screens(s)={"GenericMessageScreen": 62.9, "Screen": 102.2} peak_tree_MB=6951 peak_renderer_MB=6026
t28P  163.5 EVAL {"url": "e/webcraft-goal/handover/B28-b93-28-build/build/webcraft-v31-preview-b93-28.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t28P  961.9 EVAL {"url": "e/webcraft-goal/handover/B28-b93-28-build/build/webcraft-v31-preview-b93-28.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t28P  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
```
(`device lost` 3 in both is RLD1's own info text, as in T25-T27.) T27 b93-27: 111.5 / 112.4 s. Both T28 DevTools runs started together with another task's browser (t28L: 3 s later; t28P: 14 s later); T27's t27L/t27P had that only for part of their runs, so the 7-15 s difference is not attributable to 530 from these single samples. Pass on both pages (the check is reaching the lobby cold with 1 reload, 1 page load and WebGPU; it does).

## Check 2: settings survive F5, OneConfig before and after F5, lobby Settings button

```
t28L 196.3 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0 screen net/minecraft/client/gui/screens/options/OptionsScreen
t28L 204.9 CLICKTO ok want VideoSettingsScreen tries 1
t28L 191.6 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 213.8 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t28L 223.9 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t28L 962.1 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}   <- after F5
t28L 962.1 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t28L 186.2 NEED ok OneConfigUIScreen (before F5) ; 973.9 NEED ok OneConfigUIScreen (after F5) ; each Escape -> NEED ok PolyPlusLobbyScreen (191.5, 979.4)
t28P 188.2 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0   <- lobby Settings button, plain page
t28P 196.8 CLICKTO ok want VideoSettingsScreen tries 1
t28P 183.5 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 205.7 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t28P 215.8 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"} ; 961.9 EVAL the same (after F5)
t28P 961.8 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t28P 178.1 NEED ok OneConfigUIScreen (before F5) ; 973.6 NEED ok OneConfigUIScreen (after F5) ; Escape -> 183.5 / 979.1 NEED ok PolyPlusLobbyScreen
```
Pass on both pages; the Settings button worked on the first click in both runs. (The probe's `err:options.txt FileNotFoundException` field is the probe's own Java-path attempt and appears in T27's stdout too, 5 vs 4 times.)

## Check 2b: saved settings and mod data unchanged by F5 (probe-snap)

```
t28L  828.5 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t28L  962.1 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t28P  821.8 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t28P  961.8 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t28L/t28P  A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)  -> after F5: (0 added to options.txt)
t28L/t28P  [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 ... -> after F5: computed 0, read from config/webcraft-stbsdf-v1 282
```
All 569 stored entries (same count as T27) came back identical after F5: 0 added, 0 removed, 0 changed. Pass.

## Check 3: lobby 10 minutes (FPS and memory every 30 s)

- t28L Lithium, stay 223.9-824.1 s (`STAY completed` x2): rAF-FPS **49.8-56.6** (n=20), renderer **5,322-5,417 MB**.
- t28P plain, stay 215.8-816.0 s: rAF-FPS **48.7-57.3** (n=20), renderer **5,268-5,431 MB**.
- No `PAGE GONE`, `RENDERER CRASH` 0, memory flat. Shots `shots\t28L-lobby5.png`, `t28L-lobby10.png`, `t28P-lobby5.png`, `t28P-lobby10.png` (OneClient lobby rendered with textures; the PolyPlus FPS widget shows 57 FPS in t28P-lobby10).
- `Compose scene for PolyPlusLobbyScreen failed` **0** in both; `without a good frame in between; closing it` 0, `The UI hit a rendering error` 0, `CoroutinesInternalError` 0.

T27 b93-27: 42.9-56.6 / 40.5-56.6 FPS. Pass.

## Check 4: join 127.0.0.1:25599, stay 5 minutes (t28L)

```
1002.0 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
1008.7 UNTIL {"ready": true, "level": true, "connection": true}
1009.9 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 FPS 62.6 / 37.4 / 50.0 / 52.8 / 50.3 ; renderer 5,482-6,025 MB
1313.0 SOAK completed screen -
1313.2 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
count.py: Ticking entity 0 ; lost connection 0 ; JVM loop time budget exceeded 0
```
Pass (303 s in the world, still connected at the end; `shots\t28L-mp5.png` shows the world with stone/dirt/water textures and the HUD). Joined through OneClient's All servers -> Direct connect, as in T26/T27. The 31 `[PP2] relay forward not reachable at :8766` NETLINEs are the same count as T27's t27L (31).

## Check 5: PolyPlus

| count | t28L | t28P |
|---|---|---|
| `Failed to authenticate with Mojang` | **0** | **0** |
| `Reconnecting to PolyPlus WebSocket` | **0** | **0** |
| `was started on the render thread` | **0** | **0** |
| `Mojang rejected this session` (PP3's offline answer) | 2 | 2 |

Same as T27. Pass.

## Check 6: cold start with no DevTools client (nocdp.py)

| | t28NL Lithium (alone) | t28NP plain (1 other browser for ~3 of 4 min) | t28NP2 plain (alone) | T27 t27NL / t27NP | B28 b28L / b28P |
|---|---|---|---|---|---|
| lobby screen, s after Chrome start | **100.7** | **115.3** | **120.3** | 102.8 / 118.5 | 106.7 / 118.2 |
| [S15] lobby-build task (`naiveInitializeData`) | 22.2 s from 60.3 s | 24.9 s from 68.0 s | 28.2 s from 68.5 s | 23.2 / 26.9 s | 24.1 / 25.6 s |
| `Reloading ResourceManager` | 1 | 1 | 1 | 1 / 1 | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | **0** | 0 / 0 | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 | 0 / 0 | 0 / 0 |

```
t28NL gate: locks=0 free=16.5 at 03:33:17 | recount locks=0 free=16.5 at 03:33:27 ; started chrome pid 30056 at 03:33:44
t28NL    lobby screen 100.7 s after chrome start | lobby-build task 22.2 s from 60.3 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t28NP gate: locks=0 free=16.7 at 03:38:59 | recount locks=0 free=16.6 at 03:39:09 ; started chrome pid 32512 at 03:40:28
t28NP    lobby screen 115.3 s after chrome start | lobby-build task 24.9 s from 68.0 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t28NP2 gate 04:32:05 0 locks (recount after 10 s) free=16.3 (waiting since 04:31:55) ; lock held: slot 1 ; started chrome pid 20200 at 04:34:27
t28NP2   lobby screen 120.3 s after chrome start | lobby-build task 28.2 s from 68.5 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
t28NP's slot turned out to overlap another task's run (it took browser.lock 13 s before my lock), so I repeated the plain page as t28NP2, which ran with no other test browser. All three print the `[S17]` and `[S18]` lines (2 each). Pass on the checks (lobby reached, 1 reload, 0 failures). Timing note: the alone plain run (120.3 s) was slower than the shared one (115.3 s), so single cold starts on this PC vary by at least 5 s; none of these numbers show a speed change from 530 either way.

## Check 7: [S19] and [S20] lines in every run

| run | `[S19] x_fsKind` info line | `[S19] engine answered` warning | `[S20] path chain` line |
|---|---|---|---|
| t28L | 2 (38.7 s cold start, 853.3 s after F5) | **0** | 6 (6.5, 68.8, 69.1 worker; 832.4, 878.6, 879.1 worker) |
| t28P | 2 (37.2 s, 848.4 s after F5) | **0** | 6 |
| t28NL | 1 | **0** | 2 |
| t28NP | 1 | **0** | 2 |
| t28NP2 | 1 | **0** | 2 |

```
t28L     6.5 info [S20] path chain: /_modjar exists/isFile/isDirectory ask the engine kind before the vault-name test, Path.resolve and the /_modjar parse skip no-op replaces
t28L    38.7 info [S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the eng...
t28NL [30056:25504:1228/033349.046:INFO:CONSOLE:74] "[S20] path chain: /_modjar exists/isFile/isDirectory ask the engine kind before the vault-name test, Path.resolve and the /_modjar parse skip no-op replaces"
t28NL [30056:25504:1228/033441.244:INFO:CONSOLE:1] "[S20] path chain: ..." (second realm)
t28NL [30056:25504:1228/033415.379:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's o..."
t28NP2 [S19] info 1 warn 0 ; [S20] 2 ; [S17] 2 ; [S18] 2
```
Pass.

## Check 8 (recipe 530): missing resource / texture / sound / file errors versus T27

```
python tools\errdiff.py logs\t28L.console.log ..\T27-b93-27-test\logs\t27L.console.log
matching lines: new 6726 distinct 468 | old 6727 distinct 469
only in new (0 distinct):
only in old (1 distinct):
     1  [WARN] minecraft - Unable to play empty soundEvent: minecraft:entity.salmon.ambient     <- in-world ambient sound that fired in T27's soak and not in this one
python tools\errdiff.py logs\t28P.console.log ..\T27-b93-27-test\logs\t27P.console.log
matching lines: new 6711 distinct 458 | old 6710 distinct 457
only in new (1 distinct):
     1  [S#] stall # ms at #.# s (long task), step: Building the menu; Console lines during it: #, first: "[mod:OneConfig/ClassPreloader] Preloaded # classes (# missing) in #ms", last: "[E-#] engine view of com/teamresourceful/resourcefulconfig/cli...
only in old (0 distinct):
python tools\errdiff.py logs\t28NL.chrome_debug.log ..\T27-b93-27-test\logs\t27NL.chrome_debug.log   -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t28NP.chrome_debug.log ..\T27-b93-27-test\logs\t27NP.chrome_debug.log   -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
python tools\errdiff.py logs\t28NP2.chrome_debug.log ..\T27-b93-27-test\logs\t27NP.chrome_debug.log  -> new 3299 distinct 431 | old 3299 distinct 431 ; only in new 0 ; only in old 0
```
The one t28P-only line is not an error: it is the `[S11]` long-task timer line, whose quoted window this time started at OneConfig's `ClassPreloader ... (36 missing)` line. That ClassPreloader line itself is in T27's t27P too (it is counted on both sides). **New missing-resource, texture, sound or file errors versus T27: none.** The same lootr `Missing sprite` lines, `icons/icon_256x256.png` FileNotFoundException and ChatBlock NoSuchFileException appear in both builds. Pass.

## Other numbers (count.py)

- `minecraft - Resource reload failed` 0 and `JVM loop time budget exceeded` 0 in t28L and t28P.
- Console lines: t28L 13,682 (T27 13,660), t28P 13,221 (T27 13,219); log lines t28NL 5,904, t28NP 5,900, t28NP2 5,894 (T27 5,903 / 5,895).

## Not checked, risks

- The old stand-ins jar run (T25's t25X) was not repeated; it was not in this item's list.
- The server join ran only on the Lithium page, through OneClient's All servers -> Direct connect, as in T26/T27.
- t28L, t28P and t28NP shared the PC with one other task's test browser for part of their runs; t28NL and t28NP2 ran alone. One run per check (two for the plain nocdp); timings are single samples and vary by 5 s or more run to run, so they do not measure 530's speed effect.
- errdiff compares normalised line sets; a changed count of an already-present message would only show in the totals (they match within 1 line).
- Memory sampled every 30 s. One PC, headed 1016x780 window.

## Desktop copies (made after verdict: pass)

```
990A5691E8FCAD581D3D2C6DE402A37CAA99D58A810DB4D628818AE0DEBEC761  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-28-lithium.html
A6583DDD1B43B3FF53F174DCDBEF248A4B145B925C8457A328A86DDC52C72ACB  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-28.html
9064643BB6E85BCBDD1021262CFB5A0691F805EE580A480F4ADB0907E49057CB  C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-28-WHAT-TO-TEST.txt (= T28-b93-28-test copy)
```
