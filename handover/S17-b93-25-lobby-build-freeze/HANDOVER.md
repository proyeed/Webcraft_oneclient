# S17: the lobby-build main-thread freeze in b93-25 (item it_2e385e47)

Worker: kirocrew-worker, 2026-12-27, 10:38 PM to 11:50 PM PST. `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze`, `H` = `...\webcraft-goal\handover`.
Nothing on the Desktop and no other task's folder was written. No mod, mixin or feature is switched off, skipped, delayed or stubbed, and no time limit was changed. Every exception the game throws is still thrown and caught where it was before.

## 1. Short answer

- **What the lobby-build task is.** It is the one long browser task from about 62 s to about 104 s after page open, while `LobbyScene.build` runs. Two mod callers own most of it (profile `S\logs\s17b-start.cpuprofile`, names from the D1 map). The first is **Lithium's `BlockInfoInitializer.initializeBlockInfo`**, called from `ClientPacketListener.<init>` (its `initializeBlockInfoAfterInit` handler), at 33.0 s of a 66.2 s profiled window. Its `pathing` part alone is 24.2 s. The second is **`SoundManager.play`** at 13.3 s, which is resource lookups through ETF/ESF/EMF and Fabric's `ModNioPackResources`.
- **Why Lithium's step is slow here.** Lithium's `BlockStateBaseMixin.lithium$initializePathNodeTypeCache` calls `WalkNodeEvaluator.checkNeighbourBlocks(new PathfindingContext(view, null), ...)` once per block state. With a null mob this throws a `NullPointerException` in vanilla code (engine, TeaVM wasm), and Lithium catches it. That is real mod behaviour, the same on desktop. With 140 mods it means **36,190 NPEs** (D2 count in s17b), plus about 1,600 other engine exceptions.
- **The Webcraft part.** Each engine exception made **three JS `Error` objects**, and V8 captured a stack for each one:
  1. `takeStackTrace` (TeaVM `fillInStackTrace`), which is kept for the Java stack trace;
  2. `decorateException`, which builds TeaVM's JS-side `Error` subclass at once even when no JS ever asks for it;
  3. the translator's `X()`, which gives the caught throwable a fresh `new Error` as `_jsError`, read only by Webcraft's mod-culprit hint.
- **Recipe 500** makes this one capture: the throw-point `Error` from (1) is kept and reused for (2), which is now built only when JS first asks for it, and for (3).
- **Important limit: the saving exists only while a DevTools client is attached.** That covers every harness run here (Playwright/CDP), the profiler, and JJ's own Chrome while the DevTools Console is open. With CDP attached, V8 records a detailed stack of up to 200 frames for every `new Error` and ignores `Error.stackTraceLimit`. That costs 17-25 µs per Error in plain JS and about 80-90 µs per Error at the game's real depth. Without a client it costs about 0.5 µs (`S\tools\errcost.py`, section 4c). So with DevTools closed, the three captures together cost well under 1 s, and recipe 500 changes the lobby task by noise only (27.6 s to 27.0 s, section 4b).

