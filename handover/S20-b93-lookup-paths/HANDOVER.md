# S20: Fabric's per-probe path chain in b93-25's resource lookups, exact and cheaper (item it_1dc641e2)

Worker: kirocrew-worker, 2026-12-28 1:50 AM to about 3:12 AM PST. `S20` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S20-b93-lookup-paths`, `S19` = `...\handover\S19-engine-fskind-modjar`, `S18` = `...\handover\S18-b93-25-vfs-lookups`, `H` = `...\webcraft-goal\handover`.
S19's tools were copied into `S20\tools` (paths changed to S20); S19's and S18's builds and recipes were only read. Nothing was written to the Desktop or to another task's folder. No mod, mixin or feature is switched off, skipped, delayed or stubbed. No value is forced, no time limit changed, and nothing is cached: every call computes its answer from its input as before.

## 1. Short answer

- **Where the time goes (CPU profile, not guessed).** I took a sampling profile of a cold start of S19's Lithium page (500+510+520) with only the CDP Profiler domain attached (`S20\tools\prof.py`, run `s20prof1`; its lobby-build task was 25.7 s, the same as without the profiler). Fabric's `ModNioPackResources.getPath` (translated method `jvm__24156`, called by `getResource` `jvm__24630`) took **4,524 ms** of samples. Split by direct child:

  | ms | piece |
  |---|---|
  | 1,582 | Fabric `exists(Path)` (`jvm__14217`) = translator `Path.toFile()` 664 + Webcraft `java.io.File.exists` 846 |
  | 982 | `Path.resolve` (bridge `R.resolve`, plus `L()` making the Path) |
  | 775 | Fabric `hasAbsentNs` (`jvm__24157`), mostly the translator's EnumMap `get` (sorted-array map, `compareTo` through `invokeInterface`) |
  | 442 | `getPath`'s own translated code |
  | 248 | `ArrayList.iterator()` (translator; `_resolveClassNoInit` by class name on each new iterator) |
  | 204 + 174 + 73 | `normalize()`, `toAbsolutePath()` (each makes a new Path through `L()` / `Wt.makeObj`) |

  Most of that is the translator's general call and object machinery (`invokeVirtual` / `invokeInterface` / `_callFound`, `newInstance` -> `_resolveClassNoInit`, `Wt.makeObj`), spread at 0.1-0.3 Âµs per piece over about 1.3 million probes. That machinery is shared by every mod call; making it cheaper with exact answers needs its own item (section 6).
- **What I cut (recipe 530).** Inside `File.exists` (846 ms) the biggest single piece was the jvmfs vault-name test `M()` (`toLowerCase` + 6 `indexOf` on the whole path, about 155 ns), which runs before the engine kind on every `/_modjar` probe, although for those paths the kind is always 0 and the answer is false anyway. Recipe 530 asks the kind first for `/_modjar` paths, so `M()` runs only when the kind is non-zero (never, for these paths). It also drops two no-op regex replaces on the same chain (`Path.resolve`'s backslash replace and the `/_modjar` parse's slash strip run only when there is something to replace).
- **Measured, DevTools closed (light timers, Lithium, s20L0 -> s20L1):** `MultiPackResourceManager.getResource` inside the lobby-build task went from **3,879 ms to 3,003 ms** (20,799 / 20,823 calls), **-0.88 s**. `SoundManager.play` 4,425 -> 3,803 ms, EMF `onResourceManagerReload` 1,847 -> 1,535 ms. The lobby-build task went 26.3 -> 24.6 s on that pair.
- **Clean cold starts** (one other task's test browser was running in every run): Lithium 25.4 -> 25.6 s (s20N0L -> s20N1L), plain 27.7 -> 25.3 s (s20N0P -> s20N1P). These single runs move by 1-2 s on their own, so the timer pair is the direct number. A repeat Lithium pair in the other order gave 26.6 -> 24.4 s; the mean of two Lithium cold starts each is 26.0 -> 25.0 s.
- **Exactness in the browser (diag 593, run s20D):** on every 64th real call the old expression was also computed on the same input: `Path.resolve` 26,930 compared, `exists` 23,896, `isDirectory` 333, `isFile` 59, `/_modjar` parse 3,778, **0 differ**. Edge cases were checked with every call compared (section 3b). Every run had 1 `Reloading ResourceManager`, 0 `Resource reload failed`, 0 `Compose scene ... failed`, 0 `WebGPU failed`.
- **Honest size:** this is about 0.9 s of the 4.6 s lookup time (now about 3.0 s on the light timer), not the 2 s the brief hoped for. The rest of "per-probe path objects" is the translator's object/call cost, which I could not cut exactly inside this item (section 6).

## 2. The cause, with code evidence

Fabric API `ModNioPackResources` (fabric-resource-loader-v0), per pack probe:
```java
Path childPath = basePath.resolve(filename.replace("/", separator)).toAbsolutePath().normalize();
if (childPath.startsWith(basePath) && exists(childPath)) return childPath;
// exists(path): path.getFileSystem() == DEFAULT_FS ? path.toFile().exists() : Files.exists(path)
```
Webcraft's emulation of each call (dump `S20\src\s19L\jvm_js_bridge.js`, b93-25-lithium + 500 + 510 + 520):

- `R.resolve` (offset 796,053): `r = Zm(e).replace(/\\/g,"/")` on every call, then `"/." === t.slice(-2)`, then `L(t+"/"+r)` = `Wt.makeObj("java/nio/file/Path", {_path: Dr(...)})`.
- `toAbsolutePath` / `normalize`: `L(this._path)` again, each a new object.
- `toFile` is the translator's override (`jvm_js_translator.js` line 429, col 1,315,696): `u(r(ne(Ju(this,"toString",...))))` = `invokeVirtual(toString)` + `newInstance("java/io/File")` + the bridge File constructor (`Dr` again).
- `java.io.File.exists` (bridge offset 779,619, after 510): `sg.exists(p) || __s18has(p) || b(p)`.
- jvmfs `sg.exists` (bridge, `{normalize:Dr,...}` object):
  ```js
  exists(e){e=Dr(e);return g?!M(e)&&0!==g.kind(e):null!==O(e)||!!b()[e]}
  function M(e){e=String(e||"").toLowerCase();return 0<=e.indexOf("auth-vault")||...||0<=e.indexOf("launcher_accounts")}
  ```
  For `/_modjar` paths `g.kind(e)` is 0 by the engine's own rule (`FileExports.clean()` refuses `ModJarFs.inside()` paths before any lookup; S19 section 2), so the AND is false whatever `M` says, but `M` runs first. In a Node microbenchmark of these exact texts (`S20\scratch\b2.js`), `exists` took 258 ns old and 100 ns new per `/_modjar` probe.
- `ae()` (bridge offset 767,880), the `/_modjar/<mod>/<rel>` parse that `__s18has` calls on each probe: `rel: e.replace(/^\/+|\/+$/g,"")` on every miss of S18's last-input memo.

## 3. Recipe 530 and why every answer is the same

`S20\recipes\530-S20-path-chain.json`, **sha256 `2BDA1D9D7E3B105E29B5EEE416F7676C0D73859F64E17D927F18919BD12CE868`**, 2,303 bytes, generator `S20\tools\mk530.py` (asserts each anchor x1 in `S20\src\s19L`). All four entries target `jvm:js_bridge.js`, which both pages and both realms (client page and server worker) share.

| id | anchor (start) | change | why exact |
|---|---|---|---|
| `S20-530a-modjar-kind-first` | `isDirectory(e){e=Dr(e);return g?!M(e)&&2===g.kind(e):!!b()[e]},isFile(e){...},exists(e){...}` | for a `/_modjar` path (`e.startsWith("/_modjar")&&(8===e.length\|\|47===e.charCodeAt(8))`, ModJarFs.inside) the method returns `K===g.kind(e)&&!M(e)` instead of `!M(e)&&K===g.kind(e)`; other paths unchanged | Same two values, same AND. `M` is a pure string test. `g.kind` is a read that the engine answers 0 for every `/_modjar` path (and recipe 520 answers in JS after its 64 engine-checked calls), so it has no effect a reorder could change. Paths outside `/_modjar` keep `M` first, so the engine is still never asked about a vault-named path outside `/_modjar`. |
| `S20-530b-path-resolve-no-op-replace` | `R.resolve=function(e){var t=!(!e\|\|"object"!=typeof e...` | `replace(/\\/g,"/")` only when `indexOf("\\")>=0`; `"/."===t.slice(-2)` written as two `charCodeAt` compares (inside the existing `2<t.length` test) | A replace with nothing to replace returns an equal string; the tail test is the same condition. |
| `S20-530c-modjar-parse-no-op-strip` | `rel:e.replace(/^\/+\|\/+$/g,"")}:null;"string"==typeof k&&(ae.__k=k` | strip only when rel starts or ends with `/` | Otherwise the regex matches nothing and returns an equal string (empty rel included). |
| `S20-530d-log-line` | `attachEngine(e){if(g=e\|\|null){` | logs once per realm: `[S20] path chain: /_modjar exists/isFile/isDirectory ask the engine kind before the vault-name test, Path.resolve and the /_modjar parse skip no-op replaces` | log only |

Not a cache: nothing is remembered between calls; files written, renamed or deleted at run time (by the engine, a mod, the mod-data restore) and mods or packs changed at run time are seen exactly as before, because every call still asks the engine and the jar index.

### 3a. Offline check
`python S20\tools\test530.py`: old (anchor) and new (replacement) texts run as is in KiroCrew's Node, each with its own copy of the bridge's `Dr`, `M`, `Zm`, `Ee`, `ae`, against a mock engine kind that follows the `/_modjar` rule and a file table changed over 30 rounds (files and folders written and deleted, vault-named files under `/config`). Result: `cases 65507 diffs 0`. Inputs include `..`, `.`, `//`, `\` separators, trailing `/`, leading/trailing spaces, relative bases, bases ending in `/.`, Path arguments (relative and absolute), `null`/`undefined`/number arguments, non-ASCII and the Kelvin sign, `/_modjarx`, `/_MODJAR`, vault names inside `/_modjar`. Engine kind calls per `exists` pass: old 635, new 637 (the 2 extra are the vault-named `/_modjar` paths, which the engine refuses before looking anything up).

### 3b. In the browser (run s20D, page `S20\build\s20-diag-lithium.html` = S20 line + `S20\diag\593-S20-diag.json`)
Diag 593 (sha256 `9C1FC2A95E1DAC2F7C4C472D2590AD51EB208845057CD0BD2D083E3BDEB07174`, generator `S20\tools\mk593.py`, **measurement only, do not fold in**) replaces 530's texts with versions that also compute the old expression on every 64th call (every call while `__s20all` is set) and count differences. Final line:
```
[S20check] counts {"resolve":{"n":1719144,"cmp":26930,"bad":0},"fs.exists":{"n":1525375,"cmp":23896,"bad":0},"fs.isDirectory":{"n":19325,"cmp":333,"bad":0},"fs.isFile":{"n":1792,"cmp":59,"bad":0},"ae.rel":{"n":241184,"cmp":3778,"bad":0}} differs 0
```
Edge lines (every call compared, 150 s after page open; full list in `S20\logs\s20D.stdout`):
```
[S20check] "/config//mods": exists true isFile false isDir true File.exists true
[S20check] "\\config\\mods": exists true isFile false isDir true File.exists true
[S20check] "/_modjar/": exists false isFile false isDir false File.exists false
[S20check] "/_MODJAR/a": exists false isFile false isDir false File.exists false
[S20check] "/_modjar/minecraft/assets/minecraft/sounds.json": exists false isFile false isDir false File.exists true
[S20check] "/_modjar/fabric-resource-loader-v0/assets/minecraft/nope.json": exists false isFile false isDir false File.exists false
[S20check] "/_modjar/fabric-resource-loader-v0/../fabric-resource-loader-v0/fabric.mod.json": exists false isFile false isDir false File.exists false
[S20check] "/_modjar/fabric-resource-loader-v0/assets/": exists false isFile false isDir false File.exists true
[S20check] "/_modjar/x/auth_vault.json": exists false isFile false isDir false File.exists false
[S20check] "/config/auth-vault/x": exists false isFile false isDir false File.exists false
[S20check] runtime file before: "/config/s20check.txt": exists false isFile false isDir false File.exists false
[S20check] after write: "/config/s20check.txt": exists true isFile true isDir false File.exists true
[S20check] after delete: "/config/s20check.txt": exists false isFile false isDir false File.exists false
[S20check] after mkdirs: "/config/s20dir": exists true isFile false isDir true File.exists true | "/config/s20dir/a": exists true isFile false isDir true File.exists true
[S20check] after rmdir: "/config/s20dir": exists false isFile false isDir false File.exists false
[S20check] write into /_modjar: mkdirs false, then "/_modjar/s20": exists false isFile false isDir false File.exists true
[S20check] resolve edges 70: [...]   (5 bases incl. "/_modjar/x/." and relative "a/b", 14 arguments incl. "..", "../x", " . ", "a\\b\\c.png", "\\", Path arguments)
```
Notes: the `..` path into a jar answers false both before and after (the bridge's jar index takes the text as is; unchanged by 530). `File.exists("/_modjar/s20")` is true from the bridge's `b()` (unknown mod root counts as a folder), the same before and after. The run had 0 `[S20diag] differs` warnings in either realm.

## 4. Before / after (DevTools closed, `S20\tools\nocdp.py`, clean profile, 141 jars)

Before pages = S19's (500+510+520); after = the same + 530. Every run had one other task's test browser running (gate: at most one other).

| run | page | lobby-build [S15] | getResource in that task (light timers) | lobby screen, s after Chrome start | reload / failed / Compose failed / WebGPU failed |
|---|---|---|---|---|---|
| s20L0 | `S20\build\s20-lite0-lithium.html` (S19 line + S18 591) | 26.3 s from 65.9 s | **3,878.8 ms / 20,799 calls** | 115.1 | 1/0/0/0 |
| s20L1 | `S20\build\s20-lite1-lithium.html` (+530 + 591) | 24.6 s from 64.8 s | **3,002.7 ms / 20,823 calls** | 111.0 | 1/0/0/0 |
| s20N0L | `S19\build\webcraft-v31-preview-b93-25-s19-lithium.html` | 25.4 s from 65.3 s | | 110.8 | 1/0/0/0 |
| s20N1L | `S20\build\webcraft-v31-preview-b93-25-s20-lithium.html` | 25.6 s from 66.6 s | | 112.4 | 1/0/0/0 |
| s20N0P | `S19\build\webcraft-v31-preview-b93-25-s19.html` | 27.7 s from 66.7 s | | 117.3 | 1/0/0/0 |
| s20N1P | `S20\build\webcraft-v31-preview-b93-25-s20.html` | 25.3 s from 66.1 s | | 112.3 | 1/0/0/0 |
| s20N1Lb (repeat, after first) | S20 Lithium | 24.4 s from 70.8 s | | 117.0 | 1/0/0/0 |
| s20N0Lb (repeat) | S19 Lithium | 26.6 s from 69.6 s | | 118.2 | 1/0/0/0 |

Lithium clean starts, mean of two each: before 26.0 s (25.4, 26.6), after 25.0 s (25.6, 24.4).

Other timers in the s20L0 -> s20L1 gap: `SoundManager.play` 4,424.7 -> 3,802.7 ms, `EntityRenderDispatcher.onResourceManagerReload` 1,846.9 -> 1,535.2 ms (both are mostly lookups). The light-timer before value (3.9 s) is lower than S19's 4.6 s because S19's timer pages also carried its diag 592, which wrapped every `fsOps.kind` call.

Raw [S15] lobby-build lines:
```
s20L0   [S15] long browser task: at least 26.3 s from 65.9 s after page open (4690 loop checks; background threads 3.8 s; sleepers' clock moved ahead 9.1 s)
s20L1   [S15] long browser task: at least 24.6 s from 64.8 s after page open (4648 loop checks; background threads 3.8 s; sleepers' clock moved ahead 5.4 s)
s20N0L  [S15] long browser task: at least 25.4 s from 65.3 s after page open (4680 loop checks; background threads 3.6 s; sleepers' clock moved ahead 5.2 s)
s20N1L  [S15] long browser task: at least 25.6 s from 66.6 s after page open (4599 loop checks; background threads 3.6 s; sleepers' clock moved ahead 10.9 s)
s20N0P  [S15] long browser task: at least 27.7 s from 66.7 s after page open (4785 loop checks; background threads 4.2 s; sleepers' clock moved ahead 13.4 s)
s20N1P  [S15] long browser task: at least 25.3 s from 66.1 s after page open (4881 loop checks; background threads 4.2 s; sleepers' clock moved ahead 8.5 s)
s20N1Lb [S15] long browser task: at least 24.4 s from 70.8 s after page open (4628 loop checks; background threads 4.3 s; sleepers' clock moved ahead 5.1 s)
s20N0Lb [S15] long browser task: at least 26.6 s from 69.6 s after page open (4714 loop checks; background threads 3.9 s; sleepers' clock moved ahead 10.2 s)
s20D    [S15] long browser task: at least 26.2 s from 70.6 s after page open (4717 loop checks; background threads 4.5 s; sleepers' clock moved ahead 9.8 s)   (diag page)
s20prof1 [S15] long browser task: at least 25.7 s from 73.0 s after page open (4610 loop checks; background threads 4.3 s; sleepers' clock moved ahead 7.8 s)  (profiled, S19 Lithium)
```
Timer lines: `python S20\tools\parse.py S20\logs\s20L0.chrome_debug.log 20 14` prints `== gap from 64.8 s, 28.1 s` with `3878.8 ms 20799 outer 20799 calls J:net/minecraft/server/packs/resources/MultiPackResourceManager.getResource`; on s20L1 `== gap from 63.5 s, 26.5 s` with `3002.7 ms 20823 outer 20823 calls`.

## 5. How to apply (after 500, 510, 520)

Put `S20\recipes` as the last extra dir, after S19's:
```
SRC3_EXTRA_DIRS = H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;H\S17-b93-25-lobby-build-freeze\recipes;H\S18-b93-25-vfs-lookups\recipes;H\S19-engine-fskind-modjar\recipes;H\S20-b93-lookup-paths\recipes
```
Build log lines: `ok   S20-530a-modjar-kind-first   jvm:js_bridge.js   exact x1 renamed {}` (and 530b/c/d the same), then `syntax check: ok 11 scripts`. Page log: the `[S20] path chain: ...` line once per realm. The anchors are in the stock bridge text (500/510/520 do not touch them), so 530 does not depend on them to apply; its exactness for `/_modjar` relies on the same engine rule as 520 (recheck `FileExports.clean()` / `ModJarFs.inside()` on a new beta).

Pages built here (test builds; the build task makes the real next pages):

| file (`S20\build\`) | dirs after S19's line | bytes | sha256 |
|---|---|---|---|
| `webcraft-v31-preview-b93-25-s20-lithium.html` | S20\recipes | 134,730,943 | `990A5691E8FCAD581D3D2C6DE402A37CAA99D58A810DB4D628818AE0DEBEC761` |
| `webcraft-v31-preview-b93-25-s20.html` | S20\recipes | 134,730,943 | `A6583DDD1B43B3FF53F174DCDBEF248A4B145B925C8457A328A86DDC52C72ACB` |
| `s20-lite0-lithium.html` / `s20-lite1-lithium.html` / `s20-diag-lithium.html` | S18\diag-lite / S20\recipes;S18\diag-lite / S20\recipes;S20\diag | | test only |

Commands:
```
python S20\tools\mk530.py ; python S20\tools\mk593.py ; python S20\tools\test530.py
powershell -File S20\tools\build.ps1 -name <name> -kind lithium|plain -dirs "<full dir>;..."      # S19's line + the dirs
powershell -File S20\tools\run.ps1 -tag <tag> -html <page> -secs 200                              # gate + locked.py + nocdp.py
powershell -File S20\tools\run.ps1 -tag <tag> -html <page> -script prof -extra "40 118 200 125"   # CPU profile (Profiler domain only)
python S20\tools\cpu.py S20\logs\<tag>.cpuprofile "^jvm__24156 @" 30 ; python S20\tools\parents.py <profile> "<frame>"
python S20\tools\parse.py S20\logs\<tag>.chrome_debug.log 20 14 ; python S20\tools\lobbytime.py <tag>
```
Gates and cleanup: every run went through `run.ps1` (at least 7 GB free, at most one other test browser) and the shared `locked.py` slot with its recount; only one of my browsers ran at a time; each nocdp/prof run ended only the Chrome pid it started (`taskkill /T`) and deleted its profile (`profile deleted True` in every stdout).

## 6. What is left, not run, risks

- **The larger remaining piece is the translator's per-call machinery**, not path text: in the profile, `invokeVirtual`/`invokeInterface`/`_callFound`, `newInstance` -> `_resolveClassNoInit` (1.2 s self over the 63 s profile, everywhere), `Wt.makeObj` (inside `L()`, 442 ms self under `getPath`), the EnumMap `get` that calls `compareTo` through `invokeInterface` (Fabric `hasAbsentNs`, 775 ms), and the hooked-method wrapper (`r` at translator col 2,164,322, 789 ms self in the lobby task window). Each is shared by every mod call, so an exact fast path there needs its own item and its own proof (e.g. an EnumMap `get` fast path for bridge enums whose `compareTo` is the ordinal difference; a `toFile` that skips `invokeVirtual(toString)` for the bridge's own Path objects). I did not change these.
- Within the lobby-build task, the profile's top self time is the background-thread bytecode interpreter `Sa` (1.43 s; Quick Pack's fiber), not lookups.
- Not run with 530: F5 / warm start, Settings, OneConfig, worlds, multiplayer. The change only touches jvmfs `isDirectory/isFile/exists` for `/_modjar` paths, `Path.resolve` and the `/_modjar` parse, each with the same answers.
- One cold start per page and side (plus the repeat Lithium pair), each with another task's browser running; the page-level numbers are within run-to-run noise. The light-timer `getResource` total (-0.88 s) is the direct measurement.
- Engine kind is now asked for vault-named paths inside `/_modjar` (2 of 637 calls in the offline set). The engine refuses `/_modjar` before any lookup, so nothing is read; outside `/_modjar` the vault test still runs first.

