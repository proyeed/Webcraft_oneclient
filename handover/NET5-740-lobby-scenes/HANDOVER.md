# NET5: recipe 740b (NET4's 740 made side-effect free) and the PolyPlus lobby scene NPE (item it_a8ef6279)

`N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET5-740-lobby-scenes`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop. All browser runs used my own profiles under `N\run\prof-*` and went through the shared slot lock (`locked.py`). The full Console was captured over CDP into `N\run\logs\<tag>.console.log`.

## 1. Short version

- **The scene NPE comes from the test pack, not from 740 and not from the network.**
  - Run j36P is b93-36s plain (with 740 unchanged), started cold with JJ's real pack `webcraft-goal\testpack-jj\mods` (148 jars) and the same harness network aborts. It reached `PolyPlusLobbyScreen` with **0** `did not load` lines.
  - Every failing run (T36, FRZ2, x740, x733, my n5P) used the old 140-jar test pack `input_mods`.
  - FRZ2 r4 (b93-29-lithium, old pack) passed. T36 x733 (b93-33s without 740, old pack) failed. So with the old pack, something between b93-29 and b93-33s also takes part (section 4).
- **740 still had a real defect, and 740b fixes it.**
  - NET4's gate *probes* every `supplyAsync`/`runAsync` and every `ExecutorService.submit`, including tasks it does not move. The probe used `isInstanceOf` and `_resolveClassNoInit`, and both change runtime state:
    - they create soft stubs (`_getOrCreateStub` puts them in `stubClasses`, and a stub blocks a later `engine.generated()` class);
    - they define lazily registered classes early (`_pendingClassBuffers` -> `we()`);
    - they build engine views.
  - On a real Webcraft runtime (see section 3), 740 creates a stub for `java/util/concurrent/AbstractExecutorService` that the runtime without 740 never creates. The first stub comes from `net4Async -> isInstanceOf(x, ThreadPoolExecutor) -> _isAssignableFrom -> _resolveClassNoInit`.
  - In the game, the new stubs `com/mojang/authlib/minecraft/SessionService` and `ProfileResult` appear on the same line as 740's NET3 probe of VanillaHUD's `TabListManager` (x740 log, 46.5 s).
  - **740b** keeps every 740 behaviour. Its probe only *looks*:
    - `net5Peek` reads defined classes only;
    - `net5Is` walks the superclass chain over native or defined classes only;
    - a class that is not defined yet ends the walk without being loaded, and the miss is not remembered (`st.cut`).
- **Proof that the lobby runs:** see section 5 (n5J: b93-37-net5 = b93-36s with 740b, cold, testpack-jj).

## 2. The NPE (code and log lines)

`T36\logs\t36P.console.log` 120.7 s, and the same on every old-pack run:
`[mod:PolyPlus/Lobby] Scene bundled:snowy_village did not load [java/util/concurrent/CompletionException: java.lang.NullPointerException: Cannot invoke "java.util.concurrent.CompletionStage.toCompletableFuture()" because the return value of "java.util.function.Function.apply(Object)" is null]`. Four scenes fail, then at 141.3 s `The lobby can't run, using the vanilla title screen`.

- The message comes from the CompletableFuture native `thenCompose`: `r(f(s(a,c(t))),e)`, where `f` throws exactly that NPE when the Function returns null.
- PolyPlus has no `thenCompose` of its own (scanned the jar).
- The scene loader path is `LobbyScene.tryNext$lambda$0 -> LobbyRegistries$Companion.load -> RegistryDataLoader.load(rm, lookups, registries, Util.backgroundExecutor()).join()`.
- The 26.3 `RegistryDataLoader.load` is `supplyAsync(lambda$load$0, ex).thenCompose(lambda$load$5)`, where `lambda$load$5` is `f -> f` (javap in `N\work\RDL.javap.txt`). So the **supplier's value was null**.
- fabric-registry-sync's `RegistryDataLoaderMixin` (@ModifyArg) wraps that supplier in `ScopedValue.where(IS_SERVER,b).call(s::get)`. Its bytecode is identical in fabric-api 0.161 (test pack) and 0.170 (JJ), see `N\work\RDLM161.txt`.
- JJ's own b93-36s-lithium log has the same NPE text at 96.4 s on ModernFix reload listeners, but no scene lines. JJ's tab reached the lobby.

## 3. Recipe 740b

