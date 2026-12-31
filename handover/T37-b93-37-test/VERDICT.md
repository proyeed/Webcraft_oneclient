verdict: fail

# T37: independent browser test of b93-37 (Lithium + plain) with JJ's pack (testpack-jj)

Tester: T37 (item it_e24ed1ff), 2026-12-28 about 5:18-7:20 PM PST (PC clock). I did not build b93-37 and changed no recipe or page. No engine build, no InitTest, nothing copied to the Desktop. Only Chrome instances I started (`--user-data-dir T37-b93-37-test\prof-<tag>`, deleted after each run) were used and closed; JJ's own Chrome was not touched.

## Why it fails (short)

1. **`Failed to prepare the custom main menu panorama` is logged on every start** (t37L cold 73.1 s, t37L F5 1091.8 s, t37P-stopped cold 1 line). The conductor's steering at about 5:50 PM made any such line a fail. In these runs the cause is the harness's network block: PolyPlus downloads `https://cdn.modrinth.com/.../Alt%20Chaos%20Cubed%20Panorama%201.1%20Shader.zip`, the browser fetch fails (`TypeError: Failed to fetch`), and the line ends `java/io/IOException: Webcraft: browser fetch() failed`. Each start also logs one `minecraft - Resource reload failed, restoring default packs` (68.7 s, 1081.1 s) next to it. **JJ's own b93-36s log has a different cause** for the same line: `53.441 W [mod:PolyPlus/Panorama] Failed to prepare the custom main menu panorama [java/lang/NullPointerException: getTextureManager(...) must not be null]`. With the network blocked, these runs never reach the code path that fails for JJ, so they cannot say whether b93-37 fixes it. (SCN1 owns the lobby-scene/panorama item.)
2. **In t37L the browser showed 1 frame a second for about 3 minutes of the 10-minute lobby stay** (650-840 s): `[LAG1] 10s: browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 586 (58.6/s); worst gap: frame 1032 ms` while `[B93-12] ... last 10 s: game 65 FPS, browser frames 10, frames that drew to the canvas 10`. The game loop kept 50-65 FPS; only the frames the browser presented dropped. It ended when the harness froze and unfroze the page (CDP) at 780-838 s and came back to 55-57 canvas updates a second. Cause not found (no other test browser held the slot then; JJ was using the PC, idle time 0 s). This is the "60 FPS but feels like 1 FPS" symptom from B93-12; I count it as a fail of the lobby-FPS check.
3. Countdown on F5 is off by up to about 30-34 s (checklist: within about 10-15 s all the way), as in T36.

Everything WGP1 and FRZ2 fixed held on the Lithium page with JJ's pack: WebGPU on cold start and after F5, the `[WGP1]` dispatch line, 0 `is not for mods`, the PolyPlus lobby with its 3D scene, 0 `Tesselating block in world`, 0 failed frames after the hide, OneConfig on Right Shift, and 5 minutes on 127.0.0.1:25599 with 0 disconnects.

## Pages under test (sha256 checked before the first run; both equal B37 HANDOVER.md section 3)

```
Get-FileHash ...\B37-b93-37-build\build\*.html -Algorithm SHA256
955F9662F46C8CCC86B70006F87C685F0FA8D7B29196F4E3B3734731605D79BF  webcraft-v31-preview-b93-37-lithium.html
2F9578646B1D40BA3919A476948B2412EF472756988B21E88D78206506A93D12  webcraft-v31-preview-b93-37.html
```

## Setup and commands

- Harness `T37-b93-37-test\tools` = copy of `T36-b93-36-test\tools`, plus FRZ2's `probe-showing.js`, `probe-compile.js`, `probe-sections.js`, `hide60.step` and T29's `probe-inworld.js`. Test-side changes only:
  - `p4-run.py` line 17: `mods = Path(os.environ.get('MODS_DIR', ...input_mods))` (PACK1 step 1).
  - `gate.ps1` line 7: `$env:MODS_DIR='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods'` (PACK1 step 2). Every run logged `seeded 149 jars` (148 testpack-jj + `FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` via `-extra`).
  - `count.py`: added patterns `Failed to prepare the custom main menu panorama`, `frame attempt`, `[WGP1]`, `[FRZ2]`, `graphics: `, `Disconnected`, `Symbol(javaException)`, `reloading with WebGL2`.
