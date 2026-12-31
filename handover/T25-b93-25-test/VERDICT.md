verdict: pass

# T25: independent browser test of B25's b93-25 (b93-24 + recipe 450 QP1 + recipe 440 FPS1)

Tester: T25 (item it_3daacfdf). I did not build b93-25 and changed none of its recipes or pages. The `-pre440` files were not tested.

## Builds under test (sha256 checked before the first run; both match the conductor's message)

| file | sha256 |
|---|---|
| `B25-b93-25-build\build\webcraft-v31-preview-b93-25-lithium.html` | `1466592CDFECA402C2F6B3FE8CBE8F974EE4B2165DFA1795792370EB5A47CC65` |
| `B25-b93-25-build\build\webcraft-v31-preview-b93-25.html` | `A881668481391432BF83B2B4E8E36437C86D2F282B99759957694E9916E2F4BF` |

## Setup and commands

- Harness: `T25-b93-25-test\tools`, which is T24's tools plus the fixes in `PLAN.md`: the `clickto`/`needscreen` steps in `p4-run.py`, `probe-inworld.js`, the 10 s gate recount and `count.py`.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). t25X seeded the old `handover\P1-preview\webcraft-awt-standins.jar` (73,592 B) in its place.
- Each run had its own headed Chrome with profile `T25-b93-25-test\prof-<tag>`, clean at the start and deleted after (`Test-Path` False for all 3). I closed only browsers I started.
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were up and reused.

```
powershell -File tools\gate.ps1 -tag <tag> -html <page> -extra <stand-ins jar> -max <2700|2100|1200> -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\<tag>.repl.txt"
python tools\count.py t25L t25P t25X
```

| run | page | gate | result |
|---|---|---|---|
| t25L | Lithium | 22:05:37, 0 locks, 16.9 GB free | cold start, consent, OneConfig, settings, 10 min lobby, F5, settings and OneConfig after F5, join, 5 min soak. Watcher exited rc=0 |
| t25P | plain | 22:08:57, 1 lock (t25L), 11.5 GB free | cold start, consent, OneConfig, settings, 10 min lobby, F5, settings and OneConfig after F5. rc=0 |
| t25X | Lithium, old jar | after t25P ended, 1 lock (t25L) | cold start, 1 min lobby. rc=0 |

**Join path note (harness, not build):** after F5, t25L's lobby showed no "Prefer vanilla Minecraft?" card, because the run had closed it with its X before F5. So the planned `Use vanilla...` path had nothing to click (`CLICKTO FAILED want PolyPlusMainMenuScreen`). The two vanilla-menu `clickto` steps then failed too, as expected, since the screen was still `PolyPlusLobbyScreen`. I cut the rest of the step file and finished the join by hand through OneClient's own server panel. Steps added to `logs\t25L.repl.txt`: `All servers` (936,644), which opens OneClient's Servers view, then `Direct connect` (551,62), typing `127.0.0.1:25599`, and `Connect` (595,443). Shots `t25L-k2.png` and `t25L-k3.png`. This is the OneClient lobby flow JJ uses.

## Check 1: cold start, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens (s) | Reloading ResourceManager before F5 | navigated before F5 | WebGPU before / after F5 |
|---|---|---|---|---|---|
| t25L Lithium | **120.5** | GenericMessageScreen 57.4, Screen 103.3 | **1** | **1** | `webgpu-ok`, `webgpuFailed` null / the same (151.1, 933.3) |
| t25P plain | **120.7** | 63.9 / 115.8 | **1** | **1** | `webgpu-ok` / `webgpu-ok` (165.8, 942.7) |
| t25X Lithium | 132.4 | 65.5 / 114.9 | 1 | 1 | |

