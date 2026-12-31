verdict: fail

# T21: independent browser test of webcraft-v31-preview-b93-21-lithium.html (item it_e742be40)

Tested 2026-12-27, 4:16-5:03 PM PST, by kirocrew-worker (not the author). The build was not edited or rebuilt. `T` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T21-b93-21-test`.

**Why it fails:** settings do not stick after F5. FOV, GUI scale and render distance changed live in the game, but the saved `options.txt` holds `fov:`, `guiScale:` and `renderDistance:` with **empty values**, and after F5 all three were back at their defaults. The other three pass conditions were met: the lobby was reached, the tab survived 10 minutes in the lobby, and the 10.7-minute server stay had no crash and no disconnect.

## Setup
- Build: `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html`, 135,195,046 bytes, sha256 `6D1E5C23FB529BA4FE281844B16B74A6B8FF42F2AD8B16445D53B3E1A24787EA` (matches CR1's HANDOVER). Comparison run: `webcraft-v31-preview-b93-21.html` (sha256 `FD420AB5...` per CR1).
- Jars: all 140 in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `handover\P1-preview\webcraft-awt-standins.jar` (the stdout shows `seeded 141 jars`).
- Harness: CHK-b90-4's tools copied to `T\tools`. In my copy of `p4-run.py` I added:
  - `T21_HEADED=1`: a **headed Chrome on the real GPU**, without SwiftShader, so it matches JJ's setup (WebGPU first);
  - `stay:<s>`: a renderer and tree memory line plus a rAF FPS line every 30 s, and a stop if the renderer dies;
  - `repl:<file>`: steps read live from a file, so I could drive the clicks from screenshots;
  - download capture for `__cr1.save()`.

  I also added `T\tools\probe-options.js` (live OptionInstance values) and `T\tools\t21-series.py`, which pulls the key lines out of a run's logs.
- Browser: only the harness's own Chrome ran (`--user-data-dir` = `T\prof-<tag>`, deleted before and after each run, so each run started from clean storage). The full Console went through CDP (`page.on('console')` + `Log.entryAdded`) to the per-run log.
- Slots: `locked.py` (the same `browser*.lock` files and pid= lines as U1's ulock.py, and the same 7 GB start and 1.5 GB stop rules). `lock-events.log`: `16:16:02 took browser2.lock ... t21a pid=38764 (RAM 18.6 GB)`, `16:51:22 released`; `16:53:38 took ... t21b pid=40876 (RAM 16.2 GB)`, `17:03:19 released`. U1's source build held slot 1 the whole time. The watcher was `watch.py` (exit, crash, or 300 s of log silence); both runs ended `rc=0`.
- Optional relay: the MSA1 sign-in relay was restarted detached through `Win32_Process.Create`: cmd pid 12168, python pid **31528**, listening on 8766 and 8767. `GET http://127.0.0.1:8766/health` returned `{"ok": true, ... "name": "MSA1 local relay", "auth": true, "forward": [5 hosts]}`. Its logs are `handover\PP2-polyplus-login\relay-run\relay-stdout-t21.log` and `relay-stderr-t21.log`. It is left running for JJ; stop it with `Stop-Process -Id 31528`. No Microsoft sign-in was attempted.

## Commands (PowerShell)
```
$T="...\T21-b93-21-test\tools"; $L="...\T21-b93-21-test\logs"; $env:E_LOCK_FIRST=""; $env:EXTRA_JARS="...\P1-preview\webcraft-awt-standins.jar"; $env:T21_HEADED="1"; $env:M1_RELAY="ws://127.0.0.1:8765/socket/"
$env:P4_MAX="4500"; python "$T\p4go.py" t21a "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html" --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" "probe:$T\probe-options.js" shot:lobby0 "repl:$L\t21a.repl.txt"
$env:P4_MAX="1800"; python "$T\p4go.py" t21b "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21.html" --all "until:$T\probe-ready.js:900" startup:first ... click:499,418 ... click:142,547 ... click:574,646 ... stay:300:lobby shot:lobby5 "eval:__cr1.save()" sleep:8
```
The full step list t21a ran is `T\logs\t21a.repl.txt`:
1. Agree (499,418), Skip setup (142,547), Skip tour (574,646);
2. `stay:300` twice, then `__cr1.save()`;
3. the gear (800,20), the FOV slider click, Video Settings, GUI Scale, Render Distance, Done, Escape;
4. a localStorage read, `reload`, then `probe-options`;
5. Got it (590,547), Use vanilla (180,133), Multiplayer (500,456), Direct Connection (500,595), type `127.0.0.1:25599`, Enter;
6. `soak:600` (walking and looking around), then `__cr1.save()`.