- **Recommendation.** Fold recipe 500 in anyway. It changes no game behaviour. It takes about 8-17 s off the lobby-build task in every harness or DevTools-open start (Lithium 41.8 s to 34.2 s, plain 45.0 s in T25's t25P, which ran beside another test, to 28.1 s; section 4a), and so it makes every later test start faster. It does not shorten the start for a player with DevTools closed.

## 2. Cause by part, with profile numbers

### 2a. Timers, CDP attached, no profiler (run s17c, diag2 build, Lithium page)
`S\logs\s17c-dump-dump-q.json` (ms, whole start, nearly all inside the lobby-build task):
```
{"T": 3455.6, "Tn": 37790, "lim": 10, "D": 3379.2, "Dn": 37790, "xjs": 142.6, "t_object": 36286, "stk": 4.5, "ne": 2987, "nen": 36286, "X": 3157.1, "Xn": 36286, "limitNow": 10}
```
- `takeStackTrace` `new Error`: 37,790 calls, **3,456 ms** (91 µs each).
- `decorateException` (`new F`, even with `stackTraceLimit=0` and the S6 reuse, `Dfull` 0): 37,790 calls, **3,379 ms** (89 µs each). The same cost as a full capture: the inspector's detailed capture ignores the limit.
- `X()`: 36,286 calls, 3,157 ms, of which `new Error` for `_jsError` was **2,987 ms** (82 µs each). `x_js` was 143 ms and reading `t.stack` 4.5 ms (t is a plain object, never an `Error`).
- In total that is **9.8 s of the 43.6 s** lobby-build task in that run (`[S15] long browser task: at least 43.6 s from 84.3 s`).

### 2b. CPU profile, 2 ms sampling (run s17b, diag build with the jvm__N name map; window 88.5-157.4 s of the profile = the lobby-build task, which the profiler stretches to 68.9 s)
Main-thread self time, background-thread stepping (2.7 s) left out:

| self ms | function | what it is |
|---|---|---|
| 5,279 | `F` (runtime.js) | TeaVM JS-side Error built in `decorateException` (capture 2) |
| 5,219 | `takeStackTrace` | capture 1 (kept) |
| 4,803 | `X` (js_translator.js) | `_jsError = new Error` (capture 3) |
| 4,414 | `(anon)` wrapper (`try{return fn(..)}catch(e){...}`, line 3 col 16) | JS-to-engine call wrapper; the catch landing of the thrown NPE |
| 3,897 | `wasm-function[280209]` | the engine code that throws (PathfindingContext with null mob); all of it under Lithium's call |
| 1,698 + 823 + 643 + ... | engine VFS (`kind` < `exists`), `R.resolve`, `ae`, `read`, `isDir` | resource lookups under `SoundManager.play` |

Nearest Java callers of `takeStackTrace` time (5,219 ms): **5,096 ms** `BlockStateBaseMixin.lithium$initializePathNodeTypeCache < BlockInfoInitializer.pathing < initializeBlockInfo < ClientPacketListener.handler$eim000$lithium$initializeBlockInfoAfterInit`. The other 123 ms are `ChunkAccess.webcraft$mixinFieldInit` (PolyPlus lobby chunks) and Polytone's `GuiModifierManager.getSlotModifiers` (92 `UnsupportedOperationException: Unable to construct this menu by type`).

Inclusive by Java method in the same window (ms): `LobbyScene.build` 37,149; `ClientPacketListener.<init>` 33,051; `BlockInfoInitializer.initializeBlockInfo` 33,027 (of which `pathing` 24,228 and `flags` 8,794); `SoundManager.play` 13,260 (`ModNioPackResources.getPath` 11,102, `ETFDirectory.findDirectoryOf` 9,785, `ModNioPackResources.exists` 6,709); `BlockStateBase$Cache.<init>` 9,636; `LobbyScene.populate` 2,838; `RandomTickingSectionDataHelper.naiveInitializeData` 1,046 (S16's fix holds).

Exception kinds, whole start (D2, `S\logs\s17b-dump-dump-diag.json`): `NullPointerException` 36,190; `UnsupportedOperationException` 92 (Polytone); `IOException` 2 ("multicast unavailable in browser", PolyPlus LobbyServers); 1 each of `FileNotFoundException` (overflowanimations `mojang.png`), `IdentifierException`, `TranslatableFormatException`.

### 2c. Without any DevTools client (sections 4b and 4c)
The same Lithium page shows a lobby-build task of 27.6 s with no client attached, against 41.8 s in the same-session harness run. So **about 14 s of the harness's "~40 s" is the inspector's stack capture on exceptions**, a cost a player with DevTools closed does not pay. The rest (about 27 s) is Lithium's pathing/flags initialisation over every block state, the engine exception throw and catch itself, the sound/resource lookups and the lobby scene. Code reading and the profile show no single large Webcraft-side cost in it: it is spread over many small engine and VFS calls.

## 3. Recipe 500: `S\recipes\500-S17-one-stack-capture-per-exception.json` (4 entries)

sha256 `D2DA5F383B6073D3BC4DAFF5A128AA33FF4C4AB79EC5DBE35144F208F0C4066E`, generator `S\tools\mk500.py` (checks each anchor is x1 in b93-25-lithium's `runtime.js` and `js_translator.js`, dumped to `S\src` by `S\tools\dump25.py`).

| id | target | change |
|---|---|---|
| `S17-500a-lazy-js-error` | `js_all:runtime.js`, `decorateException` | When the exception has its throw-point `Error` from `takeStackTrace` (the S6 pairing), keep it in a WeakMap (`globalThis.__webcraftJavaThrowStack`) and return without building `F`. Without a saved `Error`, it builds `F` at once as before. Logs once: `[S17] engine exceptions: one stack capture per exception (the throw-point stack is kept and the JS Error is built when JS first asks for it)` |
| `S17-500b-rethrow-uses-throw-stack` | `runtime.js`, `b()` (Java exception leaving to JS) | `new F(a,t)` becomes `new F(a,t, savedError)`, so a lazily built `F` has the same `.stack` text as the eager one had (F's existing S6 path). |
| `S17-500c-getjsexception-builds-lazy` | `runtime.js`, `teavmJso.getJSException` | If TeaVM has no JS error yet for a Java exception that has a saved `Error`, it builds `F` with it (`F` registers itself with `setJsException`, so later calls get the same object). |
| `S17-500d-x-reuses-throw-stack` | `jvm:js_translator.js`, `X()` | `t._jsError = new Error` becomes `t._jsError = savedError || new Error`. |

What stays the same:
- Every exception is thrown, propagates and is caught exactly as before. Java's `getStackTrace()` reads the same `takeStackTrace` `Error`.
- `F.stack`, when read, is the same throw-point text as before, because the eager `F` already took it from the same saved `Error` (S6).
- Exceptions without the pairing (`__s` null) take the old path.

What changes, and the risk:
- `_jsError` is now the throw-point stack (10 frames, `Error.stackTraceLimit`) instead of a stack taken at the catch. It is read only by Webcraft's mod-culprit hint (`yr`). For an engine call that throws right away, as here, its first translated frames are the same. When the throw is deeper than 10 frames inside the engine, the hint finds no translated frame and falls back to its existing "stack at report time" path.
- `F` for an exception that no JS code ever asks about is never built. TeaVM's wasm side does not read it. The only JS readers are `b()` and `getJSException`, and both are patched.

Placement: after the b93-25 line, i.e. as the last extra dir: `SRC3_EXTRA_DIRS = H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;S\recipes`. Both pages: the anchors are in shared runtime and translator code.

Diagnostic recipes (measurement only, **do not fold in**): `S\diag\490-S17-diag.json` (D1 name map, D2 exception counts with sample stacks, D3/D4 counters), `S\diag2\491-S17-diag2.json` (timers), `S\diag3\499-S17-D1-only.json`.

## 4. Before / after

### 4a. Cold start, clean profile, harness (Playwright/CDP attached, as all test runs here), 141 jars, headed, one test browser at a time

| | s17L0: b93-25-lithium (as shipped) | **s17L1: b93-25-lithium + 500** | t25P (T25, b93-25 plain, ran next to t25L) | **s17P1: b93-25 plain + 500** |
|---|---|---|---|---|
| lobby ready (`PolyPlusLobbyScreen`, no overlay, showing 1), s after page open | 119.3 | **107.6** | 120.7 | **100.1** |
| lobby-build long task ([S15]) | at least **41.8 s** from 64.1 s | at least **34.2 s** from 60.5 s | at least 45.0 s from 70.2 s | at least **28.1 s** from 63.8 s |
| `Reloading ResourceManager` (whole run) | 1 | **1** | 1 | **1** |
| page loads (`navigated`) | 1 | 1 | 1 | 1 |
| WebGPU | `webgpu-ok`, `webgpuFailed` null | **`webgpu-ok`, null** | `webgpu-ok` | **`webgpu-ok`, null** |
| Right Shift -> OneConfig | | **opened** (`[B93-7] screen -> ...OneConfigUIScreen` at 159.8 s, shot `S\shots\s17L1-oc1.png`) | opened | **opened** (163.4 s, `S\shots\s17P1-oc1.png`) |
| lobby rAF-FPS, every 30 s over a 180 s stay | 49.3-56.5 | **49.4-56.4** (51.5, 49.4, 56.4, 55.9, 53.7, 55.7) | 44.4-56.4 (10 min) | **48.2-56.6** (51.3, 48.2, 56.6, 55.8, 53.9, 56.5) |
| `Compose scene for PolyPlusLobbyScreen failed` | 0 | **0** | 0 | **0** |
| `minecraft - Resource reload failed` | 0 | **0** | 0 | **0** |
| `WebGPU failed` / `RENDERER CRASH` / `JVM loop time budget exceeded` | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |

T25's t25L (same page as s17L0, earlier tonight): lobby 120.5 s, task 39.7 s. No plain baseline was run in this session; t25P is T25's run.

### 4b. Cold start with no DevTools client (Lithium page; `S\tools\nocdp.py`)
Playwright seeds the 141 jars on `seed.html` only and closes. Chrome is then started directly with `--enable-logging` and no debugging port, and the Console is read from `chrome_debug.log`.

| | s17N0: b93-25-lithium | s17N1: + recipe 500 |
|---|---|---|
| `[B93-7] screen -> PolyPlusLobbyScreen`, s after page open | 107.8 | 106.4 |
| lobby-build long task | at least **27.6 s** from 62.3 s | at least **27.0 s** from 60.6 s |
| ResourceManager reloads / reload failed / Compose failed / WebGPU failed | 1/0/0/0 | 1/0/0/0 |

### 4c. Cost of one `new Error` (`S\tools\errcost.html` via `S\tools\errcost.py`, headless, own profile, deleted)
```
(a) no DevTools client:          depth 20 limit 10: 0.47 us | depth 200: 0.48 us | depth 600: 0.84 us | limit 0: 0.14-0.17 us
(b) Playwright / CDP attached:   depth 20 limit 10: 2.24 us | depth 200: 20.95 us | depth 600: 24.11 us | limit 0: 2.29 / 17.05 / 25.28 us
```

## 5. Commands and raw lines

Builds (from `H`; free memory 16.6-17.0 GB):
```
$env:SRC3_STOCK = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;S\recipes"
$env:SRC3_TAG = "S17"; $env:SRC3_OUT = "S\build\webcraft-v31-preview-b93-25%s-s17.html"
python SRC3-b93-source-190\tools\build22.py lithium > S\build\s17-L.log
python SRC3-b93-source-190\tools\build22.py plain   > S\build\s17-P.log
```
Both logs: ok 254 / FAIL 0 / skip 1 (`S1-023-remap-scan-indexof`, as b93-25). The four new lines are `S17-500a..d ... exact x1 renamed {}`, followed by `syntax check: ok 11 scripts`.

| file | bytes | sha256 |
|---|---|---|
| `S\build\webcraft-v31-preview-b93-25-lithium-s17.html` | 134,730,119 | `AAAD4C4D6EB012373C09C6A6F68D0F90C3639EB3553279BA8CFF91A5A464AAE3` |
| `S\build\webcraft-v31-preview-b93-25-s17.html` | 134,730,119 | `DDB31FDCBCB189C5891554FC09A3899886CE91104E14080C9C1D87E719000EB0` |

These are test builds; the build task makes the real b93-26 pages.

Runs (harness = T25's tools copied to `S\t25tools`; step file `S\t25tools\s17.repl.txt`: consent clicks, WebGPU eval, Right Shift / Escape, `stay:180:lobby`):
```
powershell -File S\t25tools\gate.ps1 -tag <tag> -html <page> -extra H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar -max 1500 -steps "until:S\t25tools\probe-ready.js:900|startup:first|probe:S\t25tools\probe-screen.js|shot:lobby0|repl:S\t25tools\s17.repl.txt"
python S\t25tools\count.py <tag>
python S\t25tools\locked.py python S\tools\nocdp.py <tag> <page> 210
python S\tools\p4go-prof.py <tag> <page> --all profstart:2000 "until:S\tools\probe-ready.js:900" profstop:start "dump:S\tools\dump-diag.js" ...
python S\tools\prof_named.py <profile> <dump.json> <from> <to> [focus] [N]   ; prof_s17.py, prof_selfunder.py
```

| run | page | what | logs |
|---|---|---|---|
| s17a | b93-25-lithium | profile, baseline | `S\logs\s17a.*`, `s17a-start.cpuprofile` |
| s17b | diag (D1-D4) | profile + name map + exception counts | `S\logs\s17b.*`, `s17b-start.cpuprofile`, `s17b-dump-dump-diag.json` |
| s17c | diag2 (timers) | timers, no profiler | `S\logs\s17c.*`, `s17c-dump-dump-q.json` |
| s17L1 / s17P1 / s17L0 | s17 Lithium / s17 plain / b93-25-lithium | proof runs, 4a | `S\logs\<tag>.stdout`, `.console.log`, `.mem.tsv`, `.gate.txt`; shots `S\shots\<tag>-*.png` |
| s17d | s17 Lithium + D1 (`S\build\s17-diag3-lithium.html`) | profile after recipe 500, section 6 | `S\logs\s17d.*`, `s17d-start.cpuprofile`, `s17d-dump-dump-diag.json` |
| s17N0 / s17N1 | b93-25-lithium / s17 Lithium | no DevTools client, 4b | `S\logs\<tag>.stdout`, `<tag>.chrome_debug.log` |

Gates: every run started with 0 other `browser*.lock` held and 16.6-17.0 GB free. Only one of my test browsers ran at a time. All profiles `S\prof-*` were deleted (`Test-Path` False). Only browsers I started were closed: Playwright closes its own; `nocdp.py` ends only the pid it started, with `taskkill /T`.

Raw [S15] lines (the lobby-build task):
```
s17L0  108.3 info [S15] long browser task: at least 41.8 s from 64.1 s after page open (4598 loop checks; background threads 3.2 s; ...
s17L1   97.0 info [S15] long browser task: at least 34.2 s from 60.5 s after page open (4543 loop checks; background threads 3.2 s; sleepers' clock moved ahead 9.0 s)
s17P1   94.2 info [S15] long browser task: at least 28.1 s from 63.8 s after page open (4813 loop checks; background threads 3.6 s; sleepers' clock moved ahead 7.6 s)
s17N0   [S15] long browser task: at least 27.6 s from 62.3 s after page open (4683 loop checks; background threads 3.2 s; sleepers' clock moved ahead 11.7 s)
s17N1   [S15] long browser task: at least 27.0 s from 60.6 s after page open (4806 loop checks; background threads 3.4 s; sleepers' clock moved ahead 9.9 s)
```

## 6. What is left

Profile after recipe 500 (run s17d: s17 Lithium build plus the D1 name map, 2 ms sampling, CDP attached). The lobby-build task was `at least 55.1 s from 108.6 s` here, against 68.4 s in the unfixed profiled s17a on a busier PC; the earlier tasks were also slower in s17d. Window 106.3-161.4 s of the profile, main thread 50.6 s:
- `F` and `X` are gone from the top of the self list. `ClientPacketListener.<init>` (Lithium's `initializeBlockInfo`) fell from 33.0 s to **17.2 s**.
- What is left of Lithium's exception path: `takeStackTrace` 4.8 s (4.7 s under `lithium$initializePathNodeTypeCache`), the call wrapper's catch landing `(anon)` 3.8 s, and the throwing engine function `wasm-function[280209]` 3.4 s. The capture is the one kept for Java's stack trace. With DevTools closed it costs about 0.5 µs (4c), so it is not a target for players. Whether the wrapper and wasm throw/catch costs (about 100 µs per exception here) also come mostly from the attached inspector is **not measured**. A no-CDP run cannot be profiled. A follow-up could add `performance.now()` timers around the engine call in the wrapper (like diag2) and run them through `nocdp.py`.
- Sound and resource lookups under `SoundManager.play` (13.3 s in s17b): ETF/ESF/EMF directory probes go through `MultiPackResourceManager.getResource`, then Fabric `ModNioPackResources.getPath`/`exists`, then Webcraft's VFS (`R.resolve`, `kind` < `exists` in the engine, `ae`/`read`/`isDir`, a path RegExp). The cost is spread over many calls, with no single hot spot above about 1.9 s self. A real fix would be a faster VFS path lookup or exists cache in Webcraft. It is a separate item and needs its own measurements.
- The rest is real mod work running as the real mod: Lithium flags (`BlockInfoInitializer.flags` 8.8 s, shape tests), vanilla `BlockStateBase$Cache.<init>` 9.6 s, PolyPlus `LobbyScene.populate`, the walksy/STB font SDF (`sdfPixels` 0.8 s self), and quick-pack font selection.
- For players with DevTools closed, the lobby-build task is about **27 s** on this PC with or without recipe 500 (4b). The harness's "~40 s" includes about 14 s of DevTools stack capture. Future speed-up work should time player-facing numbers with `S\tools\nocdp.py`, or subtract that capture cost.

## 7. Not checked, risks

- F5 / warm start, Settings, world join and multiplayer were not run with recipe 500. A separate chat tests the folded build.
- No offline unit test of the recipe. The browser runs are its test: the `[S17]` line, 1 reload, OneConfig opened, 0 new failure lines, error counts 92 against 92 in the baseline.
- The plain page was not run with no DevTools client, and no plain baseline was run in this session (T25's t25P is used).
- The harness numbers in this folder and in earlier hand-overs (S13, S15, S16, T2x) all include the DevTools stack-capture cost. Startup timings from JJ's normal Chrome with DevTools closed are lower in exception-heavy phases.
