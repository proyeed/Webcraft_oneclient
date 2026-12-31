# S19: x_fsKind for /_modjar paths, exact and cheap (item it_3ca0a38a)

Worker: kirocrew-worker, 2026-12-28 12:51 AM to about 1:50 AM PST. `S19` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S19-engine-fskind-modjar`, `S18` = `...\handover\S18-b93-25-vfs-lookups`, `H` = `...\webcraft-goal\handover`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src` (beta.93 source, ace3e3b + patch 190, the source of b93-25's mod engine).
Nothing was written to the Desktop or to another task's folder; S18's tools were copied into `S19\tools`, S18's builds and recipes were only read. No mod, mixin or feature is switched off, skipped, delayed or stubbed; no value is forced; no time limit changed. No engine rebuild was needed.

## 1. Short answer

- **The engine never holds a file under `/_modjar`, by its own code.** In the beta.93 source, `FileExports.x_fsKind(path)` is `key = clean(path); return key == null ? 0 : kind(key);`, and `clean()` returns `null` for every path where `ModJarFs.inside(key)` is true. So x_fsKind answers **0 for every `/_modjar` path, always**, whatever the engine's files hold, before and after any write, rename or delete. The 1.5 µs per call S18 measured was only the string handover into wasm and the checks in `clean()` before that refusal.
- **Recipe 520** (`S19\recipes\520-S19-fskind-modjar.json`, 1 entry, translator `fsOps.kind`) applies the same rule in JS on the same string and returns 0 without crossing into wasm. Every other path still goes to the engine. The first 64 `/_modjar` calls are still sent to the engine and compared; a non-zero answer would switch the JS answer off for the session and log a warning. That warning never appeared.
- **Measured, DevTools closed:** `MultiPackResourceManager.getResource` inside the lobby-build task went from **6,227 ms to 4,617 ms** (light timers, s19L0 -> s19L1). The lobby-build task on clean pages went from **29.3 to 25.9 s** (Lithium) and from **29.4 to 25.5 s** (plain), one cold start each. In every run: 1 `Reloading ResourceManager`, 0 `Resource reload failed`, 0 `Compose scene ... failed`, 0 `WebGPU failed`.
- **Exactness in the browser:** across the after-run's 1,640,484 real `/_modjar` calls, 25,632 (every 64th) were also asked of the engine: **0 differ**. The same check ran on the before page: 25,679 compared, 0 differ. Engine writes, mkdirs and moves into `/_modjar` are refused by the engine (0), and `File.exists` answers the same before and after them (section 4).

## 2. The code, with evidence

`SRC\target_teavm_263\src\main\java\net\minecraft\client\web\engine\FileExports.java` (unchanged by patch 190; `git status` in SRC lists only `WebMain.java` and `WebMods.java`):
```java
private static String clean(JSObject path) {
    String key = path == null ? null : Ref.inS(path);
    if (key == null || key.isEmpty() || key.charAt(0) != '/' || key.contains("//") || key.contains("/../")
            || key.endsWith("/..") || key.contains("/./") || key.endsWith("/.") || key.indexOf('\\') >= 0
            || blocked(key) || ModJarFs.inside(key)) {
        return null;
    }
    ...
}
/** 0 nothing there, 1 a file, 2 a folder. */
public static int x_fsKind(JSObject path) {
    String key = clean(path);
    return key == null ? 0 : kind(key);
}
```
`ModJarFs.java`:
```java
static final String ROOT = "/_modjar";
static boolean inside(String key) {
    return key.startsWith(ROOT) && (key.length() == ROOT.length() || key.charAt(ROOT.length()) == '/');
}
```
Every branch of the `if` returns `null`, so when `inside(key)` is true the answer is 0 no matter which other test also matched. `clean()` also guards x_fsWrite, x_fsMkdirs, x_fsDelete and x_fsMove, so the engine's file exports refuse to write, make, move into or delete anything under `/_modjar`. The engine's own Java code that opens such a path goes through `ModJarFs.Entry`, which is read-only (`createFile` throws, a writable accessor is `null`, `delete`/`adopt` return false). The compiled class `SRC\target_teavm_263\build\classes\java\main\...\engine\FileExports.class` (4:54 PM Dec 27, from SRC3's link) contains `ModJarFs`, `inside` and `clean`.

JS side (`SRC\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js`, line 80682, minified in the page as `let ya={kind(e){return j.x_fsKind(e)},...`): `fsOps.kind(p){return E.x_fsKind(p);}`. It is the only caller of `x_fsKind`. The bridge's file calls (`sg.exists/isFile/isDirectory`, the mod-data saver's `walk/save/restore`) all reach it through `g.kind` after `attachEngine(fsOps)`.

### Recipe 520 (`S19\recipes\520-S19-fskind-modjar.json`, sha256 `E43D020755BCFC7E11D788719C7A267F8F93A0696832FD28A75B78E2F5884686`, generator `S19\tools\mk520.py`)
- target `jvm:js_translator.js`, anchor `let ya={kind(e){return j.x_fsKind(e)},read(e){` (x1 in `S18\src\s17L`, the dump of b93-25-lithium + 500; recipe 510 does not touch it).
- replacement:
```js
let __s19={n:0,off:0,said:0},ya={kind(e){
 if(!__s19.off&&"string"==typeof e&&e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))){
  if(__s19.n<64){__s19.n++;var z=j.x_fsKind(e);
   if(0!==z){__s19.off=1;console.warn("[S19] engine answered "+z+" for "+e+"; the JS answer for /_modjar paths is off")}
   return z}
  __s19.said||(__s19.said=1,console.info("[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine's own rule (FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"));
  return 0}
 return j.x_fsKind(e)},read(e){
```

## 3. Why every answer stays exact

- The JS test is `ModJarFs.inside` written out on the same JS string that `Ref.inS` hands to Java (same UTF-16 text; the prefix is ASCII). Non-strings are not matched and go to the engine as before.
- x_fsKind's answer for those strings is a fixed function of the text (0), not something the engine looks up. So nothing can make it stale: a write, rename or delete by the engine, a mod, the mod-data restore, or the server-worker realm cannot change it, because the engine refuses all of those under `/_modjar` and its `x_fsKind` refuses to look. It is not a cache.
- Mod-jar files themselves are still answered by the bridge's jar index (`__s18has` / `S()` / `b()`), which reads the live mod table on every call, exactly as before. Recipe 520 only removes the wasm round trip that always said 0.
- Paths like `/_modjarx/a`, `/_MODJAR/a` and `/a/_modjar/x` are not matched and still go to the engine.
- Offline: `python S19\tools\test520.py` runs the old and the new `fsOps` text against a mock engine that ports `x_fsKind/clean/inside` line by line over a file table changed between 40 rounds (writes, renames, deletes, including keys under `/_modjar` a hypothetical engine might hold). Result: `cases 25584 diffs 0`, engine calls per pass old 624, new 315.

## 4. Proof in the browser

All runs: `S19\tools\run.ps1` -> `locked.py` (shared slot) -> `nocdp.py` (S18's no-DevTools cold start: clean profile `S19\prof-<tag>`, 141 jars seeded = 140 from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar`, Chrome started directly with `--enable-logging`, ended by its own pid with `taskkill /T`, profile deleted: `profile deleted True` in every stdout). Gate: at least 7 GB free and at most one other test browser; runs were held back 7 times while two others ran. Every run here had **one other test browser running** (T26/B26's), so all six runs share that load.

### 4a. Before / after

| | s19L0: before, timers | **s19L1: after, timers** | s19N0L: Lithium before | **s19N1L: Lithium after** | s19N0P: plain before | **s19N1P: plain after** |
|---|---|---|---|---|---|---|
| page | `S19\build\s19-lite0-lithium.html` (500+510+591+592) | `s19-lite1-lithium.html` (500+510+**520**+591+592) | `S18\build\webcraft-v31-preview-b93-25-s18-lithium.html` (500+510) | `S19\build\webcraft-v31-preview-b93-25-s19-lithium.html` (+**520**) | `S18\build\webcraft-v31-preview-b93-25-s18.html` | `S19\build\webcraft-v31-preview-b93-25-s19.html` |
| `getResource` in the lobby-build gap | 6,226.8 ms / 20,643 calls | **4,616.9 ms** / 20,644 | | | | |
| `SoundManager.play` / EMF `onResourceManagerReload` | 6,466 / 2,211 ms | **5,565 / 1,892 ms** | | | | |
| fsOps.kind per call, bench (hot loop, 100k) | 0.402 µs (= engine) | **0.018 µs** (engine 0.347 µs) | | | | |
| lobby-build task ([S15]) | 27.8 s from 65.2 s | 27.9 s from 70.0 s | 29.3 s from 67.5 s | **25.9 s** from 67.1 s | 29.4 s from 69.6 s | **25.5 s** from 69.5 s |
| lobby screen, s after Chrome start | 114.5 | 119.7 | 120.4 | **113.6** | 120.5 | **116.6** |
| reloads / reload failed / Compose failed / WebGPU failed | 1/0/0/0 | **1/0/0/0** | 1/0/0/0 | **1/0/0/0** | 1/0/0/0 | **1/0/0/0** |
| `[S19] engine answered` warnings | | **0** | | **0** | | **0** |

Reading:
- The direct measurement is the light-timer `getResource` total: **-1.6 s** (6.23 -> 4.62 s) for the same 20,643 lookups. That is less than S18's 2.25 s estimate, because S18's full-timer number included its own timer cost.
- The timer pair's whole lobby-build task did not drop (27.8 vs 27.9 s): s19L1 ran while builds of mine were also running and free RAM fell to 4.2 GB, and its other parts were slower too (Lithium `initializeBlockInfo` 5.5 s vs 5.2 s, the earlier start-up tasks 21.7/26.0 s vs 19.3/24.3 s).
- The clean cold starts show 3.4 s (Lithium) and 3.9 s (plain) less. With one cold start per side and another test browser running, take that as "about 1.5-4 s"; the run-to-run noise here is at least 1 s.

### 4b. Runtime write check (`[S19check]` lines from diag 592, 150 s after the engine attached, s19L1)
```
[S19bench] path /_modjar/cloth-basic-math x100000: fsOps.kind 0.018 us, engine x_fsKind 0.347 us, sg.exists 0.164 us
[S19check] before: /_modjar/s19check/new.txt: fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] engine into /_modjar: mkdirs /_modjar/s19check -> 0, write /_modjar/s19check/new.txt -> 0, append -> 0
[S19check] engine write /config/s19src.txt -> 1, move it to /_modjar/s19check/new.txt -> 0, remove /_modjar/s19check/new.txt -> 0
[S19check] after: /_modjar/s19check/new.txt: fsOps.kind 0 engine 0 sg.exists false File.exists false | /config/s19src.txt: fsOps.kind 1 engine 1 sg.exists true File.exists true | /_modjar/s19check: fsOps.kind 0 engine 0 sg.exists false File.exists true
[S19check] remove /config/s19src.txt -> 1, then fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] control /config/s19check.txt: before fsOps.kind 0 engine 0 sg.exists false File.exists false; write -> 1; after fsOps.kind 1 engine 1 sg.exists true File.exists true; remove -> 1; after remove fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] a mod-jar entry that exists: /_modjar/cloth-basic-math: fsOps.kind 0 engine 0 sg.exists false File.exists true
[S19check] edge "/_modjar": fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] edge "/_modjar/": fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] edge "/_modjarx/a": fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] edge "/_modjar//a": fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] edge "/_MODJAR/a": fsOps.kind 0 engine 0 sg.exists false File.exists false
[S19check] counts: kind calls 1646860 /_modjar 1640484 compared with engine 25632 differ 0 distinct paths kept 400
```
- The engine cannot put a file under `/_modjar` at run time: its write, append, mkdirs and move-into all return 0. So "a file the engine wrote under `/_modjar`" does not exist, and `File.exists` answers exactly as the engine plus the jar index say, before and after. The s19L0 (before) page printed the same lines.
- A write outside `/_modjar` (`/config/...`) is seen at once by both `fsOps.kind` and `File.exists`, then gone after remove. Recipe 520 does not touch those paths.
- `File.exists("/_modjar/<mod id>") == true` comes from the bridge's `b()` (a mod root counts as a folder), not from the engine. It is the same before and after.
- `__s19exists` is the same three sources java.io.File.exists asks after recipe 510 (`sg.exists || __s18has || b`); it is exposed by diag 592 only.
- The page also has a second realm (the server worker). It printed its own `[S19]` lines, with the same results.

## 5. How to apply (after 500 and 510)

Put `S19\recipes` as the last extra dir, after S18's:
```
SRC3_EXTRA_DIRS = H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;H\S17-b93-25-lobby-build-freeze\recipes;H\S18-b93-25-vfs-lookups\recipes;H\S19-engine-fskind-modjar\recipes
```
It applies to both pages (the translator is shared) and is independent of 500 and 510; its anchor is in the stock translator text. Build log line: `ok   S19-520-fskind-modjar-zero   jvm:js_translator.js   exact x1 renamed {}`, then `syntax check: ok 11 scripts`. Log line in the page: `[S19] x_fsKind: /_modjar paths answered 0 in JS, ...`.
If a later Webcraft beta changes `FileExports.clean()` or `ModJarFs.inside()`, recheck this rule before carrying 520 over (the 64-call check would also switch it off and warn if the engine ever answers non-zero).

**Measurement only, do not fold in:** `S19\diag\592-S19-diag.json` (sha256 `9D1CA444EC9754C2935CAF7DACEC3DCCAAF84356A257CC78B866A8E6EB5FCE2F`, generator `S19\tools\mk592.py`) and S18's `diag-lite\591`.

## 6. Commands and builds

```
python S19\tools\mk520.py ; python S19\tools\mk592.py ; python S19\tools\test520.py
powershell -File S19\tools\build.ps1 -name <name> -kind lithium|plain -dirs "<full dir>;<full dir>"   # S18's line + the dirs; ~70-76 s each
powershell -File S19\tools\run.ps1 -tag <tag> -html <page> -secs 200|270                             # gate + locked.py + nocdp.py
python S19\tools\parse.py S19\logs\<tag>.chrome_debug.log 20 14 ; python S19\tools\lobbytime.py <tag>
```

| file (`S19\build\`) | dirs after S18's line | bytes | sha256 |
|---|---|---|---|
| `webcraft-v31-preview-b93-25-s19-lithium.html` | S19\recipes | 134,730,723 | `885A7FF6A83CFC52D3E3A5F3D096B5A3FD0D482AA9D1EB81160A69A99E812C98` |
| `webcraft-v31-preview-b93-25-s19.html` | S19\recipes | 134,730,723 | `EC73B12CFCD3DB6FE70F272D8F569B5562C419A1F4717DCA0EC138057B511C0F` |
| `s19-lite0-lithium.html` / `s19-lite1-lithium.html` | S18\diag-lite;S19\diag / S19\recipes;S18\diag-lite;S19\diag | 134,734,327 / 134,734,567 | test only |

Runs (logs `S19\logs\<tag>.stdout` and `<tag>.chrome_debug.log`): s19L1 01:01:27, s19L0 01:08:40, s19N1L 01:15:54, s19N0L 01:22:05, s19N1P 01:33:25, s19N0P 01:39:07 (Chrome start times, PST).

Raw [S15] lobby-build lines:
```
s19L0   [S15] long browser task: at least 27.8 s from 65.2 s after page open (4776 loop checks; background threads 3.8 s; sleepers' clock moved ahead 13.7 s)
s19L1   [S15] long browser task: at least 27.9 s from 70.0 s after page open (4797 loop checks; background threads 4.2 s; sleepers' clock moved ahead 17.8 s)
s19N0L  [S15] long browser task: at least 29.3 s from 67.5 s after page open (4762 loop checks; background threads 3.9 s; sleepers' clock moved ahead 4.9 s)
s19N1L  [S15] long browser task: at least 25.9 s from 67.1 s after page open (4782 loop checks; background threads 4.3 s; sleepers' clock moved ahead 5.1 s)
s19N0P  [S15] long browser task: at least 29.4 s from 69.6 s after page open (4684 loop checks; background threads 3.6 s; sleepers' clock moved ahead 12.4 s)
s19N1P  [S15] long browser task: at least 25.5 s from 69.5 s after page open (4697 loop checks; background threads 3.6 s; sleepers' clock moved ahead 14.1 s)
```
Timer gap lines: `parse.py` on s19L0 prints `== gap from 65.0 s, 28.7 s` with `6226.8 ms 20643 calls J:net/minecraft/server/packs/resources/MultiPackResourceManager.getResource`; on s19L1 `== gap from 69.8 s, 29.9 s` with `4616.9 ms 20644 calls`.

## 7. What is left, not checked, risks

- Left in the lookups (about 4.6 s): Fabric's per-probe path objects (`resolve`, `normalize`, `toFile`, about 2 s per S18), the bridge's jar-index test, and Java-to-JS call overhead. No further engine-side cost for `/_modjar` remains.
- One cold start per page and side, each with another task's test browser running; the page-level savings are noisy (section 4a). The timer number (-1.6 s in `getResource`) is the direct one.
- Not run with 520: F5 / warm start, Settings, OneConfig, world join, multiplayer. The change only affects `fsOps.kind` for `/_modjar` paths, where the answer is the same 0.
- If a future engine ever lets `/_modjar` paths through `clean()`, 520 would be wrong after the first 64 calls; the guard catches it only if one of those 64 answers is non-zero. Recheck the rule on each new beta (section 5).
