verdict: fail

# T36: independent browser test of b93-36s (B36S stage build), Lithium and plain

Tester: T36 (item it_e90356e2), 2026-12-28 about 2:29-4:20 PM PST (PC clock). I built none of b93-36s and changed no recipe or page. No engine build, no InitTest. Nothing copied to the Desktop (conductor's steering: the b93-36s pages were already copied there at 2:28 PM PST). Only Chrome instances I started (own `--user-data-dir` `T36-b93-36-test\prof-<tag>`, deleted after each run) were used and closed; JJ's own Chrome was open on this PC the whole time and was not touched.

## Why it fails (short)

1. **The OneClient (PolyPlus) lobby never opens in a fresh profile, on both pages, cold start and F5.** Every start logs four
   `[mod:PolyPlus/Lobby] Scene bundled:<snowy_village|desert_village|cherry_grove|lush_cave> did not load [java/util/concurrent/CompletionException: java.lang.NullPointerException: Cannot invoke "java.util.concurrent.CompletionStage.toCompletableFuture()" because the return value of "java.util.function.Function.apply(Object)" is null]`
   and then `[mod:PolyPlus/Lobby] The lobby can't run, using the vanilla title screen until the next launch`. The game shows the PolyPlus onboarding card and then the vanilla Minecraft title screen. T29 (b93-29, same harness, same 141 jars) had 0 such lines and reached `PolyPlusLobbyScreen`. Seen in 5 of 5 starts of b93-36s (t36L, t36P, t36L2 cold, t36L2 F5; see table) plus the bisect page.
2. **Bisect:** NET4's own check page `b93-33s-net4` (= b93-33s + recipe 740) fails the same way (run x740), **and so does the control `b93-33s` without 740** (run x733). So 740 is not the cause. See section "Bisect" below.
3. Right Shift did not open OneConfig on the vanilla title screen (`NEED FAILED OneConfigUIScreen screen net/minecraft/client/gui/screens/TitleScreen`, t36L2 408.1 s). On T29 it opened from the lobby. Probably a knock-on of 1 (not checked further).
4. The F5 countdown is off by up to about 30 s (checklist asks for 10-15 s), see check 2.

Most likely fix: not pinned by this item. b93-29 passed in T29, while b93-33s (x733), b93-33s+740 (x740) and b93-36s fail. So the cause lies in b93-30..33s, or outside the page (the conductor says NET5 owns it and is bisecting b93-30/31/32, and FRZ2 queued b93-29 as r4). The failing call is a `thenCompose` function in PolyPlus's lobby scene loader (`LobbyScene.tryNext`, which NET4's inventory lists as `supplyAsync(s, Util.ioPool())`) that returns null instead of a future, so the fix belongs in whatever recipe between b93-29 and b93-33s changed how that lambda or its callee returns.

## Pages under test (sha256 checked before the first run; both equal B36S HANDOVER.md section 2)

```
Get-FileHash ...\B36S-b93-36-stage\build\*.html -Algorithm SHA256
32BE99E78DB8A9B09FC4D2D69292D5CE513951F03FC16A45906835F8DA0196AE  webcraft-v31-preview-b93-36s-lithium.html
B4805EB6BAC850EA6646C8F0047E2E5C39EC430C5BB162E402DB205BD5661E82  webcraft-v31-preview-b93-36s.html
```

## Setup and commands

- Harness: `T36-b93-36-test\tools` = copy of `T29-b93-29-test\tools`. Test-side changes only:
  - `tools\t36-sampler.js` (init script, set through `T36_INIT` in `gate.ps1`, read by `p4-run.py`): once a second logs `[T36cd]` = the countdown box `#s7-load-note` text (its `aria-label`, because S11 paints the digits as wheels) and `[T36card]` = the text of any recipe-790 card (`[data-blk2]`), each when it changes; every 10 s `[T36fr]` = frames presented on `#game_frame` (pass-through counters on `GPUCanvasContext.getCurrentTexture` / WebGL2 `clear`), backend and `document.visibilityState`.
  - `p4-run.py`: new step `bg:<s>` (hidden-tab check, second steering). First version opened a blank tab in front; Chrome under Playwright kept the game tab `visible` (t36L2: `BG hidden visible`), so it now minimises the browser window through CDP `Browser.setWindowBounds {windowState: minimized}` and, if the page still says `visible`, falls back to `Page.setWebLifecycleState frozen/active`.
  - `count.py`: more patterns (`Deque is too big`, `Critical`, `did not load`, `lobby can't run`, `FRAME LOOP STOPPED`, `Tesselating block in world`, `is not for mods`, `[sync XHR]`, NET3/NET4, `[T36*]`).
  - `gate.ps1`: start only at >= 7 GB free; since 15:39 the run also goes through `locked.py --slot1-only` (one test browser on the PC at a time, as FRZ2/WGP1 use).
