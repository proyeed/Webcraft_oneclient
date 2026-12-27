# L1: Lithium's ~28,000 caught NPEs in BlockInfoInitializer on beta.93 (item it_b19181ca)

Written 2026-12-27, about 11:25 AM PST. `L1` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\L1-lithium-blockinfo`.
**Static checks and offline replays only. No browser run, no preview built** (S8 builds b93-5 and folds this in).

## 1. Cause (with code evidence)

The fix for this was already written: E10's recipe 097 (`E-early-ctor-weave`) weaves Mixin's constructor into classes that the engine defined before Mixin armed, and `PathfindingContext` is one of those. It is in `B93-3\recipesL` as `48__097-E-early-ctor-weave.b88.json` and applies on beta.93 (`ok E-early-ctor-weave ... fuzzy x1 renamed {'B': 'D', 'Vl': 'ts', 'R': 'F'}`, `B93-3\p3L\build.log`). **On beta.93 it is handed the wrong function as its class parser, so it does nothing and logs nothing.**

- 097's beta.88 form ends with the call `})(B,ee,sn)`. The third argument is the translator's class parser. In beta.88 that parser was minified as `sn`. `sn` is not in the recipe's anchor and the recipe has no `binds`, so reapply's fuzzy match renamed `B`, `Vl` and `R`, but left `sn` as it was.
- The parser's minified name in each build (same body, `function X(e){let ue=oe(e),t=null,ce=0;...}`):

  | build | class parser | translator module parameter | 097 call as built |
  |---|---|---|---|
  | beta.88 (`B88-beta88\p4\x-out`) | `sn` | `nn` | (097 not in that build) |
  | beta.90 (`B90-beta90\p1\x2`) | `un` | `ln` | `(B,ee,sn)` |
  | beta.93 (`B93-3\chk\x3L`, `S7\x93-4L`) | `cn` | **`sn`** | `(D,ee,sn)` |

- beta.93's translator starts with `(sn=>{"use strict";...` and ends with `})("undefined"!=typeof window?window:...globalThis...)`. So at the 097 call site, `sn` is the `window` object. `L1\replay\scope-b93-3L.txt` (lexer `tools\scope.js`, stays in sync to end of file): the only `sn` declaration that encloses the call is the module parameter at offset 1. The only `cn` that encloses it is `function cn(e){let ue=oe(e)...` at depth 1, the class parser. Loading the built translator in node confirms the export `parseClass:cn` (`tools\probe-exports.js`).
- What 097 then does with `parse = window` (translator text, b93-3-lithium):
  `const ctorMixin=t=>{for(const mx of V.mixinsTargeting(t)){let c=null;try{const b=V.classBytes(mx);c=b?parse(b):null}catch(x){}if(!c)return null;...`
  `parse(b)` throws `TypeError: parse is not a function`, the empty `catch(x){}` swallows it, `ctorMixin` returns null, `one()` stores `seen.set(t,1)` and returns. The 10-second re-check repeats this for 30 minutes. No `[E-010]` line is ever printed: no console log in `handover` contains `E-010`.
- So `PathfindingContext` keeps Mojang's constructor. Lithium's `BlockStateBaseMixin` calls `new PathfindingContext(view, null)` once per block state. Mojang's body calls `mob.level()` at offset 20 (javap of `webcraft-A\engine-all\...\PathfindingContext.class`) and throws. Lithium catches the NPE and stores `pathNodeTypeNeighbor = null`. That gives about 28,000 caught NPEs per start (S6 section 3).
- The same mistake was in every Lithium copy since beta.90. On beta.90 `sn` is not the parser either (not checked what it is there).

## 2. The fix: `L1\recipes\220-L1-097-class-parser.json` (3 entries, all `jvm:js_translator.js`)

| id | what it does |
|---|---|
| `L1-097-pass-class-parser` | Changes 097's call from `(D,ee,sn)` to `(D,ee,cn)`, so 097 gets beta.93's class parser. `binds: {"cn": "function cn(e){let ue=oe(e),t=null,ce=0;"}` finds the parser by its body, so a renamed parser on a later beta is still found. |
| `L1-097-refuse-missing-class-parser` | At 097's start: if `parse` is not a function, print `[E-010] no class parser was handed in (got <type>) ...` and stop. Today this case is silent. |
| `L1-097-say-unreadable-mixin` | The empty `catch(x){}` around `parse(V.classBytes(mx))` now prints `[E-010] <class>: mixin <mixin> could not be read ...` once per mixin. The control flow is unchanged. |

Nothing is switched off, skipped or caught-and-ignored. Lithium, its `PathfindingContextMixin`, and 097 run unchanged; 097 now receives the function it was written for. sha256 of the recipe file: `DA872F7C65FABA21B0FCDC72CBDE42BFAA6B6AD9CAF5C08FF407322EE52A6D20`.

**Order:** apply after B93-3's Lithium set (`B93-3\recipesL\*`, which contains 097 as `48__...`), and after S7's `210..212` if S8 keeps those. `220-...` sorts after both. It must come after 097. It only matches in the Lithium copy: the plain copy (`B93-3\recipes`) has no 097, so S8 should add `L1\recipes` **only to the Lithium build**. In the plain build entry 1 would FAIL (anchor not found).

Build line for S8 (same as B93-3/S7):
`python B93-3\tools\build93_3.py B93-3\recipesL <out-lithium.html> S7-b93-startup\recipes L1-lithium-blockinfo\recipes`

Note for the 097 owner: `L1\for-E10-recipe-097.md` (add a `binds` for the parser to 097 itself; then drop L1's first entry).

## 3. Dry run (reapply `--dry-run`, B93-3's ports and order, stock beta.93)

Script: `L1\tools\dry_l1.py` (build93_3.py's command plus `L1\recipes`, `--dry-run --dump`).

| run | recipes | L1 entries | 097 | FAIL | syntax check | log |
|---|---|---|---|---|---|---|
| B93-3L + L1 | 156 | all 3 `exact x1` | `fuzzy x1` as before | 0 (1 skip: S1-023, same as b93-3) | `ok 9 scripts` | `L1\dry-on-B93-3L.txt` |
| B93-3L + S7 + L1 | 162 | all 3 `exact x1` | `fuzzy x1` | 0 (same skip) | `ok 10 scripts` | `L1\dry-on-B93-3L-plus-S7.txt` |

Ports: 643, as in b93-3/b93-4. The patched translator from the first run is in `L1\dumpL\jvm_js_translator.js.js`. `L1\replay\scope-b93-3L+L1.txt`: at the new call site `cn` resolves to the class parser.

## 4. Offline replays

**A. Webcraft's own 097 code with the translator's real parser** (`L1\tools\replay097.js`, run with KiroCrew.exe as node). It loads the built translator, takes its `parseClass` export, cuts 097's block and its call argument out of the built text, and runs it on real bytes: Lithium 0.25.3 `PathfindingContextMixin.class` and `PathfindingContextAccessor.class` (from E10), and `PathfindingContext.class` as Webcraft's engine holds it. Mixin's `transform` output is the woven class from replay B. The engine and runtime are stand-ins that record calls.

| translator | handed in | result | file |
|---|---|---|---|
| b93-3-lithium as built (before L1) | `sn` = window stand-in | transform 0 calls, redirect none, no log: **the silent no-op**. ALL PASS (asserts the no-op) | `L1\replay\r097-b93-3L-as-built.txt` |
| B93-3L + L1 | `cn` = parseClass | transform asked once; `redirect(PathfindingContext, [<init>(CollisionGetter;Mob)V])`; ctor def is the woven body (85 code bytes vs Mojang's 65); both `wrapOperation$...lithium$getWorldIfNonNull/getBlockPosIfNonNull` added; stale stub dropped; `[E-010] ... run here (4 added method(s); engine hook taken)`; a second pass does nothing. ALL PASS (7 checks) | `L1\replay\r097-b93-3L+L1-as-built.txt` |
| B93-3L + S7 + L1 | `cn` | same, ALL PASS | `L1\replay\r097-b93-3L+S7+L1-as-built.txt` |

It also shows the real parser's annotation shape for Lithium's handler, `type=Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation; values.method=["<init>"]`, which is what 097's `ctorMixin` test expects. E10's earlier mock had only assumed that shape.

**B. The NPE path on a real JVM** (`L1\tools\L1Replay.java`, JDK 25, classpath = Minecraft 26.3 jar and libraries from `%APPDATA%\.dawn\cache\minecraft` and `mixinextras.jar`). It weaves Lithium's two WrapOperation handlers (bodies copied byte for byte from the mixin class) into Webcraft's `PathfindingContext` the way Mixin does (call site -> handler with an `Operation` lambda). Then it calls `new PathfindingContext(view, null)` 28,000 times, as `BlockStateBaseMixin` does (`L1\replay\jvm-replay.txt`):

- Mojang's constructor (what Webcraft runs today): completed 0, **NPE 28000**, `Cannot invoke "net.minecraft.world.entity.Mob.level()" because "mob" is null`.
- Woven constructor: **completed 28000, NPE 0**; `level` = the view passed in, `cache` = null, `mobPosition` = null, `mutablePos` set. These are the values Lithium expects for a null mob.

shortcut: replay B's weave is written by L1Replay, not by Sponge Mixin, so it shows what the woven constructor does, not Mixin's exact bytes. To upgrade, run Fabric's Mixin offline if the exact bytes matter.

## 5. What JJ should see in b93-5-lithium

- Console, once on the client and once in the server worker: `[E-010] net/minecraft/world/level/pathfinder/PathfindingContext: Mixin's constructor <init>(...)V run here (N added method(s); engine hook taken); the class was made before Mixin armed`.
- No NPE burst from Lithium's block-state init. S6 estimates the start to the lobby will be about 15-25 s shorter at full speed, or 70-110 s at 4x CPU throttle (Chromebook-like). Compare with b93-4-lithium.
- 097 now runs for every early-defined class with a constructor injector. That includes `LivingEntity` (Lithium, Polydium), `Level` (Lithium, C2ME, RSLS), `Window` (CWB), `ItemStackRenderState` (Polydium), `GameRenderer` (Better Screens, Fabric API, Polydium) and `ServerChunkCache` (ServerCore); see E10 section 3. Each one prints its own `[E-010]` line. This is the first time these run in any build, so a new problem near one of these classes should be checked first against its `[E-010]` line.

## 6. Not tested / not checked

- No browser run. Nothing shows yet that the engine runs a constructor handed over this late. E10 flagged the same risk: it is the transformer's own `redirect` path, but on a class whose objects may already exist.
- The weave for the other early classes in section 5 was not replayed. Only PathfindingContext was.
- Real Sponge Mixin output for PathfindingContext was not produced offline (replay B uses L1's own weave; replay A uses that class as transform output).
- Whether `L1-097-refuse-missing-class-parser` and `L1-097-say-unreadable-mixin` print correctly was checked only by the syntax check, not by a replay.
- beta.90 Lithium copies have the same bug. What `sn` is there was not checked, and no beta.90 recipe was written.
- S8 must add `L1\recipes` to the Lithium build only (section 2).
