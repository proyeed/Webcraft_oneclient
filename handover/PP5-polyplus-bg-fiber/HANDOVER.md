# PP5: PolyPlus HTTP calls failing with "was started on the render thread" (item it_7e6cfb73)

Written 2026-12-27, about 7:42 PM PST. `Q` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PP5-polyplus-bg-fiber`. Nothing under `C:\Users\JJ\Desktop` or another chat's folder was changed. The MSA1 relay (python pid 31528, ports 8766/8767) was left running and untouched. PP3's SessionService / 361 / 385-389 lines were not edited; PP3's accepted `385-PP3-mod-session-service.json` is only applied, unchanged, as the base.

**Short version:** the brief's premise was wrong. PolyPlus's coroutines already run on a background fiber (`DefaultDispatcher-worker-N`), as on desktop. The fault was NET1's `BrowserFetch.canBlock()` native. The fiber interpreter sets "native depth 1" before it calls any native that is not marked `__waits`, so `canBlock()` (`_bgActiveFiber && 0===_bgNativeDepth`) always saw depth 1 and returned false on every thread. Recipe 411 gives `canBlock()` the same `__waits` mark that `Thread.sleep`, `park`, `wait` and `BlockingQueue.take` carry, so it reads the caller's real depth. No call is skipped or switched off, and the render-thread refusal still works.

## 1. Cause (browser evidence)
- Diagnostic recipe `Q\recipes\410-PP5-diag-canblock.json` (diagnostic only, NOT for fold-in) logs `[PP5-diag]` with the fiber, native depth and stacks each time `canBlock()` is false.
- Run d3 (140 jars + FRZ1 stand-ins jar, b93-21-lithium + 385 + 410, `Q\logs\d3.console.log`): 40 `[PP5-diag]` lines (the cap) and 20 "was started on the render thread". Every diag line reads
  `fiber=DefaultDispatcher-worker-4 frames=11 nativeDepth=1 s3in=0 stepFromMain=false`, with stack
  `CIOEngine.net1$execute < CIOEngine.execute < HttpClientEngine$executeWithinCallContext$2.invokeSuspend < BaseContinuationImpl.resumeWith < DispatchedTask.run < LimitedDispatcher$Worker.run < TaskImpl.run < CoroutineScheduler.runSafely < CoroutineScheduler$Worker.executeTask < runWorker < run` (PolyPlus's shaded `org.polyfrost.polyplus.libs.coroutines`).
  So Ktor's `execute` is on a `Dispatchers.IO` worker fiber, and every frame is interpreted. Dispatcher selection, CoroutineScheduler worker creation and Webcraft's thread mapping are correct, and nothing in this path uses runBlocking on the render thread.
- Code (`js_translator.js`, fiber interpreter `Sa`, invoke opcodes 182-185): for a native callee the interpreter does `!0!==T.__waits&&(l._bgNativeDepth=1), T.apply(...)` and resets depth to 0 in `finally`. A native that tests the depth must therefore be marked `__waits` (`au()` does this for Thread.sleep and the blocking natives). NET1's recipe 280 registered `canBlock()Z` as a plain method, so it always read 1.
- Runs d1 and d2 (5- and 6-jar PolyPlus subsets) are void. d1 stopped on WebModErrorsScreen (the 26.2 Fabric API was set aside, so OneConfig/PolyPlus did not load). d2 stopped on OneConfig's `MixinEnvironment` init error (`WebMixin$Host.log` on null). PolyPlus never ran in either.

## 2. Recipe for fold-in
| file | target | what |
|---|---|---|
| `Q\recipes\411-PP5-canblock-reads-fiber-depth.json` (source `Q\tools\mk411.py`) | `jvm:js_translator.js`, inside NET1 280's inserted `webcraft/net/BrowserFetch` | Replaces `"canBlock()Z"(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0},` with the same function tagged `__waits=!0`. Same test: on the render thread, or under a compiled (`_callFound`) caller, it still returns false. |

- It anchors on NET1 280's text, so it goes after `NET1-polyplus-connection\recipes` (any place after PP2/PP3's dirs is fine; it does not touch their text). Expected build line: `PP5-411-canblock-reads-fiber-depth jvm:js_translator.js exact x1`.
- Build check: `python Q\tools\apply_pp3.py Q\build\b93-21-lithium-orig.html Q\build\pp5-fix.html <PP3>\recipes\385-PP3-mod-session-service.json Q\recipes\411-...json` gave `exact x1` for both and `syntax js_translator ok`. The input is a byte copy of the Desktop b93-21-lithium page (SHA-256 6D1E5C23...87EA, the same as PP3's copy).
- Ids 410-419: only 410 (diagnostic) and 411 are used. No recipe in `handover\*\recipes` used 410-419 before.

## 3. Runs
Every run took the shared lock through `locked.py` at 7 GB or more free (r3: 18.4 GB, no other slot held), used its own Chrome with `--user-data-dir Q\prof-<tag>` (deleted after), and ran under `watch.py` (exit / 5-minute silence). All are 140 jars + `FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (seeded 141) unless noted, with relay `ws://127.0.0.1:8766/socket/` selected, not signed in, and consent Agree/Skip/Skip.