## 1. Cold start (t21a, Lithium): lobby reached at 328.8 s, with one automatic page restart
```
    4.7 opened webcraft-v31-preview-b93-21-lithium.html 26.3.3-beta.93
  102.1 error net.minecraft.ReportedException: Render Frame
  102.2 error Caused by: java.lang.RuntimeException: JVM loop time budget exceeded in kotlinx.coroutines.scheduling.CoroutineScheduler.parkedWorkersStackPop()Lkotlinx/coroutines/scheduling/CoroutineScheduler$Worker;
  127.2 log [26.3-web] graphics: WebGPU failed after start (frames failing: net.minecraft.ReportedException: Render Frame); reloading with WebGL2
  127.3 navigated file:///C:/Users/JJ/Desktop/Webcraft/webcraft-v31-preview-b93-21-lithium.html
  147.5 log [26.3-web] graphics: WebGL2 - WebGL2 forced after a WebGPU failure earlier in this tab (...)
  328.8 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  328.8 STARTUP first first-screens(s)={"GenericMessageScreen": 64.9, "Screen": 99.0} peak_tree_MB=6443 peak_renderer_MB=5830
```
- The page showed "Start-up took 3:22" (`T\shots\t21a-lobby0.png`). The first 122 s were lost to the restart.
- The **Render Frame failures are not a WebGPU fault.** They are 19 Render Frame lines, with 31 `JVM loop time budget exceeded in ... CoroutineScheduler.parkedWorkersStackPop` lines behind them. Webcraft still reads them as "WebGPU failed" and reloads with WebGL2, then keeps WebGL2 for the rest of the tab, F5 included.
- The plain build (t21b) never hit this: it has 0 Render Frame lines and stayed on WebGPU.
- Records: `nbtac:partial iris:error sodium-extra:error sodium:error sspb:error`. The four errors are the refused mods.
```
[S11] stall summary at the lobby (3:28 after page open, longtask): 30 stall(s) over 200 ms, 187.7 s stalled in all (90% of the time); top 5: 1) 78.3 s at 49.1 s (Loading resources, pass 1), 2) 23.1 s at 22.2 s (Starting Minecraft), 3) 19.6 s at 182.0 s (Loading resources, pass 2), 4) 16.3 s at 4.0 s (Compiling mods), 5) 14.7 s at 135.9 s (Loading resources, pass 2)
[S15] long browser task: at least 75.5 s from 49.9 s after page open (17743 loop checks; background threads 35.5 s; sleepers' clock moved ahead 23.7 s); time by looping method: org.lwjgl.stb.STBTruetype.stbtt_GetGlyphSDF(...) (mod webcraft_awt_standins) 40.…
[S15] (2nd load) ... 18.8 s from 182.8 s ... looping now in STBTruetype.stbtt_GetGlyphSDF < stbtt_GetCodepointSDF < main.walksy.lib.core.render.font.msdf.MsdfFo…
[S14] compile cache miss (client) first start ... apply 12181 ms (live Mixin transforms 1737 class(es) in 11459 ms, 0 served from the cache)
[S14] (after the auto-reload) compile cache hit (client) 1062/1400 classes from the cache, 338 re-woven live ... saved 4.7s
[S13]: no [S13] line in either run.
```
- The 71-100 s freeze JJ reports matches the single 75.5 s task from 49.9 s. Its biggest part is the walksy MSDF font building glyph SDFs through the awt stand-ins `stbtt_GetGlyphSDF`, about 40 s.
- After F5: lobby at 124 s. `[S11] ... 2:05 after page open: 15 stalls, 117.6 s stalled; top 1) 54.9 s at 50.8 s (Loading resources, pass 1)`. The [S15] line for that start puts Lithium's `RandomTickingSectionDataHelper.naiveInitializeData` first.
- Plain build cold start (t21b): lobby at 239.8 s, with no restart. `[S11] 4:03 after page open: 43 stalls, 221.1 s stalled; top 1) 83.3 s at 68.1 s (Loading resources, pass 1)`.

