# ENG2: FB5 fix C made fail-safe, I6 back-out case run, ENG1 stage updated (item it_72090cdf)

Written 2026-12-28, 12:51 to 1:20 PM PST. `G` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG2-fb5-failsafe`, `E` = `...\handover\ENG1-engine-patch-stage`, `F5` = `...\handover\FB5-chop-frame-locals`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.

Offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run. FB5, FB1, FB2 and `SRC` were only read. Nothing went to the Desktop. No mixin was switched off, no hook was skipped, and no `require=0` was used.

## 0. Result

1. **F3, the browser JVM question.** Mixin and WebMixin do not run under TeaVM. `mixin-classes.zip` (page chunk `p-engine-mixins`) holds class files, and Webcraft's JVM translator (`SRC\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js`) runs them in the browser.
   - **Source:** `Field.set` (translator line 15150) checks only the auth-protected members. For an instance field it calls `rt.putField` (line 55706), which writes the object property and has **no final check**. The only "final" rule in the translator (line 80095) is for static fields of engine classes, and `frames` is an instance field of a translated class. `setAccessible` (line 14869) only sets a flag.
   - **Run:** `G\work\tvm` is a class shaped like `ClassInfo.Method` (a `private final List` set in the constructor, a private builder, a public getter). It was run inside the real b93 translator and bridge with KiroCrew.exe as Node, with 20,000 getter calls before and after the write. Log: `G\logs\translator-final-field.txt`:
     ```
     translator sha256 17e6f1f16ee5b04b
     result: final=true before=[port] fresh=[mojang] getterAfter=[mojang] sameObject=true warm=20000 warm2=120000
     ```
   - So the final-field write works in the translator, and no rewrite away from reflection was needed. A non-reflective path was also checked and does not exist: `FrameData`'s constructor is package-private, `gatherFrames` is private, and `frames` has no setter (javap of sponge-mixin 0.17.5). Any form of fix C needs reflection.
2. **F3, the failure path is now explicit and safe** (section 1). C works in two steps.
   - It first builds all new frame lists. If that fails, nothing has been changed.
   - It then writes each list and reads it back through `getFrames()`.
   - On any `Exception` or `LinkageError`, the class gets back the metadata Mixin read first. One line is logged at level 1, which the page prints as `Mixin: ...`. C then stays off for the rest of the session, so the transform goes on as the original WebMixin would. The transform itself never fails because of C.
   - FB5's `throw new IllegalStateException` is gone. Under FB5, that exception escaped `transform`, which catches only `Error`, so the whole class would have failed.
3. **Harness results equal FB5's** (section 2). New C against FB5's `c`: 0 of 107 class/side runs differ. With FB2 against FB5's `c-fb2`: 0 differ. The engine-patch class itself gives the same results as the harness copy.
4. **I6 has now been run.** FB2's ServerLevel port with the **original** WebMixin class (ENG1's compile of `SRC`, which matches the b93 zip 12/12): ServerLevel `failures=0 restored=null` on client and server. Compared with FB5's `stock-fb2` and `c-fb2`: 0 of 107 differ. **Backing out FB5 alone is safe**, and FB2 keeps its effect.
5. **The mutants show the fallback.** Gather throws, write throws half way, write has no effect, and log throws: each gives 0 differences from FB5's `stock` (pre-FB5) on all 38 retry runs. One mutant throws on a later retry, after a successful rebuild. It puts all 189 methods back, but the decision made on the earlier, correct retry stands (section 3).
6. **ENG1 stage updated.** Changed: `E\src\scripts\mod_engine\mixin\WebMixin.java`, `E\patches\ENG1-engine.patch` and `E\BUILD.md`. The other 8 file sections of the patch are byte-identical to ENG1's. javac and the checkout check pass (section 4).

## 1. The new fix C (engine patch)

The full file is `G\patches\WebMixin.java`, and the diff against `SRC` is `G\patches\WebMixin-FB5-ENG2.diff`. Core, as staged in `E\src`:
```java
private static final Map<String, byte[]> FRAMES_FROM = new HashMap<>();
private static final Map<String, Map<ClassInfo.Method, Object>> FRAMES_FIRST = new HashMap<>();
private static boolean framesOff;