- File: `N\recipes\740-NET4-gate-async-futures.json`, sha256 `F84E489F4DABC5C361F8EBBFE165149E8515D128D525ABB2C5BE98C908E95E08`.
- Made by `N\tools\mk740b.py` from `H\B34S-b93-34-stage\inputs\r740\740-NET4-gate-async-futures.json` (sha256 `5042AD76...3D25`, equal to NET4's 740).
- It has the same 16 entry ids and anchors. Only entry `NET4-740-a-helper` changes:
  - `net3Reach`: `_resolveClassNoInit(e.owner)` -> `net5Peek(l,e.owner)`. A class that is not defined yet sets `st.cut` and continues.
  - `net4Async`: `isInstanceOf(x, ThreadPoolExecutor|ForkJoinPool)` -> `net5Is(...)`.
  - `net3Entry`: `isInstanceOf(n, FutureTask|ForkJoinTask)` -> `net5Is(...)`.
  - new helpers `net5Peek` and `net5Is`.
- **Fold-in:** replace the r740 recipe dir on the line with `N\recipes`; it is a drop-in replacement for 740, so do not apply both. Example builder: `N\tools\split-net5.py b34 plain|lithium` (B36S's `split-b36.py` with only that dir changed, made by `N\tools\mksplit.py`).
- **Check builds:** `N\build\webcraft-v31-preview-b93-37-net5.html` (sha256 `941B6D9C321118B0F5DC4E6A332295C26D0900523CCCE7C01E270A7B0F50D447`) and `...-b93-37-net5-lithium.html` (sha256 `2029ADF55172FF904D8A066E173B961D44C2E0E41E381BBBEDF4232209DF9CCC`). Both have **361 ok / 0 FAIL / 1 skip** (S1-023, known), all 16 `NET4-740-*` entries `exact x1`, and `syntax check: ok 12 scripts` (`N\logs\build-*.log`).

## 4. Offline proof

- **NET4's own harness**, with the stand-in runtime given `definedClasses`/`nativeClasses`: `N\tools\t740-net5.js`. The original stand-in had no class maps, so the peeking gate saw nothing there.
  - Result on 740b: **18 pass / 0 fail, all 9 mutants caught** on both pages (`N\logs\t740-b33L-740b.txt`, `t740-b33P-740b.txt`).
  - The "foreign executor bypassed" mutant got 740b's spelling added, because the first rerun missed it when its text no longer matched.
- **Real runtime test** `N\tools\t740b-real.js`. It runs `N\work\run5.js`, which loads the translator in node (`createRuntime`), defines classes compiled by javac (`N\work\java\n5\N5.java`) and calls into them.
  - Chains under test:
    - RegistryDataLoader-shaped `supplyAsync(..allOf..thenApplyAsync..).thenCompose(f->f)`;
    - SimplePreparableReloadListener-shaped `supplyAsync.thenCompose(barrier::wait).thenAcceptAsync`;
    - `supplyAsync.thenApply`.
  - Executors: a `Tracing` record executor, a native pool and the common pool. The chains run on the caller and inside pool fibers.
  - Network tasks (against NET4's mock server): NET3 `submit`, NET4 `runAsync`, and NET4 `supplyAsync(pool).thenCompose`.
  - Results (`N\logs\t740b-real-b33L.txt`, `-b33P.txt`):
    - old (B33S, no 740): 0 stubs.
    - **740: FAIL**, "gate created no new class stub" (it created `java/util/concurrent/AbstractExecutorService`). The chains and the 3 moved network tasks are OK.
    - **740b: all ok**: chains equal to old, 3 network tasks moved and answered (`bytes:3000`, `+composed`), no stub.
- The extra `java2` variant adds fabric's ScopedValue-wrapped supplier. It passes on the b93-29 translator (`H\BLK1-b93-29-black-screen\x29L\jvm\js_translator.js`) and on the b93-33s translator. So the null is not reproduced by these shapes alone.
- Recipe scan of the 75 ids added between b93-29 and b93-33s: `N\tools\kwscan.py` -> `N\logs\kwscan.txt`.

## 5. Browser runs (cold, own profiles, full Console)

| tag | page | pack | result | log |
|---|---|---|---|---|
| n5P | b93-37-net5 plain (740b) | old input_mods (140) | 4 x `did not load`, lobby can't run at 141.0 s | `N\run\logs\n5P.console.log` |
| j36P | b93-36s plain (740) | testpack-jj (148) | **lobby check screen=PolyPlusLobbyScreen at 147.9 s, 0 `did not load`** | `N\run\logs\j36P.console.log` |
| n5J | b93-37-net5 plain (740b) | testpack-jj | **lobby check screen=PolyPlusLobbyScreen at 152.5 s (UNTIL ready 152.5 s, probe at 177.5 s still on the lobby), 0 `did not load`.** NET4 runAsync (betterscreens 46.6 s) and NET3 submit (VanillaHUD 52.4 s) still move to fibers. 0 SessionService/ProfileResult stubs, against 2 in j36P with 740. | `N\run\logs\n5J.console.log` |
| fa170 | b93-36s plain | old pack with fabric-api 0.161 -> 0.170 only (`N\run\mods-fapi170`) | still fails: 4 x `did not load` (113.2 to 132.3 s), lobby can't run, so fabric-api alone is not the trigger | `N\run\logs\fa170.console.log` |

## 6. Naming and fold-in target

- `b93-37-net5*` are NET5's own check pages in `N\build`. They are **not** the delivered b93-37, which a separate build chat is making from b93-36s + WGP1 + FRZ2.
- **740b goes into b93-38**: put `N\recipes` in place of B34S's `inputs\r740` on that build's line.
- Note: FRZ2's and WGP1's recipes both use number 800. 740b keeps 740's file name and ids, so it does not collide with either.

## 7. Open, risks, not checked

- The exact jar in the old pack that makes `lambda$load$0`'s value null is **not found yet**. fabric-api 0.161 -> 0.170 alone does not cure it (fa170). The next step is to bisect the other differences from PACK1's list: 13 more version changes (lithium 0.25.3/0.26.6, cwb 5.0.0/5.0.1, cloth-config, YACL, modmenu, ...), the 4 test-pack-only jars (servercore, structure_layout_optimizer, zfastsurface, zmatcomp) and the 12 JJ-only jars. Do it by halves with `MODS_DIR` = a copy of input_mods with half the JJ versions swapped in (about 3 to 4 runs of about 3 minutes each). Then port the fault as a real port; a newer or older jar breaking it is still a Webcraft bug. FRZ2 r4 shows b93-29 passes even with the old pack, so the trigger is a pack x page combination from b93-30..33s (suspects in `N\logs\kwscan.txt`: S28-590 and S30-600b bound fast paths, S26-570, S22-550b, FB4-625).
- My chain shapes do not reproduce the null on any translator, so the pack-dependent trigger needs the real Minecraft and mod classes.
- 740b's probe now misses network calls that are reachable only through classes not defined yet at probe time. Those tasks keep today's inline path, as any other gate miss does.
- The JS heap and timing cost of 740b was not measured (one Map lookup per walked call).