- Seed: the 140 jars of `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`; `[STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar is the same as this build's copy`). Fresh profile per run, deleted afterwards.
- All http(s) except the relay is aborted by the harness (as in T21-T29), so every mod web request fails fast; PolyPlus has no proxy set.
- Server 127.0.0.1:25599 (pid 28728) and relay 127.0.0.1:8765 (pid 21764) were up (`Get-NetTCPConnection`).

```
powershell -File tools\gate.ps1 -tag t36L  -html <B36S lithium page> -extra <stand-ins jar> -max 2700 -steps "until:tools\probe-ready.js:900|startup:first|probe:tools\probe-records2.js|probe:tools\probe-screen.js|shot:lobby0|repl:logs\t36L.repl.txt"
powershell -File tools\gate.ps1 -tag t36P  -html <B36S plain page>   ... repl:logs\t36P.repl.txt
powershell -File tools\gate.ps1 -tag t36L2 -html <B36S lithium page> ... repl:logs\t36L2.repl.txt   (live step file, steered by hand through the onboarding)
powershell -File tools\gate.ps1 -tag x740  -html NET4-async-futures\build\webcraft-v31-preview-b93-33s-net4-lithium.html -max 600 -steps "until:...:600|startup:first|sleep:10|probe:tools\probe-screen.js|shot:x740"
powershell -File tools\gate.ps1 -tag x733  -html B33S-b93-33-stage\build\webcraft-v31-preview-b93-33s-lithium.html (same steps)
powershell -File tools\gate.ps1 -tag t36L3 / t36P3 (cold start, onboarding, bg:60, 2-min watch; logs\t36L3.repl.txt / t36P3.repl.txt)
python tools\count.py <tag> ; python tools\errdiff.py logs\t36L.console.log ..\T29-b93-29-test\logs\t29L.console.log (and t36P / t29P)
```

| run | page | browser slot (lock-events.log) | what happened |
|---|---|---|---|
| t36L-aborted, t36L-aborted2 | Lithium | 14:30:53, 14:32:49 | stopped by me after 1 min each to fix the countdown sampler (it read the digit-wheel spans); logs kept as `logs\t36L-aborted*.*` |
| t36L | Lithium | 14:34:21-14:42 | cold start; lobby failed; stopped early at 484 s (stuck on vanilla ModsScreen, 1 FPS there) |
| t36P | plain | 14:42:56-14:46:41 | cold start; lobby failed; stopped early at 220 s |
| x740 | b93-33s-net4 Lithium | 14:47:07-14:49:56 | lobby failed |
| t36L2 | Lithium | 15:06:01-~15:22 | cold start, onboarding by hand, settings, title-screen stay, hidden-tab try (not hidden), F5 |
| x733 | b93-33s Lithium (control, no 740) | 15:45:36-15:48:19 | lobby failed |
| t36L3 | Lithium | 16:10:41-16:18:17 | cold start, onboarding, title-screen stay, hidden-tab try (minimise/freeze, not hidden) |
| t36P3 | plain | cancelled before start | the hidden-tab method cannot hide the page, see that section |

JJ's own Chrome was open on this PC during t36L/t36P (his Console log is named `...b93-36s-lithium-20261228-1436-now.log`, i.e. he was running the same page at 14:36), so t36L/t36P timings shared the PC with his tab. t36L2 had no other test browser (FRZ2 released at 15:03:43).

## Check 1: cold start (FAIL: no OneClient lobby)

