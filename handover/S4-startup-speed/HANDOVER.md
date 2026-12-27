# S4 hand-over: start-up speed round 4 (written as I go)

History: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S3-startup-speed\HANDOVER.md` (base, 100/110, the background fix 033/130/131, and the S3 4x table). Not repeated here.

Paths: `S1W` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.
Builds use `S1W\s3-build.py TAG --recipes ...`: pinned3 base + S1 010-040 + S2 050-081 + the recipes listed.
- `OUT\S1-c5.html` = c2 (base + S1 + S2 + 100 + 110) + 033 + 130 + 131.
- `OUT\S1-c6.html` = c5 + 140 (below).

## 1. 4x table (140 jars + AWT stand-ins, THROTTLE=4, one lock hold per start, 2-minute gap)
Logs: `S1W\logs\t4<tag>.summary.txt` and `t4<tag>-0.console.log`. Every start below kept records 96/42/4, 456 left-out lines, 0 S3 violations and no crash.

| Start | Build | Kind | Menu (s) | Usable (s) | Menu to usable (s) | `Reloading ResourceManager` at (s) | Peak renderer |
|---|---|---|---|---|---|---|---|
| t4c2-4 | c2 | cold | 663.2 | 1104.2 | 441 | 290, 668, 676 | 4818 MB |
| t4c2-6 | c2 | cold | 673.2 | 1172.5 | 499 | 311, 678, 686 | 5009 MB |
| t4c2-1r | c2 | cold | 693.8 | 1152.8 | 459 | 278, 699, 764 | |
| t4c2-2 | c2 | warm | 670.0 | 1064.0 | 394 | 246, 672, 736 | 4727 MB |
| t4c2-3 | c2 | warm | 573.1 | 992.1 | 419 | 229, 575, 637 | |
| t4c2-5 | c2 | warm | 596.6 | 1158.7 | 562 | 233, 599, 660 | 4743 MB |
| t4c5-1 | c5 | cold | 704.3 | 1230.0 | 526 | 299, 710, 791 | 5115 MB |
| t4c5-2 | c5 | warm | 639.8 | 1110.4 | 471 | 223, 642, 653 | 4778 MB |
| t4c5-3 | c5 | warm | 599.1 | 1293.0 | 694 | 242, 602, 678 | 4812 MB |
| t4c6-1 | c6 | cold | 742.3 | 998.8 | 256 | 440, 746 | 4895 MB |
| t4c6-2 | c6 | warm | 471.3 | 716.8 | 246 | 184, 473 | 4679 MB |
| t4c6-3 | c6 | warm | 667.3 | 1053.3 | 386 | 209, 670 | 4940 MB |

| Build | Cold menu / usable | Warm menu / usable (median of 3 for c2, mean of 2 for c5/c6) | Menu to usable, median |
|---|---|---|---|
| c2 = base + S1 + S2 + 100 + 110 (S3) | 673 / 1153 (median of 3) | 597 / 1064 | 459 s |
| c5 = c2 + 033 + 130 + 131 | 704 / 1230 | 620 / 1202 | 526 s |
| c6 = c5 + 140 | 742 / 999 | 569 / 885 | 256 s |

**What each change saved.**
- **033 + 130 + 131 (background fix): no start-up change I can measure.** c5 is 30 to 140 s slower than c2, but that is inside the spread of single 4x starts on a shared PC (c2 warm alone ranges 992 to 1159 s). The fix is for correctness: the OneConfig save lands, see S3. It does not speed up start-up, because during start-up the main thread already steps background threads through the bridge's frame and tick steppers. Only at the 140-jar lobby did nothing step them.
- **140 (engine ZipFile entries for mod code): about 200 to 270 s per start at 4x.**
  - The third full resource reload is gone in all 3 c6 starts: 2 `Reloading ResourceManager` lines against 3 in all 9 c2/c5 starts.
  - Menu to usable falls from a median of 459 s (c2) and 526 s (c5) to 256 s.
  - Cold usable falls from 1230 s to 999 s and warm from about 1200 s to 885 s (c5 to c6).
  - Menu time does not change (it is before the reload), so the c6 menu numbers are noise.
- These are single starts on a busy machine. More starts would tighten the medians. More 4x timings stay queued until browser tests may resume (JJ's rule from 12:5x: no browser tests while he is online).

## 2. The second (and third) resource reload after the menu
**What happens.** These are lines from S3's t4c2-3 (warm 4x, `S1W\logs\t4c2-3-0.console.log`):
- 229 s: first `Reloading ResourceManager` (Fabric's resource loader, `ModPackResourcesUtil`, auto-enables every mod pack; selection `[vanilla, oneconfig_sounds]` plus the mod packs).
- 337 s: the selection gains `file/__mcweb_mod_iris-…_assets.zip`, `…sodium-extra…`, `…sodium…` and `…sodium-shadowy-path-blocks…`. These are the asset packs that Webcraft itself extracts for the 4 mods that stay out (Sodium, Sodium Extra, Iris, Shadowy Path Blocks).
- 573 s: title, then at 575 s a second full `Reloading ResourceManager` with those 4 zip packs. Webcraft's `WebMods.activateResourcePackInRepo` / `applyBatchResourcePackChanges` (beta.84 source `target_teavm_263\...\web\mods\WebMods.java` lines 7044-7107) selects them and calls `mc.reloadResourcePacks()`.
- 581.9 s: `The engine has no java.util.zip.ZipFile.getInputStream(ZipEntry) for mods (asked by IoSupplier.lambda$create$1)`. Earlier, `ZipFile.getEntry(String)` was also missing (asked by Polydium's `ZipPackIndex.<init>`). Then `Reload listener net.minecraft.client.renderer.ShaderManager failed: NullPointerException`.
- 635.8 s: `Resource reload failed, restoring [...]`. Minecraft drops the 4 packs and runs a **third** full reload at 637 s. It ends near "usable" (992 s).

So **the mod is not what drives it**. Fabric's ModPackResourcesUtil only logs the sorting on every reload. Webcraft's own mod-asset packs drive the second reload, and that reload then fails on a missing engine `ZipFile` method, which forces the third. With Polydium (C6 set), zip packs are read through mod code (`ZipPackIndex`, a Polydium perf mixin on `FilePackResources`). B3/C3's zip view on engine ZipFiles answered only `entries()`, `stream()` and `size()`.

**Fix 140** (`S1W\recipes4\140-S4-engine-zipfile-entry-stream.json`). It extends the B3/C3 view with `getEntry(String)` and `getInputStream(ZipEntry)`, from the same central directory:
- Stored entries are copied.
- Deflated entries are inflated with the runtime's own inflater (`rt._inflateGzip` over a gzip frame built from the entry's CRC and size).
- A missing entry gives `null` and a `null` name throws NPE, as in Java.
- The directory lookup also tries `name + "/"`, as in Java.

Offline test `S1W\tools\t140.js` (on `S1W\tools\t140.zip`, inflated with Node's strict gunzip, which checks the CRC): deflated and stored entries read back byte for byte, a missing entry gives null, a directory is found, and null throws NPE.
Expected effect: the second reload succeeds with Webcraft's 4 asset packs, so the third reload is gone.

**140 at 140 jars, unthrottled (run s4a: `OUT\S1-c6.html`, fresh profile, A5's lobby + OneConfig steps; log `S1W\..\webcraft-A2\logs\s4a.log`):**
- **2 reloads instead of 3.** The second `Reloading ResourceManager` (Webcraft's 4 asset packs) now completes. There is no `Reload listener ShaderManager failed` and no `Resource reload failed, restoring`, so the third reload is gone.
- `[S4-140] engine ZipFile.getInputStream for mod code: first entry assets/sodium/shaders/blocks/block_layer_opaque.fsh (3104 bytes)`: the zip packs are read through Polydium's path.
- **Same packs and textures after it.** The final selection is the one Webcraft asks for: the earlier list plus `file/__mcweb_mod_{iris,sodium-extra,sodium,sodium-shadowy-path-blocks}_assets.zip`. Before, Minecraft dropped those 4 packs after the failure.
- Atlases after the second reload match the full first-reload set: blocks 2048x1024x1, items 1024x512, gui 2048x1024, particles 512x256, paintings 512x256, chest and shulker 512x512, banner and shield 1024x512, map_decorations 128x64, decorated_pot 128x128, celestials 256x128.
- One harmless warning is left. `The engine has no ZipFile.getEntry ... (asked by ZipPackIndex.<init>)` is printed once: B3/C3's `entries()` view asks the engine first, and on a null it builds the `ZipEntry` from the central directory as before.
- The OneConfig save landed too (`customSettings: true` at the first read).
- Still open: the second reload itself, which Webcraft starts at title. See section 2b once the 4x numbers are in.

## 3. c2me-urgent, c2me-worker-0 and the DefaultDispatcher fibers that stayed RUNNABLE
**Code (javap of `com/ishland/flowsched/executor/WorkerThread` and `UrgentWorkerThread` from the C2ME jar).**
- `WorkerThread.run` loops on `ExecutorManager.waitObj.acquireUninterruptibly()`, then `pollTasks()`, with `Thread.onSpinWait()` between tries.
- `UrgentWorkerThread.run` blocks on `urgentWakeup.acquireUninterruptibly()`, then `drainPermits` and `waitObj.tryAcquire()`.
- Both are blocking waits in the mod, not polling loops.

**Cause in Webcraft.** In stock beta.70, `Semaphore.acquire*()` only decrements `_permits` and returns at once. A thread that should block keeps running, so C2ME's threads spin. S2's `080` (`S1W\recipes2\080-S2-semaphore-blocks.json`) makes acquire wait for a permit on a background fiber, and `081` makes `onSpinWait` yield. A2-all24, the base S3's save check ran on, does not carry 080/081. That is why c2me-urgent and c2me-worker-0 were RUNNABLE there.

**Check on c6 (it has S2's 080/081, run s4a, `S1W\probe-s4run.js` lists every RUNNABLE fiber with 7 top frames):**
- c2me-urgent and c2me-worker-0 are **WAITING** (`_bgUse` 0.9 and 0.7 ms). 30 to 33 kotlinx workers are PARKED.
- The 1 to 3 RUNNABLE fibers do real mod work:
  - Lobby: OneConfig Class Preloader (`StbFonts.prerasterize > STBTruetype.rasterSegments`), Thread-0 (`SuggestionDataParser.parseNbtSuggestions`), wwaypoints-gui-warmup.
  - After the close: one `DefaultDispatcher-worker` in OneConfig's search index (`SearchCorpus.rebuild > HudModCardDataKt.findOwner`, then Lucene `Lucene90CompressingStoredFieldsReader > LZ4.decompress`). Also `kotlinx DefaultExecutor` in `LobbyMusicButton` delay.
- These are real work and stay as they are.

So the Webcraft fix for item 3 is S2's 080 + 081. Nothing new was needed: the integrator must carry them with 033 + 130 + 131 (ready file).

## 2b. The reload that is left (c6: about 240 s at 4x between menu and usable)
**What it is.** From t4c6-2:
- 473 s: `Reloading ResourceManager` with the earlier packs plus Webcraft's 4 `file/__mcweb_mod_*_assets.zip` packs.
- 665 s: all 12 atlases are created again, after about 190 s of re-reading and decoding every texture of all ~140 packs.
- 691 s: `ModelManager took approximately 7204 tasks/44787 ms`.
- 714 s: the overlay ends.
- 720 s: lazy shader warmup is done.

It is a complete second resource load. Its result differs from the first only by those 4 packs.

**Who asks for it: Webcraft, not a mod.** The beta.84 source (`C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src\target_teavm_263\src\main\java\net\minecraft\client\web\mods\WebMods.java`) shows the path:
- During boot, the mod batch (`runJavaModsBatch` and then `syncExtractedResourcePacksInRepo`, around line 6352) selects the extracted asset packs of the mods the engine does not run with packs (`!engineLoadsPacksOf(mod)`).
- Here those are Sodium, Sodium Extra, Iris and Sodium Shadowy Path Blocks.
- That batch ends while Minecraft's first resource load is already running (selection seen at 337 s in t4c2-3, first reload started at 229 s).
- `canReloadNow` is false then, so Webcraft only saves the selection and sets `deferredResourcePackReloadNeeded`. `onClientTick` (around line 1192) then runs `mc.reloadResourcePacks()` as soon as the title is up and the overlay is gone.

Fabric's `ModPackResourcesUtil` only prints its sort on every reload. It does not start any.

**Why I did not change it in this round.**
- That code is in Webcraft's TeaVM wasm (`p-wasm` in the HTML). The recipe tool (`reapply.py`) can only patch the JS parts (`jvm:`, `js_all:`, `boot:`), so I cannot fix it in these builds.
- Making the reload itself cheaper from the JS side (for example reusing decoded textures from the first load) would mean caching inside the engine's texture loader, which is also wasm.
- Neither change can be proven without browser runs, which are paused.

**The fix, for whoever builds Webcraft from source** (one change in `WebMods.java`; mod behaviour unchanged, the same packs end up selected):
- At boot, before Minecraft builds its first `PackRepository` selection, select every `__mcweb_mod_*_assets.zip` that is already on disk and current. The test is the one `needsResourcePackRefresh` already uses: the file exists and `hasCurrentResourcePackRevision` passes.
- Do this for the enabled mods with `!engineLoadsPacksOf(mod)`, so the first load already includes them, and the later `syncExtractedResourcePacksInRepo` finds `changed == false` and schedules nothing.
- On a warm start (packs extracted on an earlier start) the second reload then never happens: about 240 s less at 4x on c6. On a first-ever start the packs do not exist yet, so the deferred reload stays as it is.
- Proof needed once browser tests resume:
  - one `Reloading ResourceManager` on a warm start;
  - the final selection list is equal to c6's (same packs, same order);
  - the same 12 atlas sizes (c6 after its second reload: blocks 2048x1024x1, items 1024x512, gui 2048x1024, particles 512x256, paintings 512x256, chest and shulker 512x512, banner and shield 1024x512, map_decorations 128x64, decorated_pot 128x128, celestials 256x128).
- Estimate: half a day for the change plus one warm and one cold 140-jar start to prove it.

## 3b. A Webcraft wait mapping that was still missing: timed `Semaphore.tryAcquire` (recipe 150)
I checked every timed wait the translator maps in c6:
- `BlockingQueue.poll(J,TimeUnit)` and `take()`, `Condition.await(J,TimeUnit)` and `ReentrantLock.tryLock(J,TimeUnit)` already wait on a background fiber.
- `Semaphore.tryAcquire(long, TimeUnit)` and `tryAcquire(int, long, TimeUnit)` did not. They answered at once, so a caller that loops on them spins instead of waiting.
- In this pack, only PolyPlus's `org/polyfrost/polyplus/client/network/http/MinecraftLoginGate` calls them (I scanned all 140 jars, nested jars included).

**Fix 150** (`S1W\recipes4\150-S4-semaphore-timed-tryacquire.json`):
- On a background fiber, a timed tryAcquire without a free permit waits on the same object S2's 080 `release()` notifies, until a permit comes or the timeout passes, as in Java.
- A retry keeps the first deadline. The fiber's wake time is capped at 5 s and then it re-checks.
- The render thread and calls inside native code still answer at once, because nothing can block there.
- Not done: an interrupt during the wait is not delivered as `InterruptedException`. This is marked in the code as a shortcut.

Unit test: `S1W\tools\t150.js` (run with KiroCrew.exe as Node). It checks:
- render-thread answers;
- the fiber waits 200 ms, keeps its deadline, and then returns false;
- `(2, 1 s)` returns true once permits are released;
- a zero timeout returns at once;
- negative permits throw IAE;
- inside native code it does not suspend.

Result: `ALL PASS`. It is built into `OUT\S1-c7.html` (c6 + 150; all 4 recipe parts applied exact x1, syntax ok). No browser run yet: browser tests are paused.

## 4. Plan: background code at full speed (the S2 ask; replaces S3's design-2 estimate)
**What limits background threads now (measured in S3/S4).**
- Background Java threads run in the bytecode interpreter (`ha` in js_translator), at about 15 to 40 times fewer bytecodes per ms than compiled code (S3 s3test: 4.7 s against 0.3 s for the same virtual calls).
- They get time only from the main thread's steppers: bridge frame and tick, 033's timer at 4 ms per 50 ms, and 131's idle time.
- On the 140-jar lobby, OneConfig's save took about 10 s, and OneConfig's search index (Lucene `LZ4.decompress`) ran for minutes on one DefaultDispatcher worker.

**Options, cheapest first.**
1. **More compiled leaves (extend S2 060 / S3 100).**
   - Methods that provably never suspend already run compiled inside a fiber.
   - Widen the proof: loops whose callees are all leaves, and the hot Lucene and LZ4 and NightConfig serializer methods seen in the probes.
   - Files: `js_translator.js` leaf analysis (100's CHA). Estimate 1 day.
   - Gain: large for decode and serialize loops; none for code that locks or waits.
2. **Generator fibers (S3's design 2).**
   - Every method a fiber can reach gets a second translation as a JS `function*`, with `yield` at suspension points.
   - Files and steps are in S3 HANDOVER "Design 2": codegen, scheduler, wait primitives, thread start, tests. Estimate 5 to 7 days.
   - Gain: background code at compiled speed with real suspension.
   - Risks: exception-table edge cases, and two translations per method, so +10 to 20% code heap.
3. **A bigger time share where it is safe.**
   - While a LoadingOverlay or a loading screen is up and the frame has idle time, raise 131's per-call cap from 10 ms to the full `timeRemaining()`.
   - One line in recipe 131; needs a 4x check so frame pacing does not get worse.
   - Gain: shorter waits on background work during start-up, which was 23% of start-up in S1.
4. **Not possible: Web Workers for Java threads.** Java threads share one heap of JS objects. A worker cannot see it without copying, so real threads would need a different object model (SharedArrayBuffer heap). Out of scope.

Recommended order: 1, then 3 (cheap, measurable at 4x once browser tests resume), then 2 as its own work item.

## Shipped in S4 and what is queued
- Ready file: `ready-zip-reload-and-semaphore.txt` (140 and 150, on top of S2 080/081 and S3 100/110/033/130/131).
- Queued for when browser tests may resume:
  - one 140-jar start on `OUT\S1-c7.html` (150 in a real run);
  - more 4x starts of c6/c7 to tighten the medians;
  - the source change of section 2b once someone builds Webcraft from source.
- Since 12:45 PM I ran no browser test (JJ's rule).
