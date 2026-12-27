# S2 hand-over: start-up speed round 2

Paths: `S1W` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1` (S1/S2 share this work folder, harness `s1-time.py`, build `s1-build.py --a2all15`), `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `HO` = this folder.

Status: final for this round, 03:45 PST Dec 26. Fixes 050, 060, 070, 080 and 081 are proven and measured at 4x. 090 was tested and had no effect, so it is **not** in the ready list.

## Result at 4x (140 jars + AWT stand-in, DevTools CPU throttling 4x on the page; Chrome refuses it for workers)
| Build | Warm (second start) usable, median of 3 | Warm menu median | Cold usable, median of 3 | Cold menu median | Peak renderer |
|---|---|---|---|---|---|
| S1-a8 (end of S1) | 792.2 s (792.2 / 835.4 / 740.8) | 607.2 s | 911.0 s (911.0 / 895.3 / 1072.0) | 716.2 s | 4.7-5.4 GB |
| **S1-a14 (S1 + S2 050/060/070/080/081)** | **743.1 s** (538.2 / 743.1 / 907.6) | **556.7 s** (537.7 / 556.7 / 706.8) | **851.4 s** (814.3 / 851.4 / 887.8) | **669.7 s** (637.8 / 669.7 / 691.4) | 4.8-5.2 GB |
| change | -49 s (-6%) | -51 s | -60 s (-7%) | -47 s | about -0.2 GB |

Records unchanged in every run: 142 records = 96 active / 42 partial / 4 error, 478 left-out lines, menus drawn (PolyPlus lobby/onboarding). Logs: `S1W\logs\t4a14-{0..5}.console.log`, results `S1W\logs\t4a14.summary.txt`. The warm spread (538-908 s) is large: other tasks were running browser tests in the other two slots at the same time. The fastest warm start (538 s) was the first warm start after a cold one. 60 s is still far off.

Unthrottled (single runs, noisy by about 20 s because of the other tasks): S1-a8 class 246-256 s usable. a13s warm 224.5 s, a14s cold 240.8 s / warm 232.8 s. Warm menu 94.6-101.3 s, was 112-114 s.

