# B29: b93-29 = b93-28 + S21 recipe 540 (item it_bc66370d)

Written 2026-12-28, about 4:50 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B29-b93-29-build`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop or to another task's folder. No recipe was edited. S21's `diag598` and `diag599` were not copied or used (`D\r500` ... `D\r540` each hold exactly one file). Nothing is switched off, skipped, stubbed or delayed. InitTest was not run.

## 1. Final pages

| | b93-29-lithium | b93-29 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-29-lithium.html` | `D\build\webcraft-v31-preview-b93-29.html` |
| bytes | 134,731,107 | 134,731,103 |
| sha256 | `A8F224220250AA53BDB9A451DC619F35309DD68EEBD85AE1046AA9F0284486AF` | `403FD3D6691CFF24B0295A79B47DEBDEC35A4634521782940CDB30158E1A80C8` |
| recipes ok / FAIL / skip | **265 / 0 / 1** (b93-28: 263 / 0 / 1; skip `S1-023-remap-scan-indexof`, same) | **265 / 0 / 1** (same) |
| recipes in header / ports | 266 / 646 | 266 / 646 |
| fuzzy lines (`sls "  fuzzy x"`) | 58 (b93-28: 58) | 57 (b93-28: 57) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build log | `D\logs\build-lithium.log` (73 s, exit 0) | `D\logs\build-plain.log` (69 s, exit 0) |

`D\tools\cmplog.py` against B28's logs (every ok/FAIL/skip line, text-exact), both pages:
```
only in new:
    ok   S21-540a-hook-key-flag       jvm:js_translator.js   exact x1 renamed {}
    ok   S21-540b-hook-m1-skip        jvm:js_translator.js   exact x1 renamed {}
only in old:
(none)
```

## 2. Recipe line

```
$env:SRC3_STOCK      = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;D\r500;D\r510;D\r520;D\r530;D\r540"
$env:SRC3_TAG = "B93-29"; $env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-29%s.html"
cd H; python SRC3-b93-source-190\tools\build22.py lithium > D\logs\build-lithium.log 2>&1
      python SRC3-b93-source-190\tools\build22.py plain   > D\logs\build-plain.log 2>&1
```
(full paths in the actual run.)

