# S5 hand-over: start-up speed round 5 (fix work only; no browser runs while JJ is online)

History: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S4-startup-speed\HANDOVER.md` (4x table, 140, 150, the reload analysis). Not repeated here.

Paths:
- `S1W` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1`
- `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`
- `B88` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src`, a clone of github.com/chiikabu/webcraft at `13d9d33` (Release 26.3.3-beta.88)

## 1. Webcraft's own second resource reload: the real cause, and fix 160
**S4's reading was incomplete.** Webcraft selects the 4 extracted asset packs (`__mcweb_mod_{iris,sodium,sodium-extra,sodium-shadowy-path-blocks}_assets.zip`) while the first load runs, then reloads at the title. That only repeats on every start because **the selection is never saved**:
- Every 4x log has `Failed to save options ... NullPointerException`: at 179 s (Minecraft constructor), 267 s and 320 s (when Webcraft selects the packs), and 580 s (after the second reload).
- The warm profile `S1W\prof\t4c6a` (3 starts) has the 4 pack zips under `/resourcepacks/` in IndexedDB, and 99 keys in all, but **no `/options.txt`**.
- So every start begins without the packs, and Webcraft reloads everything again. JJ's own game settings (video, keys, packs) are lost on every reload of the page too.

**Where the NPE is.** The trace is wasm offsets. I mapped them on the engine wasm (`p-engine-wasm`, 63 MB) with a small reader (`S1W\tools\wasmdis.py`). Each method body starts with a hook check that carries its method number, and the engine table (`p-engine-table`) gives the names:
- `52180039` is `Options$3.writePrefix(String)`: `struct.get` of a field, `br_on_non_null`, else throw NPE.
- `50707555` is `Options$3.lambda$process$1`.
- The caller is the JS trampoline `t_SLL_V_0`.
- javap of the real 26.3 `Options$3` (from `webcraft-U1\mcdir\versions\26.3\26.3.jar`) shows `writePrefix` does `getfield val$writer`.

**Why `val$writer` is null in the engine.**
- `Options.save()` runs here in JS, because seven mods put mixins on it (OneConfig, PolySprint, Language Reload, Polydium x3, remember-my-txt). Fabric's `GameOptionsWriteVisitorMixin` changes `Options$3.process(..)`.
- So the `PrintWriter` is JavaScript's own. Its type does not cross to the engine (`crosses()`), and the engine refuses it in its field.
- The translator then keeps the value here and calls `hold(cn, name)` (beta.88 `minecraft-web-jvm-translator.js`, `accessor()` and `hold()`). `hold` redirects only the readers that `port/readers.json` lists.
- `readers.json` has no entry for `Options$3.val$writer`. I checked the decoded class pack: it lists `Options.GSON` and `Options.optionsFile`, nothing for `Options$3`. So `writePrefix` stays in wasm and reads the engine's empty field.
- A second hole is in the same accessor: when the engine exports no setter for a field, the setter was `function(){}`, and the value was dropped without a trace.

**Fix 160** (`S1W\recipes5\160-S5-held-field-readers.json`, generator `S1W\tools\mk160.py`; beta.88 source patch `source\160-held-field-readers.beta88.patch` in this folder):
- When `readers.json` has no entry, `hold()` finds the readers itself.
  - It scans the field's nest: the top-level class and the classes inside it, which is where a synthetic `val$`/`this$0` field is read.
  - It looks for `getfield`/`getstatic` of that field, using a JVMS instruction-length walk, and redirects those methods to run here.
  - For `Options$3.val$writer` that is `writePrefix` and the 6 `process` methods.
  - It logs `[S5-160] ... readers in its nest: ...` (in beta.88: through the translator's `log`).
- A field with no engine setter now keeps a JavaScript value here and holds the field, the same as a refused value. An engine value with a setter goes to the engine as before.
- shortcut: a non-private field read from an unrelated class is not found by the nest scan. Upgrade path: list such a field in `port/readers.json`.
- Mod behaviour is unchanged: the same mixins run, and `options.txt` is written by the same code with the same content.

**Expected effect.**
- `options.txt` is saved, with the 4 packs in `resourcePacks`.
- On the next (warm) start Minecraft's first load already has them, and `syncExtractedResourcePacksInRepo` finds nothing to change, so no second reload. At 4x on c6 that is the ~240 s between menu and usable.
- A first-ever (cold) start still reloads once, because the packs are extracted during that start.
- S4's proposed WebMods change (select the packs before the first load) is no longer needed, so I did not make it: Webcraft's own pack flow stays as it is.

**Checks (no browser):**
- **Unit**, `S1W\tools\t160.js` on the real 26.3 Options nest (8 class files), run with KiroCrew.exe as Node. Result: `ALL PASS`.
  - The instruction walker covers 5593 instructions with no overrun.
  - The readers of `Options$3.val$writer` found by the scan equal javap's getfield list (`S1W\s5\want160.py`): 7 methods.
  - An unknown field gives `undefined` (old behaviour).
  - Accessor cases: no setter keeps the value and holds; a refused value is kept and held; an engine value with a setter goes to the engine and nothing is held.
- **Static, beta.70:** `OUT\S1-c8.html` (c6 + 150 + 160). All 3 parts of 160 applied exact x1, the syntax check passed for 9 scripts, and in the built translator:
  - the helpers sit in the same scope as `Bt` (hold);
  - `Bt` now reads `Ft(t)||S5r(t)`;
  - the names the scan uses (`$` class map, `Y` isJdk, `yt` classDef) are the ones `Bt` itself uses.
- **Static, beta.88:** the patch passes `node --check` (KiroCrew Node 24.22). The 33 `scripts/mod_engine/*.test.mjs` files that load the translator give **254 pass / 1 fail, the same as the unpatched tree**. The one failure is `run_packs.test.mjs` in both runs. Results: `S1W\s5\b88-tests-before.txt` and `b88-tests-after.txt`.
- Not run: a browser start. Proof wanted once allowed: no `Failed to save options`, an `/options.txt` key in IndexedDB, one `Reloading ResourceManager` on a warm start, the same final pack list, and the same 12 atlas sizes as c6.

## 2. Recipe 150 (timed `Semaphore.tryAcquire`): static checks
- In `S1-c8` both timed entries sit in the same `Semaphore` method table as S2 080's `acquire`/`release`. `release()` notifies `this._s2wait`, which 150 waits on. `Z` in that table is the runtime (080 calls `Z._bgYieldWait` there).
- Unit test `S1W\tools\t150.js`: ALL PASS (from S4).
- beta.88 still has the old behaviour: `"tryAcquire(JLjava/util/concurrent/TimeUnit;)Z"(){return _semTry.call(this,1);}` (line 18580) returns at once. So 150 is still needed there.

## 3. Upstream #148 against 033, 130, 131, 150 (read: github.com/chiikabu/webcraft/pull/148, commit b3cfa40)
- What #148 does for background threads: inside `stepTrip()` (the step-limit check of long-running compiled code on the main thread) it now calls `rt.stepBackgroundThreads(4)`. If nothing ran, it moves the virtual clock up to 250 ms to the next sleeper. This fixes main-thread spin-waits such as Xaero's `waitForLoadingToFinish`.
- **033 (page timer):** partly overlapping. Both step background threads when the main thread does not. #148 only helps while the main thread is inside a long compiled loop. At an idle lobby or menu, the case of the OneConfig save, there is no such loop, so 033 is still needed. Running both is safe: both check `_bgSteppingFromMain`/`_bgActiveFiber`, and #148 adds `_bgSteppingInSpin`.
- **130 (least-recent-use order):** no overlap. beta.88's `stepBackgroundThreads` still moves `_bgRoundRobinIdx` by one per call (line 52203), so 130 still applies.
- **131 (idle-time steps):** no overlap. beta.88 has no `requestIdleCallback`.
- **150:** no overlap (see 2). S2 080 and 081 are also still needed: beta.88's `acquireUninterruptibly()` only decrements (line 18578), and `onSpinWait` is `_NOOP`.
- #148's field inline-cache change (`ic.any===1` reads/writes `obj[ic.n]` first) touches the same objects as 160's held slots. 160 keeps held values under the accessor's own slot (`"\x02"+id` in beta.88, the id string in beta.70), not under the field name, so the two do not collide. The beta.88 tests above include #148's `spin_yield_and_map_perf.test.mjs`, and it passes with 160.

## 4. Full-speed background plan: the first step
- **Plan item 3 (a bigger idle share) is already in effect.** Reading 131 again: its loop calls `stepBackgroundThreads(min(10, left-1))` until `timeRemaining()` is at or below 1.5 ms. So it already uses all the idle time the browser reports, and a separate step adds nothing.
- **The first remaining step is plan item 1 (more compiled leaves).** Its safe first part is to measure which methods hold the background time, before widening any proof. S3's test-only sampler (`S1W\recipes-test\991-*` fiber sampler) does that.
- I traced the case I have frames for, OneConfig's Lucene search index on a DefaultDispatcher worker (`LZ4.decompress < ... < StoredFields.document`):
  - its leaf proof stops at the I/O path (`BufferedIndexInput.readByte > refill > readInternal`), whose natives take a `ByteBuffer`;
  - S3 100 refuses natives with object parameters outside its value-type list (`__s3ARG`);
  - widening that list is the likely first code change, but only after the sampler confirms it on a 140-jar run.
- Queued with the 4x run: one 140-jar lobby run of c8 with 991, then the `__s3ARG` change if the sampler shows I/O-bound leaves.

## 5. Queued 4x timings (start only when JJ is offline)
- `S1W\chain-t4c8.ps1`: `OUT\S1-c8.html` (= c6 + 150 + 160), 1 cold + 2 warm on one fresh profile, one lock hold per start with s1_lock's 2-minute gap.
- After the runs it writes `S1W\logs\chain-t4c8.check.txt`, with the reload count, the failed saves and the `[S5-160]` lines per start.
- Compare with the S4 table, c6: cold 742 menu / 999 usable; warm mean 569 / 885; menu to usable 256 s.

## Shipped in S5
- `ready-held-field-readers.txt` in this folder: recipe 160 (beta.70) and `source\160-held-field-readers.beta88.patch` (beta.88).
- 150 is unchanged since S4 (ready file in the S4 folder).
- Not shipped: a full-speed code change (measurement first, see 4).