| run | first menu ready (s) | screen at ready | first screens (s) | Reloading ResourceManager | WebGPU / backend line | `did not load` / `lobby can't run` | Deque / Compose scene / UI error | T29 b93-29 |
|---|---|---|---|---|---|---|---|---|
| t36L Lithium | **141.1** | `PolyPlusOnboardingScreen`, then vanilla `TitleScreen` | GenericMessageScreen 64.6, Screen 116.6 | 1 | `[26.3-web] graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)`; `Using graphics backend WebGPU, using drivers: WebGPU blackwell`; canvases `webgpu-ok` | **4 / 1** | 0 / 0 / 0 | 120.4 s, `PolyPlusLobbyScreen` |
| t36P plain | **144.4** | same | 64.7 / 120.0 | 1 | WebGPU (same lines at 37.0 / 49.3 s) | **4 / 1** | 0 / 0 / 0 | 118.3 s, `PolyPlusLobbyScreen` |
| t36L2 Lithium (alone on the PC) | **137.4** | same | 64.2 / 115.2 | 1 | WebGPU, `webgpu-ok` | **4 / 1** | 0 / 0 / 0 | |
| x740 (b93-33s-net4) | 137.4 | same | 62.4 / 113.5 | 1 | WebGPU | **4 / 1** | | |

```
t36L  117.9 warning [mod:PolyPlus/Lobby] Scene bundled:snowy_village did not load [java/util/concurrent/CompletionException: java.lang.NullPointerException: Cannot invoke "java.util.concurrent.CompletionStage.toCompletableFuture()" because the return value of "java.util.function.Function.apply(Object)" is null]
t36L  125.1 ... Scene bundled:desert_village did not load [same]
t36L  130.8 ... Scene bundled:cherry_grove did not load [same]
t36L  138.2 ... Scene bundled:lush_cave did not load [same]
t36L  138.2 warning [mod:PolyPlus/Lobby] The lobby can't run, using the vanilla title screen until the next launch
t36L  145.3 info [B93-7] lobby check: screen=org/polyfrost/polyplus/client/gui/PolyPlusOnboardingScreen | polyplus=active oneconfig=active | MainMenuReplacement replacesTitleScreen=false enabled=false lobbyFailed=true mainMenu=LOBBY | ...
t36P  120.7 / 127.1 / 133.2 / 141.3 the same four lines ; 141.3 The lobby can't run ...
x740  114.4 / 120.5 / 126.5 / 134.4 the same four lines ; 134.4 The lobby can't run ...
t29L, t29P (b93-29): 0 'did not load', 0 'lobby can't run'
```

