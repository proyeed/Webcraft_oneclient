# S22: per-call-site cache for the background interpreter's invokestatic (recipe 550), item it_2b0ee474

Worker: kirocrew-worker, 2026-12-28 4:24 AM to about 5:50 AM PST. `S22` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S22-b93-interp-calls`, `S21` = `...\handover\S21-b93-startup-profile`, `H` = `...\webcraft-goal\handover`.
Everything was written in `S22`. Nothing was written to the Desktop or to another task's folder. No mod, mixin, thread or call is switched off, skipped, delayed or stubbed. No time limit or frame-share cap was changed.

## 1. Short answer

- **Recipe 550** caches the resolved target of each interpreted `invokestatic` site. It reuses that target only while the translator's cache epoch, its per-class method memo and the class's init state are all unchanged. Otherwise the old code runs unchanged.
- **Exactness, in the browser:** the diag ran the old resolution again on the first hit and every 64th hit of each site. In the main realm it compared **93,770 hits (s22D2, final recipe) and 98,726 (s22D1): 0 differ**, and 0 cases where only the record object differed. In the server worker 2 were compared, 0 differ. **Offline** (`tools\test550.js`): 191,961 calls with random epoch bumps, deferred invalidation, class init, late defines, alias changes and unmemoized lookups gave 0 diffs. Two broken variants of the recipe, used as checks on the test, gave 31,772 and 733 diffs.
- **invokespecial is not cached.** In s22D1 the background interpreter ran 1,097,389 invokespecial calls and **0 were cacheable**. They are all `<init>` (javac 11+ emits invokevirtual for private methods), and the translator does not memoize `<init>` lookups, so the cache could never be stored. The special-path entries were dropped from 550.
- **CPU saved** (profiler pair, whole start, call-resolution functions called directly from the interpreter `Sa`): **about 1,118 ms down to about 380 ms of profiled background-thread CPU**. `Sa` inclusive went from 19,701 ms to 18,531 ms (-1.17 s, -5.9%), while control functions in the same profiles went up 3-9% from load.
- **Wall time: the frame-share cap, not CPU, sets the YACL task's length.** The YACL `createFromImageReader` task steps background threads from its own loop checks (`stepTrip` -> `stepBackgroundThreads(4)`, a 4 ms slice per check). The check count is set by main-thread work: 2,633-2,950 in every run, before and after. The background threads fill nearly every slice (2.8-3.9 ms per check). So the task's background time is about checks x slice, and a faster interpreter only gets more background work done in the same slices. Cold starts did not change: lobby mean 112.0 s before and 110.6 s after over 3+3 runs, with a 5-11 s spread within each page (section 5). No exact cut inside the interpreter can shorten this task. Section 6 names the cuts that could.

## 2. Where `Sa`'s time goes (profile `S21\logs\s21prof1.cpuprofile`, tool `tools\sacall.py`)

Innermost `Sa` frame, its direct callees (inclusive ms, profiled). Output: `logs\s21prof1.sacall.txt`.

| | whole start (132.6 s) | after window 106.6-136.6 s |
|---|---|---|
| `Sa` inclusive / self | 17,137 / 6,517 | 10,727 / 4,162 |
| `_callFound` (calls into compiled mod code) | 1,961 | 1,830 |
| `_s1GetFieldIC` / `putField` / `getStatic` (`_resolveStaticFieldOwner`) | 974 / 582 / 656 (548) | 768 / 460 / 448 (393) |
| invokevirtual IC misses `En` (-> `_lookupMethodHierarchy`) | 493 | 283 |
| **static/special resolution: `_lookupMethodHierarchy` + `loadClass` + `_resolveClassNoInit` + `resolveMemberAlias`** | **499 + 315 + 134 + 39 = 987** | **234 + 131 + 79 + 20 = 464** |
| callers of the outermost `Sa` | `__qp1Step < stepBackgroundThreads < q.stepBackgroundThreads` 16,742 of 17,137 | same, 10,706 |

`tools\bgcallers.py` shows who steps the background threads inside the YACL task (109.9-125.3 s): every sample goes through `stepTrip` in the main thread's own compiled loops (`jvm__40855`, `jvm__40903`: the WebP decode). `Sa` took 9,287 ms of that 15,400 ms window. The main thread was never idle (9 ms idle in the after window).

### Why it is the cap (code, base dump `S22\src\base\jvm_js_translator.js`, line 5 `stepTrip`, line 429 `__qp1Step`)
- `stepTrip(n,e,t,a,r)` runs at each loop check. When the loop has run 2 ms or more, it calls `n.stepBackgroundThreads(4)`.
- `__qp1Step(e)` sets the deadline `l = now + e` (4 ms) and runs `Sa(this,h,f,l)` for the runnable threads, least-used first, until `Sn()>=l`.
- The next check comes after `u=4096` iterations whenever background work ran (`0<l?u=4096`). So the main loop's iteration count sets the number of slices, and each slice is filled while any thread is runnable.

| run | page | YACL task | loop checks | background threads | ms per check |
|---|---|---|---|---|---|
| s22P0 (profiled) | before | 15.1 s | 2,734 | 9.7 s | 3.55 |
| s22P1 (profiled) | after | 18.2 s | 2,950 | 11.5 s | 3.90 |
| s22N0a | before | 12.3 s | 2,665 | 8.0 s | 3.00 |
| s22N0b | before | 13.6 s | 2,691 | 9.1 s | 3.38 |
| s22N0c | before | 13.3 s | 2,717 | 8.9 s | 3.28 |
| s22N1a | after | 13.6 s | 2,721 | 9.2 s | 3.38 |
| s22N1b | after | 13.1 s | 2,722 | 8.8 s | 3.23 |
| s22N1c | after | 11.6 s | 2,633 | 7.4 s | 2.81 |
| s22D1 / s22D2 (diag) | after+diag | 12.4 / 12.8 s | 2,698 / 2,665 | 8.1 / 8.4 s | 3.0 / 3.15 |

The background time per task follows the PC's load, not the recipe. The main-thread share is about 4.2-6.7 s (task minus background).

## 3. The cause, with code evidence (base dump, `Sa` on line 5)

Old invokestatic in `Sa`, on every call:
```js
else if(S){var C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name);
 if(!(n=(n=l._lookupMethodHierarchy(C,w,L.descriptor,!1)||(w!==L.name?l._lookupMethodHierarchy(C,L.name,L.descriptor,!1):null))||!C.isNative||C.isStub?n:l._shadowStaticMethod(C,w,L.descriptor))){ ...NoSuchMethodError / _stubReturn }