## 2. Lobby stay, 10 min (t21a, 410-1039 s): the tab survived, with no black screen and no context or device loss
- **Renderer memory (Windows private bytes, every 30 s):** 5113, 5124, 5119, 5124, 5080, 5077, 5061, 5067, 5091, 5080, 5087, 5057, 5058, 5093, 5091, 5093, 5068, 5070, 5061, 5063, 5064 MB. That is flat, with no growth; the Chrome tree stayed at 6024-6088 MB.
- **[CR1] series (every 30 s, 208-925 s CR1 time):**
  - WebAssembly memory: 246 MB, flat.
  - GL textures live: 241, rising to 282 and then flat. GL buffers live: 316, rising to 350 and then flat.
  - WebGPU: 0 MB live, because this tab was on WebGL2.
  - Texture uploads: 598 MB, then 605 MB, then flat.
  - JS heap always read `10 MB used / 10 total / 3586 limit`. The harness's own `performance.memory` read gave the same 10 MB in this first tab session, and 1545/2222 MB after F5, so **CR1's heap number was not usable before F5**.
  - **What grows:** only `mod debug.log buffer ... formatted`, from 1,598 to 124,502 (about 170 lines/s, at its 20,000 cap with older lines rotated out). The top Console shape includes `[mod:mod] Failed to authenticate with Mojang` x5 per 30 s.
- No `webglcontextlost` or `device lost` line, no `RENDERER CRASH`, and no navigation during the stay.
- **FPS:** rAF FPS was 59.6-58.5 for the first 5 min, then 55.6-56.4. `[B93-12] last 10 s: game 60-61 FPS`, and `[LAG1] browser frames 58.4/s, worst gap 53 ms`. I could not reproduce the "1 FPS" feel in the lobby. It does appear during start-up: `[LAG1] 22.9s: browser frames 13 (0.6/s) ... worst gap 19609 ms`.
- **[B93-19] squish:** `254.6 [B93-19] first projection matrix seen: m11/m00 = 0.000 (horizontal FOV ratio), canvas width/height = 1.471 -> DIFFERENT: the picture is squished by 0.000`, again at 1301.1 after F5. The ratio is 0.000, so this looks like the probe read an empty or unset matrix on WebGL2. The screenshots `T\shots\t21a-lobby.png` and `t21a-j4.png` show no squish, and `[B93-12]` reports canvas, CSS and framebuffer all at 1000x680 (aspect 1.471). The plain build on WebGPU printed `m11/m00 = 1.471 ... -> same: no squish from this matrix`.
- **Saved logs:**
  - `T\logs\t21a-webcraft-console-webcraft-v31-preview-b93-21-lithium-20261227-1633-now.log` (after the lobby stay; CR1 printed `saved 9014 line(s)`);
  - `T\logs\t21a-webcraft-console-webcraft-v31-preview-b93-21-lithium-20261227-1651-now.log` (after the server stay).

  `?crashlog` and `save("prev")` were not needed because the tab never died.

## 3. Settings after F5: FAIL
```
 1127.2 PROBE {... "live": {"fov": "92", "guiScale": "1", "renderDistance": "16"}}
 1151.1 PROBE {... "live": {"fov": "92", "guiScale": "1", "renderDistance": "6"}}
 (after Done + Escape, back on the lobby)
 1183.3 EVAL {"lines": 252, "empty": 110, "sample": ["version:5023", "fov:", "fovEffectScale:", "guiScale:", "maxFps:", "renderDistance:", "simulationDistance:", "lang:en_us", "key_key.jump:key.keyboard.space"]}   <- localStorage mc:/options.txt
 1195.7 [OPT1] options.txt: 251 lines, 110 empty values (localStorage mc:/options.txt at page open)
 1195.7 [OPT1] empty keys: ao, biomeBlendRadius, chunkSectionFadeInTime, cutoutLeaves, enableVsync, entityDistanceScaling, entityShadows, forceUnicodeFont, japaneseGlyphVariants, fov, fovEffectScale, darknessEffectScale ... (+98)
 1320.6 PROBE {... "live": {"fov": "70", "guiScale": "0", "renderDistance": "16"}}   <- after F5: all three back to default
```
- The same 110 empty values were already stored by the first (WebGPU) session before its automatic reload (`127.5 [OPT1] ... 110 empty values`). So Options.save writes every OptionInstance-backed numeric or boolean value as an empty string. That happens on every save, not just after a change.
- `JoinMultiplayerScreen` after F5 was drawn at GUI scale Auto (`T\shots\t21a-j2.png`), which also shows the reset.
- `java.io.FileInputStream("options.txt")` gives `FileNotFoundException: /options.txt`, so the file lives only in localStorage `mc:/options.txt`.
- Screens: `T\shots\t21a-set1.png` (Options), `t21a-set3.png`, `t21a-set4.png`, `t21a-set5.png`, `t21a-set6.png`.

