# NET3: URLConnection calls that reach recipe 700's sync XHR; run them where Java would (item it_f2ed9ee3)

Written 2026-12-28, about 1:25 PM PST. `N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET3-sync-xhr`, `H` = `...\webcraft-goal\handover`.
Offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run. NET2's and B33S's files were not edited; the B33S build tools were run in place with a copied `build.ps1`. Nothing went to the Desktop. No request is skipped or stubbed, and no timeout is added that a PC would not have.

**Short version.**
- **Root cause.** Webcraft's `ExecutorService.submit()` (translator function `ja`) runs **every** task inline on the caller's thread and returns an already-completed Future. Only `execute()` (`pa`) moves a task to a background fiber. A mod that submits a download to its own pool from the render thread therefore runs the download on the render thread. Recipe 700 sees no fiber and uses a synchronous XHR, which freezes the whole page.
- **The start-up case** is OneConfig. `Multithreading.submit` is `Executors.newCachedThreadPool().submit(Runnable)`. On a PC it runs on a pool thread. Through it go `ExternalSounds` (7 sound files on the first start), `JsonUtils.parseFromUrlAsync` (third-party mod categories) and the other `getString` calls (CrashData, VanillaHUD). These are the 8 URLs that T29 logged at 40.1-43.8 s.
- **Recipe 730** (`N\recipes\730-NET3-submit-fiber-timeouts.json`):
  - When a submitted task's entry method can reach a `URL`/`URLConnection` network call (bytecode walk, bounded), the task runs on a background fiber, the same way `execute()` already does. Its Future settles when the fiber ends, with the value or the exception, as a PC `FutureTask` does.
  - Tasks that cannot reach the network keep the old inline path unchanged.
  - Recipe 730 also makes 700's fiber-path timeouts follow Java's rules (section 3).
- **Offline proof** (`N\tools\t730.js`, real code cut from the patched translators, slow mock server in its own process):
  - 15 pass / 0 fail on both pages.
  - The old path's freeze is reproduced: a 1277 ms thread block, against a 21 ms maximum heartbeat gap on the new path.
  - All 5 mutants were caught on both pages.
- **Check build:** both b93-33s pages plus 730 read **349 ok / 0 FAIL / 1 skip** (B33S: 340/0/1, plus the 9 NET3 entries, each `exact x1 renamed {}`), and `syntax check: ok 12 scripts`.
- **Not covered (residual sync-XHR paths, section 6):**
  - `CompletableFuture.supplyAsync/runAsync` also run inline (`Q(n)`). This affects Resourcify, ChatTweaks image preview and OneConfig `postAsync`. None of these runs at start-up or in the lobby. Recommended as their own item.
  - Calls made at native depth 1 (lambda proxy, reflection).
  - Render-thread callers, which also block on a PC.

## 1. Inventory

Method: `N\tools\scan.py` parses every class file in the 140 jars, nested jars included, and lists each invoke of `URL.openConnection/openStream` and `(Http|Https)URLConnection.*` (`N\work\scan.txt`, 613 rows). `N\tools\callers.py` builds a reverse call graph 3 levels deep and lists the threading members each caller uses (`N\work\callers.txt`). The Webcraft side was read from the B33S translator (`B33S\src\b33L\jvm_js_translator.js`):
- `Executors.newCachedThreadPool` gives an object whose `submit` is `ja` (inline) and whose `execute` is `pa` (fiber when `_resolveBgEntryFrame` finds a compiled entry, otherwise inline);
- `CompletableFuture.supplyAsync/runAsync` → `C()` → `Q(n)` inline, or `execute(H(n))` with a JS wrapper, which is also inline;
- `Thread.start` → `_startBgThread` fiber;
- the interpreter sets `_bgNativeDepth=1` for non-`__waits` natives and lambda-proxy calls.

"Webcraft before" means b93-33s, which already has 700. "After" means b93-33s with 730 added.