Other cold-start counts (count.py, t36L / t36P / t36L2): `Deque is too big` 0/0/0; `Compose scene` 0/0/0; `The UI hit a rendering error` 0/0/0; `WebGPU failed` 0/0/0; `is not for mods` 0/0/0 (JJ's `WebGpuBackend.createWindow is not for mods` did not happen in a fresh profile); `RENDERER CRASH` 0; `Repeated startup` 0; `Resource reload failed` 0.

Critical / ERROR lines:
- `Critical injection failure`: 6 per run, all Lithium `ai.task.launch.BrainMixin` on `Brain::stopAll` / `Brain::tickEachRunningBehavior` (LVT changes, page + server + worker realm). T29 had the same lines.
- `[26.3-web] start of the game loop failed: java.lang.NoClassDefFoundError: Could not initialize class com.sun.jna.Native` (66.2 s) - present in T29 too (same first-attempt line before the loop starts).
- `[ERROR] minecraft - Failed to create block entity ... creaking_heart ... got Block{minecraft:stone}` (lobby scene chunk, 134.4 s), `[WalksyLib] ... ClassCastException` (as T29), `No GUI provider registered for field 'io.github.sjouwer.gammautils...oneconfig$toggle'`.
- errdiff versus T29 (`logs\errdiff-t36L-vs-t29L.txt`, `logs\errdiff-t36P-vs-t29P.txt`), new distinct lines: OneConfig sound downloads now fail as `Webcraft: browser request failed` instead of `Offline sandbox: unreachable remote URL` (recipe 700, expected with the harness's network block), and new soft-stubs `com/mojang/authlib/minecraft/SessionService`, `com/mojang/authlib/services/ProfileResult`, `java/net/NetworkInterface`, `javax/crypto/SecretKeyFactory`, `javax/crypto/spec/PBEKeySpec`, `com/sun/jna/platform/win32/Advapi32Util`.

Time to the menu: 137.4-144.4 s versus T29's 118-120 s. The S11 long-task lines show where: resource pass 1 ran as one 51.7 s task (t36L, from 64.9 s) versus T29's 34.2 s, and the PolyPlus lobby scene attempts (4 scenes, about 6-8 s each) run inside that window. Not separated further.

## Check 2: loading-screen countdown

From `[T36cd]` (page time = performance.now; the box only repaints when the main thread is free):

| run | shown | true time left | lobby/menu at | "Start-up took" | box gone |
|---|---|---|---|---|---|
| t36L cold | 2.0 s `estimating time left`; 37.0 s `about 1:33 left`; 64.7 s `about 1:32 left` (then frozen by a 51.7 s + 22.2 s main-thread stall) | 102 s at 37 s; 74 s at 64.7 s | 138.9 s page time | `Start-up took 2:19` at 138.9 s | 158.1 s (19 s, not 8 s) |
| t36P cold | 36.0 s `1:31`; 64.8 s `1:29`; 120.0 s `about 1:00 left` | 108 s; 80 s; **24 s** | 144.9 s | `Start-up took 2:23` | 164.1 s |
| t36L2 F5 | 2.4 s `about 2:14 left`; 26.0 s `1:45`; 53.2 s `1:41` | about 122 s; 98 s; **71 s** | 124.3 s | `Start-up took 2:04` | 142.1 s |

- "Start-up took M:SS" matches the moment the menu appears (within 0.5 s) and no number stays up after it: pass.
- Accuracy: on the cold start it was within about 10-17 s until resource pass 1 and then 35 s high (t36P, 1:00 shown with 24 s left). On F5 it was 14 s high at once and **30 s high at 53 s** (checklist: within 10-15 s all the way): fail (minor).
- "Start-up took" stays 19 s instead of 8 s (timer fires late, the main thread is busy after the menu).

## Check 3: F5 (t36L2)

```
 749.7 reload ; 872.4 UNTIL ready (122.7 s after the reload) screen PolyPlusOnboardingScreen   <- lobby failed again: 847.6-869.1 the same 4 'did not load' + 'lobby can't run'
 768.4 [S14] compile cache hit (client) 1127/1402 classes from the cache, 275 re-woven live (plugin pre/postApply 263, ... dropped or unmatched configs 15, ...)
 806.6 [S14] compile cache hit (server) 568/604 classes from the cache, 36 re-woven live
 906.2 [T27snap] {"mode":"diff","entries":567,...,"jars":141,"before":567,"added":0,"removed":0,"changed":0}
 906.2 EVAL options.txt {"len": 8611, "lines": 252, "empty": 1, "fov": "fov:0.55", "gui": "guiScale:1", "rd": "renderDistance:24"}   <- set at 445.5 s before F5
 906.3 EVAL {"webgpuFailed": null, "gpu": true, "canvases": ["webgpu-ok"]}
 Reloading ResourceManager whole run 2 (1 per load)
```
Settings and mod data survive F5 and saved classes are reused: pass. The PolyPlus ToS/onboarding card comes back after F5 and the lobby fails again: fail.

## Check 4: lobby stay / Settings / OneConfig

There is no lobby, so the 10-minute lobby stay could not be done. On the vanilla title screen (t36L2): RAF-FPS 58.7-60.0 (lobby phase n=4) and 59.2-60.0 after the hidden-tab try; `[T36fr]` 511-600 presented frames per 10 s; renderer 5,009-5,111 MB; `The UI hit a rendering error` 0. Options opens from the title screen (`CLICKTO ok want OptionsScreen tries 1 last point 398.0 429.0`) and Video Settings (`tries 1`). Right Shift did **not** open OneConfig (`408.1 NEED FAILED OneConfigUIScreen screen net/minecraft/client/gui/screens/TitleScreen`). In t36L the vanilla ModsScreen ran at 1.0 FPS (RAF) for 2 minutes (399.6-429.6 s), first sample 59.1.

## Check 5: join localhost:25599

Not done: the join path of the harness starts from the OneClient lobby ("All servers" -> Direct connect), which never opened. Not tested on either page.

## Check 6: recipe 790 card

`[T36card]` only ever logged empty text in every run (t36L, t36P, t36L2 cold and after F5, x740): the card never appeared. The screen never went dark in these runs.

## Check 7: PolyPlus without proxy, OneConfig downloads

- `[PX1]` 0 lines (no proxy set). `Reconnecting to PolyPlus WebSocket` 0. `Failed to authenticate with Mojang` 0. `Mojang rejected this session` 1 per load (PP3's offline answer, as T29). `[mod:PolyPlus/Legal] Could not fetch the Terms of Service document; trying the cache`, `ModpackDiff`/`Panorama`/`FeaturedServers` fall back without a freeze.
- OneConfig sounds: `[net] NET3 ExecutorService.submit -> background fiber` for `JsonUtils.parseFromUrlAsync`, `TabListManager.ensureLoaded`, `CrashScanner.submitCacheRequest` (46.5-50.6 s). The 5 sound GETs at 46.6 s end in `[sync XHR]` (they fail at once because the harness blocks the network); they ran inside the usual 26 s "Starting Minecraft" task (T29: 29.9 s), so no extra frame stall. NET4 lines: 0 (no Resourcify/ChatTweaks use in these runs). Real downloads were not measured (network blocked).

## Bisect (Lithium pages, fresh profile, same 141 jars, cold start to the first menu)

| run | page | ready (s) | `did not load` / `lobby can't run` | log |
|---|---|---|---|---|
| T29 (5 AM) | b93-29 | 120.4 | 0 / 0 (PolyPlusLobbyScreen) | `T29-b93-29-test\logs\t29L.console.log` |
| x733 | `B33S-b93-33-stage\build\webcraft-v31-preview-b93-33s-lithium.html` (no 740) | 132.2 | **4 / 1** (110.3, 116.1, 121.8, 129.3 s; `lobby can't run` 129.3 s) | `logs\x733.console.log` |
| x740 | `NET4-async-futures\build\webcraft-v31-preview-b93-33s-net4-lithium.html` (b93-33s + 740) | 137.4 | **4 / 1** (114.4-134.4 s) | `logs\x740.console.log` |
| t36L / t36L2 / t36P | b93-36s Lithium / Lithium / plain | 141.1 / 137.4 / 144.4 | **4 / 1** each (+ again after F5 in t36L2) | `logs\t36L*.console.log`, `logs\t36P.console.log` |

```
x733 110.3 warning [mod:PolyPlus/Lobby] Scene bundled:snowy_village did not load [java/util/concurrent/CompletionException: java.lang.NullPointerException: Cannot invoke "java.util.concurrent.CompletionStage.toCompletableFuture()" because ...
x733 129.3 warning [mod:PolyPlus/Lobby] The lobby can't run, using the vanilla title screen until the next launch
x733 132.2 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusOnboardingScreen", ...}
```
I first reported 740 as the suspect from x740 alone; x733 shows that was wrong. No b93-29 rerun was made in this harness today (the conductor cancelled it: FRZ2 runs b93-29 as r4), so a change outside the page has not been ruled out either.

## Hidden-tab check (second steering) - NOT REPRODUCED, so not judged

Goal: after the menu is up, hide the tab for about 60 s, show it again, and watch presented frames for 2 minutes. I looked for `FRAME LOOP STOPPED`, `Tesselating block in world` and the 790 card.

| run | method | `document.visibilityState` while "hidden" | `[T36fr]` frames per 10 s during / after | FRAME LOOP STOPPED / Tesselating / 790 card / WebGL2 context lost |
|---|---|---|---|---|
| t36L2 (Lithium, title screen, 565.5-625.5 s) | blank tab brought to front (`ctx.new_page().bring_to_front()`) | `visible` (`567.5 BG hidden visible`) | 511-598 / 581-600 | 0 / 0 / none / 0 |
| t36L3 (Lithium, title screen, 264.9-324.9 s) | CDP `Browser.setWindowBounds {windowState: minimized}`, then `Page.setWebLifecycleState frozen` | `visible` (`266.9 BG hidden visible`, `BG frozen instead`) | 552-595 / 575-601 | 0 / 0 / none / 0 |

```
t36L3 264.9 t36bg hidden start (window minimised)
t36L3 266.9 t36bg still visible; page frozen instead
t36L3 [T36fr] t=270.0 frames=595 in 10.0s backend=webgpu vis=visible ... t=320.0 frames=552   <- the page kept drawing; Chrome did not freeze a visible page
t36L3 324.9 t36bg shown again ; afterbg RAF-FPS 60.0 / 59.9 / 60.0 / 59.1 ; EVAL canvases ["webgpu-ok"], webgpuFailed null
```
In this Playwright-launched Chrome neither method made the page hidden: the window did not minimise into a hidden state, and Chrome refuses to freeze a visible page. So the game never lost visibility. Frames kept coming, and nothing stopped or showed a card. **This says nothing about JJ's case**, which was a real hidden tab, 205.8-262.1 s, on WebGL2 after `WebGpuBackend.createWindow is not for mods`. It was also done on the vanilla title screen, not the PolyPlus lobby. I did not run the plain page (t36P3): with the same method it could not hide either, and it would have used up shared browser time. Graphics backend in every run: `[26.3-web] graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)` and `Using graphics backend WebGPU`; `is not for mods` 0 in every run. A way to really hide the tab would be a real OS-level cover (another window over it) or `Emulation.setFocusEmulationEnabled false` + a non-Playwright Chrome; FRZ2 owns this freeze.

## Per-check summary

| check | Lithium | plain |
|---|---|---|
| 1 cold start to OneClient lobby | **fail** (menu at 141.1 / 137.4 s, vanilla title; T29 120.4 s) | **fail** (144.4 s; T29 118.3 s) |
| 1 WebGPU, 1 RM reload, 0 Deque / Compose scene / WebGPU failed | pass | pass |
| 2 countdown ends at the menu, "Start-up took" matches | pass (2:19, 2:04 F5) | pass (2:23) |
| 2/3 countdown accuracy (F5 within 10-15 s) | **fail** (30 s high on F5) | not run on F5 |
| 3 F5: settings kept, mod data unchanged, classes reused | pass (fov 0.55 / guiScale 1 / rd 24; snap 0 changed; 1127/1402 + 568/604 from cache) | not run |
| 3 F5 back to lobby | **fail** (lobby failed again) | not run |
| 4 lobby 10 min, Settings button, Right Shift | **fail / not possible** (no lobby; title screen 59-60 FPS; Options opens; Right Shift does not open OneConfig) | not possible |
| 5 join localhost:25599 for 5 min | not possible (no lobby) | not possible |
| 6 790 card | never appeared | never appeared |
| 7 PolyPlus no proxy / OneConfig downloads | fallback without a freeze (network blocked by the harness) | same |
| hidden-tab (steering) | not reproduced (see above) | not run |

## Not checked, risks

- The lobby stay, the server join, the plain F5 and the hidden-tab freeze could not be checked because of the lobby failure, and because the harness cannot hide a Playwright tab.
- t36L and t36P shared the PC with JJ's own Chrome running the same page. t36L2/t36L3/x733/x740 had no other test browser (locked.py slot 1 only, from 15:39 on). Timings are single samples.
- All internet requests except the relay are blocked by the harness, as in T21-T29. This is also how T29 passed.
- t36L and t36P were stopped early by me once the failure was clear. Their logs end at 484 s and 220 s.
- Nothing was copied to the Desktop. All of my test profiles (`prof-t36L`, `prof-t36P`, `prof-t36L2`, `prof-t36L3`, `prof-x733`, `prof-x740`) are deleted. There are 0 `chrome.exe` processes with `T36-b93` in their command line. The locks I removed by hand are logged in `locks\lock-events.log` ("T36 removed own lock ...").