private static void framesFrom(String name, byte[] bytes) {
    if (framesOff || FRAMES_FROM.get(name) == bytes) return;
    FRAMES_FROM.put(name, bytes);
    // step 1: forName, read bytes (same flags as ClassInfo.forName), gatherFrames for every own method -> lists only
    ...  } catch (Exception | LinkageError e) { framesFailed(name, e); return; }
    // step 2: remember the first metadata of each method once, frames.set, then check getFrames() == new list
    ...  } catch (Exception | LinkageError e) { framesFailed(name, e); }
}
private static void framesFailed(String name, Throwable error) {
    framesOff = true;                       // pre-FB5 behaviour for every later apply
    // put back FRAMES_FIRST[name] (the metadata Mixin read first) via frames.set; count how many
    host.log(1, "Mixin frame metadata could not be rebuilt for " + name + " (" + error + "); " + back + " of "
        + first.size() + " method(s) put back, and every class now keeps the frame metadata Mixin read first", null);
}   // the log call is itself in try/catch(RuntimeException)
```
- **Log level.** The page's `JsHost.log` (translator line 83465) prints only `level<=1`, or level 2 together with an error. A level-2 line with no error would never reach the Console, so the level is 1.
- **When it succeeds,** each `frames` is set to `gatherFrames(m)` of the bytes about to be woven, as in FB5.
- **Memory.** `FRAMES_FIRST` is filled only for classes whose bytes change, which means retried classes. It holds their first frame lists.
- **What is caught.** `VirtualMachineError` (out of memory, stack overflow) is not caught. It reaches `transform`'s `catch (Error)` the same way any error in Mixin would.

## 2. Harness runs, raw output

The runner is `G\tools\runall.ps1`. It calls `G\tools\run5-eng2.py`, which is FB5's runner with FB5's inputs read in place and output to `G\work\h5`. The FB2 overlays are the 3 port classes and 3 mod entries from FB5's `c-fb2` overlay lines. The comparer is `G\tools\cmp5-eng2.py`, FB5's `cmp5.py` with full-path tags and `--no-culprits` for engine-class runs.
- **Harness copy.** `G\tools\src\...\WebMixin.java` is the engine code plus FB5's truth/broken flags, the `[FB5 frames]` print, and the `-Deng2.fail=` mutant switches.
- **Engine class.** `ep-*` tags run the compiled class via `FB5_CPFIRST`: `G\work\runner-eng2` for the new C, `E\work\runner-orig` for the original.

```
c2 rc=0 runs=107 53s
c2-fb2 rc=0 runs=107 55s
ep-c2 rc=0 runs=107 56s
ep-c2-fb2 rc=0 runs=107 54s
ep-orig rc=0 runs=107 55s
ep-orig-fb2 rc=0 runs=107 54s
mut-gather/set/noeffect/second/log rc=0 runs=38 each, 20-21s
c2: runs=107 exit0=107 failures>0=17 restored-nonnull=38
c2-fb2: runs=107 exit0=107 failures>0=15 restored-nonnull=30
ep-c2: runs=107 exit0=107 failures>0=17 restored-nonnull=38
ep-c2-fb2: runs=107 exit0=107 failures>0=15 restored-nonnull=30
ep-orig: runs=107 exit0=107 failures>0=15 restored-nonnull=38
ep-orig-fb2: runs=107 exit0=107 failures>0=15 restored-nonnull=30
```
The `failures>0` lines are the existing failures from b93-32. The only change in count is ServerLevel client and server under C without FB2 (17 against 15), as FB5 found.

Comparisons (`G\logs\cmp-*.txt`, last line of each):
```
cmp-fb5c-c2               classes/sides that differ: 0      <- new C == FB5's C (107 runs, results, [FAILED], culprits, woven bodies)
cmp-fb5stock-c2           classes/sides that differ: 2      <- ServerLevel client/server only, the same 2 FB5 reported
cmp-fb5cfb2-c2fb2         classes/sides that differ: 0      <- with FB2: == FB5's c-fb2
cmp-fb5stockfb2-c2fb2     classes/sides that differ: 0      <- with FB2, C changes nothing (as FB5)
cmp-eporig-epc2           classes/sides that differ: 2      <- engine classes: ServerLevel only
cmp-eporigfb2-epc2fb2     classes/sides that differ: 0
cmp-c2-epc2               classes/sides that differ: 6      <- ChunkMap, Brain, StateDefinition: restored list ORDER only
```
- **About `cmp-c2-epc2`.** A set comparison of the `restored=` lists gives `c2 vs ep-c2 restored sets differing: 0` and `stock vs ep-orig restored sets differing: 0`. Neither file has a `method differs` line. So the harness copy and the engine class list the same methods in a different order, and the woven code is the same. FB5 saw the same order effect for Brain.
- **About the retry count.** FB5's `run-stock.txt` has **38** class/side lines with `restored=[...]` (27 classes; list in `G\tools\classes-retry.txt`). FB5's text says 37, and all 38 are covered here.

### I6: FB2 ServerLevel + ORIGINAL WebMixin (`G\logs\run-ep-orig-fb2.txt`)
```
ep-orig-fb2 net.minecraft.server.level.ServerLevel client exit 0 [result] transformed=true failures=0 restored=null
ep-orig-fb2 net.minecraft.server.level.ServerLevel server exit 0 [result] transformed=true failures=0 restored=null
ep-orig-fb2 net.minecraft.world.entity.LivingEntity client/server ... failures=0 restored=null
ep-orig-fb2 net.minecraft.server.level.ChunkMap client/server ... failures=0 restored=null
ep-orig-fb2 net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator client/server ... failures=0 restored=null
cmp-I6-fb5stockfb2-eporigfb2   classes/sides that differ: 0
cmp-I6-fb5cfb2-eporigfb2       classes/sides that differ: 0
```
With FB2's port classes, ServerLevel no longer retries, so FB5 has nothing to change. FB2 shipped without FB5 gives exactly what FB2 + FB5 gives.

## 3. Mutants (`G\logs\mutant-lines.txt`, `cmp-mut*-fb5stock.txt`)

```
mut-gather: runs=38 runs-with-failsafe-line=38 max-lines-per-run=1 [FB5 frames]-lines=0     cmp vs FB5 stock: 0
mut-set: runs=38 runs-with-failsafe-line=38 max-lines-per-run=1 [FB5 frames]-lines=0        cmp vs FB5 stock: 0
mut-noeffect: runs=38 runs-with-failsafe-line=38 max-lines-per-run=1 [FB5 frames]-lines=0   cmp vs FB5 stock: 0
mut-log: runs=38 runs-with-failsafe-line=0 max-lines-per-run=0 [FB5 frames]-lines=0         cmp vs FB5 stock: 0
mut-second: runs=38 runs-with-failsafe-line=15 max-lines-per-run=1 [FB5 frames]-lines=38    cmp vs FB5 stock: 2 (ServerLevel)
--- mut-set ServerLevel-server
  [log 1] Mixin frame metadata could not be rebuilt for net.minecraft.server.level.ServerLevel (java.lang.IllegalAccessException: ENG2 mutant: final field write refused half way); 95 of 95 method(s) put back, and every class now keeps the frame metadata Mixin read first
  [result] transformed=true failures=0 restored=[explode(...)V]          <- the pre-FB5 (b93-32) result
