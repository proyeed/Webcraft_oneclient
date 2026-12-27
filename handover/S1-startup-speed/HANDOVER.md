# S1 hand-over: start-up speed with all 140 jars

Status: final for round 1, 23:45 PST Dec 25. 4x medians (140 jars, S1-a8): **warm (second start) usable 792 s (menu 607 s), cold usable 911 s (menu 716 s)**, peak renderer about 5.3 GB. Before (A2-all15) at 4x the mods never started.

Paths: `S1` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `HO` = this folder.

## Result in one paragraph
The target (title screen under 60 s on a second start at 4x CPU slowdown) is **not met**. The real 4x numbers are about 10 minutes to a usable menu. The most important finding: **with the current build list (A2-all15) the 140-jar pack never starts its mods at 4x.** The translator's 12 s loop watchdog kills Mixin's `MixinProcessor.prepareConfigs`, and Webcraft falls back to vanilla on every start, cold or warm (t4b0). Recipe 024 fixes this, so the mods now start at Chromebook speed. Recipe 040 fixes every 4th start coming up without mods. Recipe 010 makes the client Mixin cache work at all. Recipes 020-022 speed up the background-thread interpreter, and 030/031 let SmartSearch's Lucene index use the disk. No mod code is switched off, skipped, forced or stubbed. Cold and warm starts give the same records (96 active / 42 partial / 4 error on the A2-all15 list) and the same 478 left-out lines.

## How it was measured
- Harness `S1\s1-time.py <html> <tag> <plan>`. Each start opens the build in a NEW headless Chrome (Playwright persistent profile `S1\prof\<tag>`). `cold` = fresh profile, then the 140 jars + `webcraft-A\standins\webcraft-awt-standins.jar` are seeded into IndexedDB. `warm` = same profile, nothing re-seeded, so it is a real second start.
- Times are seconds from navigation. `menu` = first frame line with a screen and `overlay=-`. `usable` = the page then keeps rendering (>= 4 animation frames in 2 s, checked after the PolyPlus screen is up). Before `usable` the page may show the menu but the main thread is blocked.
- `THROTTLE=4` sends `Emulation.setCPUThrottlingRate 4` to the page. **Chrome refuses it for workers** ("Operation is only supported for pages, not workers"), so the server worker and the mesh/gen workers ran at full speed. A real Chromebook is slower there too.
- Memory = peak private bytes of the renderer process and of all of this run's Chrome processes, sampled every 2 s (ctypes GetProcessMemoryInfo).
- Webcraft's own logs: `[mods] client N ms: parts are here / started with`, `[mods] client mixin timing: setup/prepare/apply (reused x/y)`, `[minecraft-web] boot: ...`, `background work drained ...`.
- CPU profiles (CDP Profiler, 2 ms sampling): `S1\logs\b0-0.cpuprofile`, `a1-0.cpuprofile`. Splitter: `S1\tools\profsplit.py`.
- Logs per start: `S1\logs\<tag>-<n>.console.log`, results `S1\logs\<tag>.summary.txt` (RESULT lines).

## Profile before (A2-all15, 140 jars, no throttle; run b0, cold 243 s / warm 241 s)
| Phase (cold) | From-to (s) | Time | What the profile shows |
|---|---|---|---|
| Page/HTML load, engine parts | 0-1.8 | 1.8 s | wasm decode, unpack |
| Jar reading, inflate, digests | 1.8-4.9 | 3.1 s | `ko` (inflate) 1.4 s, SHA-256 of jars |
| Mod discovery + Mixin processing + class translation | 4.9-33.2 | 28.3 s | Mixin `setup` 6.4 s + `apply` 17.8 s (reused **0/1270**: the client Mixin cache never saved, see 010); byte scans `cr` 3.4 s; class resolve/translate |
| Class init, mod init (main/client entrypoints) | 33.2-47.4 | 14.2 s | translated mod code |
| Resource reload (atlases, models) | 47.4-72.3 | 25 s | engine wasm; blocks atlas at 62.3 s |
| Loading overlay (OneClient/PolyPlus init) | 72-121 | 49 s | translated mod code; ~10 s in exception/stack-trace handling (`takeStackTrace`, wasm stack RegExp) |
| Main thread blocked before the lobby renders | 132-242 | 110 s | the render thread waits on a future (`W`) and steps background threads: **100 s in the bytecode interpreter `stepBgFiber`** (getField 25 s, virtual lookup `Ln` 12 s, clock reads 8-10 s). SmartSearch's Lucene indexing (2443 documents) runs there |
| Peak memory | | | renderer 5.5 GB (cold) / 6.3 GB (warm); all Chrome processes 6.1 / 6.9 GB |