- **Network rules (unchanged from T21-T36):** Playwright aborts every http(s) request except the local relay, and Chrome runs with `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost`, so every internet request (Modrinth CDN, PolyPlus API, Mojang) fails at once. Only 127.0.0.1 is reachable: relay ws://127.0.0.1:8765 (pid 21764) and server 127.0.0.1:25599 (pid 28728), both checked with `Get-NetTCPConnection`.
- Fresh profile per run (`prof-t37L`, `prof-t37P`), headed Chrome, no `?webgl=1`. Every run went through `locked.py --slot1-only` (one test browser on the PC) and `watch.py` (exit / 5 min silence / max). Full Console through CDP in `logs\<tag>.console.log`.
- Hidden tab: Playwright's Chrome cannot really hide the page (T36, FRZ2). Each run used both methods FRZ2 used: `bg:60` (window minimise; page stayed `visible`, so CDP `Page.setWebLifecycleState frozen` for 60 s, then `active`), then `hide60.step` (60 s with rAF held and `document.visibilityState` = `hidden`; the page logged `[B93-9] tab hidden` / `tab visible again`).

```
powershell -File tools\gate.ps1 -tag t37L -html B37\build\webcraft-v31-preview-b93-37-lithium.html -extra FRZ1\webcraft-awt-standins.jar -max 3600 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t37L.repl.txt"
powershell -File tools\gate.ps1 -tag t37P -html B37\build\webcraft-v31-preview-b93-37.html (same, -max 3000, repl:logs\t37P.repl.txt)
python tools\count.py t37L   -> logs\count-t37L.txt
python tools\count.py t37P   -> logs\count-t37P.txt ; python tools\count.py t37P-stopped -> logs\count-t37P-stopped.txt
```
The repl files were steered live (onboarding cards and the join, read from screenshots); the exact steps run are in `logs\t37L.repl.txt` and `logs\t37P.repl.txt`.

| run | page | browser slot (lock-events.log) | what happened |
|---|---|---|---|
| t37L | Lithium | 17:19:42-17:50:37 | cold, cards, Right Shift, 10 min lobby, freeze 60 s + hide 60 s, F5, cards, Right Shift, join, 300 s soak |
| t37P-stopped | plain | 17:57:33-18:07:13 | **stopped for host memory**: `P4 stopped own run at stop floor, slot 1 (RAM 0.6, commit 73.0)` (locked.py), and the conductor asked me to stop it (a llama-server not ours used about 11 GB). Browser closed, lock released, profile deleted; logs kept as `logs\t37P-stopped.*`. It had reached the 3D lobby (146.7 s) and OneConfig. |
| t37P | plain | 18:27:06-18:52:01 | rerun from cold after >=7 GB free for 60 s (my wait loop: `memory ok for 60 s at 18:13:34`; gate opened 18:27:04 at 13.6 GB after SCN1's run). Same steps as t37L. Exit: `WATCHER exit rc=5 after 1616 s` (p4-run's non-zero exit after the early soak stop). Note: my 60 s >=7 GB check passed at 18:13:34, then free memory fell to 0.9-4.9 GB while SCN1 ran; the gate itself opened at 18:27:04 on its own 10 s recount at 13.6 GB, not on a fresh 60 s window. |

## Results per check

