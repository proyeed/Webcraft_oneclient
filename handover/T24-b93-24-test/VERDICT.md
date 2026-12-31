verdict: fail

# T24: independent browser test of B24's b93-24 (both pages)

Tester: T24 (item it_c6db64cf). I did not build b93-24 and changed none of its recipes or pages. Nothing was copied to the Desktop.

**Why fail:** check 2 does not hold on the plain page. In 3 plain runs (t24P, t24P2, t24P3) the lobby's Settings button (800,20) never opened Options. t24P3 alone clicked it 7 times between 180 and 200 s. Live settings stayed at fov 70, guiScale 0, renderDistance 4, so FOV, GUI scale and render distance could not be changed or checked after F5. While those clicks went in, the PolyPlus lobby's Compose scene was failing and being rebuilt about 2 times a second (114 `Compose scene for PolyPlusLobbyScreen failed and has been discarded` lines from 160 to 215 s in t24P3). In 2 of the 7 b93-24 runs the lobby UI then closed (`... failed 3 times without a good frame in between; closing it` and `[CHAT] The UI hit a rendering error and had to close`). No T23 run had that line. Every check on the Lithium page held, and checks 1, 3 and OneConfig held on the plain page.

## Builds under test (sha256 matches B24 HANDOVER section 1)

| file | sha256 |
|---|---|
| `B24-b93-24-build\build\webcraft-v31-preview-b93-24-lithium.html` | `176940E2B0403E9CCED15D1B3D200B028C3F20267F8A28F23A5057C2B783AD5A` |
| `B24-b93-24-build\build\webcraft-v31-preview-b93-24.html` | `ACD7C387FB98CC663B9484392A23CC0EAD08E3F077DE578A8F7E04D301D95C26` |

## Setup and commands

- Harness: T23's `tools` copied to `T24-b93-24-test\tools` and not edited. I added `tools\gate.ps1`, which starts a run only when at most 1 `browser*.lock` is held and at least 7 GB is free, and `tools\errkinds.py`, which compares error kinds.
- Seed: all 140 jars in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Run t24X seeded the old `handover\P1-preview\webcraft-awt-standins.jar` (73,592 B) in its place.
- Each run had its own headed Chrome (`T21_HEADED=1`) with profile `T24-b93-24-test\prof-<tag>`, clean at the start and deleted after (`Test-Path` False for all). I closed only browsers I started.
- I reused server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764), which were already running.
- Console was read through CDP into `logs\<tag>.console.log`, driver output went to `logs\<tag>.stdout`, and the step lists are in `logs\<tag>.repl.txt`.

```
powershell -File tools\gate.ps1 -tag <tag> -html <page> -extra <stand-ins jar> -max <s> -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\<tag>.repl.txt"
  -> python tools\p4go.py <tag> <page> --all <steps>   (env EXTRA_JARS, T21_HEADED=1, M1_RELAY=ws://127.0.0.1:8765/socket/, P4_MAX)
```

| run | page | what | result |
|---|---|---|---|
| t24L-void | Lithium | my gate passed the steps as one string, so the first `until` failed at once | void, harness (logs `t24L-void.*`) |
| t24La | Lithium | cold start, consent, OneConfig, settings, 10 min lobby, F5, settings and OneConfig after F5, join | checks 1, 2, 3, 5 pass. The join missed: guiScale 1 (set in the settings step) moved the menu, so the T23 click points landed on other buttons (watcher rc=6) |
| t24X | Lithium | old stand-ins jar, cold start, 1 min lobby | check 6 pass |
| t24P | plain | cold start, consent, OneConfig, settings, 10 min lobby, F5, OneConfig | settings click missed. UI closed at 278.2 s |
| t24J | Lithium | cold start, consent, then join only | the `Use vanilla...` click (180,133) missed, still on PolyPlusLobbyScreen (rc=6) |
| t24P2 | plain | like t24P, closing the `Prefer vanilla` card first (220,61) | card and settings clicks missed (shot `t24P2-set1.png`) |
| t24J2 | Lithium | interactive steps, cold start, consent, then join | UI closed at 193.7 s. After F5: Got it, Use vanilla, Multiplayer, Direct Connection, joined. Check 4 pass |
| t24P3 | plain | like t24P with 6 retries of the Settings click | 7 clicks, Options never opened |