Warm (second start): **no gain at all** (241 s). The client cache reused 0/1270. SmartSearch could not open its index ("Underlying file changed by an external force") and rebuilt it in memory.

At 4x (run t4b0): **the mods do not start.** `loop in MixinProcessor.prepareConfigs ran 24520 ms (5122 back-edges); aborted` -> "The game could not start with mods" -> vanilla TitleScreen at 105 s (cold) / 113 s (warm), 0 mod records.

## Changes (all recipes in `S1\recipes\`, generator with the reasons: `S1\tools\mkrecipes.py`)
| Recipe | Target | What and why | Effect |
|---|---|---|---|
| 010-S1-mixin-config-lenient | translator | Mixin configs with `//` comments / trailing commas (blockhighlight x2, chattweaks, polydium, polyplus, polytone) are read like Gson does. Strict JSON.parse made the cache inspection throw, so the client Mixin cache never saved | warm client reuse 0/1270 -> 817/1270; `started` 33.7 -> 24.6-26.7 s unthrottled |
| 020-S1-interp-field-ic | translator | inline cache for `getfield` in the background-thread interpreter (keyed by receiver class + the runtime's own `_cacheEpoch`/`_fieldLayoutEpoch`, off while invalidation is deferred; miss = original path) | interpreter work per field read |
| 021-S1-interp-virtual-ic | translator | same for invokevirtual/invokeinterface method lookup, plus descriptor parse cached on the constant-pool entry | |
| 022-S1-interp-clock-check | translator | time-slice clock read every 1024 instead of 64 instructions | |
| 023-S1-remap-scan-indexof | translator | `Ie`'s ~45 byte-substring scans per class via one latin1 decode + indexOf (same answers on 3900 real classes); optional, beta.70 only | ~2 s cold |
| 024-S1-loop-budget-working-loops | translator | loop watchdog: a loop averaging >= 0.25 ms per back-edge (real work, e.g. prepareConfigs ~5 ms) gets 10x the 12 s budget; tight loops keep 12 s; poisoned sites keep 100 ms | **mods start at 4x** |
| 030-S1-file-creation-time | bridge | `BasicFileAttributes.creationTime()` returned "now" on every call. It is now stable per path, so Lucene's NativeFSLock check passes (shortcut: kept in memory per session; a deleted and re-created file keeps its first time) | SmartSearch opens its index on disk |
| 031-S1-filechannel-open-dir | bridge | `FileChannel.open(<dir>, READ)` threw NoSuchFileException (Linux allows it; Lucene fsyncs the index directory after commit). Only the previously-throwing case changed | SmartSearch commits |
| 040-S1-first-menu-is-title | boot:4 | 'title' / titleSeen also on the first menu frame (screen set, `overlay=-`, not loading/connect/progress, not WebModErrorsScreen). See `HO\engine-tries-ready.txt` | no more vanilla start every 4th time; integrated-server release and mesh workers no longer wait for their fallbacks |

Source patch for beta.84 (b6238a8): `HO\source\S1.patch` + `HO\source\S1.json` (10 source-patch rows, 023 not-clean: beta.84 has no such scan). `git apply --check` is clean. Files: `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js`, `minecraft-web-jvm-bridge.js`, `minecraft-web-shell.js`. A dry run of all recipes on `OUT\U1-stock-b84-ota.html` gives every recipe `ok` (023 skips).

## Builds
- `S1\s1-build.py TAG [--a2all15] --recipes ...` uses D's reapply.py with **pinned** inputs in `S1\pinned\` (E's live `030-accessor-ifaces.json` changed at 21:01 and leaves 373 mixins out on a 1-jar run; the pinned copy is E-c7's, sha256 DFDD9291...). A2's port folder and 031-033/040-080 are pinned there too.
- `OUT\S1-a8.html` = A2-all15's list (D 010/020, E 030, A2 040/050/060/099/080, ports b5pre+D+A2) + S1 010,020,021,022,023,024,030,031,040. All timed runs below.
- `OUT\S1-e3.html` = E-c7's list (030-033 + A2 040-080, ports D + ports-extra + A2) + the same S1 recipes (built, not timed).

## Timings after (S1-a8, 140 jars + AWT stand-in)
No throttle (S1-a6 = a8 without 024/040; runs a6r):
| Start | menu (s) | usable (s) | started | peak renderer / all Chrome |
|---|---|---|---|---|
| cold | 129.1 | 251.1 | 33.7 | 5.9 / 6.6 GB |
| warm 1 | 113.8 | 245.8 | 24.6 | 5.6 / 6.1 GB |
| warm 2 | 112.2 | 256.4 | 26.7 | 5.7 / 6.3 GB |

4x CPU throttle on the page (runs t4a8, t4a8c), counter clearing OFF:
| Start | menu (s) | usable (s) | `started` (s) | Mixin setup/apply (s) | peak renderer / all Chrome |
|---|---|---|---|---|---|
| cold 1 | 716.2 | 911.0 | 193.2 | 29.0 / 120.6 | 5.3 / 6.0 GB |
| warm 1 | 607.2 | 792.2 | 188.4 | 47.6 / 102.9 | 5.3 / 5.8 GB |
| warm 2 | 656.5 | 835.4 | 176.0 | 46.1 / 84.0 | 5.2 / 5.8 GB |
| warm 3 | 565.4 | 740.8 | 142.3 | 25.2 / 83.1 | 5.3 / 5.9 GB |
| cold 2 | 687.5 | 895.3 | 203.9 | (t4a8c-0) | 5.4 / 6.0 GB |
| cold 3 | 894.6 | 1072.0 | 223.7 | (t4a8c-1) | 4.7 / 5.3 GB |
| **median warm** | **607.2** | **792.2** | | | 5.3 GB |
| **median cold** | **716.2** | **911.0** | 203.9 | | 5.3 GB |
Before at 4x (A2-all15): the mods never started (vanilla title at 105-113 s, 0 records).

Same behaviour cold vs cached: every start above has 142 records = 96 active / 42 partial / 4 error and 478 left-out lines (Pruned lines 400: the cache inspection now re-reads mixin classes, so each Pruned line is logged twice; the unique set is 205 vs 203 before 010, the 2 extra are Polydium MixinBufferBuilderElements / MixinBootstrapParallelCache, see Open). Menus with buttons drawn: PolyPlus lobby/onboarding (screenshots `S1\logs\<tag>-<n>.png`). The B5 numbers (129/8/4) belong to B5's build list; my list is A2-all15's.

## Open (what is still slow, and what I did not do)
1. **SmartSearch re-indexes all 2443 documents on every start** (68-108 s in the interpreter, blocking the lobby). With 030/031 its Lucene index now opens and commits, but the index lives in `/smartsearch-db/...` at the game-dir root, which Webcraft's engine VFS does not persist across page loads (only `/config` is synced to IndexedDB, bridge `sg`/`R()`), so a warm start finds an empty index. Fix direction: persist mod data dirs outside `/config` (owner: VFS/bridge), not done.
2. The background-thread interpreter is the biggest remaining cost (all background Java threads run in `stepBgFiber`). The real fix is translating fiber code to resumable JS (generators) or running leaf calls compiled; too large for this round.
3. Mixin `apply` is 83-121 s at 4x even with 817/1270 reused: most of it is class translation and the Mixin library itself running translated. The full-hit cache path (`pluginFree`) never applies with this pack because many configs have plugins.
4. At 4x: `loop in ...CoroutineScheduler.parkedWorkersStackPop ran 12073 ms (1287112 back-edges); aborted` (t4a8-0, 737 s), so PolyPlus's custom panorama fails to load. That is a tight CAS spin waiting on another fiber, a threading-emulation issue in the world-loading/E-033 area. It is not raised by 024.
5. 010 changes what the JS side sees for the 6 lenient configs: "mixins left out" 140 -> 139, and two Polydium perf mixins are now pruned and applied instead of left out (Polydium/C task: please check).
6. Memory: peak renderer 5.2-6.3 GB. I made no memory cut; that needs the interpreter/translation work above.
7. I did not rebuild on U1's beta.84 base (no signal yet). Recipes and the source patch apply there.

## Where the ~13 minutes at 4x go (median warm start, t4a8-1: usable 792 s), ranked
Phase boundaries come from the run's own log marks. Shares are of 792 s.
| Rank | Phase | Time at 4x | Share | Measured inside it |
|---|---|---|---|---|
| 1 | Loading overlay: first frame -> menu (OneClient/PolyPlus/OneConfig init in translated code) | 365 -> 607 s = **242 s** | 31% | unthrottled b0: ~10 of 49 s is exception/stack-trace handling (`takeStackTrace`, wasm stack RegExp); OneConfig ClassPreloader glyphs 5.6-8.2 s unthrottled |
| 2 | Main thread blocked after the menu shows (render thread waits on a future while background threads run in the interpreter `stepBgFiber`) | 607 -> 792 s = **185 s** | 23% | unthrottled a6r warm: block 114 -> 246 s, of which **SmartSearch's full re-index ("Added 2443 ... in 68.6-76.2 s") is about 55%**; b0 profile: 100 s of 105 s in the interpreter (getField 25 s, `Ln` 12 s before 020/021) |
| 3 | Mod load: discovery, Mixin, class translation | 20 -> 188 s = **168 s** | 21% | Mixin setup 47.6 s + apply 102.9 s with **817/1270 classes reused** from the cache (cold: 29.0 + 120.6 s, 0 reused); full-hit cache path off (configs have plugins) |
| 4 | Resource reload: start -> sound/gui atlases | 261 -> 390 s = **129 s** | 16% | engine wasm (atlas stitching, models); blocks atlas at 337 s |
| 5 | Class init / mod init before the reload | 188 -> 261 s = **73 s** | 9% | translated mod entrypoints |
| 6 | Page, engine parts, jar reading | 0 -> 20 s = **20 s** | 3% | inflate, SHA-256 of 141 jars |
(The frame-0 mark at 365 s falls inside the reload phase, which runs on until 390 s, so rows 1 and 4 overlap by 25 s.)

## What I would try next toward 60 s (with the share each can reach)
1. **SmartSearch index persistence** (part of rank 2, about 55% of 185 s = **~100 s, ~13%**): the index is written to `/smartsearch-db/<hash>` at the game-dir root. Webcraft's engine VFS keeps it only in memory (bridge `sg` syncs only `/config` to IndexedDB), so every start re-indexes 2443 documents. Persisting mod data directories (or that path) lets the mod's own `snapshotEntries/checkStatus` find everything up to date ("updated 0, added 0"). This is the mod's real code path, with nothing skipped. 030/031 already make Lucene's on-disk index work within a session.
2. **The main-thread wait / background interpreter** (rank 2 rest ~85 s, plus part of rank 1): all background Java threads run in the bytecode interpreter. Translating fiber methods to resumable JS (generator-style), or running leaf callees compiled when they cannot block, would make this the same speed as the main thread. Biggest single lever, largest change.
3. **Translation cache hits** (rank 3, 168 s = 21%, plus rank 5): (a) cache the translated JS per method/class in IndexedDB/OPFS keyed by class-bytes hash + Webcraft version + recipe cache tag (`@@CACHE_TAG@@`), with a cold-equal check and invalid entries thrown out; (b) make the Mixin cache's full-hit path usable with plugin configs (today 453 of 1270 targets are not reused; I did not check which exclusion each hits, plugin-affected targets are excluded by design). Mixin `setup` (25-48 s at 4x) is also uncached.
4. **Exception storms in the overlay** (~20% of rank 1, ~45 s): about 10 s unthrottled per start is spent building JS/wasm stack traces for exceptions thrown and caught every frame (E4's IndexOutOfBounds per frame, PostChainAccessor cast). Fixing the throwing ports, or building stack traces lazily, is real work saved.
5. **Resource reload** (rank 4, 129 s = 16%): profile the engine-side atlas/model work at 4x. ModernFix's StbStitcher port is the obvious candidate.
Even with 1-5 done, the profile says 60 s at 4x is out of reach for 140 jars on this architecture. A realistic goal is about 3-5 minutes. I am saying so now rather than later.