## Fixes (recipes in `S1W\recipes2\`, generator with every reason: `S1W\tools\mkrecipes2.py`; source patch for beta.84 `HO\source\S2.patch` + `S2.json`, 9 of 9 rows source-patch, `git apply --check` clean on b6238a8)
| Recipe | Target | What | Measured |
|---|---|---|---|
| 050-S2-moddata-persist | bridge | Root directories that mods create (/smartsearch-db, /oneconfig, /wwaypoints, /polydium, /data) are kept in IndexedDB `minecraft_web263_moddata`. Restore happens only into a directory that does not exist yet. A consistent snapshot is saved every 10 s and on pagehide, one IndexedDB transaction each. Webcraft's WebSaves only persisted /config, /saves, /resourcepacks, /downloads, /schematics and root *.dat/*.nbt files | warm: SmartSearch "Added 0 and updated 0 documents in 9.4-14.4 s"; before, "Added 2443" in 68-76 s on every start. `HO\ready-moddata-persist.txt` |
| 060-S2-interp-compiled-leaves | translator | When a background thread calls into a compiled method that can provably never suspend, the method now runs as compiled JS. Before, it ran in the bytecode interpreter. The check is per method, from its bytecode | cold SmartSearch index build 97 s -> 61 s; OneConfig glyphs 5.6 s -> 3.4 s (unthrottled) |
| 070-S2-lazy-stack-trace | js_all:runtime.js | TeaVM's takeStackTrace formats and parses the JS stack only when the Java trace is actually read (same frames, same prepareStackTrace) | part of the overlay gain (not isolated) |
| 080-S2-semaphore-blocks | translator | `Semaphore.acquire*` now block a background thread until `release()`. Before, they never blocked and only decremented the count. The main thread keeps the old behaviour; blocking it froze the page at C2ME init | removes C2ME flowsched's busy loop, which made up most of the interpreted instructions before (fiber sampler a10s) |
| 081-S2-onspinwait-yields | translator | `Thread.onSpinWait()` now ends the thread's time slice, as `Thread.yield()` does. Before, it did nothing | flowsched WorkerThread spin |
| 090-S2-mixin-reuse-dropped-configs | translator | Mixin cache: a config with one left-out mixin no longer excludes all its targets from reuse. Only the left-out mixins' own targets stay excluded (save-time check) | **no effect**: a15 warm still reuses 817/1270 (unthrottled a15: cold 240.6 s, warm 241.4 s; records 96/42/4, 478 left-out). The left-out mixins in these configs fail at *prepare* time ("@Mixin target ... was not found"), and those entries have no target, so the whole config stays excluded. Widening that safely needs proof that prepare-time drops never change other targets' bytes. Not done; do not ship 090 |
Ready files: `HO\ready-moddata-persist.txt`, `HO\ready-background-threads.txt` (order and paths for other tasks' builds). All recipes apply on beta.70 (after D/E-c7-pinned/A2 + S1) and on beta.84 (dry run: all ok).

## Measured shares for the items I did not do
- **2a, translated-JS cache per class:** in a warm profile (a9p) method translation (`compileMethod`) is 3.6 s, class parsing (`Qa`) 3.4 s and `defineClass` 2.9 s over the whole start, about 10 s unthrottled (about 4%). The generated functions close over runtime constants (the `C` array of resolved objects), so a source cache needs a serialisable constant table too. Not done: low share for a large change.
- **2b, why 453 of 1270 targets were not reused (client):** at inspection 391 targets are excluded. They are configs with a `parent` (162 targets); configs with any left-out mixin (polydium 108, polytone 21, nbtac 14, overflowanimations 10, polycompose 8, overlaytweaks 1); and plugin configs with real preApply/postApply (modernfix-common 44, crashpatch 7, particle_core 6, polycompose.optional 6, modernfix-fabric 2, polycrosshair 1, spark 1). The rest are excluded at save time (classes used too early, failed targets, left-out targets). 090 widened only the apply-time left-out case, and none of these is apply-time (see 090 above). Plugin configs must stay excluded: reusing their bytes would skip the plugin's own preApply/postApply code. Parent configs were not checked.
- **3, exception storms:** 070 makes stack traces lazy. The per-frame throwing ports (E4's IndexOutOfBounds per frame, `PostChain cannot be cast to PostChainAccessor`) belong to the world-loading task (E). Already reported in E4's hand-over.

## What is still slow (fiber sampler `recipes-test\991`, instruction-weighted, a14t warm)
After 080/081, the interpreted background work is mostly Lucene stored-field reads (`LZ4.decompress`, SmartSearch `snapshotEntries` and `DataStore.updateTrackedStaleEntries`, about 68%) plus STB glyph rasterizing. The render thread meanwhile waits in `SpriteLoader` -> `SpriteSourceList.load` (continuity and noxesium wraps) on atlas work. These methods contain virtual calls, so 060's analysis cannot run them compiled.

## Background-interpreter wait: design and state (item 4)
State: 060 (compiled non-suspending callees) and 080/081 (idle threads that really sleep) are done. The next step is the bigger one:
1. **Extend 060 to virtual calls by receiver class.** At an invokevirtual site the interpreter already resolves the concrete method for the receiver (and 021 caches it). The leaf analysis can be made per resolved target and its callees can be checked lazily, so a method like `LZ4.decompress` qualifies once every virtual call it makes has resolved to non-suspending targets. The risk is a later receiver of another class at the same site. Handle it by recording the receiver class set per site and re-checking on a miss. Never run compiled into a call that can suspend.
2. **Resumable compiled fibers (generators).** Translate methods reachable from background threads a second time as `function*` with `yield` at every invoke/monitor/wait. The fiber then runs at compiled speed and still suspends. This is the full fix (all of Lucene, glyphs and atlas work at compiled speed). The translator's codegen (`_compileMethodBody`) has the instruction-to-JS lowering, so a generator variant could share it. Estimated: several days of work, plus a test suite.
3. **Caller-runs on the waiting render thread.** When the render thread blocks on a future (`W` -> `z`), queued executor tasks that are not started yet could run compiled on it (ForkJoin "helping" semantics). It helps only for tasks still queued. Today `Executor.execute` starts a fiber at once, so this needs a queue-first policy while the main thread waits.

## Notes for other tasks
- **C2ME / world tasks:** 080 changes `Semaphore` semantics for background threads to real blocking. If a world task saw C2ME workers spin or the server worker stay busy, test with 080 + 081.
- **Polydium task:** S1's 010 (lenient mixin JSON) still gives 139 instead of 140 left-out mixins (2 Polydium perf mixins pruned+applied).
- Webcraft's `Semaphore` stub is also in beta.84 unchanged (same anchors).

## Why I stopped at the design for item 4
I considered extending 060 to virtual calls by running compiled code under `_bgNativeDepth=1`. It is not safe. Under native depth, a `Future.get` inside the callee polls without stepping other threads and fails after 20 s ("a future is waited for that nothing can complete"). Webcraft's ReentrantLock path also refuses to wait there. So compiled code must never be entered unless every call it can make is known not to suspend. That needs the per-site receiver tracking (design 1) or generator-based fibers (design 2), and neither fits in this round.

## Checks and what I did not check
- 4x medians: 3 cold + 3 warm on S1-a14, with other tasks running in the other two slots the whole time (large spread). 140 jars + AWT stand-in, harness `S1W\s1-time.py`, `NOCLEAR=1` (the S1 040 fix keeps every start modded).
- Records equal to S1-a8 in every run (96/42/4, 478 left-out lines, 400 Pruned lines).
- Source patch `HO\source\S2.patch` checked by `git apply --check` and `node --check` only. No build from source was run.
- Not checked: worker-side (server) effect of 080/081 in a world. 050 on the server side (it runs there too: key prefix `server:`).
