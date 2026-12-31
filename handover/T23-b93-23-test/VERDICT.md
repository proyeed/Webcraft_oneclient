verdict: pass

# T23: independent browser test of SRC3's b93-23 (hybrid page, source engines with patch 190)

Tester: T23 (item it_ca00fbfb). I did not write this build and changed none of its code.

## Builds under test (sha256 matches SRC3 HANDOVER section 10)

| file | sha256 |
|---|---|
| `SRC3-b93-source-190\build\webcraft-v31-preview-b93-23-lithium.html` | `C3606F0BA407DF60ECF10E47F224C632D3C3032FD805B11350DF387481F20679` |
| `SRC3-b93-source-190\build\webcraft-v31-preview-b93-23.html` | `F70BB98A0AFA3CC5FDE6CD62E9023F63686D7231E264ADB00642BE2F41FDAB07` |

## Setup and commands

- Harness: T22's `tools` copied to `T23-b93-23-test\tools` (p4go.py, p4-run.py, watch.py, locked.py, probes). Not edited.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus FRZ1's `handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars` in every run).
- Own headed Chrome on the real GPU (`T21_HEADED=1`), profile `T23-b93-23-test\prof-<tag>`, clean at start, deleted after each run (checked: `Test-Path prof-t23L2` = False).
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were already up from T22 and were reused, not restarted.
- Console read through CDP into `logs\<tag>.console.log`; driver output in `logs\<tag>.stdout`; memory in `logs\<tag>.mem.tsv`.

```
$T=...\T23-b93-23-test\tools; $L=...\T23-b93-23-test\logs; $B=...\SRC3-b93-source-190\build
$env:EXTRA_JARS="...\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar"; $env:T21_HEADED="1"; $env:M1_RELAY="ws://127.0.0.1:8765/socket/"
$env:P4_MAX="3600"; python "$T\p4go.py" t23L  "$B\webcraft-v31-preview-b93-23-lithium.html" --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" "probe:$T\probe-options.js" shot:lobby0 "repl:$L\t23L.repl.txt"
$env:P4_MAX="2100"; python "$T\p4go.py" t23P  "$B\webcraft-v31-preview-b93-23.html"         --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" shot:lobby0 "repl:$L\t23P.repl.txt"
$env:P4_MAX="1500"; python "$T\p4go.py" t23L2 "$B\webcraft-v31-preview-b93-23-lithium.html" --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-screen.js" shot:lobby0 "repl:$L\t23L2.repl.txt"
```

Runs:
- `t23L` lithium (slot 1, 18:18-18:41): cold start, OneConfig, 10 min lobby, settings attempt, F5, OneConfig attempt, server join + 5 min. Checks 1, 2, 3, 5, 6, 7-before-F5.
- `t23P` plain (slot 1, 18:45-18:58): cold start, 10 min lobby. Checks 1, 2, 3, 5.
- `t23L2-stopped`: void. The conductor stopped it at 19:03 as the third browser (RAM 1.0 GB). Its logs are kept as `t23L2-stopped.*`.
- `t23L2` lithium rerun (slot 2, started 19:06:11 with 1 other lock, 12.2 GB free): settings then F5, then OneConfig after F5. Checks 4 and 7.

Why t23L2 was needed: in t23L the settings click came after the 10-minute stay, when a PolyPlus "Prefer vanilla Minecraft?" card was showing, and the click at 800,20 did not open Options (`t23L-set1.png`, screen stayed PolyPlusLobbyScreen, live fov 70). After F5 a PolyPlus tour card ("Where to change this later") covered the lobby, and Right Shift did not open OneConfig (`t23L-oc2.png`). Both are my step order, not the build. t23L2 changed the settings before those cards appeared and clicked "Got it" (590,547) on the tour card before Right Shift.

## Check 1: cold start to the PolyPlus OneClient lobby

| run | lobby ready (s) | Reloading ResourceManager before F5 | S8/A11 line |
|---|---|---|---|
| t23L lithium | 177.7 | 1 (48.9 s) | 39.6 s |
| t23L2 lithium | 179.7 | 1 (46.4 s) | 37.7 s |
| t23P plain | 173.9 | 1 (43.9 s) | 35.5 s |

```
t23L.stdout   177.7 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
t23L.stdout   177.7 STARTUP first first-screens(s)={"GenericMessageScreen": 67.2, "Screen": 156.6} peak_tree_MB=6672 peak_renderer_MB=6094
t23L.console     2.1 info [S8-213] options.txt at page open: not saved yet (first start)
t23L.console    39.6 log [webmods] A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)
t23L.console    48.9 log [INFO] minecraft - Reloading ResourceManager: vanilla, adventure-platform-fabric, animatica, ...
                (next Reloading ResourceManager is at 900.7 s, after my F5 at 870.7 s)
t23P.stdout   173.9 STARTUP first first-screens(s)={"GenericMessageScreen": 61.6, "Screen": 151.8} peak_tree_MB=6549 peak_renderer_MB=5973
t23P.console    35.5 log [webmods] A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)
t23P.console    43.9 log [INFO] minecraft - Reloading ResourceManager: ...   (the only one in the run)
```

Pass. Exactly one resource reload on each cold start. The lobby took about 3 minutes in a headed Chrome on this PC, not the 131 s of SRC3's headless src3a.

## Check 2: no reload to WebGL2

