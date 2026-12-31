# B28: b93-28 = b93-27 + S20 recipe 530 (item it_3921ed4a)

Written 2026-12-28, about 3:32 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B28-b93-28-build`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop or to another task's folder. No recipe was edited. No diag recipe was used (`D\r500`, `D\r510`, `D\r520`, `D\r530` each hold exactly one file; S20's `diag` folder was not touched). Nothing is switched off, skipped, stubbed or delayed, and no time limit was changed.

## 1. Final pages

| | b93-28-lithium | b93-28 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-28-lithium.html` | `D\build\webcraft-v31-preview-b93-28.html` |
| bytes | 134,730,943 | 134,730,943 |
| sha256 | `990A5691E8FCAD581D3D2C6DE402A37CAA99D58A810DB4D628818AE0DEBEC761` | `A6583DDD1B43B3FF53F174DCDBEF248A4B145B925C8457A328A86DDC52C72ACB` |
| recipes ok / FAIL / skip | **263 / 0 / 1** (b93-27: 259 / 0 / 1; skip `S1-023-remap-scan-indexof`, same) | **263 / 0 / 1** (same) |
| recipes in header / ports | 264 / 646 | 264 / 646 |
| fuzzy lines (`sls "  fuzzy x"`) | 58 (b93-27: 58) | 57 (b93-27: 57) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build log | `D\logs\build-lithium.log` (74 s, exit 0) | `D\logs\build-plain.log` (70 s, exit 0) |

Both pages have the same sha256 as S20's test builds `H\S20-b93-lookup-paths\build\webcraft-v31-preview-b93-25-s20-lithium.html` / `-s20.html` (S20 HANDOVER section 5), which were built from the same recipe line.

Compared with B27's logs by `D\tools\cmplog.py` (every `ok`/`FAIL`/`skip` line, text-exact), both pages:
```
only in new:
    ok   S20-530a-modjar-kind-first   jvm:js_bridge.js       exact x1 renamed {}
    ok   S20-530b-path-resolve-no-op-replace jvm:js_bridge.js       exact x1 renamed {}
    ok   S20-530c-modjar-parse-no-op-strip jvm:js_bridge.js       exact x1 renamed {}
    ok   S20-530d-log-line            jvm:js_bridge.js       exact x1 renamed {}
only in old:
(none)
```
Every recipe line from b93-27 is unchanged; 530 adds 4 exact x1 matches.

## 2. Recipes and order (dir list)

```
$env:SRC3_STOCK      = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;D\r500;D\r510;D\r520;D\r530"
$env:SRC3_TAG = "B93-28"; $env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-28%s.html"
cd H; python SRC3-b93-source-190\tools\build22.py lithium > D\logs\build-lithium.log 2>&1
      python SRC3-b93-source-190\tools\build22.py plain   > D\logs\build-plain.log 2>&1
```
(full paths used in the actual run; free memory before: 16.0 GB.)

