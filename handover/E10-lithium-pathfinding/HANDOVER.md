# E10: Lithium's PathfindingContextMixin on the engine's PathfindingContext constructor (world-loading task E, item it_a8cadf87)

Started 16:26 Dec 26; the app restart at about 17:00 cut the turn, resumed 18:20 (budget to about 19:45). **Static only**: no
browser was started (JJ is the only tester). Paths: ET = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, E10 =
`ET\e10`, WORK = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`, B88 =
`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88`.

## 1. Why Lithium's mixin is not in effect (static reading)

- Lithium 0.25.3 `PathfindingContextMixin` (javap of `lithium-fabric-0.25.3+mc26.2.jar`): two `@WrapOperation(method="<init>")`
  handlers, `getWorldIfNonNull` around `Mob.level()` and `getBlockPosIfNonNull` around `Mob.blockPosition()`; each returns
  null for a null mob, else calls the original. Lithium's `ai.pathing.BlockStateBaseMixin` runs
  `new PathfindingContext(SingleBlockBlockView, null)` once per block state.
- Mojang's 26.3 ctor (javap, `webcraft-A\engine-all`): `this.level=view; Level l=mob.level(); cache = l instanceof ServerLevel ?
  ...getPathTypeCache() : null; mobPosition = mob.blockPosition();` so with a null mob it throws at `mob.level()`.
- The beta.88 engine hook list has slots for this ctor (`scripts/mod_engine/mixins.txt`: `mixin .../PathfindingContext <init>`),
  so the engine can hand the ctor to JavaScript. That hand-over happens only when the class is first defined by the
  transformer (`resolve()` -> `planClass` -> `mixed()` -> `redirect()`), and only if Mixin's output for the class is ready then.
- PathfindingContext is defined **before Mixin arms**: it is in E 030's "accessor interfaces added to ... early-defined game
  class(es)" list (`PathfindingContext<-PathfindingContextAccessor`, E9-k1 log, both the client and the server pass). 030 adds
  only accessor interfaces, duck interfaces and class-mixin methods to such classes (it skips `<init>`); nothing ever weaves
  their constructors. So the class keeps Mojang's ctor, the engine stub stays in the table, and the call from Lithium reaches
  the engine's own ctor, as S6's profile shows (wasm method 132489). No log line names it, because nothing failed: the
  woven ctor was simply never installed.

## 2. The fix: recipe 097 "E-early-ctor-weave" (Lithium unchanged, nothing switched off)

Source `E10\hook-early-ctor-weave.js`, builder `E10\mkrecipe-097.py`. After Mixin arms, for every mixin target that is an
engine-table class:
1. If one of its mixins injects into a constructor (`method = "<init>..."` with WrapOperation, Redirect, ModifyArg(s),
   ModifyExpressionValue, ModifyReturnValue, WrapWithCondition, ModifyConstant, ModifyVariable or Inject).
2. Run Mixin's `transform` on the class bytes. For each ctor that Mixin changes (woven bytes differ from the plain ones),
   **only** if the class still has the plain (unwoven) ctor and the engine has not already split or planned it
   (`web$own$` body, `bytecodeOnly`, `whole`, `unhooked`, `placed`, `left`).
3. Add the methods Mixin added to the class (the merged `wrapOperation$...` handlers, MixinExtras bridges, lambdas) and its
   new instance fields. Put the woven ctor in `methodDefs`, drop the stale method-table entry, and call the engine's own
   `redirect(class, [ctor keys])`. That is the same hand-over the transformer does for classes it defines after arming: the
   engine's ctor slot runs the woven body in JavaScript for calls from the engine and from JavaScript.
4. Re-check every 10 s for 30 min (mixin bytes that are not readable when Mixin arms, as E9 saw with Polytone).
   Log once per class: `[E-010] <class>: Mixin's constructor <key> run here (N added method(s); engine hook taken); the class
   was made before Mixin armed`.

A class whose ctor Mixin does not change, or whose ctor is already woven, is left as it is.

| File | What | Check |
|---|---|---|
| `WORK\recipes\097-early-ctor-weave.json` | beta.70 form (anchor = mixin arm call, as 030/033; parser bound by `binds`) | reapply `--dry-run` on `OUT\D-webcraft-26.3.3-beta.70.html`: `ok exact x1`, syntax check ok |
| `WORK\recipes-b88\097-early-ctor-weave.b88.json` | beta.88 recipe form: anchor `(B=Vl(ee,{configs:te,side:re,say:ie,mixinCache:R.mixinCache})).arm()`, call `(B,ee,sn)` (`sn` = beta.88's class parser) | reapply `--dry-run` with B88's own `tools\reapply.py`: **`ok exact x1`** on `B88\build\stock-b88-ota.html` and on the preview `B88\build\webcraft-v31-preview-b88.html`; syntax check ok. The beta.70 file also lands on beta.88 by fuzzy match (`renamed V->B, Nl->Vl, B->R, Qa->sn`) |
| `E10\E10-early-ctor-weave-on-b88-source.patch` | beta.88 source form: the same block after `mixins.arm();`, after U3's 033/030 blocks, before `engineFabricDormant(rt,rt._engine);`, called `(mixins,rt,parseClass)` | in my clone `ET\webcraft-b88` (13d9d33 + `B88\source\B88-source-13d9d33.patch` committed as a352b7b4): `git apply --check` **clean on B88** and **clean on B88 + `B88\source\E9-hook-points-on-b88-source.patch`**; after applying, `node --check` of the translator rc 0. Re-checked 18:20 after the restart |
| `E10\mock-e10.cjs` | mock of the engine/Mixin and of the ctor with a null mob, running the built recipe's own block | `node mock-e10.cjs WORK\recipes\097-early-ctor-weave.json`: **ALL PASS** (11 checks): woven ctor installed, stale stub dropped, `redirect(PathfindingContext, [<init>(CollisionGetter;Mob)V])`, both Lithium handlers added, other methods untouched, accessor-only class left alone, second pass is a no-op, Mojang's body with a null mob throws NPE, woven body with a null mob completes with level=view, cache=null, mobPosition=null, and with a real mob matches Mojang's |

Not proven statically: that the engine runs a ctor handed over this late without issue (same mechanism the transformer uses
for ctors it redirects, e.g. C2's ctor-wrapop Minecraft.<init> handling, but on a class whose objects may already exist).
Objects made before the hand-over keep their fields; only later ctor calls change.

## 3. Other engine-class constructors with the same gap (static scan)

`E10\scan_ctor_mixins.py` -> `E10\ctor-mixins.json`: every mixin method in the 140 jars (and nested jars) that injects into a
`<init>`. 496 ctor injectors, 441 of them on engine classes (208 classes); 59 engine classes get call-site/value injectors
(WrapOperation, Redirect, Modify*). The gap only hits classes defined before Mixin arms. The early-defined classes known from
030's log that carry ctor injectors (from `E10\early2.py`, cross-checked with E9-k1's 030 lists):

| Class | Kind | Mixin `handler` | Jar | At |
|---|---|---|---|---|
| `PathfindingContext` | WrapOperation | PathfindingContextMixin `getWorldIfNonNull` | lithium 0.25.3 | `Mob.level()` |
| `PathfindingContext` | WrapOperation | PathfindingContextMixin `getBlockPosIfNonNull` | lithium 0.25.3 | `Mob.blockPosition()` |
| `LivingEntity` | WrapOperation | LivingEntityMixin `doNotCreateClientBrain` | lithium 0.25.3 | `LivingEntity.makeBrain(...)` |
| `LivingEntity` | Inject | MixinLivingEntityCullingHead `polydium$trackEquipment` | polydium 1.4.25 | |
| `Level` | Redirect | MixinWorld `redirectWorldRandomInit` | c2me 0.4.2 | `RandomSource.create()` |
| `Level` | Inject | LevelMixin `initLithiumData`, `initHeightCache` | lithium 0.25.3 | |
| `Level` | Inject | MixinWorld `captureWorldRandom` | rsls 1.3.1 | |
| `Window` | WrapOperation | WindowMixin `patchInitialFullscreenMode` (`MonitorManager.getMonitor`), `init` (`Window.setMode()`) | cwb 5.0.0 | |
| `ItemStackRenderState` | WrapOperation | MixinItemLayersOnDemand `polydium$deferFirstLayer`, `polydium$shareNoLayers` | polydium 1.4.25 | |
| `GameRenderer` | Inject | GameRendererMixin `initNewRenderer` (betterscreens), `guiRendererReady` (fabric-api), MixinLevelProjectionRingOwner `polydium$markLevelProjection` (polydium) | | |
| `ServerChunkCache` | Inject | ServerChunkCacheMixin `servercore$onInit` | servercore 1.5.19 | |

Also in the scan but not loaded: Sodium/Iris rows (Biome `onInit`, Window `wrapGlfwCreateWindowForge`, GameRenderer
`iris$logSystem`); those jars stay out of the pack. 030's log lists only early classes that also have accessor mixins, so
the table is a lower bound: other classes defined before arming would be found by recipe 097 at run time. Each one it
handles logs one `[E-010]` line, and the browser check below reads them.
Caution for Window/GameRenderer/Level/LivingEntity: some of these may already have been handled (C2's ctor recipes,
Minecraft.<init> placed sites). 097 skips a ctor that is not the plain one or that the engine planned, so it does not
apply twice, but an `[E-010]` line for one of them is new behaviour to watch.

## 4. What JJ should notice, and the expected saving

- Start-up: Lithium's pathing cache init no longer throws about 28,000 caught NullPointerExceptions. S6 measured those at about
  **15-25 s at full speed (70-110 s at 4x CPU throttle), every start**; expect the start to the lobby to be that much
  shorter (less if S6's recipe 180 already cut part of it).
- In world: mobs path with Lithium's correct neighbour path types (the null `pathNodeTypeNeighbor` per block state is gone).
- Console: `[E-010] net/minecraft/world/level/pathfinder/PathfindingContext: Mixin's constructor <init>(Lnet/minecraft/world/level/CollisionGetter;Lnet/minecraft/world/entity/Mob;)V run here ...`
  once per side (client, integrated server).

