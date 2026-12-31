# B26: b93-26 = b93-25 + S17 recipe 500 + S18 recipe 510 (item it_abb6dee4)

Written 2026-12-28, about 1:06 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B26-b93-26-build`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop or to another task's folder. No recipe was edited. No diag, diag2, diag3 or diag-lite recipe was used (`D\r500` and `D\r510` each hold exactly one file).

## 1. Final pages

| | b93-26-lithium | b93-26 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-26-lithium.html` | `D\build\webcraft-v31-preview-b93-26.html` |
| bytes | 134,730,431 | 134,730,427 |
| sha256 | `5CD7BDB701AE480A8B9D3C1D7C647C064437E00AE14D94EE3F1CD34D70A59751` | `73BF9F1DE524CF61E99D727F843A960B865CB6578EF12C8C4E127EB9530BD07B` |
| recipes ok / FAIL / skip | **258 / 0 / 1** (`S1-023-remap-scan-indexof`, the same skip as b93-25) | **258 / 0 / 1** (same) |
| fuzzy (old recipes) | 60 (as b93-25) | 59 (as b93-25) |
| ports | 646 | 646 |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| cache key | `6bbaf340813e34a771ba33b3b1081f25_1e9b9b64c163b00e_sound` | `6bbaf340813e34a771ba33b3b1081f25_c5adcb40fe6aa672_sound` |
| build log | `D\logs\build-lithium.log` | `D\logs\build-plain.log` |

The 8 new lines, each `exact x1 renamed {}` in both logs: `S17-500a-lazy-js-error`, `S17-500b-rethrow-uses-throw-stack`, `S17-500c-getjsexception-builds-lazy` (runtime.js), `S17-500d-x-reuses-throw-stack`, `S18-510a-replace-same-text` (js_translator.js), `S18-510b-modjar-parse-last`, `S18-510c1-jar-index-presence`, `S18-510c2-file-exists-uses-index` (js_bridge.js).

Compared line by line with B25's logs (`H\B25-b93-25-build\p25L\build.log`, `p25\build.log`): the only differences are these 8 added lines. Every other entry has the same result as b93-25. Ten old entries (`x2-member-ports`, `x3-member-ports` and similar port relocations) report `exact x2`; they did the same in b93-25 and are multi-site by design, not double applies.

Both pages are byte-identical (same sha256) to S18's test builds `H\S18-b93-25-vfs-lookups\build\webcraft-v31-preview-b93-25-s18-lithium.html` / `-s18.html`, which were built from the same recipe line. So S18's runs on those files apply to these pages too.

## 2. Recipes and order

```
$env:SRC3_STOCK = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;D\r500;D\r510"
$env:SRC3_TAG = "B93-26"; $env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-26%s.html"
cd H; python SRC3-b93-source-190\tools\build22.py lithium > D\logs\build-lithium.log
       python SRC3-b93-source-190\tools\build22.py plain   > D\logs\build-plain.log
```
Free memory before the builds: 16.1 GB. Both exit 0.

