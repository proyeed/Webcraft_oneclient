# S6 hand-over: start-up speed round 6 (static only: no browser runs, JJ is the only tester)

History: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S5-startup-speed\HANDOVER.md` and the S4/S3 hand-overs it links.

Paths:
- `S1W` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1`
- `B88` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88`
- `WT` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-s6`: a git worktree of 13d9d33, with B88's `source\B88-source-13d9d33.patch` committed as `18c1aed`, then my changes.

New recipes are numbered 180, 181 and 182 (no clash with 160, 161, 162 or 170).

## 1. Where a start spends its time (ranked), as it stands in b88-2
Source: my 4x-throttled 140-jar runs of c6 (`S1W\logs\t4c6-*`), the closest measured build to b88-2. It has every start-up recipe b88-2 has except 160.
Full-speed numbers are about a quarter of the 4x ones. That is how S1-S2 compared 1x and 4x on my PC; JJ's PC may be slower.
"Every start" means every start, including a second start of the same build.
"Cold" means the first start after the mod jars or the engine change, when the Mixin cache is empty.

| # | Step | What JJ sees | When | 4x warm | 4x cold | ~1x |
|---|---|---|---|---|---|---|
| **A** | **Before Minecraft starts (Webcraft's own loader)** | Webcraft's loader screen | | **119 s** | **315 s** | 30-80 s |
| A1 | Mixin apply: weaving 1290 client target classes (`client mixin timing ... apply=`) | loader | every start; reuses 933/1290 when warm | 61 s | 194 s | 15-50 s |
| A2 | Mixin setup: Sponge reads 334 configs, prepares every mixin, runs mod plugins (`setup=`) | loader | every start | 25 s | 53 s | 6-13 s |
| A3 | Opening the HTML parts, the engine, saved converted code, jar reading | loader | every start | ~20 s | ~35 s | 5-9 s |
| A4 | Server-side Mixin in the integrated-server worker (overlaps with A1) | loader | every start | 5 s | 11 s | 1-3 s |
| **B** | **First resource load (atlases, sounds, models)** | OneClient/Better Screens loading bar | every start | **135 s** | **152 s** | ~35 s |
| **C** | **PolyPlus lobby scene build** | loading bar, then the lobby | every start | **143 s** | **150 s** | ~36 s |
| C1 | of it: Lithium block-state cache init (`BlockInfoInitializer`) | loading bar | every start | 94-138 s | 94 s | 19-35 s |
| **D** | **Webcraft's second resource reload** (adds the 4 extracted mod asset packs) | a second (Mojang) loading screen after the bar | with 160 in b88-2: only the first start ever; owned by A11 now | 238 s | 238 s | ~60 s |
| E | Lazy shader warm-up after the title | small stutter | every start | 7 s | 7 s | 2 s |

Notes on the rows:
- **A is what JJ notices most, and it is mostly Mixin (A1 + A2 = 86 of 119 s warm, 247 of 315 s cold).**
  - The incremental Mixin cache (`v16:` key: engine table/classes/mixins packs + side) survives a new preview, so a warm start reuses 933 of 1290 targets.
  - The **translator's converted-code cache** is keyed by the build's recipe hash (`@@CACHE_TAG@@`). So the **first start of every new preview is slower than later ones**: A2 setup 53 s against 25 s at 4x.
  - Tip for JJ's timing: time the second start of a preview as well as the first.
- **Why 357 client targets are never reused** (static check `S1W\s6\mixstats.py` over the 140 jars and their nested jars; it repeats `analyzeLiveTargets()`'s rules):
  - 157 targets have a mixin from a config whose plugin has a real `preApply`/`postApply`. These are ModernFix (124), C2ME worldgen-threading (37) and allocs (12), particle_core (21), CrashPatch (6), PolyCompose (8) and PolyCrosshair (4).
  - Those hooks are mod code that changes the class while it is woven. Replaying cached bytes would skip them, so they must stay live. Not changed, by the "every mod's code runs in full" rule.
  - 163 targets come from parent configs; S3 110 already reuses those whose parent has no plugin.
  - The rest come from synthetic or `$Args$` classes, and accessors with more than one target, which the cache refuses on purpose.
- **C1, Lithium, is the biggest every-start item after the loader, and it is a bug.** Details are in section 3.
- **D:** with S5's 160 in b88-2, `options.txt` is saved, so D should be gone from the second start on. On a first start it remains, and A11 now owns folding the packs into the first load (`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A11-after-loading\HANDOVER.md`, written 16:13, no saving measured yet). I did not touch that code.

## 2. Speed-ups shipped (beta.88 recipes for the preview build, and beta.88 source patches)
Recipes: `S1W\recipes6\`. Suggested p3 names, so they sort after the set: `43__180-...`, `44__181-...`, `45__182-...`.
Source patch (all three): `source\S6-180-181-182.on-B88-source-13d9d33.patch` in this folder. It applies on top of B88's `source\B88-source-13d9d33.patch` (`git apply --check` 0). It does not apply on plain 13d9d33, because it builds on B88's S2-070 and S2-080 source ports.

### 180: one JavaScript stack capture per Java exception instead of two (`180-S6-one-stack-capture-per-exception.json`, js_all:runtime.js)
**What it does.**
- TeaVM's runtime captures a JS stack in `takeStackTrace()` (the Java stack trace; S2 070 made its parsing lazy). It then captures another one in the `JavaError` that `decorateException()` makes for the same exception.
- The engine passes the same exception to both. In wasm `$165164`, `local.get 0` goes to both imports.
- The `JavaError` now builds with `Error.stackTraceLimit = 0` and takes its `.stack` lazily from the `takeStackTrace` capture of that exception: same throw site, header "Error: message".
- A `JavaError` made anywhere else (`rethrowJavaAsJs`) still captures its own stack. The message, the Java stack, `setJsException` and rethrow are unchanged.

**Why it matters.** Every engine exception that reaches JS paid two stack walks, and walking through wasm frames is the expensive part.
- In my 1x CPU profile (`S1W\logs\a9p-0.cpuprofile`, `S1W\s6\prof*.py`), Lithium's block-state init alone throws about 28,000 NullPointerExceptions (section 3).
- Exception plumbing cost about 12.5 of its 19 s: `takeStackTrace` 3.1 s, `JavaError` constructor 2.8 s, translator `fromThrow` 2.6 s, and stack regex 2.1 s (already removed by 070).
- 180 removes the `JavaError` 2.8 s and the same cost for every other engine exception.

**Checks.**
- Recipe: exact x1 on the b88-2 file and on stock beta.88 with the full p3 set (dry run: 131 recipes, syntax ok on 9 scripts).
- Mock test `S1W\tools\t180.js` (old vs new runtime functions cut out of b88-2's runtime): ALL PASS.
  - The throw site shows in `.stack`, the header is right, and `getStack()` still works.
  - No stale capture is lent to another exception, and the limit is restored.
  - Speed: 1.34x more exceptions per second with 48-frame stacks. Node has no wasm frames, so the browser gain is larger than this.
- Source: `gradle/web263/wasm-runtime-patch.gradle.kts` gets three text pairs after B88's 070 block. `S1W\tools\check180-kts.cjs` applies 070 and 180 to TeaVM's generated runtime: each original is found exactly once, the result parses, and the same behaviour checks pass. ALL PASS.

**What JJ should notice:** the loading bar before the PolyPlus lobby ends a little sooner.
**Expected saving:** about 3 s per start at full speed on my PC, about 10-12 s at 4x. It is larger in any mod that throws engine exceptions in a loop.

### 181: timed `Semaphore.tryAcquire` waits instead of spinning, for the beta.88 set (`181-S6-b88-semaphore-timed-tryacquire.json`)
- This is S4's 150, which b88-2 did not include. Its anchor is byte-identical on beta.88, and it applies exact x1.
- Source form: `_semTryTimed1`/`_semTryTimedN` next to B88's S2-080 semaphore code.
- Tests: `S1W\tools\t150.js` (recipe form) and `S1W\tools\t181-src.js` (source form), both ALL PASS.
- **What JJ should notice:** nothing at start-up. PolyPlus's login gate (the only user in the 140 jars) no longer keeps a background thread busy while it waits.
- **Expected saving:** 0 s at start-up. It saves background CPU only while that wait happens.

### 182: interpreted getfield coerces once instead of twice (`182-S6-interp-getfield-coerce-once.json`)
- The background-thread interpreter's getfield calls S1 020's `_s1GetFieldIC`, which coerced the value by its descriptor, and then pushes it with `bgPushRet`/`Sn`, which coerces again.
- The cached fast paths now return the raw value. The push coerces it once. The slow path is unchanged.
- Test `S1W\tools\t182.js` uses the real beta.88 coercers. push(coerce(v)) equals push(v) for all 260 value/descriptor pairs, and the cache still fills through the coerced slow path. ALL PASS.
- In the 1x profile, this double coercion (`St`/`Pe` under getfield) was about 3.7 s of background-thread time. Recipes 060 and 100 (compiled leaves) have since moved some of that code out of the interpreter, so the remaining share is smaller.
- **What JJ should notice:** the first loading bar (textures and models are partly loaded by background threads) is a little shorter.
- **Expected saving:** 1-3 s at full speed, 4-10 s at 4x.

### Checks on the whole beta.88 source change
- `node --check` passes on the patched translator.
- Upstream's 33 translator test files: 251 pass / 4 fail with and without my patch (`S1W\s6\tests-before.txt`, `tests-after182.txt` are identical). The 4 failures come with B88's base patch, not with S6.
- `git apply --check` and `--reverse --check` pass on the B88 base.

## 3. The biggest every-start item I could not fix statically: Lithium's 28,000 NullPointerExceptions (C1)
- **What happens.**
  - Lithium's `BlockStateBaseMixin.lithium$initializePathNodeTypeCache` runs `new PathfindingContext(SingleBlockBlockView, null)` once per block state.
  - In Java, Lithium's own `PathfindingContextMixin` wraps `mob.level()` and `mob.blockPosition()` in that constructor to allow a null mob (`getWorldIfNonNull`, `getBlockPosIfNonNull`; javap of the 0.25.3 jar).
  - In Webcraft the 1x profile shows the call going to the engine's own constructor (wasm `$323548`, method 132489 `PathfindingContext.<init>(CollisionGetter, Mob)`). That constructor throws an NPE at `mob.level()`. Lithium catches it (its exception table covers NPE) and stores `pathNodeTypeNeighbor = null`.
  - So Lithium's mixin on that constructor is not in effect. The result is about 28,000 caught NPEs per start, and a wrong (null) neighbour path type for every block state.
- No log line says why. The log has no "left out" or "does not fit" line for `PathfindingContextMixin`.
  - `PathfindingContext` appears in E 030's list of engine classes that only got the accessor interface (`PathfindingContext<-PathfindingContextAccessor`).
  - The table has no call site listed inside that constructor (`sites` only has `Minecraft.<init>`). So the WrapOperation probably cannot be split into the engine body, and the whole-method fallback did not happen.
- **To confirm, in one browser run once allowed:** read `__minecraftEngineSite.engine.runtime._resolveClassNoInit("net/minecraft/world/level/pathfinder/PathfindingContext").methodDefs` and check whether `<init>(Lnet/minecraft/world/level/CollisionGetter;Lnet/minecraft/world/entity/Mob;)V` comes from the woven class. Or count `[S6-180]`-free NPEs in Lithium's init with a breakpoint.
- **Expected saving when Lithium's mixin is applied:** about 15-25 s at full speed (70-110 s at 4x), every start, and Lithium's pathing cache becomes correct.
- Owner suggestion: the task that owns injectors on engine classes (C2's ctor-wrapop recipes, E's engine-view recipes). It is a mixin-application bug, not a speed recipe, so I left it to them. 180 already cuts part of its cost.

## 4. Not done, and why
- **Pre-Minecraft Mixin (A1/A2):** no safe gain found.
  - The 1x profile of the loader stretch is flat (ASM `ClassReader`, Sponge `InjectionInfo`, translator call caches; no single hot spot).
  - The un-reused targets need their plugins' hook code to run (section 1).
  - The next real step is the translator's own speed for compiled code, which needs a profile of a b88 start.
- **Background code at full speed (S5 plan):** the 1x profile showed 90 s of 248 s in the interpreter, run by background threads while Continuity's `SpriteSourceList.modifySources` waited. That profile is older than recipes 060 and 100.
  - The real fix is S3's generator fibers (5-7 days).
  - Running the waited-for task on the main thread was rejected in S3, because it changes which thread runs mod code.
  - 182 is the safe part I could do statically.
- **Second reload (D):** owned by A11 (steer 16:1x). S5's 160 is in b88-2. A11's saving should be counted from its hand-over when it lands.

## 5. For the next preview (integrator)
- Add `S1W\recipes6\180-...json`, `181-...json` and `182-...json` after the p3 set. All three were checked exact x1 on stock beta.88 + p3, and syntax ok.
- Source: apply `source\S6-180-181-182.on-B88-source-13d9d33.patch` after `B88\source\B88-source-13d9d33.patch`.
- Ready file: `ready-s6-speedups.txt` in this folder.