--- mut-noeffect ServerLevel-server
  [log 1] ... (java.lang.IllegalStateException: ClassInfo.Method.frames kept its old value); 1 of 1 method(s) put back, ...
--- mut-gather ServerLevel-server
  [log 1] ... (java.lang.reflect.InaccessibleObjectException: ENG2 mutant: gatherFrames refused); 0 of 0 method(s) put back, ...
--- mut-second ServerLevel-server
  [FB5 frames] net.minecraft.server.level.ServerLevel: frame metadata of 189 method(s) rebuilt from the bytes being woven
  [log 1] ... (java.lang.IllegalAccessException: ENG2 mutant: final field write refused on a later retry); 189 of 189 method(s) put back, ...
  [result] transformed=true failures=1 restored=[]
```
- **The mutants that fail at once** (`gather`, `set`, `noeffect`, `log`) each give the original WebMixin's results exactly, with one line per run. `log` checks that a throwing host log does not fail the transform.
- **`second` (a failure after a successful rebuild).** The metadata is put back, and later applies use pre-FB5 metadata. The earlier retry already ran with correct metadata and left out the Lithium mixin, and that decision stands. ServerLevel therefore ends as with C, not as b93-32. Each attempt that ran is internally consistent. The other 13 runs that printed the line, and the 23 runs that never rebuilt twice, give pre-FB5 results.
- **With FB2 in place, this case cannot change anything.** ServerLevel does not retry at all, and the other 37 retries give identical results with or without C.

## 4. Stage update, javac, files

- **Backups before any change:** `G\backup\WebMixin.java.ENG1` (`3925BE98...`), `ENG1-engine.patch.ENG1` (`56FC76CE...A528`) and `BUILD.md.ENG1`.
- **The patch** was regenerated with `git -C E\src diff`. Section check against the old patch: `same` for all 8 non-WebMixin files, `CHANGED scripts/mod_engine/mixin/WebMixin.java`.

| file | bytes | sha256 |
|---|---|---|
| `E\src\scripts\mod_engine\mixin\WebMixin.java` (= `G\patches\WebMixin.java`) | 14,032 | `201532557E644192E45A66A614B75D4CDEB767100DBE3E004DB2D4062C1B5249` |
| `E\patches\ENG1-engine.patch` | 60,888 | `2047D3C0928E0196E148AB55FD7AF43E62A06C91021766AADC65D5A14AC2BB6C` |
| `G\patches\WebMixin-FB5-ENG2.diff` (against `SRC`'s `2611D77E...FBD7`) | 5,335 | `96194485C6683CCAE3C83F12AE50C8B130DF68973158FAD2BE95BE61972407FF` |
| `G\work\runner-eng2\...\WebMixin.class` | 14,344 | `42BBA8C98DF554B5...` |

- **javac,** the way `prepare.py` compiles the runner (`G\logs\javac-runner-eng2.txt`): `--release 21 -proc:none` with `menv\mixinlibs` (`asm-*`, `sponge-mixin-*`, `mixinextras-*`), all 6 sources in `scripts\mod_engine\mixin`, JDK 25. Result: `engine javac rc 0`. 10 of 12 classes are byte-identical to ENG1's `runner-stage`. `WebMixin.class` is new. `WebMixin$Errors.class` differs only in `LineNumberTable` (javap -v compare).
- **Build-script check** (`G\logs\checkout-check.txt`): `worktree ...\ENG1-engine-patch-stage\src holds ENG1-engine.patch`.
- **BUILD.md** got three changes:
  - the new patch size and sha256, plus an ENG2 note;
  - check 2 now compares against `G\work\runner-eng2`;
  - the browser-test list now expects **0** `Mixin: Mixin frame metadata could not be rebuilt for ...` lines. If one appears, back out FB5 alone by restoring `SRC`'s WebMixin; I6 shows that is safe.

## 5. Not checked, risks

- **No browser run.** The translator check used `SRC`'s translator (sha256 `17e6f1f16ee5b04b...`) in Node. Page recipes that patch the translator (for example 600) were not applied. None of the recipes read touches `Field.set` or `putField`, but that was not checked one by one.
- **Not run in the translator:** Mixin's own `ClassInfo.Method`. The probe class has the same field and method shape.
- **Left as is from FB5:** `FRAMES_FROM` keeps the last byte array of every class that passes through `transform` for the whole session. This was not measured. It could be dropped at the end of `transform` without changing any result.
- **Not covered:** a failure after a successful rebuild keeps decisions already made (section 3). The only class where that changes a result is ServerLevel without FB2, and FB2 ships in the same stock.
