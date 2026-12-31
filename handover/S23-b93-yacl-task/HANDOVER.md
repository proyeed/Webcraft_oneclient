# S23: who fills the YACL createFromImageReader task's background slices, and is there an exact cut? (item it_819d5354)

Worker: kirocrew-worker, 2026-12-28 5:47 to about 6:20 AM PST. `S23` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S23-b93-yacl-task`, `H` = `...\webcraft-goal\handover`.
Everything was written in `S23`. Nothing was written to the Desktop or to another task's folder. No recipe 560 was made, because no exact cut exists inside the rules (section 3). Only two measurement-only diags were built.

## 1. Short answer

- **One thread fills the YACL task's slices, and it does real work.** In s23D1 the task ran 12.0 s, with 2,754 loop checks and 7.8 s of background time. **7,008 ms of that went to `DefaultDispatcher-worker-6`** (`kotlinx/coroutines/scheduling/CoroutineScheduler$Worker`). It used 2,481 slices and ran **96,692,159 interpreted bytecode ops**, and **every slice ended `RUNNABLE`**, meaning the 4 ms deadline cut it off. It was never yielding or parking. At the end of each slice its top frames were Lucene's own indexing code: `StandardTokenizerImpl.getNextToken < StandardTokenizer.incrementToken < WordDelimiterGraphFilter.incrementToken`, `StringHelper.murmurhash3_x86_32 < BytesRefHash.doHash < BytesRefHash.add`, `UnicodeUtil.UTF16toUTF8 < BytesRef.<init>`, and `FlattenGraphFilter.releaseBufferedToken`. The Lucene classes come from **SmartSearch** (`smartsearch-1.2.2.jar`, nested `lucene-core-10.5.0.jar` and `lucene-analysis-common-10.5.0.jar`), which is building its search index. No thread was spinning or polling. s23D2 gave the same picture. `DefaultDispatcher-worker-9` (the same class and the same Lucene frames) took 6,200 ms of 7.1 s, in 2,244 slices with 88,236,697 ops, and every slice ended `RUNNABLE`. `c2me-worker-0` took 783 ms in 5 slices with 4,101 ops.
- **The other threads used under 0.85 s in total.** `c2me-worker-0` (`com/ishland/flowsched/executor/WorkerThread`) took 766 ms in only 5 slices with 4,101 ops. Those are single synchronous calls from `SimpleTask.run < ExecutorManager.executeTask0` into compiled c2me task code, which is real work. `wwaypoints-gui-warmup` (`GuiWarmup.loadGroup`) took 39 ms. All the rest (kotlinx and PolyPlus coroutine workers, `kotlinx.coroutines.DefaultExecutor`, `CullThread`, `ToggleableConfigWatchService`) were 2 ms or less, and they ended their slices `PARKED` or `SLEEPING`. So they already wait properly.
- **The SmartSearch index job is not near its end during this task.** Diag 562 logged each thread's background time every 5 s (s23D2). The job (on worker-9 or worker-12 in that run, with the same Lucene work) used **6,248 ms between 84 and 96 s**. After the lobby it kept running for the whole 240 s run: 1.2-1.3 s per 5 s at the frame-share cap, with bursts of 3.2-5.0 s per 5 s at 139-154 s and 2.7 s at 233-238 s. The job is at least 60 s of background CPU and was still going when the run ended.
- **Main thread:** the task's own work is about **4.1-4.2 s** (task length minus background time: 12.0 - 7.8 and 11.2 - 7.1). The loop checks come from per-pixel Java loops. One is YACL's copy loop in `createFromImageReader` (bytecode 259-357): `BufferedImage.getRGB(x,y)` -> `Math.floor` -> `NativeImage.setPixel` for every pixel of every frame. The other is twelvemonkeys `ColorIndexingTransform.applyInverse` (`getSample` -> `System.arraycopy` -> `setDataElements` per pixel). By looping method in s23D1: `createFromImageReader` 8.4 s, `applyInverse` 3.2 s, `VP8Frame.readModes` 0.2 s, `VP8Frame.decode` 0.1 s, `VP8LDecoder.decodeBwRef` 0.1 s (these figures include the background slices that run in each loop's checks).
- **No exact cut.** The task length is about main work + loop checks x about 2.8 ms (7.8 s / 2,754 = 2.83 ms, 7.1 s / 2,524 = 2.81 ms). The check count comes from how many times those pixel loops run, not from how fast each pass is, and the 4096-pass check may not be changed. The slices are filled by real SmartSearch work that lasts far longer than the task. Section 3 explains why each allowed cut cannot shorten it.

## 2. Diags (measurement only, do NOT fold in)

| diag | file | sha256 | what it does |
|---|---|---|---|
| 561 | `S23\diag\561-S23-diag.json` (generator `S23\tools\mk561.py`) | `65126F766E881862EBF2AB4E553921C4295D27350E92DADB29DFBDCEC5D306DF` | In `__qp1Step`, for every `Sa` call made while `_bgSteppingInSpin` (main-loop check -> `stepTrip` -> `stepBackgroundThreads(4)`), it adds up the following per thread (name plus the class of the bottom frame, i.e. run()): ms, slices, ops returned by `Sa`, the state after the slice, and the top 3 frames at the end of the slice. It prints `[S23] task from ...` lines before each `[S15] long browser task` line (tasks of 5 s or more). |
| 562 | `S23\diag562\562-S23-diag.json` (generator `S23\tools\mk562.py`) | `891E6A6F44A41072ACA569014F0EF8A6C4FE6B2F42BE9FD606D0A0158F496CFB` | 561 plus `[S23w]` lines: every 5 s it logs the top 5 threads by background ms and ops over all `__qp1Step` calls. |

Anchors (each matched exactly once after 550): `function __s15st(){`, `f=Math.min(u,o-s),s+=Sa(this,h,f,l),d++,` and `S.n++;console.info("[S15]"+W+" long browser task: at least "`. The diags only count: `Sa` gets the same arguments, and its return value is still added to `s`. Page: `S23\build\s23-diag562-lithium.html`, sha256 `551D9EAA2388DFF719DACBC28B9EAFABA30AAAE0518E2D16123852E617084EFC`. It was built with S22's line plus `S23\diag562` (build log `S23\build\s23-diag562-lithium.log`: all ok x1, `syntax check: ok 11 scripts`). The 561 page was deleted after its run, and its log is kept.

Base page: `H\S22-b93-interp-calls\build\webcraft-v31-preview-b93-27-s22-lithium.html` (b93-27 + 530 + 540 + 550, sha256 `11C0ECFC...2DC2E1` per S22).

### Runs (nocdp.py, DevTools closed, 141 jars, run.ps1 gate plus locked.py slot lock with the 10 s recount)

| run | page | Chrome start | other test browsers (lock-events.log) | lobby (s after Chrome start) | lobby-build task | YACL task | checks | bg | reload / failed / Compose failed / WebGPU failed |
|---|---|---|---|---|---|---|---|---|---|
| s23D1 | 561 | 05:53:03 | none (only my lock 05:52:48-05:55:47) | 105.2 | 24.0 s from 60.8 s | 12.0 s from 87.5 s | 2,754 | 7.8 s | 1/0/0/0 |
| s23D2 | 562 | 06:02:17 | none (only my lock 06:02:02-06:06:21) | 101.3 | 22.7 s from 59.5 s | 11.2 s from 84.8 s | 2,524 | 7.1 s | 1/0/0/0 |

Full `[S23]` lines are in `S23\logs\s23D1.chrome_debug.log` and `S23\logs\s23D2.chrome_debug.log`. Main-thread profile split of S22's s22P1 over the YACL window (118.9-136.8 s of the profile, tool `S23\tools\mainself.py`, output `S23\logs\s22P1.mainself.txt`): 17,899 ms window, 10,646 ms background stepping, 7,253 ms main thread (profiled). The main-thread time is spread out: GC 1,217 ms, then about 30 compiled decoder functions (`jvm__45776` 503 ms, `jvm__45753` 372, `jvm__45777` 248, `jvm__45733` 203 and so on), `_newPrimitiveArray` 252, AWT `getRGB` / `setDataElements` about 110 each. No single function is over 0.51 s.

## 3. Why no exact cut (code: `stepTrip` and `__qp1Step` in the base translator, quoted in S22 section 2)

1. **A real wait for a spinning or polling thread:** there is none. The only thread that fills the slices is CPU-bound Lucene tokenizing and hashing. It ends every slice runnable, at 96.7 M ops in 7.0 s, which is about 72 ns per op. A park would only delay its work, and the rules forbid that. The threads that do wait already park or sleep.
2. **A faster background interpreter or compiled background code (S22's 550 line):** the slices stay full while the SmartSearch job runs, and it needs at least 60 s of background CPU, running well past the lobby. Even 2-3x faster background code would not finish it before or inside the YACL task. The task would still be main work plus checks x the slice, and SmartSearch would just do more of its work in the same slices. That matches S22's 550 result (CPU down, lobby unchanged).
3. **A faster decode:** it cuts only the main thread's own 4.1-4.2 s. The 2,500-2,750 checks, and so the 7-8 s of slices, follow from the number of passes through the pixel loops (YACL `createFromImageReader` copy loop and `applyInverse`), each checked every 4096 passes. The main-thread cost has no hot spot: the biggest function is 0.5 s of 7.25 s profiled, and GC is 1.2 s. A per-loop fast path would save at best a part of the 4 s, under the 11.2-13.6 s spread between runs. The only way such a path could cut the slices is to replace a Java loop with a JS loop that has no checks, and that changes how often background threads are stepped, which the rules forbid.

## 4. Next targets (with numbers)

- **SmartSearch's index build is the background load during the whole cold start and after it.** It uses at least 60 s of interpreted background CPU (s23D2 `[S23w]`), runs at the frame-share cap from about 84 s through 238 s, and is the work in 7.0 of the YACL task's 7.8 s of slices. S1's earlier note ranked "SmartSearch index persistence (about 100 s)" as a lever. The way to shorten the YACL task while keeping answers the same is to make that job need less CPU, so it ends sooner and frees the slices. Two options: (a) run its hot Lucene methods as compiled code on the background thread (`StandardTokenizerImpl.getNextToken`, `BytesRefHash.add/doHash`, `murmurhash3_x86_32`, `UnicodeUtil.UTF16toUTF8`, `WordDelimiterGraphFilter` / `FlattenGraphFilter.incrementToken`), or (b) look at why the index is rebuilt more than once (FPS1 saw a third rebuild still running at the lobby), and whether the mod's own persisted index is being read back on later starts.
- **c2me-worker-0 long slices:** 5 slices took 766 ms (about 150 ms each) inside synchronous compiled c2me task calls. That is real work, but it adds 0.77-0.98 s to the YACL task. Find which task (`SimpleTask.run` target) runs before the lobby.
- **Main-thread decode:** about 4 s, spread over the twelvemonkeys VP8L decoder and 1.2 s of GC (`_newPrimitiveArray`, `createMultiArray`). It is worth a look only after the background load is gone.

## 5. How to reproduce

```
python tools\dump.py <base page> base ; python tools\mk561.py ; python tools\mk562.py      (need S23\src\base and S23\scratch, deleted at the end)
powershell -File tools\build.ps1 -name s23-diag562 -kind lithium -dirs "H\S20-b93-lookup-paths\recipes;H\S21-b93-startup-profile\recipes;H\S22-b93-interp-calls\recipes;S23\diag562"
powershell -File tools\run.ps1 -tag <tag> -html build\s23-diag562-lithium.html -secs 240
python tools\mainself.py <profile> <t0> <t1>
```

InitTest was not run. Only Chrome processes my runs started were ended (by `nocdp.py` on their own pid with taskkill /T). No other task's browser was touched, and both runs ran with no other test browser. Test profiles were deleted (`profile deleted True`). The scratch extracts (`S23\src`, `S23\scratch` with the YACL and webp jar extracts) were deleted.
Not checked: the plain page, and a profiled run of the diag page. No recipe was made, so there are no before/after runs and no 0-differ proof to give.
