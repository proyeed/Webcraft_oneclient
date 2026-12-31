verdict: pass

# T27: independent browser test of B27's b93-27 (b93-26 + recipe 520 S19 x_fsKind for /_modjar)

Tester: T27 (item it_a2dcabdd), 2026-12-28 about 2:15-3:15 AM PST. I did not build b93-27 and changed none of its recipes or pages.

## Builds under test (sha256 checked before the first run; both match the conductor's message)

```
Get-FileHash ...\B27-b93-27-build\build\*.html
webcraft-v31-preview-b93-27-lithium.html  885A7FF6A83CFC52D3E3A5F3D096B5A3FD0D482AA9D1EB81160A69A99E812C98
webcraft-v31-preview-b93-27.html          EC73B12CFCD3DB6FE70F272D8F569B5562C419A1F4717DCA0EC138057B511C0F
```

## Setup and commands

- Harness: `T27-b93-27-test\tools` = copy of `T26-b93-26-test\tools`. Step files `logs\t27L.repl.txt` / `logs\t27P.repl.txt` = T26's with paths moved to T27, plus one new probe, `tools\probe-snap.js`, run once just before F5 and once right after the post-F5 lobby is ready (same tab).
- `probe-snap.js` (new, read-only): hashes every `mc:*` localStorage value and every record of every IndexedDB store of `minecraft_web263` (mod jars under `/config/mods/` by length only), stores the snapshot in sessionStorage before F5 and prints the diff after F5 as a `[T27snap]` Console line.
- `count.py` also counts `[S19] x_fsKind`, `[S19] engine answered` and `[T27snap]`.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`), clean own profiles `T27-b93-27-test\prof-<tag>`, deleted after (`dir prof-*` empty; nocdp prints `profile deleted True`). Only browsers I started were closed (0 chrome.exe with T27 in the command line at the end).
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were already up and reused.
- Gate before every run: at most 1 other `browser*.lock` and >= 7 GB free, recounted after 10 s, then `locked.py`'s slot lock. So at most two test browsers were on the PC at any time. `gate.ps1` jobs end with exit 1 only because of Python's SyntaxWarning on p4go.py's docstring on stderr (same as T26); both logs say `WATCHER exit rc=0` and `p4go rc=0`.

```
powershell -File tools\gate.ps1 -tag t27L -html <lithium page> -extra <FRZ1 stand-ins jar> -max 2700 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t27L.repl.txt"
powershell -File tools\gate.ps1 -tag t27P -html <plain page>   -extra <FRZ1 stand-ins jar> -max 2100 -steps "...|repl:logs\t27P.repl.txt"
python tools\locked.py python tools\nocdp.py t27NL <lithium page> 240
python tools\locked.py python tools\nocdp.py t27NP <plain page> 240
python tools\count.py t27L ; python tools\count.py t27P ; python tools\lobbytime.py t27NL ; python tools\lobbytime.py t27NP
```

| run | page | slot (lock-events.log) | other test browsers during the run |
|---|---|---|---|
| t27L | Lithium, DevTools | browser2.lock 02:14:03-02:35:50 (pid 28052) | 1 (another task's short runs) |
| t27P | plain, DevTools | browser.lock 02:38:05-02:54:36 (pid 10416) | 1 at times (another task's runs) |
| t27NL | Lithium, no DevTools | browser.lock, Chrome 02:57:54 (pid 17800), 240 s | none (gate: locks=0) |
| t27NP | plain, no DevTools | browser2.lock, Chrome 03:04:46 (pid 2696), 240 s | 1 (another task's run 03:04:31-03:08:49) |

## Check 1: cold start, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens (s) | Reloading ResourceManager before F5 | navigated before F5 | WebGPU before / after F5 |
|---|---|---|---|---|---|
| t27L Lithium | **111.5** | GenericMessageScreen 58.4, Screen 95.0 | **1** | **1** | `webgpu-ok`, `webgpuFailed` null (156.5) / the same (947.8) |
| t27P plain | **112.4** | 56.6 / 94.1 | **1** | **1** | `webgpu-ok` (152.9) / `webgpu-ok` (963.4) |

```
t27L  111.5 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t27L  156.5 EVAL {"url": "ft-goal/handover/B27-b93-27-build/build/webcraft-v31-preview-b93-27-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t27L  947.8 EVAL {"url": "...b93-27-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t27L  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
t27P  112.4 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t27P  152.9 EVAL {"url": "e/webcraft-goal/handover/B27-b93-27-build/build/webcraft-v31-preview-b93-27.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t27P  963.4 EVAL {... "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t27P  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
```
(`device lost` 3 in both is RLD1's own info text, as in T25/T26.) T26 b93-26: 123.5 / 120.9 s. Pass on both pages.

## Check 2: settings survive F5, OneConfig before and after F5, lobby Settings button

```
t27L 179.5 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0 screen net/minecraft/client/gui/screens/options/OptionsScreen
t27L 188.2 CLICKTO ok want VideoSettingsScreen tries 1
t27L 174.8 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 197.1 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t27L 207.5 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t27L 947.8 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}   <- after F5
t27L 947.8 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t27L 169.4 NEED ok OneConfigUIScreen (before F5) ; 959.5 NEED ok OneConfigUIScreen (after F5) ; each Escape -> NEED ok PolyPlusLobbyScreen
t27P 187.1 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0   <- lobby Settings button, plain page
t27P 195.8 CLICKTO ok want VideoSettingsScreen tries 1
t27P 182.4 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 204.7 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t27P 215.2 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"} ; 963.4 EVAL the same (after F5)
t27P 963.3 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t27P 169.1 NEED ok OneConfigUIScreen (before F5) ; 975.1 NEED ok OneConfigUIScreen (after F5)
```
Pass on both pages; the Settings button worked on the first click in both runs. options.txt is byte-for-byte the same length (8611) before and after F5, as in T26's lines.

## Check 2b (new for recipe 520): saved settings and mod data unchanged by F5 / warm start

`probe-snap.js` before F5 (after the 10-minute lobby) and after the post-F5 lobby was ready, same tab:
```
t27L  812.5 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t27L  947.7 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t27P  821.5 info [T27snap] {"mode":"saved","entries":569,"ls":1,"idb":568,"jars":141}
t27P  963.3 info [T27snap] {"mode":"diff","entries":569,"ls":1,"idb":568,"jars":141,"before":569,"added":0,"removed":0,"changed":0,"addedList":[],"removedList":[],"changedList":[]}
t27L/t27P  A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)  -> after F5: (0 added to options.txt)
```
All 569 stored entries (1 localStorage `mc:` key, 568 IndexedDB records : the 141 jars and 427 other records such as config and mod-data files) came back identical after F5: 0 added, 0 removed, 0 changed. The post-F5 Console shows the same A11/S8 line pattern as b93-26 (packs already in options.txt). Limit: T26 did not take this snapshot, so the comparison with b93-26 is by its options.txt values and Console lines, not by a stored b93-26 snapshot. Pass.

## Check 3: lobby 10 minutes (FPS and memory every 30 s)

- t27L Lithium, stay 207.5-807.8 s (`STAY completed` x2): rAF-FPS **42.9-56.6** (n=20), renderer **5,304-5,460 MB**.
- t27P plain, stay 215.2-815.5 s: rAF-FPS **40.5-56.6** (n=20), renderer **5,191-5,341 MB**.
- No `PAGE GONE`, `RENDERER CRASH` 0, memory flat. Shots `shots\t27L-lobby5.png`, `lobby10.png`, `t27P-lobby5.png`, `lobby10.png`.
- `Compose scene for PolyPlusLobbyScreen failed` **0** in both; `closing it` 0, `The UI hit a rendering error` 0, `CoroutinesInternalError` 0.

T26 b93-26: 47.4-56.5 / 42.4-56.5 FPS. Pass.

## Check 4: join 127.0.0.1:25599, stay 5 minutes (t27L)

```
 987.1 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
 994.2 UNTIL {"ready": true, "level": true, "connection": true}
 995.5 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 FPS 22.2 (first sample, right after join) / 43.1 / 47.0 / 49.2 / 42.4 ; renderer 5,318-5,705 MB