| order | recipe | source (copied to `D`) | sha256 (checked against its hand-over) |
|---|---|---|---|
| base | b93-25 line (SRC3 recipes, B25 recipes 385/411/420/430/450, FPS1 440) | unchanged, read in place | as `H\B25-b93-25-build\HANDOVER.md` section 3; rehashed, all match |
| 1 | `500-S17-one-stack-capture-per-exception.json` (4 entries) | `H\S17-b93-25-lobby-build-freeze\recipes\` -> `D\r500\` | `D2DA5F383B6073D3BC4DAFF5A128AA33FF4C4AB79EC5DBE35144F208F0C4066E` (S17 section 3: same) |
| 2 | `510-S18-lookup-fast-paths.json` (4 entries) | `H\S18-b93-25-vfs-lookups\recipes\` -> `D\r510\` | `F741555C59474C45D891D078768064A445AA354506F96E852079D456EA13E76A` (S18 section 3: same) |

## 3. Quick check: one cold start per page, clean storage, no DevTools client

Tool: S18's `nocdp.py` (copied to `D\tools`), wrapped in `D\tools\locked.py` (slot gate: >= 7 GB free, recheck after 10 s, stop rule below 1.5 GB). Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Own profiles `D\prof-b26L`, `D\prof-b26P`, both deleted (`profile deleted True`; `Test-Path` False). 200 s per run; only the Chrome pid each run started was ended (`taskkill /T`).

| | **b26L (Lithium)** | **b26P (plain)** | S18 s18N1L / s18N1P, same bytes, for reference |
|---|---|---|---|
| lobby screen (`[B93-7] screen -> ...PolyPlusLobbyScreen`), s after Chrome start | **110.2** | **122.4** | 104.6 / 104.6 |
| [S15] lobby-build long task | at least **26.8 s** from 61.4 s | at least **30.0 s** from 71.1 s | 24.5 s / 25.2 s |
| `Reloading ResourceManager` | **1** | **1** | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | **0** | **0** | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 / 0 |
| `[S17]` line / `[S18]` line | present / present | present / present | |
| Console lines | 5,883 | 5,882 | |
| gate | slot 1, 16.07 GB free, no other test browser | **slot 2**: another task's run held slot 1 from 01:01:12; 13.22 GB free at take, fell to about 4.5 GB during the run | one browser at a time |

The plain run shared the PC with another test browser, so its slower times (122.4 s, 30.0 s) are a load effect, not a regression: the page is byte-identical to S18's plain test build. The Lithium run (alone) is within about 2-6 s of S18's numbers on the same bytes; run-to-run noise here is about 1-3 s on the task.

Raw lines (`D\logs\b26L.chrome_debug.log`, `D\logs\b26P.chrome_debug.log`; stdout in `D\logs\b26L.stdout`, `b26P.stdout`):
```
b26L [17036:23228:1228/005541.883:INFO:CONSOLE:74] "[S18] resource lookups: String.replace same-text fast path, /_modjar/ path parse remembered, File.exists asks the jar index instead of reading the entry"
b26L [17036:23228:1228/005604.055:INFO:CONSOLE:74] "[S17] engine exceptions: one stack capture per exception (the throw-point stack is kept and the JS Error is built when JS first asks for it)"
b26L [17036:23228:1228/005705.696:INFO:CONSOLE:74] "[S15] long browser task: at least 26.8 s from 61.4 s after page open (4752 loop checks; background threads 3.4 s; sleepers' clock moved ahead 14.7 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b26L [17036:23228:1228/005726.157:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
b26P [35192:41300:1228/010144.879:INFO:CONSOLE:74] "[S18] resource lookups: String.replace same-text fast path, /_modjar/ path parse remembered, File.exists asks the jar index instead of reading the entry"
b26P [35192:41300:1228/010211.350:INFO:CONSOLE:74] "[S17] engine exceptions: one stack capture per exception (the throw-point stack is kept and the JS Error is built when JS first asks for it)"
b26P [S15] long browser task: at least 30.0 s from 71.1 s after page open (4663 loop checks; background threads 3.9 s; sleepers' clock moved ahead 7.9 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b26P [35192:41300:1228/010341.434:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
lobbytime.py: b26L lobby screen 110.2 s after chrome start | lobby-build task 26.8 s from 61.4 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
lobbytime.py: b26P lobby screen 122.4 s after chrome start | lobby-build task 30.0 s from 71.1 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
Other long tasks, both runs, same shape as S18's s18N1L: about 18-22 s at 6 s (mixin class reading), 22-26 s at 33-39 s (Quick Pack font loading), and 13.3-13.5 s at 91-104 s (YACL `AnimatedDynamicTextureImage.createFromImageReader`; 11.5 s in s18N1L).

## 4. What did not apply

Nothing new. The only skip is `S1-023-remap-scan-indexof` (`anchor matched exact 0 / fuzzy 0, want 1`), the same skip b93-21 to b93-25 had.

## 5. Not checked, risks

- Quick check only: no consent clicks, F5/second start, Settings, OneConfig, world join or multiplayer, and no FPS sample. The separate test chat does those.
- The plain run had another test browser beside it, so its timings are under load.
- Risks carried from S17/S18: `_jsError` now holds the throw-point stack (culprit-hint fallback for deep throws); a corrupt jar entry makes `File.exists` return true instead of throwing.
- InitTest was not run.