| check | t37L Lithium | t37P plain |
|---|---|---|
| cold start to PolyPlus lobby | pass: `UNTIL ready PolyPlusLobbyScreen` 129.9 s, `Start-up took 2:06` | pass: 139.6 s, `Start-up took 2:16` |
| WebGPU, no security error | pass: `29.2 graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)`, `39.8 Using graphics backend WebGPU`, `39.8 [WGP1] ...WebGpuBackend.createWindow... runs through ...GpuBackend's callable abstract entry`; `is not for mods` 0, `WebGPU failed` 0, `reloading with WebGL2` 0; EVAL `webgpuFailed: null, canvases: ["webgpu-ok"]` | pass: same lines at 37.1 / 49.8 s; 0 / 0 / 0 |
| F5: WebGPU again, lobby again | pass: `1035.0 graphics: WebGPU`, `1046.0 [WGP1]`; lobby in 124.5 s (`Start-up took 2:04`); `[T27snap] diff ... changed 0`; compile cache hit 1091/1407 + 540/576 | pass: `1055.1 graphics: WebGPU`, `1064.0 [WGP1]`; lobby in 98.9 s (`Start-up took 1:38`) |
| 3D lobby scene (vs `T29-b93-29-test\shots\t29L-lobby5.png`) | pass: `shots\t37L-lobby10.png`, `t37L-bg3.png`, `t37L-c1.png` show the same snowy village, player model and panels as t29L-lobby5; `Scene ... did not load` 0, `lobby can't run` 0 | pass: `shots\t37P-c4.png`, `t37P-bg3.png`; 0 / 0 |
| `Failed to prepare the custom main menu panorama` | **FAIL: 2** (73.1 s, 1091.8 s; cause: harness network block, see top) | **FAIL: 2** (93.2 s, 1094.6 s; same cause) |
| countdown | cold pass (ends `about 0:07 left` then `Start-up took 2:06`, box gone after 7 s); F5 **off by up to 34 s** (t=77 `0:17 left` with 47 s left; t=122 `0:36 left` with 2 s left) | cold: 11-23 s high, then shows `0:57 left` at 134 s with 2 s left (frozen during a stall), `Start-up took` box stayed 24 s (checklist 8 s); F5 within 6-24 s (t=38.9 `1:24` with 60 s left) |
| Right Shift opens OneConfig | pass once the onboarding cards were closed: `1455.6 NEED ok OneConfigUIScreen` (two earlier tries failed with a PolyPlus ToS / Better Grass card on top, shots `t37L-oc1.png`, `t37L-oc2.png`) | pass: `203.4 NEED ok OneConfigUIScreen`, `1230.0 NEED ok` after F5 |
| tab hidden ~60 s then shown | pass: `[B93-9] tab hidden` 841.5 / `tab visible again` 901.5; afterwards `[LAG1] canvas updates 550-575 per 10 s`, RAF-FPS 55.1-57.7; `Tesselating block in world` 0 (the 2 count.py hits are the More Culling port's own info line), `frame attempt ... failed` 0, `FRAME LOOP STOPPED` 0, `Symbol(javaException)` 0; probe-screen still PolyPlusLobbyScreen | pass: hide 873.2-933.2 s; afterbg RAF-FPS 56.0-57.1; 0 / 0 / 0 / 0 |
| 10 min lobby FPS | **FAIL**: RAF-FPS 41.6-59.8 from 238 to 628 s, then **1.0 from 688 to 778 s** (browser frames 9-10 per 10 s from 662 s while game FPS 50-65); game FPS over the stay min/max/avg 1/82/58.7 | pass with a dip: RAF-FPS 36.4-58.2, except 5.2 / 3.6 at 270-300 s (`[LAG1]` browser frames 36-37 and GPU tasks 17-20 per 10 s: the game itself stalled about 40 s, then recovered) |
| server 127.0.0.1:25599 | pass: joined through All servers -> Direct connect (`WEBSOCKET open ws://127.0.0.1:8765/socket/`, `UNTIL level true connection true` 1540.4 s), `SOAK completed` after 300 s, still in world (`shots\t37L-mp5.png`), disconnect/lost-connection lines 0; soak RAF-FPS 25.8-32.1 | **partial**: joined 1258.2 s; soak ran 220 s (1260-1480 s) and stopped when OneConfig's mod screen opened in-world (`1480.9 SOAK-STOP screen Screen`, `shots\t37P-soak-stop.png`; probe at 1483.7: `level true, connection true`). 0 disconnects in those 220 s, but not the full 5 minutes; no time left in the budget for another 30-minute run. Soak RAF-FPS 18.6-48.0 |
| other | `Deque is too big` 0, `Compose scene` 0, `The UI hit a rendering error` 0, `minecraft - Resource reload failed` 2 (one per start, right before the panorama line) | same: 0 / 0 / 0, `Resource reload failed` 2 |

## Not checked, risks

- The panorama line and the paired `Resource reload failed` come from the harness's blocked network here, not from JJ's `getTextureManager(...) must not be null` case. A run with the internet open (or the panorama zip served locally) is needed to judge JJ's flat-lobby report; SCN1 owns that.
- The 1 FPS window in t37L is unexplained and showed once in 2 runs. During it the game loop ran (game 50-65 FPS, GPU tasks 47-61 per 10 s) but Chrome presented 1 frame a second. JJ was active on the PC (idle 0 s), so a desktop effect cannot be ruled out.
- The t37P soak was 220 s, not 300 s; what opened OneConfig's mod screen during scripted walking was not traced (the soak only sends w/a/s/d/space).
- Settings-after-F5, the 790 card and OneConfig downloads were not part of this brief and were not checked. Single runs per page; timings vary.
- JS heap reached its 3586 MB limit after the join in t37L (`[CR1] ... 3586 limit (100%)`); no crash followed during the soak. Not investigated.
- Nothing was copied to the Desktop. My profiles `prof-t37L`, `prof-t37P` are deleted by p4go; 0 `chrome.exe` processes with `T37-b93` in their command line remain (checked after each run). JJ's Chrome and SCN1's browsers were not touched.