1295.8 SOAK completed screen -
1296.1 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, ...}
count.py: Ticking entity 0 ; lost connection 0 ; JVM loop time budget exceeded 0
```
Pass (300 s in the world, still connected at the end). The 31 `[PP2] relay forward not reachable at :8766` NETLINEs are the same count as T26's t26L (31).

## Check 5: PolyPlus

| count | t27L | t27P |
|---|---|---|
| `Failed to authenticate with Mojang` | **0** | **0** |
| `Reconnecting to PolyPlus WebSocket` | **0** | **0** |
| `was started on the render thread` | **0** | **0** |
| `Mojang rejected this session` (PP3's offline answer) | 2 | 2 |

Pass.

## Check 6: cold start with no DevTools client (nocdp.py)

| | t27NL Lithium (alone) | t27NP plain (1 other browser for 4 of its 4 min) | T26 t26NL / t26NP | B27 b27L / b27P |
|---|---|---|---|---|
| lobby screen, s after Chrome start | **102.8** | **118.5** | 108.6 / 119.8 | 99.1 / 107.2 |
| [S15] lobby-build task (`naiveInitializeData`) | **23.2 s from 58.4 s** | **26.9 s from 71.1 s** | 26.6 / 28.8 s | 21.8 / 24.8 s |
| `Reloading ResourceManager` | 1 | 1 | 1 / 1 | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | 0 / 0 | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | 0 | 0 | 0 / 0 | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 / 0 | 0 / 0 |

```
t27NL started chrome pid 17800 at 02:57:54
t27NL lobbytime: lobby screen 102.8 s after chrome start | lobby-build task 23.2 s from 58.4 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t27NP started chrome pid 2696 at 03:04:46
t27NP lobbytime: lobby screen 118.5 s after chrome start | lobby-build task 26.9 s from 71.1 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
Both runs print the `[S17]` and `[S18]` lines. Pass.