```
t23L.console     1.9 navigated file:///.../webcraft-v31-preview-b93-23-lithium.html
t23L.console     4.2 info [RLD1] engine wasm: a failing frame now reloads with WebGL2 only on GPU evidence (...); patched at byte 50630472
t23L.stdout    219.6 EVAL {"url": ".../webcraft-v31-preview-b93-23-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t23L.console   870.8 navigated ...lithium.html      <- my own F5 (reload step at 870.7 s)
t23L.stdout    995.0 EVAL {"url": ".../webcraft-v31-preview-b93-23-lithium.html", "webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
t23P.console     1.7 navigated file:///.../webcraft-v31-preview-b93-23.html   (only navigation in the run)
```

Pass. Backend WebGPU before and after F5, no `webgl=1` in the URL. A grep for those words matches only RLD1's own info line ("reloads with WebGL2 only on GPU evidence (device lost, ...)") and the S11 compile-stall line. The console has no `WebGPU failed`, `device lost`, `context lost`, `RENDERER CRASH`, `construction failed` or `Repeated startup` lines in any of t23L, t23P or t23L2.

## Check 3: font step (FRZ1)

```
t23L.console   105.6 [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 (1947360 px, 20300 ms), read from config/webcraft-stbsdf-v1 0 (0 ms)
t23L.console   933.9 [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 0 (0 px, 0 ms), read from config/webcraft-stbsdf-v1 282 (34 ms)   <- after F5
t23P.console    98.2 [FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 (1947360 px, 19593 ms), read from config/webcraft-stbsdf-v1 0 (0 ms)
```

Pass. About 20 s of glyph work on the first start, 34 ms from the cache after F5.

## Check 4: settings kept after F5 (t23L2)

```
t23L2.stdout  231.6 PROBE {... "live": {"fov": "70", "guiScale": "0", "renderDistance": "4"}}       <- before
t23L2.stdout  258.1 PROBE {... "live": {"fov": "92", "guiScale": "1", "renderDistance": "24"}}      <- set
t23L2.stdout  268.3 EVAL {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
t23L2.stdout  268.3 REPL reload
t23L2.console 268.7 info [S8-213] options.txt at page open: 6 resource pack(s), 4 of them extracted mod pack(s)
t23L2.stdout  405.0 STARTUP reload first-screens(s)={"GenericMessageScreen": 58.4, "Screen": 113.9} peak_tree_MB=7150 peak_renderer_MB=6556
t23L2.stdout  406.4 PROBE {... "live": {"fov": "92", "guiScale": "1", "renderDistance": "24"}}      <- after F5
t23L2.stdout  409.8 EVAL {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}
```

Pass. FOV 92, GUI scale 1 and render distance 24 are live after F5. The game's own options object reads them, not only the stored text. (The `err:options.txt FileNotFoundException` in the probe is the probe trying a Java path that this page does not use; T22's probe shows the same.) The lobby came back 135 s after F5.

## Check 5: 10 minutes in the lobby

```
t23L  (stay 230.7 s -> 831.5 s, 20 samples): RAF-FPS 17.1 ... 22.3; rendererMB 5330-5551; treeMB 6309-6535
t23L.stdout   831.5 STAY completed screen Screen ; 832.0 PROBE {"screen": ".../PolyPlusLobbyScreen", ...}
t23P  (stay 215.9 s -> 816.5 s, 20 samples): RAF-FPS 39.0 (first sample), then 14.5 ... 21.3; rendererMB 5348-5511; treeMB 6260-6437
t23P.stdout   816.5 STAY completed screen Screen ; 817.0 PROBE {"screen": ".../PolyPlusLobbyScreen", ...}
```

Pass. No crash, no `PAGE GONE`. Renderer memory flat. Shots `t23L-lobby5.png`, `t23L-lobby10.png` and `t23P-lobby10.png` show the 3D lobby (no black screen). FPS is the lobby's usual 15-22 on this PC.

## Check 6: join the local server, 5 minutes (t23L)

```
t23L.stdout  1022.3 SCREEN JoinMultiplayerScreen
t23L.stdout  1034.4 typed 127.0.0.1:25599
t23L.stdout  1036.0 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
t23L.stdout  1044.1 SCREEN LevelLoadingScreen
t23L.stdout  1065.8 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
t23L.stdout  FPS 36.2 / 49.6 / 46.2 / 46.5 / 44.9 ; rendererMB 5254-5542
t23L.stdout  1367.2 SOAK completed screen -
t23L.stdout  1367.5 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, ...}
t23L.console counts: Ticking entity 0, lost connection 0, JVM loop time budget 0, Render Frame 0
```

Pass. 301 s of scripted walking in the world, still connected at the end. The 2 `Disconnected` matches are mod-loading lines (Confirm Disconnect config and port names), not a disconnect screen.

## Check 7: Right Shift opens OneConfig before and after F5

```
t23L.stdout    225.2 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}   <- before F5 (t23L)
t23L2.stdout   226.1 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}   <- before F5 (t23L2)
t23L2.stdout   231.6 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}               <- Escape closes it
t23L2.stdout   414.3 clicked 590.0 547.0   (Got it on the tour card)
t23L2.console  419.7 info [P4-key] down code=ShiftRight key=Shift loc=2 target=BODY
t23L2.stdout   424.8 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}   <- after F5
t23L2.stdout   430.3 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
```

Pass. Note for JJ: after F5 the PolyPlus guide card may be on screen, and Right Shift only works after "Got it" closes it (t23L, `t23L-oc2.png`).

## Plain build (t23P)

Checks 1, 2, 3 and 5 pass, with the numbers above.

## Not checked

- Plain build: no settings, F5, OneConfig or server run (not required).
- A world join on the plain build, and stays longer than 10 min in the lobby or 5 min on the server.
- Only this PC's GPU, in a headed test Chrome on a 1000x680 page. Cold start was ~174-180 s here, slower than SRC3's 131 s headless run.