`WebGPU failed` 0, `RENDERER CRASH` 0, `construction failed` 0, `Repeated startup` 0 in all three. (`device lost` 2-3 matches are RLD1's own info text "reloads with WebGL2 only on GPU evidence (device lost ...)".) For comparison, b93-24 took 119.4 s and b93-23 177.7 s. Pass on both pages.

## Check 2: settings survive F5, OneConfig before and after F5

```
t25L 180.3 CLICKTO ok want OptionsScreen tries 1 ... screen net/minecraft/client/gui/screens/options/OptionsScreen
t25L 188.9 CLICKTO ok want VideoSettingsScreen tries 1
t25L 175.6 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 208.5 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t25L 208.6 EVAL options.txt {"fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t25L 928.9 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t25L 162.0 NEED ok OneConfigUIScreen (before F5) ; 946.9 NEED ok OneConfigUIScreen (after F5) ; each Escape -> NEED ok PolyPlusLobbyScreen
t25P 186.3 CLICKTO ok want OptionsScreen tries 1 ; 200.8 CLICKTO ok want VideoSettingsScreen tries 1
t25P 181.0 live {"fov": "70", "guiScale": "0", "renderDistance": "4"} -> 220.1 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}
t25P 938.1 live {"fov": "92", "guiScale": "1", "renderDistance": "24"}   <- after F5
t25P 175.6 NEED ok OneConfigUIScreen (before F5) ; 956.9 NEED ok OneConfigUIScreen (after F5)
```
Pass on both pages. The lobby Settings button worked on the first click in both runs, where T24's plain runs failed 7 times out of 7.

## Check 3: lobby 10 minutes (memory every 30 s)

- t25L Lithium, stay from 208.6 to 808.8 s: rAF-FPS **42.0 to 56.4**, renderer 5,195 to 5,463 MB. Shots `t25L-lobby5.png`/`lobby10.png`.
- t25P plain, stay from 220.1 to 820.3 s: rAF-FPS **44.4 to 56.4**, renderer 5,251 to 5,446 MB.
- No `PAGE GONE` and no renderer crash. Memory stayed flat. b93-24 Lithium ran at 20.3 to 27.2 FPS.

## Check 4: join 127.0.0.1:25599, stay 5 minutes (t25L)

```
1272.2 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
1279.3 SCREEN LevelLoadingScreen
1280.9 UNTIL {"ready": true, "level": true, "connection": true}
FPS 31.0 / 45.4 / 38.8 / 43.3 / 40.8 ; renderer 5,307-5,726 MB
1585.2 SOAK completed ; 1585.4 PROBE {"screen": null, "level": true, "connection": true}
console: Ticking entity 0, lost connection 0, JVM loop time budget exceeded 0
```
Pass. The 2 `Disconnected` matches are PolyBlur's port-description line at 55.0 and 859.9 s, not a disconnect.

## Check 5: PolyPlus

| count | t25L | t25P | t25X |
|---|---|---|---|
| `Failed to authenticate with Mojang` | **0** | 0 | 0 |
| `Reconnecting to PolyPlus WebSocket` | **0** | 0 | 0 |
| `was started on the render thread` | **0** | 0 | 0 |
| `Mojang rejected this session` (PP3's offline answer) | 2 | 2 | 0 |

Pass.

## Check 6: older stand-ins jar in mods storage (t25X)

```
4.4 info [STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar (73592 bytes, stand-ins version 0) is older than this build's copy (version 1, 80414 bytes): this build's copy is loaded in its place, the stored file is not changed
85.2 [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 (1947360 px, 3674 ms)
minecraft - Resource reload failed 0 ; JVM loop time budget exceeded 0 ; lobby at 132.4 s
```
Pass. The font step took 3.7 s. Cold font steps in the other runs: t25L 3.7 s, t25P 4.2 s, and 33-39 ms from the cache after F5.

## Check 7: the b93-25 fixes (count.py)

| count | t25L | t25P | t25X | b93-24 (T24) |
|---|---|---|---|---|
| `Compose scene for PolyPlusLobbyScreen failed` | **0** | **0** | 0 | 1,457 (t24La), about 2.3 a second |
| `... closing it` / `The UI hit a rendering error` | **0 / 0** | **0 / 0** | 0 / 0 | 2 of 7 runs |
| `CoroutinesInternalError` | 0 | 0 | 0 | 2-9 per run |
| `minecraft - Resource reload failed` | **0** | **0** | 0 | 0 |
| `JVM loop time budget exceeded` | 0 | 0 | 0 | 0 |
| lobby FPS | 42.0-56.4 | 44.4-56.4 | 30.3-35.7 (1 min, next to t25L) | 20.3-27.2 |

Error kinds against T24's t24La (`python tools\errkinds.py logs\t25L.console.log ..\T24-b93-24-test\logs\t24La.console.log`):
- Errors and warnings dropped from 7,677 to 1,161.
- The rss.xml retry loop dropped from 1,233 to 12, `relay forward not reachable` from 1,253 to 35, and `net::ERR_FAILED` from 2,529 to 99.
- The only new kinds are 1-line items from the server join, which t24La never reached: `Soft-stubbing unknown class: io/netty/...` and `ClientHandshakePacketListener`, PolyPlus chat/invite `SessionRejectedException`, `ClientCommandInternals` argument ambiguity (wWaypoints), and ModernFix timing lines.

## Not checked, risks

- The server join ran only on the Lithium page, as the item asks. It used OneClient's own Direct connect, not the vanilla Multiplayer screen.
- The closed "Prefer vanilla" card stays closed after F5. That is PolyPlus behaviour, but it means my planned vanilla join path is not available after F5.
- Memory was sampled every 30 s, not every 5 s. Only this PC's GPU, a 1000x680 headed window, and up to 2 of my test browsers at once.