| order | recipe | source -> copy | sha256 (checked) |
|---|---|---|---|
| base | b93-25 line (SRC3 190, B25, FPS1 440) | read in place | as B28 |
| 1 | `500-S17-one-stack-capture-per-exception.json` | `H\B28-b93-28-build\r500\` | `D2DA5F383B6073D3BC4DAFF5A128AA33FF4C4AB79EC5DBE35144F208F0C4066E` (= B28) |
| 2 | `510-S18-lookup-fast-paths.json` | `H\B28-b93-28-build\r510\` | `F741555C59474C45D891D078768064A445AA354506F96E852079D456EA13E76A` (= B28) |
| 3 | `520-S19-fskind-modjar.json` | `H\B28-b93-28-build\r520\` | `E43D020755BCFC7E11D788719C7A267F8F93A0696832FD28A75B78E2F5884686` (= B28) |
| 4 | `530-S20-path-chain.json` | `H\B28-b93-28-build\r530\` | `2BDA1D9D7E3B105E29B5EEE416F7676C0D73859F64E17D927F18919BD12CE868` (= B28) |
| 5 | `540-S21-hook-m1-key-test.json` | `H\S21-b93-startup-profile\recipes\` -> `D\r540\` | `3DCF4F82A854C45458A761BAF1C0B957873B6BB08D1BF0BD3B6321FA35B109CF` (= brief) |

## 3. Quick cold start per page, DevTools closed (nocdp)

Tools in `D\tools`: B28's `run.ps1` (path changed to `D`, gate changed to "at most two other test browsers" as the brief allows), `locked.py` (shared slot lock with the 10 s recount), `lobbytime.py`, `cmplog.py`, and S21's `nocdp.py` (same as B28's, also prints `[S20]`/`[S21]` lines). Seed: 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). 220 s per run. Only the Chrome pid each run started was ended (26632, 15164; neither alive afterwards). Profiles `D\prof-b29L`, `D\prof-b29P` deleted (`profile deleted True`, `Test-Path` False). No scratch extracts were made.

| | **b29L (Lithium)** | **b29P (plain)** | b28L / b28P (B28, reference) |
|---|---|---|---|
| Chrome start | 04:28:07 | 04:40:59 | 03:17:07 / 03:23:47 |
| lobby screen, s after Chrome start | **107.5** | **114.8** | 106.7 / 118.2 |
| [S15] lobby-build task | at least **22.1 s** from 65.5 s | at least **26.6 s** from 65.3 s | 24.1 / 25.6 s |
| `[S21] hooked-method wrapper` line | **2** (once per realm: page 04:28:18, worker 04:29:35) | **2** (04:41:09, 04:42:04) | n/a |
| `Reloading ResourceManager` | **1** | **1** | 1 / 1 |
| `Resource reload failed` | **0** | **0** | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | **0** | **0** | 0 / 0 |
| `WebGPU failed` | **0** | **0** | 0 / 0 |
| `[S20] path chain` lines | 2 | 2 | 2 / 2 |
| Console lines (CONSOLE entries / log lines) | 5,810 / 5,894 | 5,809 / 5,893 | 5,812 / 5,896, 5,806 / 5,890 |
| gate / lock | 9.45 GB free, 1 other test browser; slot 2 at 10.60 GB | 14.34 GB free, 1 other test browser; waited for T28's t28NP2 to finish; slot 1 at 15.90 GB | |

### Which starts shared the PC (from `...\webcraft-goal\locks\lock-events.log` and the Chrome process list)

- **b29L** (04:28:07 to about 04:31:47): T28's tester browser `t28P` (`H\T28-b93-28-test`, lock line `t28P pid=37232`, Chrome pid 2780) was still running and released `browser.lock` at 04:28:35, 28 s into my start. Alone after that.
- **b29P** (04:40:59 to about 04:44:39): S22's run `s22D1` (`H\S22-b93-interp-calls`, lock pid 30972, took `browser2.lock` 04:41:13, Chrome pid 13592 started 04:41:28) ran alongside for most of the start and released at 04:44:21. Free memory dipped to 5.5-6.2 GB (lowest sample 5.54 GB at 04:43:12), never near 1.5 GB.
- Note: `locked.py` writes every lock line with the label `P4`, so my own lines look like `P4 ... run pid=28396` (b29L) and `P4 ... run pid=11708` (b29P).

Timing note: single cold starts on a shared PC move 1-3 s on their own (S20 and S21 saw this), so these lobby times are not a measure of 540. S21's profiler pair (-1.13 s hooked-wrapper self time) is the measurement.

Raw lines (`D\logs\b29L.chrome_debug.log`, `D\logs\b29P.chrome_debug.log`; stdout `D\logs\b29L.stdout`, `b29P.stdout`):
```
b29L [26632:24736:1228/042818.460:INFO:CONSOLE:74] "[S21] hooked-method wrapper: the per-call method-def lookup for Immutable* args runs only for methods whose key names an Immutable* type"
b29L [26632:24736:1228/042935.847:INFO:CONSOLE:74] "[S15] long browser task: at least 22.1 s from 65.5 s after page open (4645 loop checks; background threads 3.4 s; sleepers' clock moved ahead 4.9 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b29L [26632:24736:1228/042935.852:INFO:CONSOLE:429] "[S21] hooked-method wrapper: ..." (second realm)
b29L [26632:24736:1228/042954.546:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
b29P [15164:4828:1228/044109.510:INFO:CONSOLE:74] "[S21] hooked-method wrapper: ..."
b29P [15164:4828:1228/044204.816:INFO:CONSOLE:429] "[S21] hooked-method wrapper: ..." (second realm)
b29P [15164:4828:1228/044232.245:INFO:CONSOLE:74] "[S15] long browser task: at least 26.6 s from 65.3 s after page open (4756 loop checks; background threads 4.2 s; sleepers' clock moved ahead 18.6 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b29P [15164:4828:1228/044253.801:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
lobbytime.py: b29L lobby screen 107.5 s after chrome start | lobby-build task 22.1 s from 65.5 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
lobbytime.py: b29P lobby screen 114.8 s after chrome start | lobby-build task 26.6 s from 65.3 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
`[S17]`, `[S18]`, `[S19]` and `[S20]` lines are present in both runs too (see stdout).

## 4. Not run, risks

- Quick check only: no consent clicks, F5/second start, Settings, OneConfig, world join, multiplayer or FPS sample. The separate test chat does those.
- One cold start per page; timings are single samples, and both starts shared the PC with one other test browser for part or most of the run.
- Risk carried from S21: 540 relies on method defs being stored under name+descriptor (0 mismatches in 1.43 M checked calls). Recheck with S21's diag 599 on a new Webcraft beta.
- Risk carried from S19/S20: 520/530 rest on `FileExports.clean()` refusing `ModJarFs.inside()` paths.
