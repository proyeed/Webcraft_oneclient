# S13: what fills the ~96 s menu-frame call and the 35.5 s Minecraft constructor (item it_f12b7082)

Written 2026-12-27, about 1:55 PM PST (Get-Date). `S13` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S13-long-calls`.
**Static only.** No browser run and no profiler run: JJ is online. The recipe numbers start at 295. Both recipes edit the translator, in places no other recipe touches. They apply `exact x1` on top of the full b93-14 set (section 5).

## 1. Short answer

- **How the page freezes.** Inside both long stretches, the page's main thread is **waiting** in Java:
  - either `Object.wait` / `LockSupport.park` / `Thread.sleep` / `Thread.yield`, in the translator's `Cl`/`wl`/`Al`/`me`;
  - or a future's join that ends in one of those.
- While it waits, Webcraft steps every runnable **background thread** in 5 ms slices (`Ol` -> `stepBackgroundThreads`). Webcraft's background threads are interpreted, and they all share that one page thread.
- So the freeze lasts as long as the waited-for work, **plus** whatever other mods' background threads run in the same slices. On a desktop those threads would be on other CPU cores.
- **Not the cause:** the work the wait spends its time on is mostly mods' **background-thread** work. It is not main-thread code that Webcraft runs inline. Section 3 shows each mod does this work on its own thread or dispatcher on desktop too, and Webcraft keeps it there. So no "move it off the main thread" port exists. It is already off the main thread, and the browser has only one thread to give it.
- **What can cut seconds is scheduling while the main thread waits:**
  1. Lithium's error burst, which is already fixed in b93-x: about 22 s.
  2. Mods' explicit lowest-priority warm-up threads, which compete with the work the main thread waits on. Recipe 296 lets them yield, the way the mods ask for (`Thread.setPriority(1)`). It is held back until we know what the main thread waits on (section 4).
  3. SmartSearch's index build, which is not in a wait path we can shorten without knowing the waiter.
- **What this item ships:** recipe **295**, a Console line for every main-thread wait over 1 s. Each line names the Java methods the main thread is waiting in and how long each background thread ran during the wait. Plus `tools\run-profile.ps1`, the offline CPU-profile run for when JJ is offline.

## 2. The parts, ranked (our 140-jar runs on this PC; page Console lines inside each window)

Sources: `handover\CHK-b90-4\logs\chk1.console.log`, `CHK-b90-5\logs\chk5.console.log`, `LO1-leftout-mixins\logs\lo6.console.log`, `R010-v29-switchoffs\logs\r10.console.log`. Tool: `S13\tools\window.py <log> <from> <to>`. It shows lines per 3 s and every gap of 1.5 s or more. The four runs agree within about 2 s on every part.

### 2a. The menu-frame call (chk1 97 -> 193.5 s; frame 0 at 82.7 s, frame 15 at 193.5 s)

| rank | part | cold start (chk1 / chk5 / lo6 / r10) | after F5 (chk1 / chk5) | runs on, on desktop | evidence |
|---|---|---|---|---|---|
| 1 | **SmartSearch index build** (`SearchIndex.ingest`, Lucene, 2440 docs) | **43.4 / 44.5 / 42.9 / 43.3 s** | **11.6 / 10.4 s** ("Added 0", same docs checked) | a background thread: OneConfig's `SearchCorpus` scope is `SupervisorJob + Dispatchers.Default`. `SmartSearchProvider.onCorpusUpdate` does `runBlocking { DataStore.ingest }`, and `ingest` is `withContext(Dispatchers.IO)` (javap). The ONNX model fails to load (`Unsupported arch:wasm`), so this is Lucene only. | `[mod:SmartSearchClient] Added 2440 and updated 0 documents in 43362ms` at 143.4 s. OneConfig `Rebuilt corpus ... 4/4 sources` ends 99.9 s, so ingest runs 100.0 -> 143.4 s. |
| 2 | **Lithium block-state init burst** (about 28,000 caught NPEs from `new PathfindingContext` in `BlockStateBaseMixin`, S6/L1) | **21.6 / 23.2 / 23.1 / 23.8 s** (silence after `Mixins of ...lithium...BlockStateBaseMixin failed` until `engine view of ClientLevel`) | 11.9 / 13.5 s | wherever the lobby's level/tag load runs. It is not a desktop cost at all, because desktop has no NPEs. | **Already fixed in every b93 build since b93-5 Lithium / b93-6 plain:** b93-12's logs show `E-early-ctor-weave` plus all 3 `L1-097-*` entries `ok` in **both** copies (`B93-12-lobby-avatar\p12\build.log`, `p12L\build.log`), and b93-13/14 keep them. Expected gone in b93-13. Unproven: no b93 run has a Console log. |
| 3 | after the index: unnamed | 10.5 / 8.2 / 10.8 / 9.3 s (143.4 -> about 154 s) | 14.1 / 10.3 s | ? | Only server-worker lines (E-033) in that time, then `PolyPlus/Lobby Unable to start LAN server detection` at 156.0 s. The page prints nothing, so 295 and the profile must name it. |
| 4 | **PolyPlus lobby build**: LAN detection, `sounds_index.json`, 2,704 missing-sound warnings in 3 s (a sound-event load), 51 `[mod:MappedRegistry]` lines, `failed to list packs in /polyplus/lobby/datapacks`, then the lobby `ClientLevel` | about 12 s (156.0 -> 166.6 s) + 5.3 s (188.2 -> 193.5 s), so **about 17 s** | about 15 s | partly the client thread (screen init, level creation: main thread on desktop too), partly `LobbyPacks`/`LobbyCapture` threads (both `setPriority(1)`, javap) | lines at 154-166 s and 188-193.5 s. On F5 the same shape is at 485-497 s and 513-518 s. |
| 5 | pass-1 tail and OneConfig search corpus | about 3 s (97.0 -> 100.0 s; corpus `took 1954ms`) | about 2 s | corpus on `Dispatchers.Default` | |

Sum: 43.4 + 21.6 + 10.5 + 17 + 3 = about 96 s, the whole window.
**In b93-13 (Lithium fixed), expect about 74 s cold and 50 s after F5** for this window, from the burst alone. No other part has a fix that is proven safe yet.

### 2b. The Minecraft constructor (chk1 46.6 -> 82.1 s, `Minecraft constructed in 35534ms`; after F5 33,434 ms)

| rank | part | cold (chk1) | after F5 | runs on, on desktop | evidence |
|---|---|---|---|---|---|
| 1 | **OneConfig `ClassPreloader`**: preload 2,395 classes, then `StbFonts.prerasterize` of 443 glyphs | **5.1 s + 16.0 s = 21.1 s** (52.2 -> 73.3 s) | **18.9 s + 1.6 s = 20.5 s** | its own thread `"OneConfig Class Preloader"`, `setDaemon(true)`, **`setPriority(1)`** (javap `ClassPreloader.init`: `iconst_1; setPriority`) | `Preloaded 2395 classes (38 missing) in 5140ms` 57.3 s, `Prerasterized 443 glyphs in 16005ms` 73.3 s. A second run at the title takes 0.9 s + 0.04 s, warm. |
| 2 | pass 1 resource load, running inside the constructor (`Reloading ResourceManager` 58.0 s; atlases 75.5 s) | about 20 s overlap (57.6 -> 78.0 s) | similar | vanilla: the `resourceLoad` executor's workers (here `WebYieldingExecutor` -> Trampoline, drained in slices) | constructor stage lines `ctor after font` 57.6 s, then `fast defaults` 78.0 s |
| 3 | `ctor after resourceManager` -> `ctor after window` (mod client entrypoints: OneConfig config, YACL, sounds, SmartSearch init) | 8.1 s (48.5 -> 56.6 s) | similar | client thread on desktop too (entrypoints) | `[26.3-web] ctor after ...` lines |
| 4 | pack extraction + offline translation notes | 4.1 s (78.0 -> 82.1 s) | about 0 after F5 | client thread | `[webmods] extracted resource pack` x4 (first start only, S8) |
| 5 | resource manager setup | 1.8 s | | client thread | |

Rows 1 and 2 overlap in time. ClassPreloader's 21 s and pass 1's work share the main thread's waits.

## 3. Where each part runs on desktop, and what Webcraft does with it

- **SmartSearch ingest:** a background thread on desktop (Default/IO dispatchers), and a background thread on Webcraft too: Kotlin's scheduler starts real `Thread`s, which Webcraft runs as interpreted fibers.
  - Nothing runs inline that should not. The 43 s is the interpreter running Lucene. It shows up as a page freeze only because the main thread is in a wait at the same time, and that wait's slices also step this thread.
  - Honest outcome: no port would keep the mod's results the same and cut this, short of making background threads faster in general (S1's "interpreted background threads", the engine's job).
  - A Web Worker is not possible: Lucene works on JVM heap objects and SmartSearch's `/smartsearch-db` files.
- **ClassPreloader, PolyCompose Warmup, PolyPlus LobbyCapture/LobbyPacks:** all `setPriority(1)` (MIN_PRIORITY) threads.
  - On desktop the OS runs them only when cores are free.
  - Webcraft stores the priority (`Thread.setPriority` keeps `_priority`) but does not use it: its stepper orders runnable fibers by recent use only. So a priority-1 warm-up thread gets the same share of a main-thread wait as the work the main thread waits on. That is the one place where Webcraft runs work differently from what the mod asks for. Recipe 296 is the port (section 4).
- **The Lithium burst:** not a desktop cost (desktop has no NPEs). Fixed by 097 + L1-220, already in b93-x.
- **PolyPlus lobby screen and level setup, mod entrypoints, pack extraction:** main/client thread on desktop too. They stay as they are.
- `ModernFix perf.thread_priorities` sets Minecraft's Util worker pool to priority 4 (javap `UtilMixin`: `iconst_4`). That is why 296 targets priority **1** only. Lowering everything below 5 would also hold back the Util workers that the resource load runs on.

## 4. Recipes

### 295 (ships): `S13\recipes\295-S13-main-thread-wait-log.json`, 2 entries, `jvm:js_translator.js`

| id | anchor (b93-14, x1) | change |
|---|---|---|
| `S13-295-main-wait-log` | the main-thread wait stepper `function Ol(e){if(!U._bgActiveFiber&&!U._bgSteppingFromMain&&U.hasBackgroundWork()){...}}` | Adds `__s13mk`/`__s13st` before it. `Ol` sets `U.__s13w=1` while it steps, and times each call. A **wait** = consecutive `Ol` calls with less than 50 ms between them, ended at the next free event-loop turn. |
| `S13-295-main-wait-per-thread` | `s+=Sa(this,h,f,l),d++,h._bgUse+=Sn()-g0+.01,` in `stepBackgroundThreads` | while `__s13w` is set, adds the slice's ms to that thread's name (marked `(priority 1)` when so) |

- **What it prints:** one line per wait over 1 s, at most 300:
  `[S13] main thread waited 43.6 s from 100.0 s (N wait steps, X s of it running background threads); main thread is waiting in: <Java method> < <caller> < ...; background threads that ran: DefaultDispatcher-worker-1 31.0 s, OneConfig Class Preloader (priority 1) 4.2 s, ...`
- **The Java stack** is taken once per wait, after 1 s, with the translator's own `tu()` (the `StackWalker` frame mapper). The scope check with `L1\tools\scope.js` confirms that the `tu` visible at `Ol` is the module-level frame mapper.
  - The helper uses `performance.now()`, not `Sn`: at `Ol`'s depth a different `Sn` (`return this._r._stride`) is in scope.
- **Cost:** one `performance.now()` and one `Map` add per stepped slice during main-thread waits. Nothing is reordered or skipped.
- **Saves:** 0 s. It names the waiter, which decides 296 and any further port.

### 296 (held, not in `recipes`): `S13\recipes-hold\296-S13-min-priority-threads-yield.json`, 1 entry

- **Where:** anchor `q.sort((x,y)=>x._bgUse-y._bgUse);` in `stepBackgroundThreads` (x1).
- **What it does, only during main-thread waits (`__s13w`):** when a normal-priority thread is runnable, a priority-1 thread runs at most one slice per 20 ms of waiting, which is about a quarter of the slices. When nothing else is runnable, it runs freely.
- **Outside main-thread waits** (timer, idle and frame-pump stepping), nothing changes. The work of every thread stays the same. Only the order changes, as an OS scheduler would order it.
- **Expected saving:** ClassPreloader takes 21 s of the 35.5 s constructor today. If the constructor waits on pass 1 or font work (normal-priority threads), its share drops from about half to about a quarter, which would be about **8-12 s off every start's constructor**. The warm-up then finishes later, in idle time. OneConfig's own `stopWarmUp` path and the second preload at the title already cope with that.
- **Why it is held:** if the main thread is ever waiting **on** a priority-1 thread, that wait gets up to about 4x longer while other threads are runnable. LobbyPacks (PolyPlus lobby datapacks) is priority 1 and sits in the menu window. Ship 296 only after a 295 line (or the profile) shows that the waits are not on `LobbyPacks`/`LobbyCapture`/`Warmup`/`Class Preloader`.

### Offline tests: `S13\tools\t_s13.js` (KiroCrew.exe as Node)

- **Recipe text (`S13\t_s13-src.txt`):** ALL PASS (8 checks). It covers:
  - the wait line's text, the stack and the per-thread split;
  - silence under 1 s and splitting on a 50 ms gap;
  - flags restored, also after a throw;
  - with 296: the priority-1 share during a wait is about a quarter, and it runs fully when it is alone;
  - no change outside main-thread waits.
- **Built translators:** section 5.

## 5. Check on the b93-14 recipe set (scratch builds under `S13\scratch`, not the Desktop)

- **Command, run from `handover`:** b93-14's plain line, output into `S13\scratch`, with `S13-long-calls\recipes` added at the end. The hold build also adds `S13-long-calls\recipes-hold`.
- **Environment:** `B93_EXTRA_PORTS=P1-pruned-injectors\ports;NET1-polyplus-connection\ports`, `B90_TAG=S13` / `S13H`.

| check | `b93-14-s13` (b93-14 + 295) | `b93-14-s13-hold` (b93-14 + 295 + 296) |
|---|---|---|
| build rc | 0 (`scratch\build.log`) | 0 (`scratch\build-hold.log`) |
| recipe entries ok / FAIL / skip | **186 / 0 / 1** (b93-14's 184 + 295's 2; skip `S1-023` as always) | **187 / 0 / 1** |
| S13 entries | `S13-295-main-wait-log` `exact x1`, `S13-295-main-wait-per-thread` `exact x1` | same + `S13-296-min-priority-yields-in-main-waits` `exact x1` |
| ports | 645 (as b93-14) | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| `t_s13.js` on the BUILT translator | ALL PASS (8), `S13\t_s13-b93-14-s13.txt`. The 296 checks there use the held recipe's text, because 296 is not in this build. | ALL PASS (8), `S13\t_s13-b93-14-s13-hold.txt`, with the built 296 text |
| file | 135,148,345 bytes, scratch only | 135,148,553 bytes, scratch only |

- Recipe sha256: 295 `9374DA551890063F152963383C1A2C61B43DE04E147C4E637C4AF5ADBF7CB8F5`. 296 (held, 20 ms version) `B90188431DC3B22BEBD95052823C317AB79CB957D9C0822354CF38711B091AED`.
- The lobby chat should add **`S13-long-calls\recipes` only**. `recipes-hold` waits for 295's data.

## 6. The offline profile run (for the conductor, when JJ is offline)

- **Script:** `S13\tools\run-profile.ps1 [-Html <preview>] [-Tag s13p1]`. It uses `S13\tools\p13-run.py`, which is CHK-b90-4's `p4-run.py` plus 3 steps, generated by `tools\mk_p13.py`:
  - `waitline:<text>:<secs>`
  - `profstart:<us>`: CDP `Profiler.enable` / `setSamplingInterval` / `start`
  - `profstop:<name>`: writes `logs\<tag>-<name>.cpuprofile`
- **Slot rules:** it goes through `locked.py`: take a slot at 7 GB or more free RAM, the newest run stops below 1-1.5 GB, and the lock events are logged. It uses a clean Chrome profile of its own and closes only that browser.
- **Jars:** all 140 jars plus the AWT stand-ins jar, as CHK-b90-4/5.
- **Two profiles at 1 ms sampling:**
  - `ctor`: from `[mods] client mixin timing:` to `Minecraft constructed in`;
  - `menu`: from there to `[minecraft-web] boot: assets` at the title.
  - The first start only, then `until:probe-ready.js` (the lobby).
- **Which build:** pass the newest preview that has 295 (the next build after this item). On b93-14 or older the run still gives the profile, but no `[S13]` lines.
- **Reading it:** `python tools\prof_top.py logs\<tag>-menu.cpuprofile 40` lists self and total time per function.
  - `stepBgFiber` is the interpreter running background threads.
  - `jvm__N` are compiled Java methods.
  - TeaVM wasm names are Webcraft's Java.
  - The `[S13]` lines in `logs\<tag>.console.log` name the Java methods in Java terms.
- **Checks done without a browser:** `py_compile` of `p13-run.py` and `prof_top.py` (rc 0), and `prof_top.py` on a 4-sample synthetic profile. The script has not run against Chrome.

## 7. Untested / limits

- No browser run:
  - 295's line has not appeared in a real page;
  - the Lithium burst being gone in b93-13 is expected from the build logs, not seen;
  - the "unnamed 10 s" part (2a row 3) is not identified.
- "The main thread is waiting during these windows" rests on two facts. Background threads only run when something steps them, and the page ran no task in that time (S11's relay evidence, S12's code reading). Which Java call waits is exactly what 295 and the profile will show.
- `shortcut:` 295 takes one Java stack per wait (after 1 s), so a wait that moves between call sites shows only its first one. Upgrade: sample the stack every 5 s if the lines show mixed waits.
- 296 changes scheduling order only. Its saving depends on what the waiter is, so it stays in `recipes-hold` until 295's data is in.
- SmartSearch (43 s cold, 11 s F5) has no port here. Its cost is the background-thread interpreter, which is an engine-wide item (S1).