| mod (jar) | class.method (network sink) | reached from | PC thread | Webcraft before (700) | after 730 | when |
|---|---|---|---|---|---|---|
| OneConfig 1.9.5 (utils jar) | `NetworkUtils.setupConnection` ← `getString`/`downloadFile` ← `ExternalSounds.download` ← `ensureDownloaded$lambda$0` | `Multithreading.submit(Runnable)` = cachedThreadPool `submit` | OneConfig pool thread | `ja` inline on the caller (render thread at init) → **sync XHR, page freeze** | **fiber, fetch** | start-up (7 sounds on the first start) |
| OneConfig | `NetworkUtils.getString` ← `JsonUtils.parseFromUrl` ← `parseFromUrlAsync` (javap: `Multithreading.submit`) ← `ThirdPartyModCategories.init` | same | pool thread | **sync XHR** | **fiber** | start-up |
| OneConfig | `getString` for CrashData `crashes.json`, VanillaHUD `tablist_uuids.json` (T29 lines 1272, 1364) | same OneConfig network helpers; the exact caller was not traced | pool thread (expected) | sync XHR if through `submit` | fiber if through `submit` | start-up / lobby |
| OneConfig | `ModrinthChangelogs$load$3.invokeSuspend` → `projectTitle` → `setupConnection` | Kotlin coroutine (Dispatchers.IO) | coroutine worker thread | worker threads are `Thread.start` fibers → async (700) | unchanged | changelog screen |
| OneConfig | `NetworkUtils.post` ← `postAsync` | `CompletableFuture.supplyAsync` | common pool | `Q(n)` inline → sync XHR | **not covered** | no in-mod caller found |
| OneConfig | `OneImage.uploadToImgur` | caller's thread | caller | sync if render thread (PC blocks too) | unchanged | user action |
| OneConfig | `CommunityTranslations.refresh` → `NetworkUtils` | not traced | ? | ? | gated like the rest if through `submit` | ? |
| Resourcify 1.8.7 | `NetworkUtil.setupConnection`, `getEncodedInputStream` ← `getStringAsync`/`getBytesAsync`/`DownloadManager`/services | `CompletableFuture.supplyAsync/runAsync` | ForkJoin common pool / Resourcify executor | inline → **sync XHR** | **not covered** | Resourcify screen only |
| ChatTweaks 1.2.5 | `ImagePreview.loadUrl` ← `request` | `CompletableFuture.runAsync` | common pool | inline → **sync XHR** | **not covered** | in game, chat image preview |
| UniLib 1.2.1 | `UrlUtils.getURLStream` ← `ImageUtils.lambda$static$0` (`BlockingQueue.take` loop) | own `Thread` | that thread | fiber → async | unchanged | when an image URL is queued |
| Collective 8.67 | `HttpFunctions.getResponseBody` ← `TranslationResolver.load`/`TranslationLoader`/`ServerTranslationPack` | `new Thread(...).start()` | own thread | fiber → async | unchanged | start-up / language change |
| Collective | `RegisterMod.checkForUpdate` ← `register` | `ExecutorService.execute` | pool thread | `pa` → fiber when the lambda has a compiled entry, otherwise inline (sync) | unchanged (`execute` not touched) | start-up |
| EvergreenHUD 3.10.2 | `LyricsKt.open`, `MediaService.fetch` ← `acquire$lambda$0`/`send$lambda$0` | lambdas, executor not traced | background | depends on the executor | fiber if through `submit` | media HUD |
| PolyCompose 3.0.10 | `McPlayerFaces.httpGet` ← `pumpFetches$lambda$1`; `UrlConnectionFetcher.fetch` ← `ImageLoader.resolve` (CompletableFuture) | scheduled executor / CompletableFuture | background | `submit` path now fiber; `supplyAsync` path not covered | partly | lobby avatars, images |
| Sentry (shaded in PolyPlus and in TRansition inside EntityCulling, SkinLayers3D, WaveyCapes) | `HttpConnection.open/readAndLog` ← `AsyncHttpTransport$EnvelopeSender.run` | Sentry's executor (`submit`) | Sentry worker | sync if via `ja` | fiber | only when Sentry is enabled with a DSN and reports an error |
| spark 1.10.187 | `BytebinClient.postContent` | spark's async executor | background | depends on the executor | fiber if through `submit` | `/spark` upload only |
| adventure (in OneConfig, spark, Noxesium) | `ResourcePackInfoImpl.lambda$computeHash$0` | `Executor.execute` | executor | `pa` | unchanged | server resource packs |
| SmartSearch 1.2.2 / DJL / langchain4j | `ArcticEmbedXsKt.bundledSize` (jar resource), DJL `DownloadUtils`, `Ec2Utils`, `RpcClient` | n/a | n/a | `bundledSize` reads a bundled resource (not http); the DJL/EC2/RPC code is not called by SmartSearch's client path. T29's `Checksum request ... returned 503` comes from another client (no URLConnection sink matched it) | unchanged | – |
| Iris | `UpdateChecker` (openStream) | own thread | – | Iris is not loaded in Webcraft | – | – |
| resource-only (jar:/file: URLs, never reach 700's http path) | night-config `ConfigParser.parse(URL)`/`FileNotFoundAction` (Ixeris, AsyncLogger, LambDynamicLights, LambdaBetterGrass, C2ME, zconfig, kaleido in Cull Fewer Leaves and Sciophobia, OneConfig core), kotlinx `FastServiceLoader`, kotlin-reflect builtins, kotlin `readBytes(URL)`, MixinExtras `MixinAPVersion`, JNA `Native`, ini4j, commons-text, TwelveMonkeys SPI, PolyCompose `ComposeClasspathCheck`, OneConfig `CompatLoader.resolveOwner`, Sentry `ManifestVersionReader`/`ResourcesDebugMetaLoader`, ktor `URIFileContent`, Noxesium `EncryptionUtil` | – | – | stock jar/file path (700 leaves it byte for byte) | unchanged | – |
| Webcraft's own code | 700 `ra()`/`URL.openStream` for http(s); NET1 `BrowserFetch`, PP2 363, PX1 use fetch/WebSocket and not URLConnection | – | – | – | – | – |

Raw output: `N\work\scan.txt` (one row per jar/class/method/member), `N\work\callers.txt` (467 lines). The T29 evidence that the OneConfig calls are the start-up ones is `H\T29-b93-29-test\logs\t29L.console.log` lines 1183-1199 (40.1 s, 6 URLs within 0.1 s, so all inline), 1272 and 1364.

## 2. Recipe 730

| | |
|---|---|
| file | `N\recipes\730-NET3-submit-fiber-timeouts.json` (9,160 bytes) |
| sha256 | `0F6E79526C1A0846442BACB037C1AC1BBF2437DCD9889594A81F0BB92A62B4EC` |
| source | `N\src\730-net3-submit-fiber.js` (helper); generator and anchor check `N\tools\mk730.py` (`N\work\mk730.txt`: all 9 anchors x1 on b33L and b33P) |
| target | `jvm:js_translator.js`, 9 entries |
| order | after `B33S\r721` (it anchors on 700's text, so it must come after r700) |

The entries:
- **a.** Adds the `net3*` helpers before `ja()`, in the same scope as `yn`/`Wt`/`__s3V`/`An`/`Mn` (brace-balance check: net 0 between each of them and the helper).
  - `net3Reach` walks the entry method's bytecode through resolvable compiled callees: depth ≤ 8, ≤ 600 methods, results cached per method and class-set version. Cycles and the cap count as "no" and are not cached.
  - The walk looks for an invoke of `URL.openStream` or `(Http|Https)URLConnection.getInputStream/getResponseCode/getResponseMessage/getContentLength(Long)/getContentType/getHeaderField`, which are exactly the members 700 makes wait.
- **b.** In `ja` (only for `e === Future`, the `submit` overloads), a task that reaches the network goes to `net3Submit`:
  - It creates a `CompletableFuture`, then calls `_runBgRunnable(task, entryFrame, executor)`, as `pa` does for `execute()`.
  - It logs once per entry method: `[net] NET3 ExecutorService.submit -> background fiber (task reaches URLConnection): <cls.method>`.
  - FutureTask/ForkJoinTask, JS wrappers, tasks with no compiled entry, and Callables whose body returns a primitive keep the old inline path.
- **c.** The pool-worker fiber takes the pending Future (taken once, so a nested `execute` does not inherit it).
- **d.** `An()` (fiber end) settles the Future.
- **e.** The entry frame's return value is kept for a Callable.
- **f.** An exception that ends a NET3 fiber goes into the Future instead of the uncaught handler, as with a PC FutureTask.
- **g-i.** These entries change 700's fiber-path timeouts (section 3).

Request and response behaviour is still 700's (`net2Http` itself is unchanged apart from g-i): same request, guard, header rules and JDK exceptions.

## 3. Timeouts (Java semantics, fiber path)

The 700 behaviour this replaces: one deadline of connect+read from the start, also when one of the two is 0, covering the whole body.
- **Changed:** with read 1000 ms, a download whose chunks keep arriving every 400 ms failed at about 2 s. A PC does not fail there, because SO_TIMEOUT applies per read.
- **Changed:** connect 500 / read 0 put a 500 ms cap on a request that a PC lets wait forever.

What 730 does instead:
- **Headers.** Until the headers arrive, the deadline is connect+read, and only when the mod set **both** to a value above 0. A browser cannot tell the connect phase from the wait for the first byte.
- **Body.** The body is read through `resp.body.getReader()`, and the read timeout restarts at every chunk. A read timeout of 0 means no deadline.
- **Error.** A timeout throws `java/net/SocketTimeoutException: Read timed out` and aborts the fetch, as before. The check runs when the fiber wakes, at most every 250 ms (700's yield).
- shortcut: when only one of connect or read is set, no header deadline is applied, because a page cannot see the connect phase on its own. Upgrade if a mod relies on connect-only timeouts.
- **Sync XHR path:** a page cannot set a timeout on a synchronous XHR (the spec throws `InvalidAccessError` in a window). Timeouts therefore cannot be honoured there. After 730, the sync path is left only for the residual cases in section 6.

## 4. Offline proof (raw output)

`N\tools\t730.js` cuts the real `net2Http` helper, the `net3` helpers, `ja()`, the `_net3Fut` take expression and the `An` settle statement out of each translator. It runs them with stand-ins for the runtime around them. The slow mock server (`N\tools\mock.js`) runs in its own process. The sync XHR stand-in really blocks the harness process (it does a child-process HTTP request), as a page's synchronous XHR blocks the page. The heartbeat is a 5 ms `setInterval`.

`N\work\t730-b33L-nomut.txt` (b33L + 730 against B33S b33L):
```
ok   old: submit ran inline, sync XHR blocked the thread 1277 ms (max heartbeat gap 1277 ms)
ok   new: submit returned in 17 ms, max heartbeat gap 21 ms, 0 sync XHR
ok   new: Future settles when the fiber ends (Runnable result null)
ok   new: task body ran on the background fiber
ok   same answer on both paths for /slow: status 200 bytes 3000
ok   same answer on both paths for /404: status 404 FileNotFoundException
ok   same answer on both paths for /500: status 500 IOException
ok   connect 500 + read 1000, headers after 2.5 s -> java/net/SocketTimeoutException: Read timed out at 1559 ms
ok   read 1000, body chunk every 400 ms for 2.4 s -> ok 3000 at 2491 ms (PC: no timeout)
ok   (700 alone on the same trickle: java/net/SocketTimeoutException: Read timed out at 2059 ms, a timeout a PC would not have)
ok   connect 500, read 0 (infinite), headers after 2.5 s -> ok 4 (no timeout added)
ok   read 300 < 400 ms chunk gap -> java/net/SocketTimeoutException: Read timed out at 751 ms
ok   non-network task: still inline, completed Future returned at once
ok   task exception settles the Future exceptionally
ok   one Console line names the moved task
15 pass, 0 fail
```
"Same answer" compares the old sync-XHR path with the new fetch path on status, status text, the body bytes (hex), the error class and message, the error-stream bytes, and the response headers after 700's rules. Date, connection and keep-alive are left out because they differ per request.

Mutants (`--mutants`; full runs in `N\work\t730-b33L.txt` and `N\work\t730-b33P.txt`). The result is the same on both pages:
```
15 pass, 0 fail
mutant "sink lookup broken": CAUGHT (3 checks failed)
mutant "submit gate removed": CAUGHT (3 checks failed)
mutant "no settle on fiber end": CAUGHT (2 checks failed)
mutant "read deadline not reset per chunk": CAUGHT (1 checks failed)
mutant "header deadline ignores a 0 timeout": CAUGHT (1 checks failed)
```

## 5. Check build

`N\tools\build.ps1` is a copy of `B33S\tools\build.ps1`. It adds `;$N\recipes` after `$D\r721`, sets tag `B93-33S-NET3`, and writes its output to `N\build` and its logs to `N\logs`. B33S's python chain (`build22-b33s.py` → `build93_11s-b33s.py` → S35 `reapply.py`) runs unchanged.

| | b93-33s-net3-lithium | b93-33s-net3 (plain) |
|---|---|---|
| file | `N\build\webcraft-v31-preview-b93-33s-net3-lithium.html` | `N\build\webcraft-v31-preview-b93-33s-net3.html` |
| bytes | 134,800,313 | 134,800,317 |
| sha256 | `C8B23AB9294671EAF29B634565157AEA427829F4DD18E19FFA32CF8565CF2A80` | `E755450A7EA7DCB182EA2A3B281D77D84EAA214EAC7922A4C81B623513521C4D` |
| ok / FAIL / skip | **349 / 0 / 1** (B33S 340 / 0 / 1 + 9) | **349 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| NET3 lines | `NET3-730-a..i  jvm:js_translator.js  exact x1 renamed {}` (all 9) | same |
| syntax | `syntax check: ok 12 scripts`, exit 0, 68 s | same, exit 0, 66 s |

`node --check` (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`) exits 0 on `N\work\translator-b33L-730.js` and `translator-b33P-730.js`.

## 6. Residual sync-XHR paths, risks, not checked

- **`CompletableFuture.supplyAsync/runAsync`** (translator `C()` → `Q(n)` or `execute(H(n))` with a JS-closure wrapper) still run inline on the caller. They reach sync XHR in Resourcify (its whole browser), ChatTweaks image preview, OneConfig `postAsync` and PolyCompose `ImageLoader`. None of these is on the start-up or lobby path in T29. The fix is the same pattern, but it must keep the Supplier object instead of a JS closure in `w()`/`X()`. **Recommended as its own item (NET4)**, because it is a second dispatch point with its own proof.
- **`execute()` inline fallback** (`pa` when no compiled entry frame) and **depth-1 calls** (lambda-proxy invoke at `_bgNativeDepth=1`, reflection, MethodHandle) still use sync XHR. 700's `__waits` marks already keep compiled-direct runs off these sinks.
- **Render-thread callers** keep sync XHR. A PC blocks its render thread there too, so this matches the PC.
- **Risk: timing.** OneConfig's start-up downloads now run on fibers. `_runBgRunnable` steps the fiber at once (up to 12-25k steps, 1.5-2.5 ms), then the request waits in the background, so the render thread no longer waits on the network.
  - A caller that does `future.get()` from the render thread now meets an unfinished CompletableFuture and gets the runtime's existing bounded stepping wait. OneConfig `Multithreading.submit` callers ignore the Future.
  - This is the same Future shape `ja` already returns when a pool is at its max worker count.
- **Risk: the reachability walk.**
  - The walk follows static/special calls and virtual calls that resolve on the declared owner. It does not follow calls through interfaces, lambdas created inside the task, or unloaded classes.
  - A task that reaches the network only through those keeps the old inline path, so nothing is worse than b93-33s.
  - A wrong "yes" only moves a task to a fiber, which is what a PC does anyway.
- **Not checked:**
  - Any browser run (JJ online), so there are no time-to-lobby or Console numbers.
  - Whether CORS lets the OneConfig requests through: 700's topic, unchanged.
  - Other hand-overs' harness reruns on these pages.
  - The exact callers of CrashData/VanillaHUD/CommunityTranslations, which were not traced.
  - The harness uses stand-ins for the fiber scheduler (`Sa`/`_runBgRunnable` body). The patched `_runBgRunnable` literal and `An` tail run as cut text, but the interpreter loop does not.
- **Browser check for a tester** (when tests may run):
  1. On b93-33s-net3, expect `[net] NET3 ExecutorService.submit -> background fiber ... ExternalSounds.ensureDownloaded$lambda$0...` and similar lines.
  2. Expect the `[net] NET2 URLConnection ...` lines for OneConfig **without** ` [sync XHR]`.
  3. Expect no frame stall at about 40 s, compared with b93-33s.

## 7. Reproduce

```
cd N\tools
python scan.py > ..\work\scan.txt
python callers.py OneConfig-26.2 Resourcify UniLib chattweaks collective evergreenhud polycompose smartsearch spark-1 polyplus entityculling > ..\work\callers.txt
python mk730.py
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\work\translator-b33L-730.js
& 'C:\Program Files\KiroCrew\KiroCrew.exe' t730.js ..\work\translator-b33L-730.js ..\..\B33S-b93-33-stage\src\b33L\jvm_js_translator.js --mutants
powershell -File build.ps1 -kind lithium ; powershell -File build.ps1 -kind plain
```
`N\work\translator-b33{L,P}-730.js` (about 17 MB each) are kept for reruns.
