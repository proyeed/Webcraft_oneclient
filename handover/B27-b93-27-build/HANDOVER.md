# B27: b93-27 = b93-26 + S19 recipe 520 (item it_113d67a4)

Written 2026-12-28, about 2:12 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B27-b93-27-build`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop or to another task's folder. No recipe was edited. No diag recipe was used (`D\r500`, `D\r510`, `D\r520` each hold exactly one file). Nothing is switched off, skipped, stubbed or delayed, and no time limit was changed.

## 1. Final pages

| | b93-27-lithium | b93-27 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-27-lithium.html` | `D\build\webcraft-v31-preview-b93-27.html` |
| bytes | 134,730,723 | 134,730,723 |
| sha256 | `885A7FF6A83CFC52D3E3A5F3D096B5A3FD0D482AA9D1EB81160A69A99E812C98` | `EC73B12CFCD3DB6FE70F272D8F569B5562C419A1F4717DCA0EC138057B511C0F` |
| recipes ok / FAIL / skip | **259 / 0 / 1** (skip `S1-023-remap-scan-indexof`, same as b93-26) | **259 / 0 / 1** (same) |
| recipes in header / ports | 260 / 646 | 260 / 646 |
| fuzzy lines | same count as b93-26's log (58 by `sls "  fuzzy x"`) | same as b93-26 (57) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build log | `D\logs\build-lithium.log` (72 s, exit 0) | `D\logs\build-plain.log` (77 s, exit 0) |

Both pages have the same sha256 as S19's test builds `H\S19-engine-fskind-modjar\build\webcraft-v31-preview-b93-25-s19-lithium.html` / `-s19.html` (S19 section 6). Those were built from the same recipe line, so S19's runs on them (s19N1L, s19N1P, 0 x_fsKind differences) apply to these bytes.

Compared with B26's logs by `D\tools\cmplog.py` (every `ok`/`FAIL`/`skip` line, text-exact):
```
only in new:
    ok   S19-520-fskind-modjar-zero   jvm:js_translator.js   exact x1 renamed {}
only in old:
(none)
```
Same result for both pages. Every recipe line from b93-26 is unchanged.

## 2. Recipes and order (dir list)

```
$env:SRC3_STOCK      = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;D\r500;D\r510;D\r520"
$env:SRC3_TAG = "B93-27"; $env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-27%s.html"
cd H; python SRC3-b93-source-190\tools\build22.py lithium > D\logs\build-lithium.log
      python SRC3-b93-source-190\tools\build22.py plain   > D\logs\build-plain.log
```
(full paths used in the actual run; free memory before: 10.75 GB.)

| order | recipe | source -> copy | sha256 (checked) |
|---|---|---|---|
| base | b93-25 line (SRC3 recipes, B25 recipes, FPS1 440) | read in place | as B26 |
| 1 | `500-S17-one-stack-capture-per-exception.json` | `H\B26-b93-26-build\r500\` -> `D\r500\` | `D2DA5F38...C4066E` (= B26) |
| 2 | `510-S18-lookup-fast-paths.json` | `H\B26-b93-26-build\r510\` -> `D\r510\` | `F741555C...E13E76A` (= B26) |
| 3 | `520-S19-fskind-modjar.json` | `H\S19-engine-fskind-modjar\recipes\` -> `D\r520\` | `E43D020755BCFC7E11D788719C7A267F8F93A0696832FD28A75B78E2F5884686` (= S19 section 2) |

## 3. Smoke: one cold start per page, DevTools closed (nocdp)

Tools: S19's `run.ps1` (path changed to `D`), `nocdp.py`, `locked.py`, `lobbytime.py`, copied to `D\tools`. Gate in run.ps1: >= 7 GB free and at most one other test browser; then the shared slot lock with its 10 s recount. Seed: 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Profiles `D\prof-b27L`, `D\prof-b27P` deleted (`profile deleted True`, `Test-Path` False). 220 s per run; only the Chrome pid each run started was ended (`taskkill /T`).

| | **b27L (Lithium)** | **b27P (plain)** | b26L / b26P (B26, for reference) |
|---|---|---|---|
| Chrome start | 01:58:37 | 02:04:39 | |
| lobby screen, s after Chrome start | **99.1** | **107.2** | 110.2 / 122.4 |
| [S15] lobby-build task | at least **21.8 s** from 59.4 s | at least **24.8 s** from 60.8 s | 26.8 / 30.0 s |
| `Reloading ResourceManager` | **1** | **1** | 1 / 1 |
| `Resource reload failed, restoring` | **0** | **0** | 0 / 0 |
| `Compose scene for PolyPlusLobbyScreen failed` | **0** | **0** | 0 / 0 |
| `WebGPU failed` | 0 | 0 | 0 / 0 |
| `[S19] x_fsKind` info line | **1** | **1** | |
| `[S19] engine answered` warning | **0** | **0** | |
| Console lines (CONSOLE entries / log lines) | 5,808 / 5,892 | 5,809 / 5,893 | |
| gate / lock | slot 1, 16.31 GB free, 0 other test browsers (waited about 7 min while T26's t26NP held slots) | slot 1, 16.66 GB free, 0 other test browsers | |

Both runs ran alone, so they are faster than B26's (which shared the PC). One cold start each; noise is at least 1-3 s.

Raw lines (`D\logs\b27L.chrome_debug.log`, `D\logs\b27P.chrome_debug.log`; stdout `D\logs\b27L.stdout`, `b27P.stdout`):
```
b27L [14444:3232:1228/015908.326:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"
b27L [14444:3232:1228/015959.094:INFO:CONSOLE:74] "[S15] long browser task: at least 21.8 s from 59.4 s after page open (4639 loop checks; background threads 3.1 s; sleepers' clock moved ahead 9.0 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b27L [14444:3232:1228/020016.086:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
b27P [30168:31204:1228/020511.142:INFO:CONSOLE:74] "[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"
b27P [30168:31204:1228/020606.213:INFO:CONSOLE:74] "[S15] long browser task: at least 24.8 s from 60.8 s after page open (4747 loop checks; background threads 3.6 s; sleepers' clock moved ahead 10.0 s); time by looping method: net.caffeinemc.mods.lithium.common.world.section.RandomTickingSectionDataHelper.naiveInitializeData(...)
b27P [30168:31204:1228/020626.228:INFO:CONSOLE:74] "[B93-7] screen -> org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen"
lobbytime.py: b27L lobby screen 99.1 s after chrome start | lobby-build task 21.8 s from 59.4 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
lobbytime.py: b27P lobby screen 107.2 s after chrome start | lobby-build task 24.8 s from 60.8 s | reloads 1 | reload failed 0 | compose failed 0 | WebGPU failed 0
```
`[S17]` and `[S18]` lines are present in both runs too (see stdout).

## 4. Not run, risks

- Quick check only: no consent clicks, F5/second start, Settings, OneConfig, world join, multiplayer or FPS sample. The separate test chat does those.
- One cold start per page; timings are single samples.
- Risk carried from S19: if a later Webcraft beta lets `/_modjar` paths through `FileExports.clean()`, recipe 520 must be rechecked (its 64-call check would warn and switch itself off on a non-zero engine answer).
- InitTest was not run. Nothing copied to the Desktop.