## 4. Server join and stay (t21a): PASS
```
 1458.2 WEBSOCKET open ws://127.0.0.1:8765/socket/?transport=websocket
 1466.2 SCREEN LevelLoadingScreen
 1467.6 SCREEN -
 1488.1 PROBE {"screen": null, "overlay": null, "level": true, "connection": true, "lt": {"url": "ws://127.0.0.1:8765/socket/?transport=websocket", "fallback": false}}
 2111.0 SOAK completed screen -
 2111.3 PROBE {"screen": null, ... "level": true, "connection": true, ...}
```
- The stay lasted 10.7 min in the world, walking and looking around. Terrain draws: `T\shots\t21a-j4.png`, `t21a-soak-*.png`.
- Counts in the whole Console: `Ticking entity` 0, `Disconnected` 0, `lost connection` 0. The error count rose only from 3042 to 3056.
- FPS per minute: 59.9, 29.3, 31.3, 32.5, 32.8, 32.8, 33.1, 32.5, 44.3, 41.3.
- Renderer: 5225-5313 MB, flat.

## 5. Plain b93-21 lobby, 5 min (t21b): no crash, WebGPU
- The backend was WebGPU for the whole run. `[B93-12] game 83-94 FPS`, rAF 52.3-56.4.
- Renderer memory: 5278, 5299, 5304, 5304, 5315, 5319, 5314, 5300, 5295, 5304 MB (flat).
- CR1: WebAssembly 365 MB (flat); WebGPU textures 191 MB, then 197 MB live; buffers 57 MB, then 48 MB live.
- `texture uploads total` reads **1,346,272 MB, then 1,358,546 MB**. That is about 1.3 TB, impossible for 9 minutes, so CR1's WebGPU upload counter over-counts (probably writeTexture sizes).
- The debug.log buffer grows about 300 lines/s.
- Saved log: `T\logs\t21b-webcraft-console-webcraft-v31-preview-b93-21-20261227-1703-now.log`.

## JJ's reports vs this test
| report | seen here? |
|---|---|
| lobby lags, then black screen, DevTools closes | **No** in 10 min (Lithium, WebGL2 after the fallback) or in 5 min (plain, WebGPU). Renderer memory, WebAssembly memory and GPU live MB were all flat. DevTools was not open: CDP was attached instead, so CR1's rank-1 suspect, DevTools' async stack chains, was not exercised. |
| squished picture | Not in the screenshots. [B93-19] says DIFFERENT on Lithium/WebGL2 only, with ratio 0.000, which looks like a probe artefact. |
| 1 FPS | Only during start-up (0.6 browser frames/s, 19.6 s frames). The lobby ran at 56-60 FPS and the world at about 30-44 FPS. |
| settings reset after restart | **Yes, reproduced**: options.txt is saved with 110 empty values. |
| start freezes 71-100 s | **Yes**: one 75.5 s task (S15), led by walksy MSDF glyph SDFs in the awt stand-ins, plus the Lithium-only WebGPU-to-WebGL2 restart (about 122 s lost). |

## Logs (all in `T\logs`)
- `t21a.console.log` (full Console, 3.9 MB), `t21a.stdout`, `t21a.mem.tsv`, `t21a.repl.txt`, `t21a.key-lines.txt` (CR1 series, B93-19, S11, S15, GFX, OPT1, LAG1/B93-12 samples, counts, and every MEM/FPS line).
- The same set for `t21b`.
- Screenshots: `T\shots\t21a-*.png`, `T\shots\t21b-*.png`.

## Not checked, and risks
- The lobby stay was 10 min, as asked. JJ's black screen may need longer, or DevTools open.
- The tab is headed and Playwright-driven. Page visibility was not checked separately.
- The CR1 JS-heap reading of 10 MB is unexplained.
- The server's own log was not read. The connection was taken from the client probe, the relay socket, and the absence of disconnect lines.
