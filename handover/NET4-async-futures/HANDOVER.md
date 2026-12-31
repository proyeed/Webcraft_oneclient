# NET4: CompletableFuture.supplyAsync/runAsync off the render thread, plus the fixed shared network-task gate (item it_0eeed912)

Written 2026-12-28, about 1:40 PM PST. `N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET4-async-futures`, `H` = `...\webcraft-goal\handover`.
This was done offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run. NET2, NET3, B33S and the ENG1 stage were not edited. B33S's build tools were run in place through a copied `build.ps1`. Nothing went to the Desktop. No call is skipped, no feature is switched off, and no timeout is added that a PC would not have.

## Fold-in (read this first)

- **Recipe 740 REPLACES NET3's recipe 730.** Do not apply both. On the recipe line, put `N\recipes` where `H\NET3-sync-xhr\recipes` was: after `B33S\r721`, because it anchors on 700's text.
- 740 carries 730's nine entries (a-i, same anchors and the same changes, except for the gate fix in the helper) and adds seven new entries (j-p).

| recipe | file | bytes | sha256 |
|---|---|---|---|
| **740 (use this)** | `N\recipes\740-NET4-gate-async-futures.json` | 15,930 | `5042AD767D6F3C67703E4080DADDB7C647E93492750B19465E2ACA1CFEC83D25` |
| 730 (superseded, do not fold in) | `H\NET3-sync-xhr\recipes\730-NET3-submit-fiber-timeouts.json` | 9,160 | `0F6E79526C1A0846442BACB037C1AC1BBF2437DCD9889594A81F0BB92A62B4EC` |
| 700 (unchanged, still needed) | `H\B33S-b93-33-stage\r700\...` (NET2) | | see NET2 HANDOVER |

The example build line is `N\tools\build.ps1`: it is B33S's line with `;$N\recipes` after `$D\r721`, and NET3 is not on it.

## 1. Short version

- **730 as shipped did not move real mod tasks.**
  - `net3Entry` returned null for any task with a `__jsCallable`, and every Webcraft lambda proxy has one. `_invokeDynamic`'s makeProxy returns `{__cls,__interfaces,__samName,__samMethodMap,__jsCallable,__lambdaSite}`.
  - OneConfig's `ExternalSounds.ensureDownloaded$lambda$0` is an indy lambda, so 730 left it inline. 730's harness task had no `__jsCallable`, so the harness could not see this.
  - Proof: the same harness run on the 730 translator gives `0 fibers, 3 sync XHR, page blocked 3785 ms` (section 4, `info` line).
