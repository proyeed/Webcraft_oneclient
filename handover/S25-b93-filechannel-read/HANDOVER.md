# S25: FileChannel.read(dst,pos) / size() stop copying the whole file per call, same bytes (item it_c2deca33)

Worker: kirocrew-worker, 2026-12-28 6:56 to about 7:50 AM PST. `S25` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S25-b93-filechannel-read`, `H` = `...\webcraft-goal\handover`.
Everything was written in `S25`. Nothing went to the Desktop or to another task's folder. InitTest was not run. No mod work is skipped, delayed, stubbed or switched off, and no slice, cap or loop-check limit was changed. No engine or translator source change and no engine rebuild was needed.

## 1. Short answer

- **Recipe 560** (`S25\recipes\560-S25-filechannel-range.json`, sha256 `174A271B81CE7F8C372B78E902A26AA03767CE555509E9671420C2773A174B1F`, 4 entries, generator `S25\tools\mk560.py`) goes after 550. All 4 anchors matched `exact x1` on both pages, and the build logs end with `syntax check: ok 11 scripts`.
- **Route: no cache and no engine change.** Every `read` and `size()` still asks the engine `x_fsRead(path)` fresh, exactly as before. What changes is the copy afterwards: `read` copies only the range it returns out of that same fresh engine array, and `size()` takes the array's length (`x_arrayLength`) without copying anything. Because nothing is kept between calls, every write from any path (bridge writers, `FileChannel.write/truncate`, rename, delete, engine-side `x_fsWrite`, the engine's own Java file code, the other realm) is seen exactly as before. There is nothing to invalidate.
- **Why this route:** S24's profile (`H\S24-b93-smartsearch-index\logs\s24LP.read.txt`) splits the 14.2 s below `FileChannel.read` into **10.65 s for the JS 64 KB copy loop** (`fsOps.read` -> `be()`/`x_save` + `Uint8Array.set`) and **3.4 s inside wasm `x_fsRead`** (the engine's `new byte[size]` + accessor read). This recipe removes the first part, about 75%. The remaining in-wasm whole-file copy needs a new engine export (`x_fsReadRange`, section 6). That would mean a TeaVM mod-engine relink plus the hybrid splice (SRC3: 13-14 GB, 30+ min, and a code-generation change that would need its own test), so I left it as a follow-up.
- **Diag counts (diag 596): every FileChannel read in a real start is SmartSearch's Lucene index.** Over the cold start and the warm start together, there were 97,205 reads and 128 `size()` calls. **0 differ** between the new answer and the old whole-file path, compared on every call. The old path copied **16.8 GB** (cold, first 300 s) and **22.6 GB** (warm, first 240 s) out of the engine to return 45 MB and 54 MB. The one other caller is `/config/servercore/config.yml`, read 3 times by the server worker.
- **Timing (Lithium, DevTools closed, no other test browser, cold then warm on the same profile):** the warm SmartSearch index check went from **15.2 + 32.3 s to 12.0 + 18.6 s**, and the warm lobby went from 92.8 s to 86.7 s. On the cold start, the second ingest went from 53.5 s to 41.8 s. See section 4 for the details and how noisy these single runs are.

## 2. The change (b93-29 + 550 text, both pages; the translator and bridge are shared)

| id | target | anchor (x1) | change |
|---|---|---|---|
| `S25-560a-fsops-range` | `jvm:js_translator.js` | `},write(e,t,a){return j.x_fsWrite(e,Sa(t),a?1:0)},list(e){` | adds `fsOps.readRange(path,pos,max)` and `fsOps.length(path)` next to `read` |
| `S25-560b-sg-range` | `jvm:js_bridge.js` | `readBytes(e){var e=Dr(e);return g?M(e)?null:g.read(e):` | adds `sg.readRange` / `sg.fileLength` before `sg.readBytes` |
| `S25-560c-channel-size` | `jvm:js_bridge.js` | `size(){return B(this),ag(E,Ne(this).length)}` | `_ro` channel: `_ro.length` (same as `Ne`), else `sg.fileLength(path)` |
| `S25-560d-channel-read` | `jvm:js_bridge.js` | FileChannel `read`'s tail from `return 0===i?0:t>=(r=Ne(this)).length?-1:` | `_ro` channel: the old code unchanged; else `sg.readRange(path,t,i)` |

New translator code (minified names as in the page; `be(arr,off,n)` = `j.x_save(arr,off,n)` into the block, the same helper `read` uses):
```js
readRange(e,t,r){e=j.x_fsRead(e);if(null===e)return null;
 var a=j.x_arrayLength(e),n=t<a?Math.min(r,a-t):0,o=new Uint8Array(n);
 for(let i=0;i<n;i+=65536){var s=n-i<65536?n-i:65536;be(e,t+i,s),o.set(h().B.subarray(0,s),i)}
 return{n:a,b:o}},
length(e){e=j.x_fsRead(e);return null===e?0:j.x_arrayLength(e)}
```
Bridge:
```js
readRange(e,t,r){var n=Dr(e);if(g&&g.readRange)return M(n)?null:g.readRange(n,t,r);var a=this.readBytes(e);
 return a?{n:a.length,b:t<a.length?a.subarray(t,t+Math.min(r,a.length-t)):new Uint8Array(0)}:null},
fileLength(e){var n=Dr(e);if(g&&g.length)return M(n)?0:g.length(n);var a=this.readBytes(e);return a?a.length:0},
...
size(){return B(this),ag(E,void 0!==this._ro?this._ro.length:sg.fileLength(this._path))}
read(...){ ...unchanged checks, i=remaining()...
 return 0===i?0:void 0!==this._ro?<old code on _ro>
  :null===(r=sg.readRange(this._path,t,i))||t>=r.n?-1:(i=r.b.length,C._buffers.fill(e,r.b),n||(this._pos=t+i),0|i)}
```

## 3. Why every answer is byte-for-byte the same

- Old `read`: `r = sg.readBytes(path) || empty`; `t >= r.length` gives -1; else `i = min(remaining, r.length - t)` and fill `r[t, t+i)`. `sg.readBytes` with an engine attached is `M(path) ? null : fsOps.read(path)`, and `fsOps.read` copies all `x_arrayLength(x_fsRead(path))` elements out of that fresh array.
- New `read`: the same `Dr` path, the same `M` block test (blocked gives null, which gives -1, as the old empty array did), the same single fresh `x_fsRead(path)`, and `n = x_arrayLength` of it, which is the old `r.length`. It copies elements `[t, t+min(i, n-t))` of the same array with the same `x_save` helper. That is the old `r.subarray(t, t+i)`, element for element. The -1 condition `t >= n` is the old one. `_pos` and the return value are computed the same way.
- New `size()`: `x_arrayLength(x_fsRead(path))`, or 0 for null. Old: `(readBytes(path) || empty).length`. Both are the same number from the same call. I did not use `x_fsSize`, because it could differ from the read length on a short accessor read (`FileExports.x_fsRead` uses `Arrays.copyOf(out, at)`).
- The checks that run first are unchanged: `B(this)` (closed), `_read`, the `De` position check, `remaining()`, and `0 === i -> 0`. The order of side effects is the same too: `remaining()` is still called before any file access, as before.
- Read-only channels (`_ro`: jar or resource entries) and the no-engine fallback (`g` null, localStorage) keep the old code. In the fallback, `sg.readRange` calls the old `readBytes` and slices it.
- **No state is kept between calls**, so no write path can make an answer stale. This is why I did not need the invalidation audit that S24 described for a cache.

## 4. Proof

### 4a. Offline (`python S25\tools\test560.py`, KiroCrew's Node)
The test runs the old text (`fsOps.read`, `sg.readBytes`, FileChannel `size`/`read`, cut from the base dump) and the new text (with the recipe applied) side by side on one mock engine. In the mock, `x_fsRead` returns a fresh copy, `x_save` copies a range into the block, and the block is read as Int8 as in the page. Between 13 rounds the file table is changed by writes, appends, same-size rewrites, truncates, renames, deletes, a zero-length file, a 1.1 MB file and a blocked (`auth_vault`) path. Each round asks positional and channel-position reads with 14 `remaining()` sizes at 21 positions (including 2^31-1, 2^31 and 1e7), `size()`, a read-only channel, a closed channel, and both the engine and fallback modes. It compares the return value, the buffer bytes and `_pos`.
Result: `rounds 13 cases 77584 diffs 0`. Copy cost for one 4,096-byte read of a 140,000-byte file: old 140,000 bytes, new 4,096. For `size()`: old 140,000, new 0.
Mutation check: an off-by-one in `readRange` (`a-t-1`) gave `diffs 4143`, so the harness does catch a wrong slice.
Static checks: `node --check` passed on the translator and bridge text with 560, and with 560 + 596 applied to the dump. Both builds reported `syntax check: ok 11 scripts`.

### 4b. In the browser: diag 596 (`S25\diag\596-S25-diag.json`, sha256 `965A6ACB12FF65EA0EF32CC01078CD913301FF9C678335EC82E2473C40E5823C`, measurement only, do not fold in)
Diag 596 applies after 560. On every non-`_ro` `read` it also runs the old whole-file `sg.readBytes` and compares the -1/count and the bytes. On every `size()` it compares the lengths. It counts calls and bytes per path, and logs `[S25]` totals every 30-60 s with the top 25 paths. At 150 s, `[S25check]` runs write, append, same-size rewrite, shrink, rename (old and new name), delete, empty file and delete-again on `/config/s25check.bin` through the bridge writers. Those writers reach the engine's `x_fsWrite/x_fsMove/x_fsDelete`. After each step it compares `readRange`/`fileLength` with `readBytes` at 11 positions x 5 lengths.

Run **s25D** (`build\s25-560d-lithium.html`, sha256 `149A7D7D6EED3194743F7CDBCE46949BABE1DF4C1A67B96FCBBE94F058CB898F`): cold Chrome 07:03:34, warm 07:09:08, `S25\tools\warm.py` cold 330 s and warm 300 s, DevTools closed, no other test browser. Logs: `S25\logs\s25D.stdout`, `s25D-cold.chrome_debug.log`, `s25D-warm.chrome_debug.log`.

| | cold (page, t=300 s) | warm (page, t=240 s) | worker (both) |
|---|---|---|---|
| FileChannel.read calls / compared / **differ** | 44,827 / 44,827 / **0** | 52,375 / 52,375 / **0** | 3 / 3 / **0** (warm) |
| size() calls / **differ** | 114 / **0** | 14 / **0** | 0 |
| bytes returned | 45,093,286 | 53,581,343 | 12,747 |
| bytes the old path copied out of the engine | **16,823,136,628** | **22,612,506,790** | 38,241 |
| `[S25check]` write/append/rewrite/truncate/rename/delete | page `ok 560 bad 0` | page `ok 560 bad 0` | worker `ok 560 bad 0` |
| lobby / reload / reload failed / Compose failed / WebGPU failed | 104.9 s / 1/0/0/0 | 89.0 s / 1/0/0/0 | |

**Callers, by path** (warm, page): `/smartsearch-db/<id>/_0.cfs` 30,052 reads (14.09 GB old copy, about 1 KB returned per read, which is Lucene's `BufferedIndexInput` buffer), `_1.cfs` 2,883 reads (378 MB), and the small `.cfe/.si/segments_3` files with 2 reads each. Cold: `_0.cfs` 34,997, `_0.nvd` 8,281 (217 MB), `_1.cfs` 1,450, plus the `.tim/.fdt/.doc/.pos/.tip/.fnm/.nvm/.tmd/.fdm/.psm` files of the new segments (fewer than 20 reads each), and `write.lock` with 42 `size()` calls. The only caller outside `/smartsearch-db` is `/config/servercore/config.yml`, read 3 times (12.7 KB) by the server worker at about 20 s on the warm start. So the "between ingests" reads in S24's profile are SmartSearch's own searcher/refresh reads of the same index files. No other mod uses `FileChannel` on game files in these starts.

### 4c. Timing (one cold and one warm start per page, Lithium, DevTools closed, no other test browser, `warm.py`, same profile kept between the two phases)

| | s25B base cold | **s25N 560 cold** | s25B base warm | **s25N 560 warm** |
|---|---|---|---|---|
| page | `H\S22-b93-interp-calls\build\webcraft-v31-preview-b93-27-s22-lithium.html` (b93-29 + 550, sha256 `11C0ECFC...8DC2E1`) | `S25\build\s25-560-lithium.html` | same base | same 560 |
| Chrome start | 07:30:09 | 07:16:46 | 07:35:04 | 07:22:20 |
| SmartSearch ingest 1 | Added 2440 in 82,532 ms | Added 2440 in **80,626 ms** | Added 0 in 15,245 ms | Added 0 in **11,988 ms** |
| SmartSearch ingest 2 | Added 404 in 53,456 ms | Added 404 in **41,766 ms** | Added 0 in 32,250 ms | Added 0 in **18,551 ms** |
| ingest 2 ends (s after start) | 237.9 | **212.5** | 161.7 | **129.9** |
| lobby screen (s after Chrome start) | 99.7 | 99.9 | 92.8 | **86.7** |
| reload / failed / Compose failed / WebGPU failed | 1/0/0/0 | 1/0/0/0 | 1/0/0/0 | 1/0/0/0 |

S24's s24L runs of the same base page (06:17 and 06:23, same harness) give 85.1 / 52.2 s cold and 15.7 / 33.5 s warm, with the lobby at 104.6 / 92.5 s. These agree with s25B, so the base side is repeatable to about 1-3 s.
Reading:
- The warm index check (SmartSearch's `Added 0` pass) dropped from 47.5 s to 30.5 s, which is -17 s or -36%.
- Cold ingest 2 dropped by 11.7 s. Cold ingest 1 dropped by only 1.9 s: in that phase most reads go into the new in-memory segment and tokenizing dominates.
- The cold lobby is unchanged (about 100 s), because it is reached before the ingests' heavy read phase. The warm lobby is 6 s earlier.
- s25N on 560 also printed SmartSearch's own `Failed to load native libraries [... OnnxRuntime: Unsupported arch:wasm]`, and the base runs print it too. It is the mod's own fallback and was not changed here.

## 5. How to apply

Add `S25\recipes` as the last extra dir, after S22's (550):
```
... ;H\S20-b93-lookup-paths\recipes;H\S21-b93-startup-profile\recipes;H\S22-b93-interp-calls\recipes;H\S25-b93-filechannel-read\recipes
```
Command used: `powershell -File S25\tools\build.ps1 -name <name> -kind lithium|plain -dirs "<S20>;<S21>;<S22>;S25\recipes"`. It is S24's build line (SRC3 hybrid stock + SRC3/B25/FPS1/S17/S18/S19 dirs) with the tag set to S25. Build log lines:
```
  ok   S25-560a-fsops-range         jvm:js_translator.js   exact x1 renamed {}
  ok   S25-560b-sg-range            jvm:js_bridge.js       exact x1 renamed {}
  ok   S25-560c-channel-size        jvm:js_bridge.js       exact x1 renamed {}
  ok   S25-560d-channel-read        jvm:js_bridge.js       exact x1 renamed {}
syntax check: ok 11 scripts
```
The only `skip` is the known `S1-023-remap-scan-indexof`, which the base build also skips. Recipe count: 272, which is the base's 268 + 4.

| file (`S25\build\`) | bytes | sha256 |
|---|---|---|
| `s25-560-lithium.html` (b93-29 + 550 + 560, Lithium) | 134,731,791 | `CC14EFF5E7869D289C9EA0E97FD91D38A158848E6B17E38291C19B3BA44B245B` |
| `s25-560.html` (b93-29 + 550 + 560, plain) | 134,731,791 | `ABFC5EBF7CB59BA53C04398200A49E8E16062744D4BEA4A787F6B57B5E9CDA43` |
| `s25-560d-lithium.html` (+ diag 596, test only) | 134,733,527 | `149A7D7D6EED3194743F7CDBCE46949BABE1DF4C1A67B96FCBBE94F058CB898F` |

The plain page was only built (anchors x1, syntax ok). It had no browser run.

## 6. What is left, not checked, risks

- **Still to do in the browser:** the plain page; F5 within one page load; Settings after F5; a world join and multiplayer with 560. The diag proof ran on Lithium only, with one cold start and one warm start.
- **Remaining cost:** each read still makes the engine copy the whole file into a new `byte[]` (`FileExports.x_fsRead`, about 3.4 s of the 14.2 s in S24's profile). Removing it exactly needs a new mod-engine export, for example `x_fsReadRange(path, pos, len)` returning the file length plus the range through `createAccessor(true,false,false)` + `seek`/`read`. That is a change to `SRC\target_teavm_263\...\engine\FileExports.java`, then a relink of the mod engine and the SRC3 hybrid splice, followed by its own test. I recommend it as a separate item if the remaining ~25% matters.
- The timing comparison is one cold/warm pair per page. The repeat agreement with S24's base runs is 1-3 s.
- `FileChannel.write`, `truncate` and the `APPEND` open still read the whole file through `sg.readBytes` (unchanged, as asked: this item covers read/size only). In these starts they were not on the hot path. The diag does not count them.
- Not checked: realms where `g` is attached late (before attach, the fallback path is the old code, covered offline).

## 7. Files and host

| file | what |
|---|---|
| `S25\recipes\560-S25-filechannel-range.json` | the recipe |
| `S25\diag\596-S25-diag.json` | diag only |
| `S25\tools\mk560.py` | writes both from the base dump, asserts every anchor x1 |
| `S25\tools\test560.py` | offline old-vs-new harness (needs `S25\scratch\src\base`, made by `python S25\tools\dump.py <base page> base`) |
| `S25\tools\warm.py`, `run.ps1`, `locked.py`, `build.ps1`, `dump.py`, ... | S24's tools with paths changed to S25 |
| `S25\logs\s25D*`, `s25N*`, `s25B*` | stdout and `-cold`/`-warm` chrome_debug logs |

Runs (`locks\lock-events.log`): s25D 07:03:19-07:14:12, s25N 07:16:31-07:27:24, s25B 07:29:54-07:40:08. Every run held the slot alone, with 17.0-17.1 GB free and 0 other test browsers at its gate. Only the Chrome pids my runs started were ended, with taskkill /T on their own pid, and every profile was deleted (`profile deleted True` x3). No S25 Chrome was left after 7:40. `lobbytime.py`'s traceback at the end of each `run.ps1` is harmless: `warm.py` names its logs `-cold`/`-warm`, and `warm.py` prints the lobby time itself.
