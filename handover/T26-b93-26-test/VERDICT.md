verdict: pass

# T26: independent browser test of B26's b93-26 (b93-25 + recipe 500 S17 + recipe 510 S18)

Tester: T26 (item it_da80fcfa), 2026-12-28 about 1:08-1:58 AM PST. I did not build b93-26 and changed none of its recipes or pages.

## Builds under test (sha256 checked before the first run; both match the conductor's message)

| file | sha256 |
|---|---|
| `B26-b93-26-build\build\webcraft-v31-preview-b93-26-lithium.html` | `5CD7BDB701AE480A8B9D3C1D7C647C064437E00AE14D94EE3F1CD34D70A59751` |
| `B26-b93-26-build\build\webcraft-v31-preview-b93-26.html` | `73BF9F1DE524CF61E99D727F843A960B865CB6578EF12C8C4E127EB9530BD07B` |

## Setup and commands

- Harness: `T26-b93-26-test\tools` = copy of `T25-b93-25-test\tools`, with B26's `locked.py` (FPS1's 10 s lock recount), `nocdp.py` and `lobbytime.py`. Step files `logs\t26L.repl.txt` / `logs\t26P.repl.txt` are T25's templates with paths moved to T26. The Lithium join uses T25's working OneClient path (All servers 936,644 -> Direct connect 551,62 -> type -> Connect 595,443) in place of the "Use vanilla" path that had nothing to click in T25.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars` in every run).
- Own profiles `T26-b93-26-test\prof-<tag>`, clean at start, deleted after (`dir prof-*` empty; nocdp prints `profile deleted True`). Only browsers I started were closed.
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were already up and reused.
- `gate.ps1` exits 1 in PowerShell only because Python's SyntaxWarning on p4go.py's docstring goes to stderr; both watchers ended `WATCHER exit rc=0`, `p4go rc=0`.

```
powershell -File tools\gate.ps1 -tag t26L -html <lithium page> -extra <FRZ1 stand-ins jar> -max 2700 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t26L.repl.txt"
powershell -File tools\gate.ps1 -tag t26P -html <plain page>   -extra <FRZ1 stand-ins jar> -max 2100 -steps "...|repl:logs\t26P.repl.txt"
python tools\locked.py python tools\nocdp.py t26NL <lithium page> 240
python tools\locked.py python tools\nocdp.py t26NP <plain page> 240
python tools\count.py t26L ; python tools\count.py t26P ; python tools\lobbytime.py t26NL ; python tools\lobbytime.py t26NP
```

| run | page | slot (lock-events.log) | other test browsers during the run |
|---|---|---|---|
| t26L | Lithium, DevTools | browser2.lock 01:09:09-01:30:47 | 1 at a time (other task's runs) |
| t26P | plain, DevTools | browser.lock 01:25:43-01:41:48 (3 earlier takes were given back by the 10 s recount: "3 locks held") | t26L to 01:30:47, then another task's run |
| t26NL | Lithium, no DevTools | browser.lock 01:44:51-01:49:09 (pid 41500) | none |
| t26NP | plain, no DevTools | browser2.lock 01:51:34-01:55:52 (pid 20904) | another task's run 01:51:33-01:54:10 |

## Check 1: cold start, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens (s) | Reloading ResourceManager before F5 | navigated before F5 | WebGPU before / after F5 |
|---|---|---|---|---|---|
| t26L Lithium | **123.5** | GenericMessageScreen 62.9, Screen 105.0 | **1** | **1** | `webgpu-ok`, `webgpuFailed` null (163.5) / the same (936.3) |
| t26P plain | **120.9** | 61.7 / 104.9 | **1** | **1** | `webgpu-ok` (164.9) / `webgpu-ok` (933.8) |

```
t26L  123.5 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t26L  163.5 EVAL {"url": ".../webcraft-v31-preview-b93-26-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t26L  936.3 EVAL {... "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t26L  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0 ; construction failed 0 ; Repeated startup 0
t26P  120.9 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
t26P  count.py: before F5: Reloading ResourceManager 1 | navigated 1 ; WebGPU failed 0 ; RENDERER CRASH 0
```
(`device lost` 3 in both is RLD1's own info text, as in T25.) T25 b93-25: 120.5 / 120.7 s. Pass on both pages.

## Check 2: settings survive F5, OneConfig before and after F5, lobby Settings button

```
t26L 192.9 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0 screen net/minecraft/client/gui/screens/options/OptionsScreen
t26L 201.6 CLICKTO ok want VideoSettingsScreen tries 1
t26L 188.2 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 210.4 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t26L 220.9 EVAL options.txt {"fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t26L 932.5 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t26L 180.1 NEED ok OneConfigUIScreen (before F5) ; 950.1 NEED ok OneConfigUIScreen (after F5) ; each Escape -> NEED ok PolyPlusLobbyScreen
t26P 188.6 CLICKTO ok want OptionsScreen tries 1 last point 800.0 20.0   <- lobby Settings button, plain page
t26P 197.3 CLICKTO ok want VideoSettingsScreen tries 1
t26P 183.9 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 206.1 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t26P 216.4 EVAL options.txt {"fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"} ; 931.9 EVAL the same (after F5)
t26P 930.3 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t26P 178.5 NEED ok OneConfigUIScreen (before F5) ; 948.4 NEED ok OneConfigUIScreen (after F5)
```
Pass on both pages; the Settings button worked on the first click in both runs.

## Check 3: lobby 10 minutes (FPS and memory every 30 s)

- t26L Lithium, stay 220.9-821.1 s (`STAY completed` x2): rAF-FPS **47.4-56.5** (n=20), renderer **5,226-5,435 MB**.
- t26P plain, stay 216.4-816.6 s: rAF-FPS **42.4-56.5** (n=20), renderer **5,206-5,428 MB**.
- No `PAGE GONE`, `RENDERER CRASH` 0, memory flat. Shots `shots\t26L-lobby5.png`, `lobby10.png`, `t26P-lobby5.png`, `lobby10.png`.
- `Compose scene for PolyPlusLobbyScreen failed` **0** in both; `closing it` 0, `The UI hit a rendering error` 0, `CoroutinesInternalError` 0.

T25 b93-25: 42.0-56.4 / 44.4-56.4 FPS. Pass.

## Check 4: join 127.0.0.1:25599, stay 5 minutes (t26L)

```
 977.7 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
 984.1 UNTIL {"ready": true, "level": true, "connection": true}
 984.9 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 FPS 29.9 / 40.8 / 44.2 / 44.7 / 39.0 ; renderer 5,434-5,654 MB
1286.4 SOAK completed screen -
1286.6 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, ...}
count.py: Ticking entity 0 ; lost connection 0 ; JVM loop time budget exceeded 0 ; DisconnectedScreen in console 0
```
Pass (302 s in the world, still connected at the end).

## Check 5: PolyPlus

| count | t26L | t26P |
|---|---|---|
| `Failed to authenticate with Mojang` | **0** | **0** |
| `Reconnecting to PolyPlus WebSocket` | **0** | **0** |
| `was started on the render thread` | **0** | **0** |
| `Mojang rejected this session` (PP3's offline answer) | 2 | 2 |

Pass.

## Check 6: cold start with no DevTools client (nocdp.py)

| | t26NL Lithium (alone) | t26NP plain (shared with 1 other browser for 2.6 of its 4 min) | B26 b26L / b26P | S18 same bytes |
|---|---|---|---|---|
| lobby screen, s after Chrome start | **108.6** | **119.8** | 110.2 / 122.4 | 104.6 / 104.6 |
| [S15] lobby-build task (`naiveInitializeData`) | **26.6 s from 61.7 s** | **28.8 s from 67.6 s** | 26.8 / 30.0 s | 24.5 / 25.2 s |
| `Reloading ResourceManager` | 1 | 1 | 1 / 1 | |
| `Resource reload failed, restoring` | **0** | **0** | 0 / 0 | |
| `Compose scene for PolyPlusLobbyScreen failed` | 0 | 0 | 0 / 0 | |
| `WebGPU failed` | 0 | 0 | 0 / 0 | |

```
t26NL started chrome pid 30544 at 01:45:06
t26NL [30544:41304:1228/014654.632:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
t26NL [S15] long browser task: at least 26.6 s from 61.7 s after page open (4685 loop checks; background threads 3.4 s; sleepers' clock moved ahead 14.5 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
t26NL lobbytime: lobby screen 108.6 s after chrome start | lobby-build task 26.6 s from 61.7 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
t26NP started chrome pid 21236 at 01:51:49
t26NP [21236:23712:1228/015348.779:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
t26NP [S15] long browser task: at least 28.8 s from 67.6 s after page open (4773 loop checks; background threads 3.8 s; sleepers' clock moved ahead 15.5 s); ... naiveInitializeData(...)
t26NP lobbytime: lobby screen 119.8 s after chrome start | lobby-build task 28.8 s from 67.6 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
Both runs print the `[S17]` and `[S18]` lines. Other long tasks match B26: mixin class reading 18.7-21.0 s at 6 s, Quick Pack fonts 21.5-24.2 s at 34-37 s, YACL image 12.4-13.7 s at 91-99 s. The Lithium page alone is 1.6 s faster than B26's b26L; the plain page under load is 2.6 s faster than B26's b26P (also under load). Neither reaches S18's 104.6 s; the gap is within the 1-6 s run-to-run spread B26 noted. Pass (0 reload failures; times in line with B26).

## Other numbers (count.py)

- `minecraft - Resource reload failed` 0 and `JVM loop time budget exceeded` 0 in t26L and t26P.
- `[STJ1] ... is the same as this build's copy` in both runs; `[FRZ1] stbtt_GetGlyphSDF: 282` cold 4,410 ms (t26L) / 3,696 ms (t26P), 35 / 33 ms from the cache after F5.
- Console lines: t26L 13,640.

## Not checked, risks

- The old stand-ins jar run (T25's t25X) was not repeated; it was not in this item's list.
- The server join ran only on the Lithium page, through OneClient's All servers -> Direct connect, as in T25.
- t26P and t26NP shared the PC with one other test browser for part of their runs, so their times are under load.
- Memory sampled every 30 s. One PC, headed 1016x780 window.