- **The shared gate in 740.**
  - It now admits lambda proxies (`__jsCallable && !__lambdaSite` is still refused, so the runtime's own JS-closure wrappers stay out).
  - Compiled code's Supplier and Callable proxies carried no target at all. Both proxy paths now record one as `__net4Lt` (entries k and l). Only the gate reads `__net4Lt`, so the interpreter's direct-dispatch path is unchanged.
- **CompletableFuture.** `supplyAsync`/`runAsync` (with or without an executor) and `completeAsync` go through `C()` in the CompletableFuture natives.
  - A task whose code reaches a `URL`/`URLConnection` network call now runs on a background fiber, as a PC runs it on the common pool or the given pool.
  - The fiber end completes the future as `AsyncSupply`/`AsyncRun` do: the value, or a `CompletionException` wrapping the error, and then the dependents fire.
  - Tasks that cannot reach the network keep today's inline path.
  - Executors that are not Webcraft's own pools (Minecraft's `Util.ioPool`/`backgroundExecutor`, a mod's own `Executor`) still get `execute()` called exactly as today, because those executors pick the thread on a PC too.
- **A render thread that waits (`join()`/`get()`) right after `supplyAsync`.** The new fiber is queued, not stepped inside `supplyAsync` (entry j).
  - The waiter's own loop then steps it while `net4MainWait > 0` (entry o). A request that starts inside that wait uses 700's blocking request (entry p), because a fetch cannot settle inside a synchronous wait.
  - The result is that `join()` returns the same value or exception as today and as a PC. The waiting thread blocks, as the PC render thread does.
- **Proof:** `N\tools\t740.js` runs on both pages with **18 pass / 0 fail**, and **all 9 mutants are caught** on both, including "old 730 `__jsCallable` guard restored" (6 checks failed).
- **Check build:** both b93-33s pages plus 740 give **356 ok / 0 FAIL / 1 skip** (B33S 340/0/1 plus the 16 NET4 entries, each `exact x1 renamed {}`), and `syntax check: ok 12 scripts`.

## 2. Inventory: supplyAsync/runAsync callers (all 140 jars, nested jars included)

`N\tools\scan_cf.py` produces `N\work\scan_cf.txt`. It found 174 supplyAsync/runAsync call sites in 41 jars, and 41 of them reach a URLConnection sink. There were 0 parse failures. The file is UTF-16 (PowerShell `>`).

For each call site, the scan finds the task target from the nearest LambdaMetafactory `invokedynamic`, then searches up to depth 8 for a sink: `URL.openStream` or `URLConnection`/`HttpURLConnection`/`HttpsURLConnection` `getInputStream`/`getResponseCode`/`getResponseMessage`/`getContentLength(Long)`/`getContentType`/`getHeaderField`. "via-iface" means the path was found only through a same-name interface fallback.

| mod | caller (task target) | dispatch | PC thread | b93-33s today | with 740 | when | tested |
|---|---|---|---|---|---|---|---|
| Resourcify 1.8.7 | 33 sites: `NetworkUtilKt.getStringAsync$lambda$2`, `getBytesAsync$lambda$0`, `NetworkUtil.startFetch$lambda$0`, Modrinth/CurseForge services (`fetchCategories`, `fetchMinecraftVersions`, `getVersions`, `getUpdates`, `fetchProject`, `fetchMembers`, `getDependencies`, `getChangeLog`, `getDescription`), `DownloadManager.downloadNext$lambda$0` (runAsync), `CachingImageProvider`/`DefaultImageProvider.getImage` (runAsync), `UIImage.ofURL`, `BlurHashImage.ofURL`, `ElementaUtilsKt.ofURLCustom`, `DefaultAdProvider.fetchAds` | `MultiThreading.supplyAsync/runAsync` = `CompletableFuture.supplyAsync(s, pool)`, pool = `Executors.newCachedThreadPool(threadFactory)` (javap, `N\work\cls`); elementa `UIImage` uses `supplyAsync(s)` | Resourcify pool thread / common pool | inline, **sync XHR, page freeze** | **fiber, fetch** | Resourcify screens only (not start-up, not lobby) | yes: `getStringAsync$lambda$2` with the pool, `thenApply`+`thenAccept`, the 404 path with `join`/`get`/`exceptionally`, and render-thread `join`/`get(timeout)` |
| ChatTweaks 1.2.5 | `ImagePreview.lambda$request$0` | `runAsync(r)` | common pool | inline, **sync XHR** | **fiber** | in game, chat image preview | yes |
| OneConfig 1.9.5 (utils) | `NetworkUtils.lambda$postAsync$0` -> `post` -> `getResponseCode` | `supplyAsync(s, Multithreading.getExecutor())` (a native cached pool) | OneConfig pool | inline, sync XHR | fiber | no in-mod caller found (NET3) | same path as Resourcify (pool + Supplier); not a separate case |
| OneConfig 1.9.5 (submit, 730's case) | `ExternalSounds.ensureDownloaded$lambda$0` -> `downloadFile` -> `getInputStream`; also `JsonUtils.parseFromUrlAsync` | `Multithreading.submit(Runnable)` = pool `submit` (`ja`) | pool thread | inline, **sync XHR** (730 too, section 1) | **fiber** | **start-up** (7 sounds on the first start, categories, CrashData, VanillaHUD) | yes: 3 proxy tasks |
| PolyPlus 2.4.1 | `LobbyScene.tryNext$lambda$0`, `RealmsShellScreen.async$lambda$1`, `PackFiles.remove$lambda$0` | `supplyAsync(s, Util.ioPool())` / `RealmsCompat.getIoPool` / `supplyAsync(s)` | Minecraft IO pool | Minecraft's executor (Java) runs it as today | unchanged (not a Webcraft pool) | lobby | path is via-iface through ktor `URIFileContent.readFrom` (jar/file URLs, never 700's http path, NET3 section 1), so it does not reach the network. "Foreign executor unchanged" is tested |
| SmartSearch 1.2.2 (DJL) | `RpcClient.lambda$send$0` -> `getInputStream` | `supplyAsync(s)` | common pool | inline | fiber | not called by SmartSearch's client path (NET3) | no |
| Iris 1.11.4 | `UpdateChecker.lambda$check*Updates$0` | `supplyAsync(s)` | common pool | Iris is not loaded in Webcraft | n/a | n/a | no |
| 34 other jars (C2ME 28 sites, VMP 13, wWaypoints 8, SmartSearch 7 more, packed_packs 7, tcdcommons 6, polycompose 3, polydium 3, spark 3, fabric-api 3, ...) | none reaches a sink | | | inline as today | **unchanged** (the gate says no) | | non-network path tested: same thread, order and result |
| Webcraft itself | 700's `net2Http`; NET1 `BrowserFetch`, PP2 363 and PX1 use fetch/WebSocket and not CompletableFuture tasks | | | | unchanged | | n/a |

**Start-up and lobby.** No supplyAsync/runAsync caller reaches 700's http path there. The start-up network tasks are OneConfig's `Multithreading.submit` lambdas, which are 730's case. 730 did not move them, and 740 does.

## 3. Recipe 740

- Source: `N\src\740-net4-gate-async.js` (helper).
- Generator and anchor check: `N\tools\mk740.py` (output in `N\work\mk740.txt`: all 16 anchors match once on B33S `b33L` and `b33P`).
- Target: `jvm:js_translator.js`.
- Scope check: `N\tools\scope.js` (output in `N\work\scope-740.txt`). The helper sits at brace depth 1 (`(sn=>{`). `net2Http`, the CompletableFuture natives (`C`, `W`) and `_invokeDynamic` are all nested inside it, so they see `net4Async`/`net4MainWait`.

| entry | what it changes |
|---|---|
| a | The helpers before `ja()`. 730's `net3Reach`/`net3Submit` are kept. The gate `net3Entry` admits lambda proxies, reads `__lambdaTarget` or `__net4Lt`, and takes `r=2` for `Supplier.get`. `net3Settle` gains a `net4` branch that completes the CompletableFuture with no fiber active, so the dependents run as they do today. New: `net4Async`, `net4MainWait`. |
| b-i | Same as 730 b-i: submit to a fiber, the fiber carries its Future, settle at the fiber end, the Callable/Supplier return value, the task exception goes into the Future, and the Java connect/read timeouts (NET3 section 3). |
| j | `_runBgRunnable`: a NET4 fiber is queued (`net4Defer`) instead of being stepped at once. NET3 submit fibers are still stepped at once, as in 730. |
| k, l | `_invokeDynamic`: Supplier/Callable proxies from the fast make path and from makeProxy record `__net4Lt={mh, captured, direct:canFast}`. |
| m | `w()`/`X()`: the task closures keep the Java Supplier/Runnable (`net4Obj`, `net4Sup`). |
| n | `C()`: `if(net4Async(...))return t;` comes before the old `Q(n)` / `execute(H(n))`. The completion is `x?S(t,null,b(p(x))):S(t,v,null),I(t)`, the same expression as the inline path. |
| o | `W()` (get/join when the caller is not a yielding fiber): `net4MainWait++` for the length of the synchronous wait. |
| p | `net2Start`: no fetch while `net4MainWait > 0`; it uses the blocking request instead. |

Executor rule (`net4Async`): an executor is moved to a fiber only when it is `ThreadPoolExecutor`/`ForkJoinPool`, is not shut down, has no compiled `execute` override, and is not at `_maxWorkers`. Otherwise the old path runs unchanged: a shut-down pool still throws `RejectedExecutionException` through `pa`, and a full pool still queues.

Console line, once per task method: `[net] NET4 CompletableFuture.supplyAsync -> background fiber (task reaches URLConnection): <cls.method>`. The NET3 submit line is unchanged.

## 4. Offline proof (raw output)

`N\tools\t740.js` cuts the REAL code out of each translator and runs it together:
- `net2Http`, the helper, `pa`, `ja`, `An`, `_runBgRunnable`, `_resolveBgEntryFrame`;
- the whole CompletableFuture native installer (`(l=>{...registerNativeClass...})`);
- both lambda-proxy statements of `_invokeDynamic`.

Tasks are built the way Webcraft makes them:
- The proxy shape is checked against the translator text (check 1).
- The real proxy statements then add `__lambdaTarget` (Runnable) or `__net4Lt` (Supplier, fast make path).

Stand-ins:
- Only the bytecode interpreter `Sa` and class loading are stand-ins. A "method" is a JS body plus the invoke list the gate walks, and it mirrors the jar's call chain (OneConfig `ExternalSounds.ensureDownloaded$lambda$0 -> NetworkUtils.downloadFile -> setupConnection -> getInputStream`, Resourcify `getStringAsync$lambda$2 -> NetworkUtil.setupConnection`, ChatTweaks `lambda$request$0 -> loadUrl`).
- The page is a 5 ms heartbeat plus a background slice every 10 ms.
- The slow mock server (`N\tools\mock.js`, a copy of NET3's with `/slowN` and `/404x` added) runs in its own process. The sync-XHR stand-in really blocks the harness process.
- "Old" is B33S's translator (700, no 730).

Run: `KiroCrew.exe t740.js <b33X+740> <B33S b33X> <NET3 b33X+730> --mutants`, with output in `N\work\t740-b33L.txt` and `N\work\t740-b33P.txt`. The results are the same on both pages:

```
ok   translator still makes lambda proxies as {__cls,__interfaces,__samName,__samMethodMap,__jsCallable,__lambdaSite}
ok   old (b93-33s): OneConfig submit ran inline, 3 sync XHR, page blocked 3793 ms
ok   new: OneConfig ExternalSounds-style submit x3 on fibers, call 21 ms, max heartbeat gap 24 ms, 0 sync XHR
ok   same Future result: done null ok | done null ok | done null ok
ok   old: Resourcify supplyAsync(pool) ran inline, page blocked 1284 ms
ok   new: Resourcify getStringAsync on a fiber (pool), not done at return, max gap 18 ms, 0 sync XHR
ok   same value and callback order: value parsed(bytes:3000:0b30557a9fc4e90e) | order thenApply,thenAccept:parsed(bytes
ok   old: ChatTweaks runAsync ran inline, page blocked 1279 ms
ok   new: ChatTweaks ImagePreview runAsync on a fiber, max gap 19 ms, 0 sync XHR
ok   same result: value null image bytes:3000:0b30557a9fc4e90e error undefined
ok   exception as Java (CompletionException / ExecutionException / exceptionally), on a fiber: join throws java/util/concurrent/CompletionException cause java/io/FileNotFoundException:... | get throws java/util/concurrent/ExecutionException cause java/io/FileNotFoundException | exceptionally got value handled java/util/concurrent/CompletionException cause java/io/FileNotFoundException
ok   the task exception went into the future, not to the uncaught handler
ok   render-thread join() right after supplyAsync: join throws java/util/concurrent/CompletionException cause java/io/FileNotFoundException:.../404x (task on the fiber, stepped inside the wait)
ok   render-thread get(5 s), answer after 1.2 s: value bytes:3000:0b30557a9fc4e90e
ok   a render-thread waiter uses the blocking request (the PC render thread blocks in join/get too)
ok   non-network supplyAsync: same thread, order and result as today: value local:x | order after-call,thenAccept:local:x,after-thenAccept | done at return true
ok   supplyAsync(net task, a mod's own Executor): that executor runs it, as today: executor.execute calls 1 done true join throws java/util/concurrent/CompletionException cause java/io/FileNotFoundException:.../404y
ok   one Console line names each moved task
info 730 as shipped, same OneConfig proxy task: 0 fibers, 3 sync XHR, page blocked 3785 ms
18 pass, 0 fail
mutant "old 730 __jsCallable guard restored": CAUGHT (6 checks failed)
mutant "Supplier target not recorded (make path)": CAUGHT (4 checks failed)
mutant "async gate removed": CAUGHT (5 checks failed)
mutant "error not wrapped in CompletionException": CAUGHT (1 checks failed)
mutant "dependents not fired on settle": CAUGHT (2 checks failed)
mutant "fiber stepped inside supplyAsync (no defer)": CAUGHT (3 checks failed)
mutant "waiter flag ignored by the request start": CAUGHT (3 checks failed)
mutant "foreign executor bypassed": CAUGHT (1 checks failed)
mutant "sink lookup broken": CAUGHT (6 checks failed)
```

How to read the checks:
- "Same value / result" compares what Java code sees on the old inline sync-XHR path and on the new fiber fetch path: the `join()` value or the thrown exception with its cause, `get()`'s `ExecutionException`, the argument of `exceptionally`, and the callback order.
- The callback order on a moved task is `thenApply` then `thenAccept`, on both paths.
- One thing differs, and it is a valid Java ordering: on a moved task, the callbacks run after the caller has registered them (at the fiber end). Before, they ran inline during registration. On a PC both orders happen, depending on the race.

NET3's own `t730.js` was not rerun against 740: its task model has no `__jsCallable`, and t740 covers the same submit, timeout and settle paths with real proxies.

## 5. Check build

`N\tools\build.ps1` is B33S's chain with `;$N\recipes` after `$D\r721`. It does not include NET3. The tag is `B93-33S-NET4`. The logs are `N\logs\build-lithium.log` and `N\logs\build-plain.log`.

| | b93-33s-net4-lithium | b93-33s-net4 (plain) |
|---|---|---|
| file | `N\build\webcraft-v31-preview-b93-33s-net4-lithium.html` | `N\build\webcraft-v31-preview-b93-33s-net4.html` |
| bytes | 134,801,825 | 134,801,821 |
| sha256 | `3AF29FA0357A2DF562736ECCBA4B055C8C70A3AE65425820B9511D7A245165A7` | `177EAC63B5983E0191DF18C0FF1E381A5F61830D3006795B89B776E630271C4E` |
| ok / FAIL / skip | **356 / 0 / 1** (B33S 340/0/1 + 16) | **356 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| NET4 lines | `NET4-740-a..p  jvm:js_translator.js  exact x1 renamed {}` (all 16); no NET3-730 lines | same |
| syntax | `syntax check: ok 12 scripts`, exit 0, 55 s | same, exit 0, 66 s |

`node --check` (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`) exits 0 on `N\work\translator-b33L-740.js` and `N\work\translator-b33P-740.js`.

## 6. Residuals, risks, not checked

- **A render-thread wait on a task that started its fetch earlier.**
  - Case: `supplyAsync` in one frame, then `join()` on the render thread in a later frame, while the response is still on its way.
  - The fetch cannot settle inside the synchronous wait loop `z()`. The runtime's existing 20 s cap then ends the wait, with "a future is waited for that nothing can complete any more".
  - No caller in the inventory does this. Resourcify, ChatTweaks and OneConfig use callbacks or ignore the future.
  - The only page-side cure is to send the request again as a blocking request (a duplicate request to the server). That was not done.
  - The same limit applies to a render-thread `get()` on a NET3 submit Future.
- **`get(timeout)` on the render thread when the answer is slower than the timeout.** The blocking request returns late with the value. A PC would throw `TimeoutException` at the deadline. A page cannot put a timeout on a synchronous XHR (NET2/NET3).
- **Executors that are not Webcraft pools** (Minecraft `Util.ioPool`/`backgroundExecutor`, a mod's `Executor`) behave as today.
  - If such an executor hands the JS task wrapper to a Webcraft pool, that task runs on a fiber at native depth 1 and still uses the blocking request.
  - No network task in the inventory goes this way. PolyPlus's `ioPool` tasks do not reach http.
- **Cancel before start.** A NET4 task is queued until the next background slice. On a PC, `AsyncSupply` skips `get()` when the future was completed first. Webcraft runs the task and drops its result: `S()` ignores a second completion, so the future's result is the same.
- **The gate's reach.**
  - The reachability walk follows only resolvable compiled callees. It does not follow interface calls, lambdas created inside the task, or unloaded classes.
  - A proxy whose `canFast` is false (the body needs boxing or adaptation) keeps the inline path.
  - A wrong "no" keeps today's behaviour. A wrong "yes" only moves a task to a fiber, which is what a PC does.
- **`__net4Lt` on Callable proxies** also lets 730's `submit(Callable lambda)` path through the gate. It is covered by the same settle code, but the harness tests the Runnable `submit` and the Supplier/Runnable CompletableFuture paths only.
- **The `*Async` callback variants** (`thenApplyAsync` and the others) are not moved. None reaches the network in the inventory.
- **Not checked:**
  - No browser run (JJ is online), so there are no time-to-lobby or Console numbers.
  - The interpreter's `Sa` loop, the real `stepBackgroundThreads` scheduling and Kotlin coroutine interplay run only as stand-ins.
  - The interpreter's own indy path (case 186, which sets `__lambdaTarget` for every SAM) was not exercised separately.
  - CORS for the Resourcify and Modrinth hosts is 700's topic and is unchanged.
- **Browser check for a tester** (when tests may run, on b93-33s-net4):
  1. On the first start, expect `[net] NET3 ExecutorService.submit -> background fiber ... ExternalSounds.ensureDownloaded$lambda$0...`.
  2. Expect OneConfig's `[net] NET2 URLConnection ...` lines **without** ` [sync XHR]`.
  3. Expect no frame stall at about 40 s.
  4. Open Resourcify and expect `[net] NET4 CompletableFuture.supplyAsync -> background fiber ... getStringAsync$lambda$2` with no page freeze while the lists load.
  5. In chat, post an image link and expect ChatTweaks' `runAsync` line.

## 7. Reproduce

```
cd N\tools
python scan_cf.py > ..\work\scan_cf.txt
python mk740.py
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\work\translator-b33L-740.js
& 'C:\Program Files\KiroCrew\KiroCrew.exe' t740.js ..\work\translator-b33L-740.js ..\..\B33S-b93-33-stage\src\b33L\jvm_js_translator.js ..\..\NET3-sync-xhr\work\translator-b33L-730.js --mutants
& 'C:\Program Files\KiroCrew\KiroCrew.exe' scope.js ..\work\translator-b33L-740.js "net3Logged=new Set,net4MainWait=0" "function net2CanWait(){" "if(net4Async(l,t,e,a,"
powershell -File build.ps1 -kind lithium ; powershell -File build.ps1 -kind plain
```
Repeat the t740 line with `b33P` for the plain page. `N\work\translator-b33{L,P}-740.js` (about 17 MB each) are kept for reruns.
