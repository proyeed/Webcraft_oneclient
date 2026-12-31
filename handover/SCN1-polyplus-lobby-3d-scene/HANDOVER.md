# SCN1: PolyPlus lobby "still flat" on JJ's pack (item it_4dad23f4)

Written 2026-12-28, 5:35-8:50 PM PST. `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SCN1-polyplus-lobby-3d-scene`, `H` = `...\webcraft-goal\handover`.

Nothing was written to the Desktop. Browser runs used my own profiles (`S\run\prof-*`) and the shared slot lock (`S\run\tools\locked.py`, a copy of NET5's). Each run was started by `S\run\tools\go.py` under `watch.py` (exit / crash / 5 min silence). The full Console of each run is in `S\run\logs\<tag>.console.log`. Pack: `webcraft-goal\testpack-jj\mods` (148 jars, `MODS_DIR`).

Network: every host is refused as in earlier tests **except `cdn.modrinth.com`**, the only host PolyPlus's panorama uses (`S\run\tools\p4-run.py`, env `SCN_ALLOW`, both the DNS rule and the request route).

## 0. Status (short)

- **3D lobby scene: draws** on b93-38 with JJ's pack, both cold and after F5, with 0 `did not load` and 0 `lobby can't run`. This was so in every run below. T37 saw the same on b93-37 with the network blocked. My runs found no "flat lobby" in the scene itself.
- **Custom panorama: the cause of JJ's `getTextureManager(...) must not be null` is found and fixed (recipe 810).**
  - JJ's case is reproduced on b93-38 (k38L).
  - With 810 the texture registration waits for the game thread, and the panorama cube map is registered on cold start and after F5 (`cubeMapReady=1`, f1L / f3L Lithium, f3P2 plain).
- **Not done:** one `Failed to prepare the custom main menu panorama [NullPointerException: Cannot invoke java/lang/Boolean.booleanValue()Z on null]` line still shows on each start with 810. That is a second Webcraft fault (section 4), and my 811 attempt does not fix it yet. So the acceptance check "0 `Failed to prepare`" is **not met**.
- "Flat": the panorama is PolyPlus's backdrop for its menus (onboarding, main menu backdrop, menus over the lobby). Without it the vanilla panorama shows. This is my best reading of JJ's "still flat"; the 1-FPS lobby stall is a separate chat's item.

## 1. Runs

| tag | page | profile | result | log / shots |
|---|---|---|---|---|
| s38L | b93-38-lithium (`H\B38-b93-38-build\build`, sha256 `AF19BD95...05A4`) | fresh | Cold: lobby at 143.6 s, scene `bundled:snowy_village`, 3D drawn, 0 `did not load`. F5: lobby at 342.4 s, 3D drawn. The panorama download started (48.4 s / 242.2 s) but gave no result line within 157 s (this run had no request logging). | `s38L.*`, `S\run\shots\s38L-lobby1.png`, `s38L-f5b.png` |
| c38L-stopped | b93-38-lithium | prof-s1 (new) | Stopped by the conductor at 18:16 (host memory); partial logs kept. The pack downloaded (HTTP 200, 10,598,967 bytes at 113.5 s), and `Custom main menu panorama loaded` came at 127.6 s with 0 `Failed to prepare`, because the download ended after `ctor after texture` (65.0 s). Every coroutine worker got its own fiber. | `c38L-stopped.*` |
| **k38L** | b93-38-lithium | prof-s1 (pack now cached, as in JJ's Chrome) | **JJ's error reproduced:** `Failed to prepare the custom main menu panorama [java/lang/NullPointerException: getTextureManager(...) must not be null]` at 38.4 s (JJ: 53.441 s). It came between `ctor after resourceManager` (32.3 s) and `ctor after texture` (39.4 s), with no `Downloading` line, on fiber `DefaultDispatcher-worker-10`, with `Minecraft.textureManager` = NULL. `cubeMapReady` stayed 0. The 3D lobby drew. | `k38L.*`, `k38L-lobby1.png` |
| k38L2, k38L3 | b93-38-lithium | prof-s1 | Thread diagnosis (section 2). | `k38L2.*`, `k38L3.*` |
| f1L | b93-38-**scn1a** (810 only) lithium | prof-s1 (cached) | 810 is active (`[mods] SCN1: isSameThread() on background thread DefaultDispatcher-worker-1 -> false`, `execute() ... queued for the loop's own thread`). The getTextureManager NPE is gone. The new error is `Failed to prepare ... [NullPointerException: Cannot invoke java/lang/Boolean.booleanValue()Z on null]` (50.2 s cold, 258.0 s F5). Then the queued block ran on the game thread: **`cubeMapReady=1`** at 178-410 s, cold and F5. Lobby 3D on both, 0 `did not load`. | `f1L.*`, `f1L-lobby1.png`, `f1L-f5b.png` |
| f2L (stopped) | scn1 (810 + first 811) lithium | prof-s1 | The first 811 called `replace()` on CountDownLatch; the engine has no hook there (`startup failed Error: no hook for java/util/concurrent/CountDownLatch.await(...)`). I stopped my run and cleared my own lock. Webcraft then turned 3 jars off for that profile after the failed start, so prof-s1 is no longer usable (q3L opened `WebModErrorsScreen`). | `f2L.*`, `q3L.*` |
| **f3L** | **b93-38-scn1-lithium (810 + 811 fixed)** | fresh `prof-f3` | Cold: pack downloaded (HTTP 200 at 94.2 s). One `Failed to prepare [... Boolean.booleanValue() on null]` at 103.4 s. Lobby at 143.9 s, `cubeMapReady=1`. F5 (cached pack, JJ's case): lobby at 328.3 s, `cubeMapReady=1`, one `Failed to prepare [... Boolean ... null]` at 243.9 s. **0 `getTextureManager` NPE, 0 `did not load`, 0 `lobby can't run`.** 811's answers are attached (`attached: await(...)Z answer, await()V answer, countDown()V answer`) but did not take effect (section 4). | `f3L.*`, `S\run\shots\f3L-lobby1.png` (cold), `f3L-f5b.png` (F5) |
| **f3P2** | **b93-38-scn1 (plain, 810 + 811)** | fresh `prof-f3p2` | Started 8:38 PM after the memory gate passed (7.83 GB at 20:38:17, at least 7 GB for 60 s). Cold: pack downloaded, one `Failed to prepare [... Boolean.booleanValue() on null]` at 113.1 s, lobby (STARTUP cold at 153.4 s), `cubeMapReady=1`. F5 (cached pack): lobby at 355.0 s, `cubeMapReady=1`, one `Failed to prepare [... Boolean ... null]` at 253.0 s. **0 getTextureManager NPE, 0 `did not load`, 0 `lobby can't run`**, 3D lobby drawn (`S\run\shots\f3P2-lobby1.png`, `f3P2-f5b.png`). | `f3P2.*` |
| f3P-stopped | b93-38-scn1 (plain, 810 + 811) | fresh `prof-f3p` | Took the lock at 8:34:49 PM. I stopped it about 2 minutes in, on the conductor's order (host memory 1.4 GB free); I killed only my runner and its Chrome and removed my own lock. Up to 97.6 s: 810 and 811 installed, `execute() from background thread pool-worker-7: queued for the loop's own thread`, panorama zip HTTP 200 at 93.2 s. It stopped before `register` and before the lobby. | `f3P-stopped.*` |

Screenshots side by side: the working 3D lobby reference is `H\T29-b93-29-test\shots\t29L-lobby5.png`. `S\run\shots\f3L-lobby1.png` and `f3L-f5b.png` show the same snowy-village scene, drawn in 3D (blocks with depth, water, the avatar), under OneClient's first-start consent card. The harness does not click Agree.

## 2. Root cause of JJ's panorama NPE (diag init script `S\run\tools\init-scn.js`, read only)

PolyPlus 2.4.1 (decompiled in `C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\polyplus-2.4.1+26.2`) works like this:
- `CustomPanorama.initialize()` (option callback during client init, inside the Minecraft constructor) -> `launch(Dispatchers.IO)` -> `prepare`.
- If `PolyPlus/panorama/alt-chaos-cubed-1.1.2/` is already unpacked, `prepare` calls `register` at once. Otherwise it downloads `https://cdn.modrinth.com/data/abtyNK6x/versions/VNOEJAJZ/Alt%20Chaos%20Cubed%20Panorama%201.1%20Shader.zip` (sha1 `ea2d2987...e419`, CORS `*`), unzips it, then calls `register`.
- `register` calls `ClientPlatform.runOnMainSync { getTextureManager().registerAndLoad(...) }`. That runs the block at once if `Minecraft.isSameThread()`; otherwise it calls `client.execute(block)` and waits on `CountDownLatch.await(30, SECONDS)`.

What k38L3 showed at the failure, on fiber `DefaultDispatcher-worker-9`:
- the Webcraft runtime's `Thread.currentThread()` = `DefaultDispatcher-worker-9`;
- `Minecraft.gameThread` = the render thread object;
- yet the engine's `Minecraft.isSameThread()` returned **1**, and no fiber unparked the render thread, so `schedule` never ran.

The reason: `BlockableEventLoop`/`Minecraft` are engine (TeaVM) code. Inside the engine, `Thread.currentThread()` is TeaVM's single thread, and every `java/lang/Thread` maps to `_mainThreadObj` (`attach`: `o.set(j.x_thread(), z._mainThreadObj)`; the converter maps `java/lang/Thread` to `_mainThreadObj.__e`). So on any Webcraft background fiber the engine answers "this is the game thread".

As a result, PolyPlus's block ran inline on the worker during the constructor, before `textureManager` was set. It shows only when the pack is cached (JJ's second session, F5). On a PC the block waits for `runTick -> runAllTasks`. PolyPlus's code is the same as on a PC; **the fault is in Webcraft**.

Side evidence: in k38L2 the render thread is named `ModMenu/Update Checker/Marlow's Crystal Optimizer`. Background tasks that call `Thread.currentThread().setName(...)` renamed it.

Offline control: in node, the b93-38 runtime with javac-built classes (`S\work\t6\S6.java`, `S7.java`; `run6.js`, `run7.js`) gives correct `currentThread()` on fibers for translated code. So the identity fault is only in engine code.

## 3. Fix 810 (real port; engine bodies and PolyPlus unchanged)

- File: `S\recipes\810-SCN1-bel-same-thread-on-fibers.json`, made by `S\tools\mk810.py`.
- Target: `jvm:js_translator.js`. Anchor: the A6/094 anchor `let i="net/minecraft/client/Minecraft",s="runTick(Z)V",h=r(i,`, with the new text inserted before it. Bind: `E`.
- It uses the engine's `own()/replace()/answer()` (the 092/094 pattern) on `net/minecraft/util/thread/BlockableEventLoop`:
  - `isSameThread()Z`: on a background fiber it answers `getRunningThread() == that fiber's Thread`, which is the PC result. Everywhere else the engine body runs.
  - `execute(Runnable)V`: from a fiber that is not the loop's thread it calls `schedule(wrapRunnable(task))`, the 26.3 branch for `scheduleExecutables()==true`. Everywhere else the engine body runs.
- Proven by f1L and f3L: the getTextureManager NPE is gone, the block is queued and runs on the game thread, and `cubeMapReady=1` on cold start and F5.

## 4. Open: the second fault (CountDownLatch.await on fibers), and 811

With 810, `runOnMainSync` now waits on `latch.await(30, SECONDS)`. On a fiber that call returns `true` at once with count 1, and `result.get()` is null. The result is `NullPointerException: Cannot invoke java/lang/Boolean.booleanValue()Z on null`, PolyPlus logs `Failed to prepare`, and its retry is set for 5 minutes later. The block itself still runs right after on the game thread, so the panorama does show.

`CountDownLatch` is an engine class as well. Its await cannot park a Webcraft fiber.

`S\recipes\811-SCN1-latch-await-on-fibers.json` (made by `S\tools\mk811.py`) adds fiber-aware `await()`, `await(long, TimeUnit)` and `countDown()` through `answer()`. It uses the Semaphore.acquire pattern: `_retryInvoke` plus `_bgYieldWait`, re-checked every 50 ms, with a wall-clock deadline. `replace()` is not available for these methods; that is what crashed f2L, and it is now in try/catch.

In f3L the answers are attached, but none of their log lines fire. My unproven guess: the fiber interpreter calls the engine's wrapper (native depth 1), not my function (`__waits`). Because of that, `scn2Fiber()` sees `_bgNativeDepth=1` and falls back to the engine body.

**Next step:** find how `_engine.answer` exposes the callable to the fiber interpreter, and mark that wrapper `__waits`, or register the latch waits as JVM-side natives the way Semaphore is. Then rerun f3L/f3P and expect 0 `Failed to prepare`.

## 5. Pages built

Builder: `S\tools\split-scn1.py b34 lithium|plain`. It is B38's `split-b38.py` plus `S\recipes` after r801, with output in `S\build`, tag `B93-38-SCN1`. Logs: `S\logs\build-*.log`.

| page | recipes | sha256 | build |
|---|---|---|---|
| `S\build\webcraft-v31-preview-b93-38-scn1a-810only-lithium.html` | b93-38 + 810 | `E670EDA8563A0BB9432E298F3F4671F1C102BA600F58903F0397FE760C7BB482` | 367 ok / 0 FAIL / 1 skip (S1-023, known), syntax ok 12 (`build-810only-lithium.log`) |
| `S\build\webcraft-v31-preview-b93-38-scn1a-810only.html` | b93-38 + 810 | `A590030559CA641F1C6AAC713CF68FD30B32986A1461FFBE3EA295FB259B5C5E` | same (`build-810only-plain.log`) |
| `S\build\webcraft-v31-preview-b93-38-scn1-lithium.html` | b93-38 + 810 + 811 (try/catch version) | `3E1AAFE8DEC7467F09E6C88BB791D2C5021CE0E14E6B043145EF9941FF93E425` | 368 ok / 0 FAIL / 1 skip, `SCN1-810` and `SCN1-811` exact x1, syntax ok 12 |
| `S\build\webcraft-v31-preview-b93-38-scn1.html` | same, plain | `907F3728A6E49998E5764C0CC7EF5E7997E6454AA69B48386A3CEB068C8DDFB9` | same |

## 6. Not checked, risks

- The plain page ran in f3P2 (cold + F5) after f3P was stopped for host memory. Both pages give the same result.
- Nearby inputs not tried in this item: other bundled scenes and the old 140-jar pack. NET5 / T36 / T37 cover the old pack.
- 810 changes engine `isSameThread()`/`execute()` only for calls made on a background fiber. Any mod or engine code that relied on the old (wrong) `true` there will now queue its work to the game thread, as on a PC. That is the intended behaviour, but it is new on Webcraft: watch for a fiber that waits on a game-thread task while the game thread waits on it. In f1L/f3L the lobby reached cold and F5 with 0 new error kinds besides the Boolean line above.
- prof-s1 has 3 jars turned off by Webcraft after the f2L failed start. Delete `S\run\prof-s1` before reusing it.