## Check 1: cold start to the PolyPlus lobby, 1 ResourceManager reload, 1 page load, WebGPU

| run | lobby ready (s) | first screens | Reloading ResourceManager before F5 | page loads before F5 |
|---|---|---|---|---|
| t24La Lithium | **119.4** | GenericMessageScreen 57.3, Screen 104.0 | 1 (39.6 s) | 1 |
| t24X Lithium (old jar) | 127.3 | 61.9 / 110.3 | 1 (42.8 s) | 1 |
| t24J2 Lithium | 128.8 | | 1 (44.4 s) | 1 |
| t24P plain | **131.1** | | 1 (44.1 s) | 1 |
| t24P2 plain | 128.0 | | 1 (40.0 s) | 1 |
| t24P3 plain | 122.5 | | 1 (40.1 s) | 1 |

```
t24La.stdout  119.4 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t24La.stdout  119.4 STARTUP first first-screens(s)={"GenericMessageScreen": 57.3, "Screen": 104.0} peak_tree_MB=6059 peak_renderer_MB=5601
t24La.console   1.7 navigated ...lithium.html   (the next navigation is my F5 at 805.7; the next ResourceManager reload is at 837.1)
t24La.stdout  150.7 EVAL {"webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}   after F5: 923.5 EVAL {... "webgpuFailed": null, "canvases": ["webgpu-ok"]}
t24P.stdout   164.1 EVAL {"webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}   after F5: 934.8 the same
```

`WebGPU failed` appears 0 times in every run. T23 measured 177.7 s (Lithium) and 173.9 s (plain). Pass on both pages.

## Check 2: settings survive F5, Right Shift opens OneConfig before and after F5

Lithium (t24La): **pass**.
```
161.2 PROBE live {"fov": "70", "guiScale": "0", "renderDistance": "4"}      <- before
204.1 PROBE live {"fov": "92", "guiScale": "1", "renderDistance": "24"}     <- set
204.4 EVAL {"fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
919.1 PROBE live {"fov": "92", "guiScale": "1", "renderDistance": "24"}     <- after F5
922.1 EVAL {"fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
155.8 PROBE OneConfigUIScreen (before F5) ; 938.1 PROBE OneConfigUIScreen (after F5, after Got it at 927.7)
```
Plain: OneConfig before and after F5 **pass** (t24P 169.4 s and 949.2 s; t24P2 also 345.9 s after F5). Settings **FAIL / not reachable**:
```
t24P   161.9 clicked 800,20 -> no SCREEN OptionsScreen; 215.8 EVAL fov:0.0 guiScale:0 renderDistance:4 ; after F5 the same
t24P2  click 220,61 (card X) then 800,20 -> nothing; shot t24P2-set1.png still shows the card and the lobby
t24P3  clicked 800,20 x7 (180-200 s) -> 207.0 PROBE PolyPlusLobbyScreen ; 211.7 live fov 70, guiScale 0, renderDistance 4
t24P3  after F5: 369.8 PROBE OneConfigUIScreen (Right Shift works); watcher rc=0, profile deleted, no UI close in this run
```

## Check 3: lobby 10 minutes (memory sampled every 30 s by the harness)

- t24La Lithium, stay from 204 to 805 s, 20 samples: rAF-FPS **20.3 to 27.2**, renderer 5,485 to 5,581 MB, tree 6,427 to 6,556 MB. Screen PolyPlusLobbyScreen at the end. No `PAGE GONE`.
- t24P plain, stay from 216 to 816 s, 20 samples: rAF-FPS **15.7 to 54.4** (45 to 54 after 300 s, once the lobby UI had closed), renderer 5,369 to 5,561 MB.
- `[CR1] ... s: JS heap ...` crash-log lines are in each console. Renderer memory stayed flat in both runs, with no black screen and no renderer crash. T23's lobby ran at 15 to 22 FPS.

## Check 4: join 127.0.0.1:25599 and stay 5 minutes (t24J2, Lithium)

