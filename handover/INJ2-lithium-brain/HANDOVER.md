# INJ2: Lithium Brain and SimpleBitStorage injectors on Webcraft 26.3.3-beta.93 (item it_971d0003)

Written 2026-12-28, about 10:50 AM PST. Conductor ruling: **A** (no port recipe), on two conditions proven offline below.
`D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INJ2-lithium-brain`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src` (Webcraft at `ace3e3b Release 26.3.3-beta.93 (#167)`).
Offline only: no browser of any kind, no CDP, no InitTest. Nothing written outside `D`; nothing copied to the Desktop. INJ1's Fabric API / Architectury ports were not touched. No recipe, no log-text change, no mixin switched off.

## 0. Result

All four Lithium injectors the item names **apply and run** on beta.93, on Mojang's own 26.3 bodies, with the effect Lithium has on desktop. No recipe is needed, so no page was rebuilt: the b93-32 pages (`H\B32-b93-32-build\build\...`, 310 ok / 0 FAIL / 1 skip, sha256 `7EC7E4C9...6250` Lithium, `DC7ABC8C...34DC` plain) are the pages this hand-over covers, unchanged.

| Lithium injector | 26.3 target in the class mixins see | After Webcraft's WebMixin.transform |
|---|---|---|
| `ai.task.launch.BrainMixin` `@Inject removeStoppedTask` (CAPTURE_FAILHARD: `J, Iterator, BehaviorControl`) | `Brain.stopAll`: Webcraft port body (array + int) does not fit | Mojang's body restored; handler call injected before `doStop` |
| `ai.task.launch.BrainMixin` `@Inject removeTaskIfStopped` (same locals, shift AFTER) | `Brain.tickEachRunningBehavior`: same | Mojang's body restored; handler call injected after `tickOrStop` |
| `ai.task.memory_changes.BrainMixin` `@ModifyArg Collection.forEach` | `Brain.forgetOutdatedMemories`: port body has no `forEach` | Mojang's body restored; Lithium's consumer replaces Mojang's |
| `chunk.no_validation.SimpleBitStorageMixin` `@Redirect Validate.inclusiveBetween(JJJ)V` | `get(I)I`, `set(II)V`, `getAndSet(II)I`: port inlined the checks, no call | Mojang's bodies restored; all 5 calls go to Lithium's empty `skipValidation` |

The premise in the brief ("26.3 uses an array and an int index") is wrong: Mojang's 26.3 class uses an Iterator. The array + int is Webcraft's own port body (section 2). The AUDIT-X3 rows 1145/1147 say "not covered" because that audit only reads port bodies. X4 row 13 already put the same pattern (FolderRepositorySource) under "present (Webcraft restores Mojang's body)".

## 1. Condition 1: the real WebMixin.transform, offline, shows Lithium's calls in the methods

**What ran.** `D\harness\src\Inj2Harness.java` implements `WebMixin.Host` and calls Webcraft's own runner: `WebMixin.start`, `addConfig`, `finish`, `transform` (classes from `SRC\build\mod-engine\mixin-classes.zip`, built from ace3e3b: Mixin 0.8.7, MixinExtras 0.5.5, ASM, `net/minecraft/client/web/mixin/*`). Inputs are the ones the page gives the runner:
- `classBytes(n)` = `port/<n>.class` from `SRC\build\mod-engine\engine-classes.zip` for ported classes, else the top-level class. This is the translator's `U` (`jvm_js_translator.js`: `null!==P(e)&&V("port/"+e+".class")`).
- `officialBytes(n)` = the top-level class (Mojang's 26.3 file). `changed(n)` = `port/classes.json[n][0]` (the translator's `We(e)[0]`). Brain lists 16 changed methods including `stopAll`, `tickEachRunningBehavior` and `forgetOutdatedMemories`. SimpleBitStorage lists `getAndSet`, `set`, `fill`, `get`, `getAll` and `unpack`.
- These engine classes are byte-equal to the beta.93 page's engine pack extracted by B8 (`H\B8-b93\eng93\engine-classes`). Checked for the 4 files used: port and official Brain and SimpleBitStorage.
- Mixins: Lithium 0.25.3+mc26.2 (`lithium-fabric-0.25.3+mc26.2.jar`, sha256 `FDDE92E2...4AC563`). Config `D\harness\cfg\inj2-lithium.mixins.json` has Lithium's own package, `defaultRequire 1`, mixinextras and overwrites settings. It lists every Lithium mixin into Brain (`ai.task.launch.BrainMixin`, `ai.task.memory_changes.BrainMixin`, `ai.useless_behaviors.BrainMixin`, `ai.useless_sensors.BrainAccessor`, `collections.brain.BrainMixin`) and into SimpleBitStorage (`chunk.no_validation.SimpleBitStorageMixin`, `chunk.serialization.SimpleBitStorageMixin`).
- Harness-only differences: (a) Lithium's config plugin is not loaded (it needs Fabric Loader), so all listed mixins are on, as in Lithium's default config. (b) `mixinrt.jar` carries a manifest section `org/objectweb/asm/ Implementation-Version: 9.10.1`. Without it, Mixin reads ASM as 9.0 on HotSpot and refuses `JAVA_25`; the zip's `Opcodes` has `V27`, so it is ASM 9.10.x. (c) Other mods' mixins into these classes are not loaded.

**Log of the run** (`D\harness\run-client.log`, `run-server.log`): the same two lines as the browser's cold start, then the same restore:
```
[mixin log L1] Critical injection failure: LVT in net/minecraft/world/entity/ai/Brain::stopAll(...)V has incompatible changes at opcode 34 in callback inj2-lithium.mixins.json:ai.task.launch.BrainMixin ... Expected: [J, Ljava/util/Iterator;, ...BehaviorControl;] Found: [J, [L...BehaviorControl;, I]
[mixin log L1] Critical injection failure: LVT in net/minecraft/world/entity/ai/Brain::tickEachRunningBehavior(...)V ... (same)
   restored (Mojang's bodies): forgetOutdatedMemories()V, stopAll(...)V, tickEachRunningBehavior(...)V
   restored (Mojang's bodies): getAndSet(II)I, set(II)V, get(I)I
```
No `[LEFT OUT]` line on either side (0 calls to `host.failed`). The order of the three Brain names varies between runs: the first run's client side printed stopAll, tickEachRunningBehavior, forgetOutdatedMemories, which is the browser's order. The set of names is the same every time.

**Transformed bytecode** (`javap -c -p -l`, `D\harness\out-client\Brain-out.javap.txt`; `out-server\` has the same lines at the same line numbers):
```
1255: public void stopAll(net.minecraft.server.level.ServerLevel, E);
   9: invokevirtual getRunningBehaviors:()Ljava/util/List;        12: List.iterator   31: Iterator.next
  46: aload_0 aload_1 aload_2 aconst_null lload_3 aload 5 aload 6
  55: invokevirtual handler$zza000$lithium$removeStoppedTask:(ServerLevel;LivingEntity;CallbackInfo;JLjava/util/Iterator;BehaviorControl;)V
  58: invokeinterface BehaviorControl.doStop:(ServerLevel;LivingEntity;J)V
1295: private void tickEachRunningBehavior(net.minecraft.server.level.ServerLevel, E);
  43: invokeinterface BehaviorControl.tickOrStop:(ServerLevel;LivingEntity;J)V
  57: invokevirtual handler$zza000$lithium$removeTaskIfStopped:(ServerLevel;LivingEntity;CallbackInfo;JLjava/util/Iterator;BehaviorControl;)V
1239: private void forgetOutdatedMemories();
   9: invokedynamic accept:()Ljava/util/function/Consumer;   (Mojang's MemorySlot ticker)
  17: invokevirtual modify$zzb000$lithium$tickExpiringSlotsTrackingChanges:(Consumer;)Consumer;
  20: invokeinterface Collection.forEach:(Consumer;)V
getRunningBehaviors(): 1: invokevirtual getCurrentlyRunningTasks:()L.../lithium/common/util/collections/MaskedList;   (Lithium @Overwrite)
```
The same class also has the rest of Lithium's Brain work: `startEachNonRunningBehavior` (Lithium @Overwrite), `reinitializeBrainCollections`/`reinitializeTasksSorted`/`onPossibleActivitiesChanged`/`addStartedTasks` (launch), and `increaseMemoryModCount`/`clearTrackingChanges`/`setTrackingChanges` (memory_changes, applied on the port's own `clearMemories`/`setMemoryInternal` bodies). It also has `filterSentinels` (useless_behaviors), and implements `MemoryModificationCounter` and `BrainAccessor`.

`D\harness\out-*\SimpleBitStorage-out.javap.txt`: `getAndSet` 23/46, `set` 23/46 and `get` 23 each call `invokevirtual redirect$zze000$lithium$skipValidation:(JJJ)V` (5 sites, the 5 `Validate.inclusiveBetween` calls of Mojang's bodies). The one `Validate.inclusiveBetween` left (line 150) is in the constructor, which Lithium does not target. The port's added bulk methods `web263UnpackRange/CountInto/PackFrom/ScanMask/UsedMask` and its `fill`/`getAll`/`unpack` bodies are still in the class.

**Offline equality, SimpleBitStorage** (`D\harness\src\SbsEquality.java`, `D\harness\sbs-equality.log`). Mojang's class, the port view and the WebMixin output were each loaded in their own class loader and given the same seeded random inputs: 400 storages, bits 1-31, size 1-4096, 200 get/set/getAndSet calls each.
```
in-range: ops 80000, mismatches (results or raw data) 0
out-of-range mojang:  set(64,1) threw IllegalArgumentException; set(3,16) threw IllegalArgumentException
out-of-range port:    set(64,1) threw IllegalArgumentException; set(3,16) threw IllegalArgumentException
out-of-range lithium(webmixin): set(64,1) threw ArrayIndexOutOfBoundsException; set(3,16) returned, get(3)=0, get(4)=0
```
In-range results are identical. Out of range, the checks are gone, which is what `no_validation` does on desktop. HotSpot needed `-XX:-BytecodeVerificationRemote` for the WebMixin output because `WebMixin.apply` writes with `COMPUTE_MAXS` only and keeps Mixin's merged frames. The browser JVM does not verify frames.

**Brain** was not executed offline: `stopAll`/`tickEachRunningBehavior` need a live `LivingEntity`/`ServerLevel`. Its proof is the bytecode above plus section 2's equivalence argument. That method body is exactly what Lithium runs on desktop, because it is Mojang's 26.3 body with Lithium's injections.

**How the browser picks it up** (read, not run). The translator's `resolve` diffs the transformed class against `m.base()` (the class with Mojang's bodies) and gives the edited methods their translated bodies. It prints `Mixins into ... fit Mojang's bodies, not the port's, for ...` from `m.restored()`. `WebMixin.transform` sets `base`/`restored` only when the retry on Mojang's bodies succeeded (`result != from && from != bytes`). A mixin that still fails goes to `host.failed` and is logged as "left out". `scripts\mod_engine\engine.txt` gives SimpleBitStorage `noweave` "except those named by a mixin rule", and `mixins.txt` 3513-3517 names `get(I)I`, `getAndSet(II)I` and `set(II)V`, so those three keep their entry checks. Brain has no `noweave` rule.

## 2. Condition 2: why Webcraft has its own Brain bodies, and what the fallback loses

**Origin.** `SRC\patches\port263\net\minecraft\world\entity\ai\Brain.json` (manifest entry `isolated: true`) and `...\util\SimpleBitStorage.json` came in with one commit: `50c8314 v26.3.1: Fabric Mixin support, subtitles fix, perf passes` ("Optimized chunk generation ... with ... zero-alloc hot paths"). Neither patch carries a comment, test or note about a translator bug or a 26.3 behaviour fix. `git grep` finds `web263GetAllBehaviors`, `web263ExpiringSlots` and `tickEachRunningBehavior` only in the patch and in `mixins.txt` (the mixin-rule list).

**What the Brain port does** (patch inserts; javap `D\jav\Brain-eng93.txt` vs `Brain-eng93-port.txt`):
- Mojang's `stopAll`/`tickEachRunningBehavior` call `getRunningBehaviors()`. In Mojang's 26.3 body that method allocates a new `ObjectArrayList` and walks priority map -> activity map -> behaviour set to collect the RUNNING ones (javap `getRunningBehaviors`, bytes 0-140) on every server tick for every mob with a Brain. The port replaces that with a cached flat array `web263AllBehaviors` (rebuilt only when behaviours change) and an index loop that checks `getStatus() == RUNNING`. It visits the same behaviours in the same nesting order and runs the same `doStop`/`tickOrStop` calls, without the per-tick allocation. That is a speed-up and nothing else: same calls, same order, same status filter.
- `forgetOutdatedMemories`: Mojang ticks every memory slot (`memories.values().forEach(MemorySlot::tick)`). The port walks only `web263ExpiringSlots`, a list `setMemoryInternal` fills with slots that `canExpire()`, de-duplicated by identity, and drops slots that no longer expire. Also a speed-up.
- Not touched by the fallback and still the port's: `tickSensors` (sensor array `web263Sensors`), the constructor/`addActivity`/`removeAllBehaviors`/`setActiveActivity` cache resets, and `startEachNonRunningBehavior`'s port body. Lithium @Overwrites that last one on desktop too, so it is Lithium's body both with and without the fallback.

**What the fallback loses, and what replaces it:**
- `stopAll`/`tickEachRunningBehavior`: the per-tick list build the port removed does not come back. Lithium's @Overwrite of `getRunningBehaviors()` returns its cached `MaskedList` of running tasks (javap above). Lithium's handlers keep that list current: `removeStoppedTask`/`removeTaskIfStopped` hide stopped tasks, and `addStartedTasks` shows started ones. So the loop now walks only running tasks with no list allocation (one iterator object), where the port walked every behaviour. The port's speed-up is supplied by Lithium itself, which is the purpose of `ai.task.launch`. Nothing functional is lost, because the calls and order are Mojang's. The port's `web263GetAllBehaviors`/`web263GetActiveBehaviors` have no callers left in the transformed class (javap: only their declarations at 1425/1510).
- `forgetOutdatedMemories`: Lithium's consumer ticks only `canExpire()` slots and counts changes for `memory_changes`. It still walks all slots, as Lithium does on desktop. Left-over port bookkeeping: `setMemoryInternal` (port body, javap out 535-600) still adds expiring slots to `web263ExpiringSlots`. Each slot is the persistent `memories` map value and the add is skipped when the slot is already in the list, so the list stays at or below the number of memory types and is cleared by `clearMemories` (javap out 419). It cannot grow without bound. The cost is a short scan per memory set, which is small.
- SimpleBitStorage: the port's inline checks are the port's version of the validation that Lithium removes. Mojang's body without validation (Lithium's result) does less work than the port body, and the in-range results are identical (section 1). The port's bulk methods stay.
- Translator workaround: none found. The patches have no comment or test naming one. The restored bodies use only `List.iterator`/`Iterator.next` on Lithium's `MaskedList` (Lithium's own Java) and `Collection.forEach`. These are the same paths as desktop and are not on the queue iterator path that A2's recipe 040 fixed. T29 ran the Lithium page with these exact restores (lines 894/2281/5963), held a 301 s join and a 600 s stay, and got `verdict: pass` (`H\T29-b93-29-test\VERDICT.md`).
- So option B (porting the two launch handlers onto the port's array locals) is **not** needed and was not done.

## 3. Console lines for a tester (client and server worker)

A **cold** start (empty storage) shows Mixin's own log of the first try on the port body, followed by the restore. The Critical lines are the first try and **not** a failure. The line that means **applied** is the `fit Mojang's bodies` line for the same class, with no `left out` line for the mixin. Read the result from these lines:

Client (main page, about 23 s cold in t29L; again at about 73 s for the integrated server start):
```
[mods] Mixins into net/minecraft/util/SimpleBitStorage fit Mojang's bodies, not the port's, for getAndSet(II)I, set(II)V, get(I)I
[mods] Mixins into net/minecraft/world/entity/ai/Brain fit Mojang's bodies, not the port's, for stopAll(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/LivingEntity;)V, tickEachRunningBehavior(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/LivingEntity;)V, forgetOutdatedMemories()V
```
Server worker (same text with the `[worker]` prefix, `log-warning` level):
```
[worker] [mods] Mixins into net/minecraft/util/SimpleBitStorage fit Mojang's bodies, not the port's, for getAndSet(II)I, set(II)V, get(I)I
[worker] [mods] Mixins into net/minecraft/world/entity/ai/Brain fit Mojang's bodies, not the port's, for stopAll(...)V, tickEachRunningBehavior(...)V, forgetOutdatedMemories()V
[worker] [mods] server ... ms: started with 150 mod(s), ... mixins left out 0, dormant hooks 12
```
Expected on a cold start only, immediately before the Brain line (2 on the client, 2 in the server worker), and **to be read as the first try**:
```
[mod-loader] Mixin: Critical injection failure: LVT in net/minecraft/world/entity/ai/Brain::stopAll(...)V has incompatible changes at opcode 34 in callback lithium.mixins.json:ai.task.launch.BrainMixin ...->@Inject::removeStoppedTask(...)
[mod-loader] Mixin: Critical injection failure: LVT in net/minecraft/world/entity/ai/Brain::tickEachRunningBehavior(...)V ... ->@Inject::removeTaskIfStopped(...)
```
A warm start (cached) shows only the two `fit Mojang's bodies` lines (t29L 7765-7766, 9098-9099, 12794-12795).
A real failure would look like `Mixin lithium.mixins.json:net.caffeinemc.mods.lithium.mixin.ai.task.launch.BrainMixin ... left out` or `mixins left out 1` on the server line. The order of the three Brain names may vary.

## 4. Files

| path | what |
|---|---|
| `D\FINDINGS-premise.md` | first-round premise check (sent as the question) |
| `D\jav\` | javap of Mojang's and the port's Brain / SimpleBitStorage (beta.93 engine) and of Lithium's three mixins |
| `D\harness\src\Inj2Harness.java` (sha256 `B4E8BC27C231BF66...`) | WebMixin.Host + transform driver |
| `D\harness\src\SbsEquality.java` (`2AA29D2BBFEBDA0C...`) | SimpleBitStorage three-way equality |
| `D\harness\cfg\inj2-lithium.mixins.json` (`7F1978239D593E70...`) | Lithium's Brain + SimpleBitStorage mixins, Lithium's own settings |
| `D\harness\mixinrt.jar` | `mixin-classes.zip` (sha256 `E98175C412D97517...`) as a jar + ASM version manifest section |
| `D\harness\run.ps1` | reproduces everything (compile, both sides, javap, equality) |
| `D\harness\run-client.log`, `run-server.log`, `sbs-equality.log` | outputs |
| `D\harness\out-client\`, `out-server\` | `*-in.class` (port view), `*-out.class` (WebMixin output), `*.javap.txt`. Hashes change between runs because the Brain name order varies; the bytecode lines quoted above stay the same. |

Engine zip used: `SRC\build\mod-engine\engine-classes.zip` (sha256 `7B344E0152C3F4B6...`).

## 5. Not checked, risks

- No browser run (JJ online). The tester check is section 3.
- Brain's restored methods were not executed offline (they need a live entity and level). The proof is the bytecode plus the fact that the method is exactly Lithium-on-Mojang.
- T29's join was to an external server (localhost:25599), where mob brains tick on that server, not in the page. So the restored Brain bodies have not been seen ticking mobs in a browser world yet; a singleplayer or LAN-host world with mobs would exercise them.
- Harness differences: no Lithium config plugin, no other mods' mixins, ASM version manifest (section 1). SimpleBitStorage `get`/`set`/`getAndSet` now run Lithium's translated bodies through their mixin entry checks instead of the port's compiled body. That is the cost of running the mod at all (option B would have the same cost there) and was not timed.
- `mixin-classes.zip` was built from the beta.93 release commit (`SRC` working tree differs only in `WebMain.java` and `WebMods.java`, not in `scripts\mod_engine\mixin`). It was not byte-compared with the page's own packed copy.
