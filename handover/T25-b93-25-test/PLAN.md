# T25 plan: independent test of b93-25 (b93-24 + recipe 450 Quick Pack time limit + recipe 440 lobby Compose fix)

Tester: T25 (item it_3daacfdf). I test only the final pages the conductor names. I do not test the `pre440` pages, and I do not edit any recipe or page.
`R` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T25-b93-25-test`.

## Harness (copied from T24, with the T24 faults fixed)

`R\tools` is a copy of `T24-b93-24-test\tools`. These parts are changed or new:

| file | what changed | T24 fault it fixes |
|---|---|---|
| `p4-run.py` | new step `clickto:<Screen|Screen>:<x,y;x,y>:<tries>:<wait>`. It clicks the points in turn and, after each click, reads the live screen class with `probe-screen.js`. It stops as soon as the class contains one of the names, and prints `CLICKTO ok` or `CLICKTO FAILED` with the try count and the last screen. | t24P, t24P2 and t24P3: a Settings click that did nothing went unnoticed, and the steps after it ran on the wrong screen. |
| `p4-run.py` | new step `needscreen:<Screen|Screen>`. It only checks the live screen class and prints `NEED ok/FAILED`. It clicks nothing. | Right Shift/Escape and "back on the lobby" were only visible by reading PROBE lines. |
| `probe-inworld.js` | `{ready: level && connection}` for `until:`. The run moves on as soon as the world is joined, without a fixed 30 s sleep. | t24La: a failed join was only found after the fact. |
| `gate.ps1` | Starts only with at most 1 other `browser*.lock` and at least 7 GB free, and counts both again 10 s later before it starts. Steps go in one `|`-separated string. | t24L-void (steps passed as one comma string), and the 10 s recount the conductor asked for. |
| `count.py TAG...` | Prints every number in VERDICT.md from `logs\TAG.stdout` and `logs\TAG.console.log`. It was tested on T24's t24La and t24J2 logs (`T25_LOGS=<dir>`). | Hand greps. |

Click fixes in the step lists (`R\logs\TEMPLATE-L.repl.txt`, `TEMPLATE-P.repl.txt`, `TEMPLATE-X.repl.txt`):
- **Join after a GUI-scale change:** the Lithium run sets guiScale 1 before F5, so the vanilla menu buttons move. Each join click now tries the GUI scale 2 point first, then the scale 1 point, and checks the screen. Multiplayer is `clickto:JoinMultiplayerScreen:500,456;500,403` (at scale 2, 500,456 is Multiplayer; at scale 1 that point is empty space and 500,403 is Multiplayer). Direct Connection is `clickto:DirectJoinServerScreen:500,595;500,637` (the scale 2 point and the scale 1 footer row). `Use vanilla...` is `clickto:PolyPlusMainMenuScreen:180,133` with up to 5 tries. The address is typed only once `DirectJoinServerScreen` is live. The soak starts only after `until:probe-inworld.js:120` says ready.
- **'Prefer vanilla Minecraft?' card:** it is closed with its X (220,61), with `shot:card0`/`card1` before and after. I do not click "Keep OneClient", because that may hide the card for good, and the join path uses the card's "Use vanilla..." button after F5. A closed card cannot be checked by screen class (the screen stays PolyPlusLobbyScreen), so the shots are the evidence. The Settings `clickto` after it is what actually guards the run.
- **Lobby Settings click, retried and verified:** `clickto:OptionsScreen:800,20;800,22:8:4` makes up to 8 clicks, 4 s apart, and moves on only when `net/minecraft/client/gui/screens/options/OptionsScreen` is live. Then `clickto:VideoSettingsScreen:341,249:4:4` follows the same rule. After Done and Escape, `needscreen:PolyPlusLobbyScreen` checks the run is back on the lobby. A `CLICKTO FAILED` on the Settings button after 8 tries counts against the build, as it did in T24, and I report the Compose counts around it. It does not count as a harness slip.
- If the card is not there after F5 (so there is no `Use vanilla...`), I drive the rest of the join by hand by adding steps to the live `repl:` file, as in t24J2, and record each added step.

## Runs (one Chrome of my own per run, profile `R\prof-<tag>`, clean at start and deleted after; only browsers I started are closed)

| tag | page | seed | steps |
|---|---|---|---|
| t25L | b93-25-lithium | 140 jars + FRZ1 stand-ins jar | cold start, consent, card X, OneConfig, Settings (FOV, GUI scale 1, render distance 24), 10 min lobby, F5, settings check, Got it, OneConfig, Use vanilla, Multiplayer, Direct Connection, 127.0.0.1:25599, 5 min soak |
| t25X | b93-25-lithium | 140 jars + **old** `handover\P1-preview\webcraft-awt-standins.jar` (73,592 B) | cold start, 1 min lobby |
| t25P | b93-25 (plain) | 140 jars + FRZ1 stand-ins jar | cold start, consent, card X, OneConfig, Settings, 10 min lobby, F5, settings check, OneConfig |

Order: t25L first, t25X after t25L's cold start (only if the gate allows a second browser), then t25P. Command per run:
```
powershell -File R\tools\gate.ps1 -tag <tag> -html <page> -extra <stand-ins jar> -max <2700|1200|2100> -steps "until:R\tools\probe-ready.js:900|startup:first|probe:R\tools\probe-records2.js|probe:R\tools\probe-screen.js|shot:lobby0|repl:R\logs\<tag>.repl.txt"
```
(`<tag>.repl.txt` is a copy of the matching TEMPLATE.) The p4go watcher ends a run on exit, crash, 5 minutes with no log output, or P4_MAX. Each run is a tracked background job, so its end wakes me. After every run I run `python R\tools\count.py <tag>`.

## Checklist (both pages, Lithium first)

1. **Cold start** reaches PolyPlusLobbyScreen (record s; b93-24: 119.4 s Lithium, 122.5-131.1 s plain). Before F5: exactly 1 `Reloading ResourceManager` and 1 `navigated`. `webgpuFailed` null and the canvas is `webgpu-ok` before and after F5. 0 `WebGPU failed`.
2. **Settings and OneConfig:** `CLICKTO ok want OptionsScreen`. Live fov, guiScale and renderDistance after F5 equal the values set (92 / 1 / 24), as does options.txt. `NEED ok OneConfigUIScreen` before and after F5.
3. **10 min lobby:** rAF-FPS range and renderer/tree MB (MEM every 30 s), plus `[CR1]` crash-log lines. No `PAGE GONE` and no black screen (`lobby5`/`lobby10` shots). FPS is reported but does not fail the build alone (b93-24 Lithium: 20.3-27.2).
4. **Server 5 min (Lithium):** `until probe-inworld ready`, then `SOAK completed`, still `level/connection true` at the end. Count `Ticking entity`, `lost connection` and real disconnect screens (`Disconnected` lines that are port descriptions are listed separately).
5. **PolyPlus:** `Failed to authenticate with Mojang` 0, `Reconnecting to PolyPlus WebSocket` 0, `was started on the render thread` 0.
6. **Old stand-ins jar (t25X):** `[STJ1] ... is older than this build's copy ... loaded in its place`, the `[FRZ1] stbtt_GetGlyphSDF: 282` time (about 3-17 s cold), and 0 `minecraft - Resource reload failed`.
7. **New for b93-25** (each run, from count.py):
   - `Compose scene for PolyPlusLobbyScreen failed` (b93-24: about 2.3 a second in the lobby, 1457 in t24La) and `CoroutinesInternalError`. Recipe 440 should take these down.
   - `without a good frame in between; closing it` and `The UI hit a rendering error` (b93-24: 2 of 7 runs). Expected 0.
   - Lobby FPS (same as check 3).
   - `minecraft - Resource reload failed` and `JVM loop time budget exceeded` (recipe 450, Quick Pack's time limit). Expected 0.
   - Error kinds new against T24's t24La (`python R\tools\errkinds.py logs\t25L.console.log ..\T24-b93-24-test\logs\t24La.console.log`).

**Pass** needs checks 1, 2, 4, 5 and 6 to hold on the Lithium page, and checks 1 and 2 on the plain page. A lobby UI close (`closing it`) in any run will be named in VERDICT.md. On pass only: copy both pages to `C:\Users\JJ\Desktop\Webcraft\` with the same names and write `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-25-WHAT-TO-TEST.txt` in plain words (what is new since b93-24, first start takes about 2-3 minutes, keep the tab in front). On fail, nothing is copied.

## Not covered by the harness

- A closed `Prefer vanilla` card is checked only by screenshot.
- The scale 1 point for Direct Connection (500,637) comes from the vanilla footer layout and was not seen in a T24 run. If it misses, `CLICKTO FAILED` names it and I finish the join by hand.
- No browser has run with the new `clickto`/`needscreen` steps yet. `p4-run.py` parses (`ast.parse` ok), and count.py was run on T24 logs.