| order | recipe | source -> copy | sha256 (checked) |
|---|---|---|---|
| base | b93-25 line (SRC3 recipes, B25 recipes, FPS1 440) | read in place | as B27 |
| 1 | `500-S17-one-stack-capture-per-exception.json` | `H\B27-b93-27-build\r500\` -> `D\r500\` | `D2DA5F383B6073D3BC4DAFF5A128AA33FF4C4AB79EC5DBE35144F208F0C4066E` (= B27) |
| 2 | `510-S18-lookup-fast-paths.json` | `H\B27-b93-27-build\r510\` -> `D\r510\` | `F741555C59474C45D891D078768064A445AA354506F96E852079D456EA13E76A` (= B27) |
| 3 | `520-S19-fskind-modjar.json` | `H\B27-b93-27-build\r520\` -> `D\r520\` | `E43D020755BCFC7E11D788719C7A267F8F93A0696832FD28A75B78E2F5884686` (= B27) |
| 4 | `530-S20-path-chain.json` | `H\S20-b93-lookup-paths\recipes\` -> `D\r530\` | `2BDA1D9D7E3B105E29B5EEE416F7676C0D73859F64E17D927F18919BD12CE868` (= S20 section 3) |

## 3. Smoke: one cold start per page, DevTools closed (nocdp)

Tools: B27's `run.ps1` (path changed to `D`), `nocdp.py`, `locked.py`, `lobbytime.py`, `cmplog.py`, copied to `D\tools`. Gate in run.ps1: >= 7 GB free and at most one other test browser; then the shared slot lock with its 10 s recount. Seed: 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Profiles `D\prof-b28L`, `D\prof-b28P` deleted (`profile deleted True`, `Test-Path` False). 220 s per run; only the Chrome pid each run started was ended (pids 38028, 38408; neither alive afterwards).

| | **b28L (Lithium)** | **b28P (plain)** | b27L / b27P (B27, for reference) |
|---|---|---|---|
| Chrome start | 03:17:07 | 03:23:47 | |
| lobby screen, s after Chrome start | **106.7** | **118.2** | 99.1 / 107.2 |
| [S15] lobby-build task | at least **24.1 s** from 61.8 s | at least **25.6 s** from 69.8 s | 21.8 / 24.8 s |
| `Reloading ResourceManager` | **1** | **1** | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | **0** | **0** | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 / 0 |
| `[S19] x_fsKind` info line | **1** | **1** | 1 / 1 |
| `[S19] engine answered` warning | **0** | **0** | 0 / 0 |
| `[S20] path chain` line (once per realm) | 2 | 2 | |
| Console lines (CONSOLE entries / log lines) | 5,812 / 5,896 | 5,806 / 5,890 | 5,808 / 5,892, 5,809 / 5,893 |
| gate / lock | 16.18 GB free, 0 other test browsers; waited for pid 21532 to go first; slot 1 at 16.32 GB | 15.6 GB free, **1 other test browser** (the b93-27 test chat's); slot 2 at 14.26 GB | B27's runs were alone |

Timing note: B27's runs had the PC to themselves; b28P shared it with the b93-27 test browser, and b28L started right after another task took its slot turn. Single cold starts move 1-3 s on their own (S20 saw this too), so these lobby times are not a measure of 530. S20's direct timer pair (getResource -0.88 s) is the measurement for 530.

Raw lines (`D\logs\b28L.chrome_debug.log`, `D\logs\b28P.chrome_debug.log`; stdout `D\logs\b28L.stdout`, `b28P.stdout`):
```
b28L [38028:40024:1228/031712.965:INFO:CONSOLE:74] "[S20] path chain: /_modjar exists/isFile/isDirectory ask the engine kind before the vault-name test, Path.resolve and the /_modjar parse skip no-op replaces"
b28L [38028:40024:1228/031739.926:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"
b28L [38028:40024:1228/031834.584:INFO:CONSOLE:74] "[S15] long browser task: at least 24.1 s from 61.8 s after page open (4650 loop checks; background threads 3.5 s; sleepers' clock moved ahead 11.1 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b28L [38028:40024:1228/031853.718:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
b28P [38408:38184:1228/032422.784:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"
b28P [38408:38184:1228/032523.324:INFO:CONSOLE:74] "[S15] long browser task: at least 25.6 s from 69.8 s after page open (4730 loop checks; background threads 4.2 s; sleepers' clock moved ahead 10.8 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b28P [38408:38184:1228/032545.165:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
lobbytime.py: b28L lobby screen 106.7 s after chrome start | lobby-build task 24.1 s from 61.8 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
lobbytime.py: b28P lobby screen 118.2 s after chrome start | lobby-build task 25.6 s from 69.8 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
`[S17]` and `[S18]` lines are present in both runs too (see stdout).

## 4. Not run, risks

- Quick check only: no consent clicks, F5/second start, Settings, OneConfig, world join, multiplayer or FPS sample. The separate test chat does those.
- One cold start per page; timings are single samples, and b28P shared the PC with one other test browser.
- Risk carried from S19/S20: 520 and 530's `/_modjar` exactness rests on `FileExports.clean()` refusing `ModJarFs.inside()` paths; recheck on a new Webcraft beta.
- InitTest was not run. Nothing copied to the Desktop.