## 5. The one browser check when tests resume

On a beta.88 build with `WORK\recipes-b88\097-early-ctor-weave.b88.json` (or the source patch), all 140 jars, start to the lobby,
then in the page:
```
(()=>{const rt=__minecraftEngineSite.engine.runtime,d=rt._resolveClassNoInit("net/minecraft/world/level/pathfinder/PathfindingContext"),
k="<init>(Lnet/minecraft/world/level/CollisionGetter;Lnet/minecraft/world/entity/Mob;)V",o=rt._getAllocFn(d)();let err=null;
try{rt.invokeSpecial(o,d.name,"<init>",k.slice(6),[null,null])}catch(e){err=String(e.detailMessage||e)}
return{woven:Object.keys(d.methodDefs).filter(x=>/lithium\$get(World|BlockPos)IfNonNull/.test(x)),err,
log:performance.now()|0}})()
```
Pass: `woven` lists both handlers, `err` is null (a null mob no longer throws), and the console has the `[E-010]` line for
PathfindingContext, plus no `NullPointerException` burst in Lithium's init. Compare start time to the lobby with S6's baseline.

Skipped / not checked: no build or run; whether a late ctor hand-over is safe for Level/LivingEntity/Window/GameRenderer (watch
their `[E-010]` lines on the first run).