```
621.6 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
628.5 SCREEN LevelLoadingScreen
651.4 PROBE {"screen": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
FPS 61.5 / 46.6 / 48.0 / 48.1 / 46.2 ; renderer 5,092-5,482 MB
953.2 SOAK completed ; 953.3 PROBE {"level": true, "connection": true}
console: Ticking entity 0, lost connection 0, JVM loop time budget 0, Render Frame 0
```
Pass. The 2 `Disconnected` matches are PolyBlur's port-description line (`AbstractMethodError disconnected the client ...`), not a disconnect.

## Check 5: PolyPlus

| count | t24La | t24J2 | t24P | T23 t23L |
|---|---|---|---|---|
| `Failed to authenticate with Mojang` | **0** | **0** | 0 | 85 |
| `Reconnecting to PolyPlus WebSocket` | **0** | **0** | 0 | 40 |
| `was started on the render thread` (main-thread network) | **0** | **0** | 0 | 597 |
| `Mojang rejected this session` (PP3's one-time offline answer) | | 2 | | 0 |

Pass. PP3 385 and PP5 411 both worked.

## Check 6: older stand-ins jar in mods storage (t24X)

```
4.3 info [STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar (73592 bytes, stand-ins version 0) is older than this build's copy (version 1, 80414 bytes): this build's copy is loaded in its place, the stored file is not changed
80.8 [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 (1947360 px, 3733 ms), read from config/webcraft-stbsdf-v1 0 (0 ms)
'minecraft - Resource reload failed' 0 ; 'JVM loop time budget' 0 ; lobby at 127.3 s
```
Pass. The font step took 3.7 s, below the expected about 17 s and close to B24's smoke run (3.3 s) and t24La's own 3.1 s. The `[FRZ1]` line comes only from FRZ1's jar, so the build's copy is the one that ran. (One console line contains "the resource reload failed", but it is a port description at 7.8 s, not a reload failure.)

## Error kinds new against T23 (`python tools\errkinds.py logs\t24La.console.log ..\T23-b93-23-test\logs\t23L.console.log`)

Total errors and warnings: 7,677 in t24La against 2,747 in t23L.
- **The lobby UI closes:** `Compose scene for PolyPlusLobbyScreen failed 3 times without a good frame in between; closing it` followed by `The UI hit a rendering error and had to close`. It happened in t24P at 278.2 s and in t24J2 at 193.7 s; T23 had 0. The preceding discards carry `kotlinx/coroutines/CoroutinesInternalError: Fatal exception in coroutines machinery for DispatchedContinuation[Dispatchers.IO, Continuation at org.polyfrost.polyplus.client.gui.lobbyshell.LobbyChromeKt$QuitButton$3$1$1.invokeSuspend]` and `CompletionHandlerException ... StandaloneCoroutine{Cancelling}`. The discard rate itself (about 2.3 a second) is the same as T23's.
- **HTTP now runs and fails in the browser:** 1,233 `NET1 BrowserFetch GET https://polyfrost.org/rss.xml failed: TypeError: Failed to fetch` (about 1.5 a second, a news retry loop), 1,253 `[PP2] relay forward not reachable at http://127.0.0.1:8766/fwd`, 2,529 `net::ERR_FAILED`, and 410 `Failed to load news`. Other polyfrost, modrinth and status URLs fail a few times each. Port 8766 is MSA1's `msa1relay.py`, which answers `use_post_fwd`, so the forward is not available in this setup. In T23 these calls stopped earlier with `was started on the render thread`.
- **Friends, account status, requests, blocked players and cosmetics** each failed 10 times with `PolyAuthorization$SessionRejectedException: Mojang rejected the current session`, the expected offline answer after PP3.

## Not checked, risks

- Settings after F5 on the plain page (see above). I did not try the vanilla Options path (Use vanilla, then Settings), because the item wants the lobby flow JJ uses.
- I did not prove whether the click loss and UI close come from b93-24's new recipes (for example 411 on Dispatchers.IO fibers) or are T23-era behaviour that got worse. T23 had the same discard rate, and T23's t23L also lost a Settings click.
- Memory was sampled every 30 s, not every 5 s.
- Only this PC's GPU, a 1000x680 headed window, and 1-2 other test browsers sharing the PC.