| run | page | result |
|---|---|---|
| d1 | 410 | void, 5-jar subset (mod error screen) |
| d2 | 410 | void, 6-jar subset (OneConfig Mixin init error) |
| d3 | 385+410 | lobby 175 s; 40 diag lines; **20** render-thread lines |
| r1 | 385+411 | lobby 157 s, stay 300 s done; **0** render-thread lines; 22 BrowserFetch requests, all "Failed to fetch" (harness blocks all http except :8765) |
| r2 | 385+411, harness allows 8765-8767 | lobby 173 s, stay done; **0** render-thread; 517 forwards refused by CORS (see below); news rss retried ~100/min while failing; errors=2097 |
| **r3** | 385+411, harness Origin shim for 8767 | lobby 154 s, stay 240 s done; **0** render-thread lines; forwards answered, errors=81 |

r3 (`Q\logs\r3.console.log`), the proof run:
- `[PP2] relay forward GET ... -> HTTP 200` for `data-v2.polyfrost.org/oneclient/tos.json` (67,295 bytes), `servers.json` (457), `bad-mods.json` (12,687) and `plus.polyfrost.org/cosmetics` (105,656). 0 "relay forward not reachable", 0 CORS blocks.
- Still failing, as expected: Modrinth API and the panorama zip (public hosts the harness blocks at DNS and the relay does not forward), and `status.polyfrost.org` (not on the relay's forward list).
- No `S3-leaf` SUSPEND violation, no Uncaught, no WebSocket reconnect loop, no `CoroutinesInternalError`. 6 `[S15] long` lines (start-up, as in other runs). 23 "Mojang rejected this session" (PP3's area; PolyPlus's account login follows it).
- Errors in the first 250 s against d3 (`Q\tools\errdiff.py`): the only new kinds are the 6 blocked Modrinth/panorama loads. The render-thread cosmetics error is gone.

Harness notes (test-only, in my copy `Q\tools\p4-run.py`):
- PP3/T21's harness aborts every http(s) request except `127.0.0.1:8765`. `PP5_ALLOW_PORTS` adds ports.
- The test Chrome runs with `--allow-file-access-from-files`, so the `file://` page sends Origin `file://`. The MSA1 relay allows only Origin `null` (checked: `null` gives 200 with the real servers.json, `file://` gives 403). `PP5_FWD_PORT=8767` sends forward requests with Origin `null` and echoes the page's origin back. JJ's own Chrome (no flag) should send `null` from a file:// page; not checked here.
- r2's rss loop: with the forward refused, PolyPlus re-requested `polyfrost.org/rss.xml` about 100 times a minute. In r1 (same failure, aborted earlier) it asked 3 times; in r3 (forward working) it did not ask at all. I did not trace which lobby code retries it.

## 4. Nearby callers on this path
- Only `polyplus-2.4.1+26.2.jar` ships Ktor (`libs/ktor/client/engine/cio/CIOEngine`) among the 140 jars (zip scan, jar-in-jar included), so only PolyPlus reaches `BrowserFetch` and 411. Tested live in r1-r3: ModpackDiff, Panorama, Legal ToS, BadMods, servers list, cosmetics catalog, status page, news rss (r1/r2). All run on the same `DefaultDispatcher-worker` path.
- Other Kotlin mods (OneConfig, PolyCompose, and any mod on Fabric Language Kotlin's bundled `kotlinx-coroutines-core-jvm-1.11.0`) use coroutines but not Ktor or BrowserFetch, so 411 does not change them. Tested only as "lobby loads and stays 240-300 s without new errors"; no per-mod check.
- The translator's other natives that test `_bgNativeDepth` (Thread.sleep, BlockingQueue.take, Semaphore.acquire/tryAcquire, LockSupport park, Object.wait) are already registered through `au()` / `__waits=!0`. `canBlock()` was the only one without the mark.

## 5. Not checked
- The signed-in path (no Microsoft sign-in tried), so player cosmetics / account login after a real join were not seen. The WebSocket upgrade still throws NET1's "cannot send the Authorization header" IOException by design.
- Callers from compiled (non-interpreted) frames: `canBlock()` still returns false there. None were seen in d3, but one would still get the IOException.
- The `CoroutinesInternalError` Compose scene discard seen once in d3 and r1 (not in r2/r3, nor in T21 t21a or PP3 r1). It also appears without 411, so it is not from 411.
- The plain (non-Lithium) b93-21 page, and JJ's own Chrome's Origin header.

## 6. Files
- Recipes: `Q\recipes\410-PP5-diag-canblock.json` (diagnostic), `Q\recipes\411-PP5-canblock-reads-fiber-depth.json` (fix).
- Tools: `Q\tools\mk410.py`, `mk411.py`, `errdiff.py`, `dumpall.py`, `pp-subset6.json`, plus the harness copied from PP3 (`p4go.py`, `watch.py`, `locked.py`, `p4-run.py` with `PP5_ALLOW_PORTS` / `PP5_FWD_PORT`).
- Pages: `Q\build\pp5-fix.html` (385+411), `Q\build\pp5-diag2.html` (385+410), `Q\build\pp5-diag.html` (410).
- Logs `Q\logs\{d1,d2,d3,r1,r2,r3}.*`, screenshots `Q\shots`.
