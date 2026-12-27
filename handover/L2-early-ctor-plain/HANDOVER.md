# L2: constructor mixins on early-defined classes in the plain (non-Lithium) beta.93 build (item it_8a7233fa)

Written 2026-12-27, about 11:35 AM PST. `L2` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\L2-early-ctor-plain`, `L1` = `...\handover\L1-lithium-blockinfo`.
**Static only. No browser run, no Desktop build.** S8 owns b93-5 and folds these files in.

## 1. Answer

**No, not all of them run.** The plain build (`B93-3\recipes`, and so b93-4 = B93-3\recipes + S7\recipes) has no recipe 097. Nothing else in that build weaves a Mixin constructor into an engine class that was defined before Mixin armed. The plain copy still contains all 140 jars, Lithium included; only recipe 097 is missing. Lithium's `PathfindingContextMixin` is shown not to run there. The other classes are in the same gap by the same mechanism, but no log names their constructors one way or the other. So I added 097 together with L1's parser fix to the plain set (section 3). With those two files, the plain build's scripts are **identical** to the Lithium build's with L1 (section 4), so the plain and Lithium copies now behave the same.

## 2. Evidence, class by class

Sources:
- Plain 140-jar run `handover\CHK-b90-5\logs\chk5.console.log`: b90-5 plain. Its VERDICT says "b90-5-lithium not run". It has the same recipe kinds as b93-4 plain, with no 097.
- S6's 1x profile of c6, a plain build.
- E10's scan `E-tools\e10\ctor-mixins.json` (E10 hand-over section 3).
- The b93-4/b93-3 plain recipe list: `B93-3\recipes` has no `097` file (`Compare-Object` of the two dirs: only `48__097-E-early-ctor-weave.b88.json` differs).

How the engine applies a mixin to an engine class (beta.93 translator, `B93-3\chk\x3\jvm\js_translator.js`):
- Mixin's output is read only when the engine builds the class view. That is the call `...(f,t,a||!r||null!==s&&2===s[3]?null:null!==s?cn(B(e)):n||o)`, and then `i.changed.length&&qa(r.name,i.changed)`, where `qa` = `redirect`, the only function that puts a changed method (`<init>` included) into its engine hook slot.
- A view built before Mixin arms is never revisited. Recipe 030 (`E-tools\hook-accessor-ifaces.js`) adds only accessor and duck interfaces and new methods to such classes. Recipe 032 / A4 runs only plain mixin **field initializers**, and only for mixins whose constructor injection is an `Object.<init>` head. The others are listed as `not registered: ... (no Object.<init> head)` (chk5 line 884). Neither one weaves an `@Inject`, `@WrapOperation`, `@Redirect` or `@ModifyArg` into a constructor.
- Recipe 097 is the one that does this, and it is in `B93-3\recipesL` only.

| Class (ctor injectors, from E10) | Early-defined in the plain run? | Ctor injectors run in plain? |
|---|---|---|
| `PathfindingContext` (Lithium `getWorldIfNonNull`, `getBlockPosIfNonNull`) | yes: chk5 line 887 (client) and 3671/6797 (server, worker): `Mixin accessor interfaces added to ... early-defined game class(es) ... PathfindingContext<-PathfindingContextAccessor` | **no**. S6's profile of plain c6 shows the engine's own ctor running (wasm method 132489) and Lithium's ~28,000 caught NPEs. No `[E-010]` line in any log. L1 section 1 has the cause chain. |
| `Window` (Cubes Without Borders `patchInitialFullscreenMode`, `init`) | yes: chk5 887 `Window<-WindowExclusiveFullscreenAccessor`, and 884 (A4) `Window<-WindowExt` | no weaving path in plain (above). Only A4 field inits run. Not observed directly. |
| `ItemStackRenderState` (Polydium `deferFirstLayer`, `shareNoLayers`) | yes: chk5 887 `ItemStackRenderState<-ItemStackRenderStateAccessor`, and 877 (it is also a JS-bridge class with class mixins) | no weaving path in plain. Not observed directly. |
| `ServerChunkCache` (ServerCore `servercore$onInit`) | yes: chk5 887 and 3671 `ServerChunkCache<-ServerChunkCacheAccessor`; A4 3657 runs only its mixin field inits (`ServerChunkCacheMixin`, one with `fields not on class: debugDeadServerAccess`) | `@Inject` into the ctor: no weaving path. Field inits only. |
| `Level` (Lithium `initLithiumData`, `initHeightCache`; C2ME `redirectWorldRandomInit`; RSLS `captureWorldRandom`) | yes: chk5 887 and 3671 `Level<-LevelThreadAccessor` (client and server) | no weaving path in plain. Not observed directly. |
| `LivingEntity` (Lithium `doNotCreateClientBrain`; Polydium `trackEquipment`) | not named in any early list in chk5 (030 lists only classes with accessor mixins, so this is not a no) | unknown from logs. 097 checks at run time and weaves only if the ctor is still Mojang's. |
| `GameRenderer` (Better Screens `initNewRenderer`, Fabric API `guiRendererReady`, Polydium `markLevelProjection`) | not named in any early list | unknown from logs; same run-time check. |

E10's list is a lower bound (section 3 of its hand-over). 097 covers every mixin target that is an engine-table class with a constructor injector, not only these.

## 3. Recipe files (in `L2\recipes`, applied after `B93-3\recipes` and `S7-b93-startup\recipes`, in this order)

| order | file | what | sha256 |
|---|---|---|---|
| 1 | `01-097-E-early-ctor-weave.b93.json` | E10's recipe 097, the same block as `B93-3\recipesL\48__097-E-early-ctor-weave.b88.json` (sha256 `40FC239B...22BDB2`), written in its beta.93 form. The anchor names that reapply fuzzy-renamed on beta.93 (`B->D`, `Vl->ts`, `R->F`) are written out, so it applies `exact` instead of `fuzzy`. Made by `L2\tools\mk097b93.py`, which asserts that the block is character for character the one reapply builds into b93-3-lithium. | `777C0269158C8F10923CD72A55D12C383A366BB71C4C622AC13E2BD14ADF755D` |
| 2 | `02-220-L1-097-class-parser.json` | Unchanged copy of `L1\recipes\220-L1-097-class-parser.json`: 097 gets beta.93's class parser `cn` instead of `sn` (the window object), plus two warning lines. Must come after file 1. | `DA872F7C65FABA21B0FCDC72CBDE42BFAA6B6AD9CAF5C08FF407322EE52A6D20` |

Build line for S8 (plain copy): `python B93-3\tools\build93_3.py B93-3\recipes <out.html> S7-b93-startup\recipes L2-early-ctor-plain\recipes`.
For the Lithium copy, use L1's line (`B93-3\recipesL ... L1-lithium-blockinfo\recipes`). Do not add `L2\recipes` to the Lithium copy: 097 would apply twice there.

## 4. Dry run and comparison

- `L2\tools\dry_l2.py B93-3\recipes dumpP S7-b93-startup\recipes` (reapply `--dry-run --dump`, B93-3's ports and order, stock beta.93). Log: `L2\dry-on-B93-3-plus-S7.txt`.
  - 162 recipes, 161 ok, **0 FAIL**. 1 skip: `S1-023`, the same skip as in b93-3/b93-4.
  - `E-early-ctor-weave exact x1`, `L1-097-pass-class-parser exact x1`, `L1-097-refuse-missing-class-parser exact x1`, `L1-097-say-unreadable-mixin exact x1`. All 6 S7 entries exact.
  - `syntax check: ok 10 scripts`. Ports 643.
- Reference: Lithium + S7 + L1 (`L2\ref-B93-3L-plus-S7-plus-L1.txt`, 162 recipes, 0 FAIL, syntax ok).
- `L2\tools\cmpdumps.py` compares every patched script of the two (`L2\cmp-plainL2-vs-lithiumL1.txt`). **All 10 scripts are identical.** The translator differs only in the cache tag. So L1's offline replays hold for the plain build too: `L1\replay\r097-b93-3L+S7+L1-as-built.txt` (097 weaves PathfindingContext's ctor, hands it to the engine, prints `[E-010]`) and `L1\replay\jvm-replay.txt` (28,000 NPE -> 0). The patched plain translator is kept at `L2\dumpP\jvm_js_translator.js.js`.

## 5. What JJ should see in the plain b93-5

- The same as the Lithium copy: one `[E-010] <class>: Mixin's constructor ... run here` line per early-defined class that has a constructor injector, on the client and in the server worker. PathfindingContext should be among them, with no NPE burst from Lithium's block-state init. That should save about 15-25 s per start at full speed (S6's estimate).
- Since both copies now carry the same scripts, b93-5 and b93-5-lithium differ only in the cache key. S8 may decide whether a second file is still needed.

## 6. Untested / not checked

- No browser run. No log yet shows `[E-010]` lines or the effect of the woven constructors.
- Whether `LivingEntity` and `GameRenderer` are defined before Mixin arms is not known from the logs. 097 decides at run time (it weaves only a constructor that is still Mojang's and that the engine has not planned).
- The engine running a constructor handed over this late (E10's open risk) is unproven. It is new behaviour for `Window`, `Level`, `LivingEntity`, `GameRenderer`, `ItemStackRenderState` and `ServerChunkCache` in both copies.
- Possible double field initialization: on classes where A4 (032) already runs a mixin's field initializers (e.g. `ServerChunkCache<-ServerChunkCacheMixin`, `Window<-WindowExt`), the woven constructor also contains those initializers, so they may run twice per object. PathfindingContext's mixin has no fields, so it is not affected. Check the `[E-010]` classes against A4's list if a field of one of them looks reset.
- Only PathfindingContext was replayed offline. The other classes' woven constructors were not.
- The evidence run (chk5) is b90-5, not b93. No plain 140-jar b93 Console log exists.
