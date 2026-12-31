# S24: SmartSearch's Lucene index at every start: build count, triggers, persisted index read-back (item it_28be2dd6)

Worker: kirocrew-worker, 2026-12-28 6:12 to about 7:12 AM PST. `S24` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S24-b93-smartsearch-index`, `H` = `...\webcraft-goal\handover`.
Everything was written in `S24`. Nothing was written to the Desktop or to another task's folder. **No recipe 560 was made**: Webcraft's file answers already let the mod keep and reuse its index (section 2), so there is no file divergence to fix. InitTest was not run.

## 1. Short answer

- **The premise "60+ s at every cold start because the index is not kept" does not hold for a storage-kept start.** A cold start here is a fresh browser profile, which is a PC's first launch. On a start with browser storage kept, recipe 050 (S2, in b93-29) restores `/smartsearch-db` (9 files, 587 KB) before the game starts. SmartSearch opens it and logs `Added 0 and updated 0 documents` for every batch. No document is rebuilt or re-tokenized.
- **Per cold start the index is built once and then extended once.** OneConfig's `SearchCorpus` builds its corpus from 4/4 sources (2,440 documents). SmartSearch's `SmartSearchProvider.onCorpusUpdate(added, removed)` then calls `DataStore.ingest(added)`, which adds all 2,440 (80.7-85.1 s). Later, OneConfig's `ConfigRegistry` registers more mod config trees and calls `SearchCorpus.invalidate(...)`. That rebuilds 3 of the 4 sources, which adds 427 documents, and SmartSearch adds 404 of them (the other 23 ids are already in the index) in 51.9-52.2 s. On b93-23, the same 427 documents arrived as 2-3 smaller batches (+31, +396 and sometimes +1), which is the "third rebuild" FPS1 saw. Since b93-25 they arrive as one batch. Every trigger is the mods' own code, and the same calls happen on a PC.
- **The warm start still spends 48-49 s of background wall time on SmartSearch's index check, with 0 changes.** Each `ingest` reads the stored `id` and `content_hash` of every document in the index (`snapshotEntries`: `StoredFields.document` for each live doc, through LZ4), takes an MD5 (`SearchIndexKt.hash`) of every incoming document, compares, and commits. That took 15.7 s for the 2,440-document batch and 32.0-33.5 s for the 427-document batch. This is the mod's own PC logic, running interpreted on background slices.
- **One Webcraft difference does exist: which `Directory` class is used.** On a 64-bit PC JVM, `FSDirectory.open` returns `MMapDirectory`. The existing Webcraft port "Lucene 10.5.0: original NIOFSDirectory file-channel path for SmartSearch" makes `open` return 
IOFSDirectory` (Lucene's own non-64-bit path). The index format, the persisted files and the search results are the same, because both directory classes read the same bytes. Reads, however, go through `FileChannel.read` into Lucene's buffered input instead of a memory map. See section 4.
- **Next target, with numbers:** Webcraft's `FileChannel.read(dst, pos)` and `size()` copy the **whole file** out of the engine on every call (
e(this)` -> `sg.readBytes(path)` -> `x_fsRead` plus 64 KB chunk copies), then return only the bytes asked for. In the profiled warm start, **15.2 s of 35.6 s (43%) of interpreted background CPU** was in that copy, including 40-47% of each SmartSearch ingest window. The bytes returned are correct, so this changes cost, not answers. An exact fix is a ranged engine read (section 4). It needs an engine/translator export that does not exist yet (`x_fsRead` only returns whole files), so I did not write it as a 560 JSON recipe in this item.

## 2. Measurements (DevTools closed, `S24\tools\warm.py`)

`warm.py` seeds 140 jars plus the stand-ins jar into a fresh profile and starts chrome.exe on the page for 360 s (cold). It then ends that Chrome tree with taskkill /T on its own pid and starts chrome.exe again on the **same** `--user-data-dir` for 300 s (warm: localStorage and IndexedDB kept, as after closing and reopening the browser). Logs: `S24\logs\<tag>-cold.chrome_debug.log`, `<tag>-warm.chrome_debug.log`, stdout `S24\logs\<tag>.stdout`. Every run went through the gate (7 GB or more free, at most 2 other test browsers) and `locked.py` (slot lock with the 10 s recount).

Pages: Lithium = `H\S22-b93-interp-calls\build\webcraft-v31-preview-b93-27-s22-lithium.html` (b93-29 + 550, sha256 `11C0ECFCF006755B68010977CDCC77E1D7B2F7422E1F82F0B1BF3421148DC2E1`; S22's "before" page has the same sha256 as b93-29-lithium). Plain = `S24\build\s24-base.html` (b93-29 plain + 550, built here with S23's build line + S20/S21/S22 recipes, 134,731,507 bytes, sha256 in section 6; build log `S24\build\s24-base-plain.log`: all ok x1, `syntax check: ok 11 scripts`).

| | s24L cold | s24L warm | s24P cold | s24P warm |
|---|---|---|---|---|
| Chrome start | 06:17:10 | 06:23:15 | 06:30:35 | 06:36:39 |
| other test browsers | none | none | none | none |
| `/smartsearch-db` restored (S2-moddata) | - | 9 files, 587 KB at 4.6 s | - | 9 files, 587 KB at 4.6 s |
| OneConfig corpus 4/4 sources (s after start) | 70.6 s, 1,842 ms, added 2440 | 77.2 s, 17,287 ms, added 2440 | 66.8 s, 1,780 ms | 77.5 s, 17,509 ms |
| SmartSearch ingest 1 | **Added 2440**, updated 0, in **85,107 ms** (ends 155.8 s) | **Added 0**, updated 0, in **15,721 ms** (93.0 s) | Added 2440 in 80,654 ms (147.6 s) | Added 0 in 15,706 ms (93.3 s) |
| OneConfig corpus 3/4 sources | 191.3 s, added 427 | 131.7 s, added 427 | 181.5 s, added 427 | 131.1 s, added 427 |
| SmartSearch ingest 2 | **Added 404** in **52,245 ms** (243.6 s) | **Added 0** in **33,547 ms** (165.3 s) | Added 404 in 51,875 ms (233.4 s) | Added 0 in 32,011 ms (163.2 s) |
| lobby screen (s after Chrome start) | **104.6** | **92.5** | **99.0** | **93.9** |
| ResourceManager reload / reload failed / Compose failed / WebGPU failed | 1/0/0/0 | 1/0/0/0 | 1/0/0/0 | 1/0/0/0 |
| `Keeping the search index in memory` (mod's fallback when the disk index cannot be opened) | 0 | 0 | 0 | 0 |

The same pattern is in every older log I checked (`H\B24...B29`, `FPS1`, `FRZ1`, `CHK-b90-4/5`): one 4/4 corpus build with 2,440 documents per start, then 427 more documents in one to three batches. CHK-b90-4/5 had an F5 inside the run, and SmartSearch logged `Added 0 and updated 0` three times after it (11.6 / 29.7 / 11.7 s and 10.4 / 32.1 / 15.2 s).

S2-moddata logs only its first 3 saves and every 50th (`(st.saves<=3||st.saves%50===0)&&log(...)` in `js_bridge.js`). That is why no save line appears after the index commits at 155.8 s and 243.6 s. The warm restore and the warm `Added 0` for the 427-document batch show that both commits were saved.

## 3. What the mod does (from its bytecode, `javap` on `smartsearch-1.2.2.jar`, OneConfig `internal-1.9.5.jar`)

- `SearchIndex.open(Path)`: `FSDirectory.open(path)` then `open(Directory)`. On `LockObtainFailedException`, or on an exception that is not corruption, it logs a warning and falls back to 
ew ByteBuffersDirectory()` with "Keeping the search index in memory for this session". On corruption it calls `wipe(path)` (deletes `write.lock`, `segments*`, `pending_segments*`) and opens again. **None of these paths ran** (0 such lines in all runs).
- `DataStore.onRebuilt()` (only after a wipe/rebuild) re-ingests every OneConfig document. It did not run.
- `SmartSearchProvider.onCorpusUpdate(added, removed)`: `Embedder.dropQueued(removed)`, `runBlocking { DataStore.ingest(added) }`, `Embedder.queueEmbedding(...)`, `DataStore.updateTrackedStaleEntries`.
- `SearchIndex.ingest`: `snapshotEntries(searcher)` reads `id` and `content_hash` from the stored fields of every live doc. `checkStatus` compares `SearchIndexKt.hash(doc)` (MD5 over title, description, section, category, subcategory, path, mod title, mod description, tags and scopes) with the stored hash. New or changed documents get `buildDocument` (tokenized fields `title`, `title_joins`, `mod_joins`, `general`, `context`, `tags` and so on). Then `commitAndRefresh` (`IndexWriter.commit`, `SearcherManager.maybeRefreshBlocking`, `refreshStats`).
- OneConfig `SearchCorpus.invalidate(sources...)` is called from `ConfigRegistry` (3 sites), `BuiltinHudRegistrar`, `KeybindProviderRegistry`, `HudDocumentSource` and `HudModCardDocumentSource`. The 3/4-source rebuild most likely comes from `ConfigRegistry` registering config trees later in loading (3 of the 7 call sites are there). The registrations come from mod loading order, not from a Webcraft file answer. I did not trace which compat layer registers the 427 documents.

## 4. Where the warm-start check time goes, and the next target

Run **s24LP** (`S24\tools\warmprof.py`, Lithium page as above): 330 s cold with DevTools closed, then a warm start on the same profile with `--remote-debugging-port=9424`. Only the Profiler domain was used, sampling every 250 us from 80.7 to 207.0 s after Chrome start. Profile: `S24\logs\s24LP-warm.cpuprofile`. Cold Chrome 06:43:20, warm Chrome 06:48:54, no other test browser. Cold: lobby 95.3 s, Added 2440 in 82,159 ms, Added 404 in 50,585 ms. Warm: `/smartsearch-db` restored (9 files, 587 KB), lobby 87.3 s, **Added 0** in 17,544 ms (ends 106.7 s) and **Added 0** in 42,067 ms (ends 196.7 s). Both phases had 1/0/0/0 reload / failed / Compose / WebGPU. The profiler slows the page, so these ingest times are longer than in s24L.

Tools: `S24\tools\sacall.py` (S22's, direct callees of the interpreter `Sa`), `S24\tools\under.py` (what runs below one frame). Outputs: `S24\logs\s24LP.sacall.txt`, `S24\logs\s24LP.read.txt`.

| window (s after warm Chrome start) | window ms | `Sa` (interpreted background) inclusive | of which `FileChannel.read` (`read@0:823831`, js_bridge) |
|---|---|---|---|
| ingest 1, 89.2-106.7 | 17,500 | 10,036 | **3,967 (40%)** |
| ingest 2, 154.6-196.7 | 42,100 | 10,099 | **4,717 (47%)** |
| between ingests, 106.7-154.6 | 47,900 | 12,423 | 5,528 (44%) |
| whole profile, 80.7-207.0 | 121,533 | 35,639 | **15,178 (43%)** |

**What `FileChannel.read` does in Webcraft** (`jvm_js_bridge.js`, base dump; this is the read path 
IOFSDirectory` uses):
```js
read(e,t){...;i=C.invokeVirtual(e,"remaining","()I",[]);return 0===i?0:t>=(r=Ne(this)).length?-1:(i=Math.min(i,r.length-t),C._buffers.fill(e,r.subarray(t,t+i)),...)}
function Ne(e){return void 0!==e._ro?e._ro:sg.readBytes(e._path)||new Uint8Array(0)}
size(){return B(this),ag(E,Ne(this).length)}
```
`_ro` is set only for read-only (jar/resource) paths. For a file in the game's file system, **every `read(dst, pos)` and every `size()` copies the whole file out of the engine**. The call chain is `sg.readBytes` -> `read@428` (`j.x_fsRead(path)`, then a 64 KB chunked copy through `be(...)` into a new `Uint8Array`) -> wasm. Then it hands back only `dst.remaining()` bytes, which is Lucene's buffer size. Below `read@0:823831`, 14,213 ms of the 89.2-196.7 s window goes into 
e < readBytes < read@428` and its wasm callees (`s24LP.read.txt`). On a PC, a positional read costs about the bytes asked for. Here it costs the size of the whole file (the 9 index files total 587 KB) on every call. The bytes returned are the same, so this is a cost difference, not an answer difference. That is why the mod behaves the same and still uses its index.

**Next target (exact, same bytes): a `FileChannel` read and size that do not copy the whole file per call.** Two ways that keep every answer the same:
1. A ranged read from the engine (a new `x_fsReadRange(path, pos, len)` and `x_fsSize` for `size()`; `sg.size` already exists as `j.x_fsSize`). This needs a translator or engine source change, because the current `x_fs*` exports are `Delete, Kind, List, Mkdirs, Modified, Mount, Move, Owned, Read, Size, Write`, and none of them reads a range.
2. A per-channel byte cache that is dropped on every write to that path. This is exact only if every write path is covered: `sg.writeBytes`/`renameRaw`/`deleteEntry`, `FileChannel.write`/`truncate`, every other bridge writer, **and** writes made on the engine side (`x_fsWrite` from the other realm). I did not find an engine-side write counter, and `x_fsModified` alone is not exact (same size and same timestamp after a quick rewrite). So option 1 is the safer one.

The profile's numbers give the size: about 43% of interpreted background CPU during the warm start (15.2 s of 35.6 s profiled) is in this copy. Some of it is outside SmartSearch's ingest windows (5.5 s between them), so other readers that use `FileChannel` (Lucene searcher refresh, or other mods) would gain too. The profile cannot tell which Java caller made each read, because the callers are interpreted. A diag that counts `read` calls and bytes copied per path would name them. The cold-start index build itself (2,844 documents tokenized in 131-137 s of ingest wall time) is real first-launch work. S23's targets for it still apply: compiled Lucene tokenizer and hash methods on the background thread.

`Constants.JRE_IS_64BIT` and the 
IOFSDirectory` port: on a PC, `MMapDirectory` would be used. Lucene 10's `MMapDirectory` needs `java.lang.foreign` memory segments, so the existing port picks Lucene's own other directory class. The index files are identical either way. Not a target by itself. Fixing `FileChannel.read` (above) removes most of the cost difference between the two.

## 5. Why no recipe 560

The rule for 560 was: make Webcraft's file answers match a PC so that the mod's own persisted index is used, or stop a spurious rebuild trigger. Both already hold.
- The persisted index is written (S2-moddata saves `/smartsearch-db`), restored before the game starts on a kept-storage start, opened without lock, corruption or in-memory fallback, and every stored hash matches (`updated 0`).
- Every rebuild trigger is OneConfig's own corpus invalidation from config registration, which a PC runs too. Nothing in Webcraft's file, lock, mmap or directory calls causes an extra ingest.
- The remaining Webcraft cost difference (FileChannel.read/size copying the whole file per call, section 4) returns the same bytes. An exact fix needs a ranged engine read, which is a translator or engine export and not a JSON anchor patch on the current text, plus its own 0-differ diag. That did not fit in this item's time.
- The cold-start cost (about 133-137 s of SmartSearch ingest wall time) is the PC's first-launch work: tokenizing and indexing 2,844 documents.

## 6. Files

| file | what |
|---|---|
| `S24\build\s24-base.html` | plain b93-29 + 550, 134,731,507 bytes, sha256 `38197AADE33536FBC5E51F4D25912CA9BDFFCE9657415023FA5F62323F031319` (build log `S24\build\s24-base-plain.log`) |
| `S24\tools\warm.py` | cold, then a warm start on the same profile, DevTools closed (section 2) |
| `S24\tools\warmprof.py` | the same with a Profiler-only CDP session in the warm phase |
| `S24\tools\sacall.py`, `under.py` | profile attribution (S22's sacall; under.py = time below one frame) |
| `S24\tools\port.py`, `snip.py`, `dump.py` | read-only extraction of the NIOFSDirectory port class and code snippets from the base dump |
| `S24\tools\run.ps1`, `build.ps1`, `locked.py`, `lobbytime.py`, 
ocdp.py` | S23's tools, with paths changed to S24 (run.ps1's gate allows 2 other test browsers) |
| `S24\logs\s24L*`, `s24P*`, `s24LP*` | stdout, `-cold`/`-warm` chrome_debug logs, `s24LP-warm.cpuprofile`, `.sacall.txt`, `.read.txt` |

Run times (Chrome starts): s24L cold 06:17:10 / warm 06:23:15; s24P cold 06:30:35 / warm 06:36:39; s24LP cold 06:43:20 / warm 06:48:54. Every run ended before 6:53 AM. Each run held `browser.lock` alone (`locks\lock-events.log`: 06:16:55-06:28:19, 06:30:20-06:41:43, 06:43:05-06:52:39). Only the Chrome pids my runs started were ended (taskkill /T on their own pid). No S24 Chrome was left afterwards. Test profiles were deleted (`profile deleted True` x3). The scratch extracts (`S24\scratch`: SmartSearch and OneConfig jar extracts, the base dump and the port classes) were deleted at the end.

The s24P background job's PowerShell wrapper hit its 25-minute tool timeout during `locked.py`'s 2-minute gap after release. The run itself had already finished, and the profile was deleted and the lock released (06:41:43).

Not checked: F5 inside one page load (I used a close and reopen on the same profile instead; CHK-b90-4/5 show the same `Added 0` after F5). Settings or mod-file comparison after F5 was not done, because no recipe was made. Which Java callers make the `FileChannel.read` calls outside the ingest windows. Whether a PC run also splits the 427 later documents into one batch.