```
- `loadClass` = `_resolveClassNoInit` (`resolveClassName` + map lookups), then `_ensureInitialized` only when `initState` is 0 or 3.
- `resolveMemberAlias` -> `resolveMemberAliasInHierarchy` (map lookup).
- `_lookupMethodHierarchy(s,o,u,false)` builds the key `o+u` (a new string each call), then reads `s._scache[key]` when `s._scacheEpoch===H`. On a miss it walks the hierarchy and stores the answer with `Yn(s,L,c,H,O)`.
- The compiled-code static call site (`xa`, line 5) already caches its target until `ce()` clears `_ics`, and only when `initState===2`. The interpreter had no such cache. Diag counts in s22D1 (main realm, about 170 s): 5,986,719 cache hits against 8,734 old-path calls, so 99.85% of background invokestatic calls repeat a site.

## 4. Recipe 550 and why every answer is the same

`S22\recipes\550-S22-interp-call-site-cache.json`, **sha256 `282B19CE7852BE2A271C8D74F3FD9D2C779DAF56EC1CD3D3E3DC94E8E793FA1F`**, 1,508 bytes. Generator: `S22\tools\mk550.py`, which asserts each anchor x1 in the base dump. Target `jvm:js_translator.js`, the same for both pages and both realms.

| id | anchor | change |
|---|---|---|
| `S22-550a-site-ok-fn` | `function Sa(l,t,F,V){` | adds `__s22ok(sc,se,e,k1,k2,two,n)` before it: true only when `se===e` and `sc[k1]===n`, or `sc[k1]===null && two && sc[k2]===n`. |
| `S22-550b-static-site` | the invokestatic block above | **hit** when `L.__s22s` exists, `.e===l._cacheEpoch`, `!l._deferInvalidate`, `2===C.initState` and `C._scache===` the memo object stored. Then `C,w,n` come from the site. **Otherwise** the old code runs unchanged, and stores `{e,C,w,n,sc}` only if `n` is non-null, `initState===2`, nothing is deferred, the epoch did not move during the call, and `__s22ok(C._scache, C._scacheEpoch, epoch, w+desc, name+desc, w!==name, n)` holds. |

Log line, once per realm: `[S22] background interpreter: invokestatic reuses the resolved target per call site while the cache epoch and the class memo are unchanged`.

Why the answer is the same:
- **Method:** a site is stored only when the old answer is the memo entry `C._scache[key]` at epoch H. `_lookupMethodHierarchy` returns that same entry on every later call while `C._scacheEpoch===H`, because it returns any defined entry, null included. The memo object is replaced only when the epoch moves (`Yn`), or set to null by the unregister path, which then calls `ce()`. The hit test requires the same epoch and the same memo object. An answer that came from `_shadowStaticMethod`, or from a lookup path that does not memoize, fails `__s22ok` and is never cached.
- **Epoch:** `ce()` does `H++, d._cacheEpoch=H` together, and both start at 1. Every change that can alter a class lookup or alias calls `ce()` or `ce(!1)`. That includes defining a class over a stub or fallback (`defineClass`: `e&&!i&&!n||ce()`), registering aliases and member aliases, registering native classes, adding interfaces, fields and methods, and unregistering. A define with no earlier stub skips `ce()`, but then nobody could have resolved that name before. During `_deferInvalidate` the cache is neither used nor stored, so the `ce()` that ends a deferral still takes effect.
- **Class init order:** the hit requires `initState===2`, and then the old `loadClass` would not call `_ensureInitialized` either. A class still initializing (1), uninitialized (0) or failed (3) always takes the old path, so `<clinit>` runs at the same call as before.
- **Classes defined later, overridden or aliased members:** all of these move the epoch (above), and the next call re-resolves.
- No time limit, slice or scheduler value is touched. `invokespecial`, `invokevirtual`, `invokeinterface` and `strInit` keep their old code. The `strInit` check still comes first.

### 4a. Offline (`S22\tools\test550.js`, KiroCrew.exe as Node; output `tools\test550.js.out`)
The test cuts the interpreter's static/special/strInit text out of the base dump (old) and out of the dump with 550 applied (new). It runs both in two identical mock runtimes driven by the same random sequence of events: calls, `ce()`, deferral on and off, class redefinition, alias changes, methods added with and without an epoch bump, init-state changes, unmemoized lookups and shadow methods. For every call it compares the method (fn and owner), the stub or throw outcome and the init count. Result: `mut none seeds 400 calls 191961 diffs 0 cache hits (new) 3936`. The two broken variants are there to show the test catches a bad cache: `mut epoch` (no epoch test) gives 31,772 diffs, and `mut init` (no init-state test) gives 733. The test needs `src\base` and `scratch\translator-550.js`, which were deleted at the end. Recreate them with `python tools\dump.py <base page> base` and `python tools\mk550.py`.

### 4b. In the browser (diag 551)
`S22\diag\551-S22-diag.json`, sha256 `6C17221135F2868C7A811C727071FF6C94091EB3C44D40D51E1DCC605547AA7A`, generator `tools\mk551.py`. It is **measurement only. Do not fold it in.** It is 550 plus a check: on the first hit and every 64th hit per site, it re-runs the old `loadClass`, `resolveMemberAlias`, `_lookupMethodHierarchy` and `_shadowStaticMethod` and compares the class, the alias and the method object. The counts are logged every 15 s per realm. Page: `S22\build\s22-diag551-lithium.html` (sha256 `72FDF8909173779FE99CCA84BC44FC37DA079223DE2D41725B76C8869EF796AB`).
```
s22D2 (final 550) [S22check] page   {"hitS":5673200,"cmpS":93770,"difS":0,"objS":0,"misS":8335,"stS":8333,...,"ex":[]}
s22D2             [S22check] worker {"hitS":6,"cmpS":2,"difS":0,"objS":0,"misS":8,"stS":7,...}
s22D1 (550 v1 with the special entries; static text identical) page {"hitS":5986719,"cmpS":98726,"difS":0,"objS":0,"misS":8734,"stS":8732,"hitP":0,"cmpP":0,"difP":0,"misP":1097389,"stP":0}
```
Both runs had 1 `Reloading ResourceManager`, 0 `Resource reload failed`, 0 `Compose scene ... failed` and 0 `WebGPU failed`. They reached the lobby at 116.7 s and 114.4 s after Chrome start.

## 5. Before / after

Before page: `S21\build\webcraft-v31-preview-b93-27-s21-lithium.html` (b93-27 + 530 + 540, sha256 `A8F224220250AA53BDB9A451DC619F35309DD68EEBD85AE1046AA9F0284486AF`, checked). After page: `S22\build\webcraft-v31-preview-b93-27-s22-lithium.html` (the same + 550), 134,731,507 bytes, **sha256 `11C0ECFCF006755B68010977CDCC77E1D7B2F7422E1F82F0B1BF3421148DC2E1`**. Build log `S22\build\webcraft-v31-preview-b93-27-s22-lithium.log`: `ok S22-550a/550b exact x1`, `syntax check: ok 11 scripts`. Every run had 141 jars and went through `run.ps1` (gate) and `locked.py` (slot lock and 10 s recount).

**Profiler pair** (`prof.py`, Profiler domain only, 250 us, 1.8-138 s after Chrome start; `logs\s22P0.sacall.txt`, `logs\s22P1.sacall.txt`):

| profiled ms, whole start | s22P0 (before) | s22P1 (after) |
|---|---|---|
| `Sa` inclusive / self | 19,701 / 7,362 | **18,531** / 7,258 |
| `_lookupMethodHierarchy` called directly from `Sa` | 583 | **136** |
| `loadClass` called directly from `Sa` | 343 | **67** |
| `_resolveClassNoInit` / `resolveMemberAlias` called directly from `Sa` | 147 / 45 | 155 / under 30 |
| controls: `_s1GetFieldIC` / `putField` / `getStatic` / `En` | 1,076 / 645 / 758 / 622 | 1,106 / 703 / 784 / 599 |
| YACL task ([S15]) | 15.1 s from 118.1 s, bg 9.7 s | 18.2 s from 119.4 s, bg 11.5 s |
| lobby screen | 116.7 s | 138.9 s |
| reload / failed / Compose failed / WebGPU failed | 1/0/0/0 | 1/0/0/0 |

The two profiles did not run under the same load. s22P0 (Chrome 04:55:15) ran alone for its first 47 s, then alongside the tester's t29L cold start (lock 04:56:02). s22P1 (Chrome 05:00:05) ran alongside t29L's later phase. P1's mixin task was also slower (28.3 s against 24.1 s), which 550 does not touch. So use the resolution rows: they fell by about 730 ms, while every control rose.

**DevTools-closed cold starts** (`nocdp.py`, 160 s). "Shared with" comes from `H\..\locks\lock-events.log`.

| run | page | Chrome start | shared with | lobby (s after Chrome start) | [S15] lobby-build task | YACL task | reload / failed / Compose / WebGPU failed |
|---|---|---|---|---|---|---|---|
| s22N0a | before | 05:09:57 | t29L, later phase | 108.4 | 23.0 s from 65.6 s | 12.3 s | 1/0/0/0 |
| s22N1a | after | 05:14:57 | t29L, later phase (it ended 05:17:54) | 114.8 | 26.1 s from 66.6 s | 13.6 s | 1/0/0/0 |
| s22N0b | before | 05:20:59 | t29P **cold start** (lock 05:20:22) | 116.6 | 25.8 s from 67.3 s | 13.6 s | 1/0/0/0 |
| s22N1b | after | 05:25:59 | t29P, later phase | 111.4 | 24.5 s from 64.7 s | 13.1 s | 1/0/0/0 |
| s22N1c | after | 05:34:25 | t29P, later phase (until 05:36:45), then alone | 105.5 | 22.7 s from 63.8 s | 11.6 s | 1/0/0/0 |
| s22N0c | before | 05:39:57 | another task's run (browser.lock pid 9200, 05:39:35-05:43:54) during its cold start | 110.9 | 25.5 s from 64.2 s | 13.3 s | 1/0/0/0 |

Means: lobby **112.0 s before / 110.6 s after**, lobby-build task 24.8 / 24.4 s, YACL task 13.1 / 12.8 s. The spread within one page is 8.2 s (before) and 9.3 s (after), so these runs show no page-level effect. They are not fully matched: N0b and N0c each shared the PC with another browser's cold start, and N1c ran partly alone. Every after run logged the `[S22]` line once per realm.

## 6. What is left, next targets

- **The YACL task is capped by the background slices.** Its length is about main-thread work (4-7 s) plus 2,700 loop checks x up to 4 ms of background time. Cutting background CPU does not shorten it while any background thread stays runnable for the whole task. To shorten it without changing the cap:
  1. **Find which background threads fill those slices, and whether their work is needed before the lobby.** S13's per-thread accounting hook (`__s13w` / `__s13.acc` in `__qp1Step`, recipe `H\S13-long-calls\recipes\295-S13-main-thread-wait-log.json`) can name them. If a thread spins or polls, a real wait for it (a park the scheduler skips) would free the slices exactly.
  2. **The main thread's own decode work** (`ColorIndexingTransform.applyInverse` 4.0 s in s21prof1 by looping method) sets the number of loop checks.
- **Remaining exact CPU cuts in `Sa`** (they save CPU, but per the above they shorten only uncapped stretches). From s22P1, whole start: `getStatic` -> `_resolveStaticFieldOwner` 643 ms (no site cache, the same epoch-plus-memo pattern would apply), `_s1GetFieldIC` 1,106 ms, `putField` 703 ms, invokevirtual IC misses `En` 599 ms, and `Sa`'s own dispatch about 7.3 s.
- **invokespecial `<init>`**: 1.1 M calls. A site cache needs a memo of `_getCompiledOrNativeMethod`'s `<init>` answer first, plus its own diag.
- Not run with 550: the plain page, F5 / warm start, Settings, OneConfig, worlds and multiplayer. 550 touches only the interpreter's invokestatic and gives the same answers. The build task makes both pages, because the anchors are the same text.
- Risk: 550 relies on every class/alias change moving the epoch, the same rule the compiled-code site caches (`xa`/`ka`, `_ics`) and the interpreter's invokevirtual IC (`__s1v`) already follow. Recheck with diag 551 if a later beta changes `ce()` or `_lookupMethodHierarchy`'s memo.

## 7. How to apply (after 540)

Add `S22\recipes` as the last extra dir, after S21's:
```
SRC3_EXTRA_DIRS = ...;H\S20-b93-lookup-paths\recipes;H\S21-b93-startup-profile\recipes;H\S22-b93-interp-calls\recipes
```
Expect `ok S22-550a-site-ok-fn jvm:js_translator.js exact x1` and the same for `S22-550b-static-site`, then `syntax check: ok 11 scripts`. Do not add `S22\diag`. The anchors are in the translator's own interpreter text, which 500-540 do not touch.

Commands (from `S22`):
```
python tools\dump.py <base page> base ; python tools\mk550.py ; python tools\mk551.py
$env:ELECTRON_RUN_AS_NODE='1'; & "C:\Program Files\KiroCrew\KiroCrew.exe" tools\test550.js     (TEST550_MUT=epoch|init for the broken variants)
powershell -File tools\build.ps1 -name <name> -kind lithium|plain -dirs "H\S20-b93-lookup-paths\recipes;H\S21-b93-startup-profile\recipes;S22\recipes"
powershell -File tools\series.ps1 -list tools\runs1.txt          (runs run.ps1 per line: tag|html|nocdp or prof|prof args)
python tools\sacall.py logs\<tag>.cpuprofile 1.8 whole=0:150 yacl=<t0>:<t1>
python tools\bgcallers.py logs\<tag>.cpuprofile 1.8 yacl=<t0>:<t1>
python tools\lobbytime.py <tag>
```

InitTest was not run. Only Chrome processes started by my runs were ended (by `nocdp.py`/`prof.py` on their own pid). The tester's browsers were not touched. Test profiles were deleted (`profile deleted True` in each run). The scratch extracts in `S22\src` and `S22\scratch` were deleted at the end.
Not checked: the plain page, and an idle-PC cold-start pair. Risk: none known beyond the epoch rule above.
