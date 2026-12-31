# LATCH1: CountDownLatch.await on Webcraft fibers (item it_e4afba82)

Written 2026-12-28 from 8:53 PM PST. `L` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LATCH1-latch-await-fibers`, `S` = `...\handover\SCN1-polyplus-lobby-3d-scene`, `H` = `...\handover`. Nothing was written to the Desktop or to `H\B39-b93-39-build`.

## 1. Why SCN1's first 811 never took effect (found offline in the b93-38 translator, `H\B38-b93-38-build\src\b38L\jvm_js_translator.js`)

- `_engine.answer(cls, sig, fn)` is `Xa`: `ne.set(cls+"."+sig, ae(fn))`, and `ae(fn)` returns a wrapper with `__isCompiled=!0` and `__direct=fn`.
- The fiber interpreter's invoke step treats a callee with `__isCompiled` as compiled code: it goes to `__s3Run(...)` / `l._callFound(...)`, and a compiled call cannot yield. The `__waits` path (`!0!==T.__waits&&(l._bgNativeDepth=1), T.apply(...)`, plus a retry on `oh` when `_retryInvoke` is set) exists only for natives (no `__isCompiled`). So an `answer()` hook can never pause a fiber, whatever flags `fn` has.
- The way Webcraft's own blocking natives work (for example `Semaphore.acquire`) is a JVM-side native class whose methods carry `__waits`. But at engine attach, `attach()` deletes every JVM native whose class the engine also has, unless it is marked `engine:!0`: `for(e of d.nativeClasses.keys())D(e)&&!0!==d.nativeClasses.get(e).engine&&a.push(e); ... d.nativeClasses.delete(t)`. Webcraft's Fabric shims, such as `Event$CompatShim` and `HudRenderCallback`, use `engine:!0`.
- So on the real page, `CountDownLatch` for mod code is the engine (TeaVM) class, and its `await` returns at once on a fiber.

## 2. Recipe 811 (rework; 810 kept as is)

- `L\recipes\811-LATCH1-countdownlatch-waits-on-fibers.json` (made by `L\tools\mk811.py`). Target `jvm:js_translator.js`. It is inserted before `Y(uc+"Semaphore",{interfaces:[Rc],methods:Tc({"<init>(I)V"(e){this._permits=0|e,this._fair=!1},`, with binds `Y`, `Tc`, `U`.
- It registers `java/util/concurrent/CountDownLatch` as a JVM-side native class with `engine:!0`, so engine attach keeps it. Webcraft's conversion table `dl` already lists `CountDownLatch` (`(I)V`, `getCount()J`) for handing such objects to the engine.
  - `<init>(I)V`: `IllegalArgumentException("count < 0")` below 0, as in the JDK.
  - `countDown()`: decrements to 0 and, at 0, wakes fibers waiting on the latch (`_bgNotifyObject`).
  - `getCount()J`, `toString()`: as in the JDK.
  - `await()V` and `await(long, TimeUnit)Z` are `__waits` natives. On a fiber, the interpreter calls them at native depth 0. While the count is above 0 they yield (`_retryInvoke` + `_bgYieldWait` on the latch's wait object), and they come back when `countDown()` reaches 0 or the wall-clock timeout ends (`false`), as on a PC.
  - On the browser main thread, which cannot block, `await` steps background threads, as `Thread.join` on the main thread does, until the count is 0 or the timeout ends (untimed await: 30 s). This is marked `shortcut:` in the code.
- One-time Console lines: `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native ...`, and the first 3 timed waits: `[mods] LATCH1: CountDownLatch.await(<ms> ms) on background thread <name> waits for countDown()`.
- `L\recipes\810-SCN1-bel-same-thread-on-fibers.json` is a byte copy of SCN1's 810.

## 3. Offline tests (node, real b93-38 runtime, javac-built classes, `L\work\t1`, results in `L\logs\node-tests.txt`)

The node runtime has no engine, so before the recipe `CountDownLatch` there is a stub (count 0).
- `l1/L2` (untimed): `await returned count=0 waitedMs=191 | countDown at count=1`. The waiter blocks until the other thread's `countDown()` about 0.2-0.3 s later.
- `l1/L1` (timed): a latch nobody counts down, `await(400 ms)` -> `false` after 410 ms. In node, `TimeUnit.SECONDS` is null, so the `5 SECONDS` case reads as 5 ms and times out; the game has the real enum.

## 4. Builds

Builder: `L\tools\split-latch1.py b34 lithium|plain` = `S\tools\split-scn1.py` with the recipe dir `L\recipes`, output in `L\build`, tag `B93-38-LATCH1`.

| page | sha256 | build |
|---|---|---|
| `L\build\webcraft-v31-preview-b93-38-latch1-lithium.html` | `C3D199DCC3D7A2C00DDC9490A87909DEB165072151212CD0A3A60B9089147929` | 368 ok / 0 FAIL / 1 skip (S1-023, known), `SCN1-810` and `LATCH1-811` exact x1, syntax ok 12 (`L\logs\build-lithium.log`) |
| `L\build\webcraft-v31-preview-b93-38-latch1.html` | `17495E838E24C1F4CC7982C6248E8641639B4660E54C46CB2C2E383995A98D63` | same (`L\logs\build-plain.log`) |

## 5. Runs (JJ's pack `testpack-jj`, only `cdn.modrinth.com` allowed, fresh profiles, slot lock, memory gate 7 GB for 60 s, stop floor 1.5 GB)

| tag | page | result | log |
|---|---|---|---|
| l1L-old811 | first v2 of 811 (no `engine:!0`) | Still `Failed to prepare ... Boolean.booleanValue() on null` at 102.5 s: engine attach had deleted the native class. I stopped it at 21:03 (it was obsolete); the lock was released by `locked.py`. | `L\run\logs\l1L-old811.*` |
| l2L | b93-38-latch1-lithium (sha256 `C3D199DC...7929`) | **Not run.** The memory gate (7 GB free for 60 s) waited from 21:09 to 22:28 and free RAM stayed at 5.8-6.75 GB the whole time (`L\run\logs\l2L.gate.txt`; llama-server about 9.2 + 3.1 GB, JJ's). I cancelled the gate at 22:28 so that a 9-minute run would not go past the 22:55 budget. No browser was started and no lock was taken. | `L\run\logs\l2L.gate.txt` |

## 6. Status and the run still needed

- Proven offline: why the first 811 could not work (section 1), and that the new natives behave correctly on the real b93-38 runtime: they wait for `countDown()` and honour the timeout (section 3). Both pages build cleanly with 810 + 811.
- **Not proven in a browser yet:** the acceptance run. Use `L\build\webcraft-v31-preview-b93-38-latch1-lithium.html`, JJ's pack, a fresh profile, `SCN_ALLOW=cdn.modrinth.com`, cold + F5. The F5 start is the cached-pack case.
  - Command: `$env:PROFILE="L\run\prof-l2L"; $env:SCN_ALLOW="cdn.modrinth.com"; python L\run\tools\memgate.py python L\run\tools\go.py l2L <page>`.
  - Expect, on both starts: `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native`, `[mods] LATCH1: CountDownLatch.await(30000 ms) on background thread DefaultDispatcher-worker-N waits for countDown()`, `Custom main menu panorama loaded from PolyPlus/panorama/alt-chaos-cubed-1.1.2`, 0 `Failed to prepare`, 0 `getTextureManager`, `cubeMapReady=1`, 3D lobby, 0 `did not load`. Then the same on the plain page.
- Risks to watch in that run:
  - Section 6 of SCN1: a fiber now really waits for a game-thread task. If the game thread were itself waiting on that fiber, it would hang until the 30 s timeout. The main-thread path steps background threads instead of blocking, which keeps such a case from freezing forever.
  - Mod code now gets the JVM-native `CountDownLatch`. A latch handed to engine code is converted by Webcraft's `dl` table into an engine copy (count copied, not shared). I found no engine API in PolyPlus's path that takes a latch.
  - The untimed `await()` on the browser main thread gives up after 30 s (shortcut, logged in the code).
- `L\run\tools\locked.py` here has the slot-1 stop floor raised from 1.0 to 1.5 GB (conductor rule).

## 7. 811 v3 (2026-12-29, 9:41-11:10 AM PST): why 811 v2 did nothing in b93-40, and the fix

Offline only. No browser was opened, nothing on the Desktop or in `H\B40-b93-40-build` was written (both were only read).

### Evidence

`H\T40S-b93-40-test\logs\t40L.console.log` (b93-40 Lithium, JJ's pack, cold):
- 810 works: `[mods] SCN1: isSameThread() on background thread DefaultDispatcher-worker-5 -> false` and `execute() ... queued` at 76.6 s;
- then `Failed to prepare the custom main menu panorama [java/lang/NullPointerException: Cannot invoke java/lang/Boolean.booleanValue()Z on null]`, with 0 `[mods] LATCH1` lines.

The first `new CountDownLatch(...)` from mod code never reached 811's native `<init>`, which logs `[mods] LATCH1: CountDownLatch runs as ...` once. So the native class was gone at runtime: the same shape as l1L-old811.

### The 810/811 apply order is not the cause

`H\B40-b93-40-build\logs\diff40-lithium.txt` shows that b93-40's translator equals my `b93-38-latch1` translator (tag-normalised), and that 810's replacement is there once. My extraction below finds 811 v2's replacement exactly once in both Desktop b93-40 pages. 811 is in the page exactly as I wrote it, so the fault is in 811 itself.

### Cause (in the b93-40 translator)

1. 811 v2 registered the class with the native-table helper `Y(name, def)` (the one Semaphore uses). `Y` builds a **new** def `{superName, isInterface, interfaces, fields, staticFields, methods, staticMethods, ctor}` and calls `U.registerNativeClass` with it. The `engine:!0` I had put in the def is **dropped**.
2. `registerNativeClass` does not copy `engine` to the stored class entry anyway. The stored entry is a fresh `{name, superName, ..., methods, ...}`. `engine` is read only at registration time, through `this._engine.owns(o)&&!0!==u.engine`, which matters only once an engine exists.
3. At engine attach (the `attach(e)` of the engine module), Webcraft runs `for(e of d.nativeClasses.keys())D(e)&&!0!==d.nativeClasses.get(e).engine&&a.push(e);for(t of a)d.nativeClasses.delete(t)`. That deletes every JVM-side native of an engine-owned class whose **stored entry** lacks `engine===true`.
   - `java/util/concurrent/CountDownLatch` is engine-owned, and 811's entry had no `engine`, so it was deleted.
   - Mod code then got the engine latch, whose `await` returns at once on a fiber. Result: `result.get()==null` and the Boolean NPE.
   - My SCN1/LATCH1 node tests could not see this, because node has no engine and no attach.

### Fix: 811 v3

- File: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LATCH1-latch-await-fibers\recipes\811-LATCH1-countdownlatch-waits-on-fibers.json`, sha256 `A5682AD955D8F8CCB08582A992695F94A8662F710D2FB553C2C14F4470F881A0`, made by `L\tools\mk811.py`.
  - Same id, anchor (the Semaphore table entry) and binds as v2; still 1 entry, `exact x1`.
  - Byte copy for builds: `L\r811v3\` (that folder holds only 811, so a `--recipes` glob over it does not pull in 810 twice).
  - v2 is kept for reference as `L\logs\811-v2-as-in-b93-40.json` and `L\tools\mk811-v2.py`.
- The one change from v2: the class is registered with `U.registerNativeClass(uc+"CountDownLatch", {engine:!0, methods:...})`, and **`engine=!0` is then set on the entry it returns**. The wrapper `(function(latchDef){latchDef&&(latchDef.engine=!0)})(...)` does this.
  - The attach filter now keeps the class.
  - After attach, `registerNativeClass` would also accept it, because `u.engine` is passed.
- All latch behaviour is unchanged from v2 (sections 2-3): `__waits` `await()` / `await(long, TimeUnit)` yield the fiber until `countDown()` reaches 0 or the timeout ends, and `countDown()` wakes the waiters. Nothing is switched off, and PolyPlus is unchanged.
- 810 is unchanged (byte copy of SCN1's).

### Node test against the real b93-40 page translators

- Test: `L\work\t2\t811-b40.js <translator> L\work\t1\out`, run with KiroCrew.exe and `ELECTRON_RUN_AS_NODE=1`. Output: `L\logs\t811-b40.txt`.
- Translators:
  - `L\tools\x40.py` read the two Desktop b93-40 pages (read only) and wrote their `jvm:js_translator` (`b40L-translator.js`, `b40P-translator.js`). It also wrote the same text with v2's 811 replacement swapped for v3's (`*-v3-translator.js`, asserted once).
  - `L\tools\xv3.py` extracted the translators of the built v3 pages (`v3L/v3P-page-translator.js`).
- Each run builds the real runtime (`createRuntime`) and checks four things:
  1. the attach-filter text is in that translator (1 time each);
  2. `CountDownLatch` is a native with `__waits` awaits;
  3. it **survives the attach filter**. The filter predicate is applied with "engine owns the class" = true, which holds for `java/util/concurrent/*`; the real engine attach is not run in node;
  4. behaviour (`l1/L2`): a fiber's `await()` waits for another thread's `countDown()`.

| translator | native present, `__waits` | survives attach (`entry.engine`) | await waits for countDown | result |
|---|---|---|---|---|
| Desktop b93-40 Lithium (as tested, 811 v2) | ok | **FAIL (undefined)** | ok (waited 184 ms) | **FAIL**, matches t40L |
| Desktop b93-40 plain (811 v2) | ok | **FAIL (undefined)** | ok (191 ms) | **FAIL** |
| b93-40 Lithium with v3 swapped in | ok | ok (true) | ok (186 ms) | PASS |
| b93-40 plain with v3 swapped in | ok | ok (true) | ok (190 ms) | PASS |
| built `b93-40-latch1v3-lithium` page | ok | ok (true) | ok | PASS |
| built `b93-40-latch1v3` (plain) page | ok | ok (true) | ok | PASS |

### Pages

| page | sha256 |
|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html` (tested by T40S, read only) | `7C407A48D3A3F75797510DAF7FE807A18264F154104F2ADE0437DE4CA6368F66` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html` (read only) | `27E453492D5F6CE98FF473B6EED2BFEB9FB3001C9CC6DFB4E7EBAAA1FAFE61A1` |
| **`L\build\webcraft-v31-preview-b93-40-latch1v3-lithium.html`** (= b93-40's line with 811 v3) | `899D5BDB8F7ABFDB1272914463AF7C15470DA5323293CD1719AB43CA8B2C1C2F` |
| **`L\build\webcraft-v31-preview-b93-40-latch1v3.html`** | `2B04CFB189B4509446D4699174177E57739CBCBE20D4084C63A7AAC696B794E7` |

- Builder: `L\tools\split-b40-l1v3.py b34 lithium|plain`, a copy of `H\B40-b93-40-build\tools\split-b40.py` with only the r811 dir (`L\r811v3`), the output dir/name and the tag (`B93-40-L1V3`) changed, each asserted once.
- Logs `L\logs\build-b40v3-*.log`: **381 ok / 0 FAIL / 1 skip (S1-023, known)**, `SCN1-810` and `LATCH1-811` `exact x1`, `315 of 382 recipes keyed`, `syntax check: ok 12 scripts`. Same counts as b93-40.
- For the next build: replace `B40\inputs\r811\811-...json` with the v3 file. It has the same file name and id.

### Not checked, risks

- No browser run (by instruction). Node has no TeaVM engine, so the node test applies the attach filter's own predicate instead of running `attach`. It is still unproven in a browser that, once the native is kept, mod code resolves `CountDownLatch` to it rather than to the engine class. Webcraft's Fabric shims that use `engine:!0` work this way.
- Browser checks for the next test: `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native`, `[mods] LATCH1: CountDownLatch.await(30000 ms) on background thread DefaultDispatcher-worker-N waits for countDown()`, `Custom main menu panorama loaded from PolyPlus/panorama/alt-chaos-cubed-1.1.2`, 0 `Failed to prepare`, 0 `getTextureManager`, `cubeMapReady=1`, on cold start and F5.
- Now that engine attach keeps the native latch, **every** mod's `CountDownLatch` is the fiber-aware one. That is the intended PC behaviour, but it is new. Watch for about 30 s freezes: a fiber waiting on a game-thread task while the game thread waits on that fiber; the main-thread path gives up after 30 s. A latch passed into engine code is converted to an engine copy (count copied, not shared).