## Check 7: [S19] lines in every run

| run | `[S19] x_fsKind` info line | `[S19] engine answered` warning |
|---|---|---|
| t27L | 2 (35.3 s cold start, 837.4 s after F5) | **0** |
| t27P | 2 (33.5 s, 850.0 s after F5) | **0** |
| t27NL | 1 | **0** |
| t27NP | 1 | **0** |

```
t27L    35.3 info [S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine
t27NL [17800:17380:1228/025825.200:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule ..."
t27NP [2696:16124:1228/030522.296:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule ..."
```
Pass.

## Other numbers (count.py)

- `minecraft - Resource reload failed` 0 and `JVM loop time budget exceeded` 0 in t27L and t27P.
- Console lines: t27L 13,660, t27P 13,219; t27NL 5,903 log lines, t27NP 5,895.

## Not checked, risks

- The old stand-ins jar run (T25's t25X) was not repeated; it was not in this item's list.
- The server join ran only on the Lithium page, through OneClient's All servers -> Direct connect, as in T26.
- t27L, t27P and t27NP shared the PC with one other test browser for part of their runs, so their times are under load. One run per check; timings are single samples.
- The saved-data check compares before/after F5 within b93-27; there is no stored b93-26 snapshot to diff against.
- Memory sampled every 30 s. One PC, headed 1016x780 window.

## Desktop copies (made after verdict: pass)

```n885A7FF6A83CFC52D3E3A5F3D096B5A3FD0D482AA9D1EB81160A69A99E812C98  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-27-lithium.html
EC73B12CFCD3DB6FE70F272D8F569B5562C419A1F4717DCA0EC138057B511C0F  C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-27.html
37E6B44C847A072F8E8CDD904208AFAF1155F9966506EBB60E4995DCB4A901A8  C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-27-WHAT-TO-TEST.txt (= T27-b93-27-test copy)
```
