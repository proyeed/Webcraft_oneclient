# RULE1: particle_core's setting works in low-memory mode, polytone ships exactly as in its jar (ruling F9b option A), and the bare ThreadingDetector body is audited (item it_ccb4899d)

Written 2026-12-28, about 1:12 PM PST. `R` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RULE1-particles-polytone`, `H` = `...\webcraft-goal\handover`, `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.

This was done offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run. I wrote only inside `R`. FB2, FB3, B90, B33S and ENG1 files were only read; B33S's tools were copied to `R\tools\b33s` and not edited. **No engine change is needed**, so there is no engine patch file. No mixin was switched off or skipped, no `require=0` was added, and no handler body was changed.

## 0. Result

| part | what changed | proof |
|---|---|---|
| F9a particle_core | Its own `@ModifyConstant` now lists `{1024, 256, 16384}`. 256 is the port's low-memory queue size, so `maxParticlesPerSheet` sets the queue size in both modes, as it does on a PC. The handler is unchanged. | `check_rule1.py rule1`: capacity = cfg in all 4 runs (cfg 16384 and 2000, lowmem off and on) |
| F9b polytone (ruling: option A) | Polytone's `ParticleGroupMixin` is shipped byte-for-byte as in `polytone-fabric-26.2-5.10.2.jar`. This override entry loads before B4's entry and wins over it. The jar mixin still goes through Mixin and is merged, and its `require=0` ModifyArg matches 0 targets, the same as on the PC. | `pc` and `rule1`: the polytone handler is merged with 0 call sites; capacity = cfg; cap 16384, reservoir 12288, band 4096 (normal mode); failures=0. `mut-b4` (B4 kept) is caught. |
| FB2:49 ThreadingDetector | No change. On JJ's PC and in Webcraft, Lithium's own `chunk.no_locking` overwrites `PalettedContainer.acquire/release` with empty bodies, so `ThreadingDetector.checkAndLock/checkAndUnlock` are never called. The PC runs no real code there either. | harness `ptd-pc` and `ptd-lith`: woven `acquire()` and `release()` are both `0: return`, with no `checkAndLock` or `checkAndUnlock` call |
| check builds | Both b93-33s pages + `R\ports`: **340 ok / 0 FAIL / 1 skip** (S1-023), with the same 341 recipe lines as B33S. Ports stay at 655 (2 changed, 0 added, 0 removed). `syntax check: ok 12 scripts`. | `R\logs\build-*.log`, `pagediff-*.txt`, `cmplog.txt` |

Mutants were all caught: `mut-b4`, `mut-no256` (byte-equal to FB3's current entry), `mut-257` and `mut-only256` each give `RESULT ... FAIL`, and the unmodified b33s state also fails the check (section 4).

## 1. When low-memory mode turns on (F9a question)

`ParticleGroup`'s `WEB263_LOW_MEM = Boolean.getBoolean("minecraft.lowmem") || Boolean.getBoolean("web263.lowmemCull")` (`S\port263\java\net\minecraft\client\particle\ParticleGroup.java`).
- **`web263.lowmemCull`** is set at every start by `S\target_teavm_263\src\main\java\net\minecraft\client\web\WebMain.java:110` to `lowEndDevice()` (line 1136). That function returns:
  - `true` when `navigator.deviceMemory <= 4`;
  - the weak-GPU flag when `deviceMemory >= 8` (`__minecraftWebWeakGpu`/`__twitcraftWeakGpu`);
  - when `deviceMemory` is missing, `true` if `hardwareConcurrency <= 4`, or the user agent has `CrOS`, or the GPU is weak.
  - Chrome reports `deviceMemory` as at most 8, so **any 4 GB Chromebook runs in low-memory mode**, while an 8 GB one does so only with a weak GPU.
- **`minecraft.lowmem`** is never set anywhere in `S` (searched `target_teavm_263`, `port263`, `site`, `game263-teavm`). It is only read: by `Options.load` (low-memory default options on a first start), by `LevelExtractor` and by `ParticleGroup`. So in practice it is off.

## 2. F9a: particle_core in low-memory mode

The port's `<init>` is `new ArrayDeque<>(WEB263_LOW_MEM ? 256 : 1024)`. FB3's entry targeted only 1024 (and Mojang's 16384), so in low-memory mode the setting was ignored and the queue stayed at 256.

The new entry (`R\tools\PortRule1.java`, kind `pg-particle_core`) changes only the annotation:
- before: `constant={@Constant(intValue=16384)}`
- after: `{1024, 256, 16384}`

Each of 1024 and 256 occurs once in the port's `<init>`. 16384 is kept so the handler still fits a restored Mojang `<init>`. Woven port `<init>` (harness `rule1`):
```
 9: getstatic WEB263_LOW_MEM  12: ifeq 25
15: aload_0  16: sipush 256   19: invokevirtual constant$zzd000$particle_core$modifyParticleMaxCount  22: goto 32
25: aload_0  26: sipush 1024  29: invokevirtual constant$zzd000$particle_core$modifyParticleMaxCount
32: invokespecial java/util/ArrayDeque."<init>":(I)V
```
On a PC, particle_core's setting only sets the queue's starting size. Mojang's `add()` cap (16384 / 12288 / 4096) is not a particle_core target on 26.2 or 26.3, so it is the same with or without the mod. The port's low-memory `add()` cap (1024 / 768 / 256) is a Webcraft engine value that no mod targets on a PC. It is unchanged; see section 6.

## 3. F9b: polytone exactly as in its jar (ruling option A)

**Evidence** (`R\evidence\javap-polytone-ParticleGroupMixin-jar.txt`):
- Jar: `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polytone-fabric-26.2-5.10.2.jar`. `fabric.mod.json` gives version `26.2-5.10.2` and `minecraft >=26.2 <26.2.1`. FB1's `configs.json` lists the same jar as the pack's polytone.
- `net/mehvahdjukaar/polytone/mixins/ParticleGroupMixin.class` is 925 bytes, sha256 `52D9DE98222292E67BE0FA09D4E8948A680303B86569F156D67C9CF7F9F5AEEE`. It has one handler:
  ```
  private int polytone$increaseEvictingQueueSize(int);   0: iload_1  1: bipush 50  3: imul  4: ireturn
  @ModifyArg(method=["<init>"], require=0, at=@At(value="INVOKE", target="Lcom/google/common/collect/EvictingQueue;create(I)Lcom/google/common/collect/EvictingQueue;"))
  ```
- Mojang 26.2 has no `EvictingQueue` in any particle class. The only class that uses it is `com/mojang/blaze3d/opengl/GlDebug`.
- The 26.2 and 26.3 `ParticleGroup` bodies are identical: `javap -c` with constant-pool indexes masked shows 0 differing lines (`R\logs\mojang-262-vs-263-ParticleGroup.txt`). So the harness's Mojang 26.3 bytes stand in for JJ's 26.2 PC.
- No other polytone mixin changes particle limits. `ParticleEngineMixin` is `makeParticle` RETURN, and `QuadParticleGroupMixin` is a Frustum redirect.
- The `add()` ModifyConstants `increaseParticleLimit`/`increaseParticleBand` and the `ArrayDeque.<init>` retarget come from Webcraft's B4 entry, "Polytone: 50x particle limit on Webcraft's ParticleGroup ...". It is in `H\B90-beta90\p1\ports\09-U1-20-B4\20-B4.json` and was ported to sha `322C529B...C578`, 1144 bytes.

**Override**: `R\ports\RULE1-ports.json` entry 2 has `original` = `ported` = the jar's 925 bytes. `reapply.py load_ports` keeps the **first** entry for each original (`if e['original'] in seen: continue`), so with `R\ports` at the front of `B93_FIRST_PORTS`, B4's entry is never used. B90's folder is not edited.
- The page's `webcraftSourcePort` returns the same bytes and logs the entry name once. Mixin then loads and applies the jar mixin as the PC does.
- This is not a skip: the mixin is in its config, it is prepared and merged, and only its own `require=0` target is missing.

## 4. Raw proof output

The harness is FB3's copy of FB1's harness (Webcraft's own WebMixin; `R\tools\cls` copied from FB3, source in `R\tools\Harness-FB3-copy.java`). The runner is `R\tools\run_rule1.py <scenario>`, which puts the mod-class overlay before FB1's `modcp-noplugin.zip`. The checker is `R\tools\check_rule1.py`.

The checker is a small stack interpreter over `javap -c` of the woven `<clinit>`, `<init>` and `add()`. It interprets each merged mod handler from its own woven bytecode, and a body that reads `PcConfigImpl.getMaxParticlesPerSheet` returns `cfg`. It also runs `<clinit>` with `web263.lowmemCull` on or off. Logs are in `R\logs\run-all.txt` and `R\logs\check-behaviour.txt`.
```
== pc ParticleGroup ... [result] transformed=true failures=0 restored=null
== rule1 ...            [result] transformed=true failures=0 restored=null
(b33s, mut-b4, mut-no256, mut-257, mut-only256: all failures=0 restored=null)

== pc | polytone handlers merged: ['increaseEvictingQueueSize'] | polytone call sites: 0
   ok   cfg=16384 lowmem=False capacity=16384   cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
   ok   cfg=16384 lowmem=True  capacity=16384   cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
   ok   cfg=2000  lowmem=False capacity=2000    cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
   ok   cfg=2000  lowmem=True  capacity=2000    cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
RESULT pc expect pc PASS
== rule1 | polytone handlers merged: ['increaseEvictingQueueSize'] | polytone call sites: 0
   ok   cfg=16384 lowmem=False capacity=16384   cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
   ok   cfg=16384 lowmem=True  capacity=16384   cap=1024    reservoir_start=768     band=256.0    particle_core calls=1 polytone calls=0
   ok   cfg=2000  lowmem=False capacity=2000    cap=16384   reservoir_start=12288   band=4096.0   particle_core calls=1 polytone calls=0
   ok   cfg=2000  lowmem=True  capacity=2000    cap=1024    reservoir_start=768     band=256.0    particle_core calls=1 polytone calls=0
RESULT rule1 expect rule1 PASS
== b33s (what b93-33s ships today) | polytone merged: ['increaseParticleBand','increaseParticleLimit','increaseEvictingQueueSize'] | call sites: 1
   FAIL cfg=16384 lowmem=False capacity=819200  cap=16384 ...  particle_core calls=1 polytone calls=1
   FAIL cfg=16384 lowmem=True  capacity=12800   cap=1024  ...  particle_core calls=0 polytone calls=1
RESULT b33s expect rule1 FAIL
== mut-b4 (RULE1 particle_core, B4 polytone kept)
   FAIL cfg=16384 lowmem=False capacity=819200  ... polytone calls=1          -> RESULT FAIL
== mut-no256 (= FB3's entry, sha E1872D87...63CC5)
   FAIL cfg=16384 lowmem=True  capacity=256     ... particle_core calls=0     -> RESULT FAIL
== mut-257      FAIL lowmem=True capacity=256                                  -> RESULT FAIL
== mut-only256  FAIL lowmem=False capacity=1024                                -> RESULT FAIL
```
The b33s rows show today's state: normal mode preallocates cfg x50 = 819,200 slots per group with a cap of still 16,384, and in low-memory mode the setting is ignored (12,800 = 256 x 50).

## 5. FB2:49: why `ThreadingDetector.checkAndUnlock` is bare, and what a PC runs

- **Why it is bare:** `S\patches\port263\net\minecraft\util\ThreadingDetector.json` deletes both lock bodies (`[{"start":972,"delete":587},{"start":1599,"delete":504}]`), and the port source has `checkAndLock() {}` and `checkAndUnlock() {}`. Git history for both files has only `04969cf 2026-11-18 Initial commit` (upstream), and no comment gives a reason. The Mojang 26.2 body (`R\evidence\javap-ThreadingDetector-26.2.txt`) uses a `Semaphore` plus a `ReentrantLock` and throws the "Accessing PalettedContainer from multiple threads" crash.
- **Users:**
  - In 26.2 and 26.3 Mojang: `PalettedContainer` (`acquire`/`release`), and `LegacyRandomSource`, which only calls the static `makeThreadingException`. The port keeps that method intact.
  - In the engine's port classes: `ThreadingDetector` and `PalettedContainer` only.
  - See `R\logs\threadingdetector-users.txt`.
- **What JJ's PC runs:** JJ's instance has `lithium-fabric-0.26.4+mc26.3.jar`, with an empty `lithium.properties`, so all defaults are on. Lithium's `chunk.no_locking.PalettedContainerMixin` does two things:
  - It `@Overwrite`s `acquire()` and `release()` with `0: return`.
  - It nulls `threadingDetector` in all 3 constructors (`R\evidence\javap-lithium-no_locking-PalettedContainerMixin.txt`).
  FerriteCore's `useSmallThreadingDetector=true` (set by PolyPlus `ModConfigDefaults`) is turned off by FerriteCore itself when Lithium is present. Webcraft consoles show the same, for example `H\..\E-tools\E7-k10-console.log:304`: `Mixin malte0811.ferritecore.mixin.threaddetec.PalettedContainerMixin is disabled automatically as lithium is installed`. **So a PC never runs ThreadingDetector's lock code**, and zfastnoise's skipped `acquire()` and the extra `release()` are no-ops on both sides.
- **Harness:** `ptd-pc` uses Mojang bytes and `ptd-lith` uses the port body, each with the Lithium no_locking and FerriteCore threaddetec configs (FerriteCore's plugin is removed as in FB1). Both give `failures=0`, `Method overwrite conflict for acquire/release in ferritecore ... previously written by ...lithium...no_locking.PalettedContainerMixin. Skipping method.`, and a woven `acquire()` and `release()` of `0: return` with no `checkAndLock`/`checkAndUnlock` left (`R\evidence\woven-ptd-lith-acquire-release.txt`). Both pages carry all 140 jars, Lithium included (L2 hand-over).
- **Conclusion:** the bare port body is never reached in JJ's pack, and the PC runs no real code at that spot. So by the ruling ("if it does, make it real") nothing changes. If Lithium's `chunk.no_locking` were ever turned off, the port would differ from a PC: Mojang's semaphore detector would run on a PC, and the bare body would run in Webcraft. That is not JJ's config.

## 6. Fold-in steps for the next build

1. Put `H\RULE1-particles-polytone\ports` at the **front** of `B93_FIRST_PORTS`, as `R\tools\build22-rule1.py` does (diff against B33S's `build22-b33s.py`: that one line plus a header comment). It must load before FB3's `ports` (particle_core, same original) and before `B90-beta90\p1\ports` (B4 polytone, same original). Keep FB3's folder in `B93_EXTRA_PORTS` for its 3 other entries.
2. Expected result: ports stay at 655, and the port table changes in 2 places and adds or removes none. The 2 changes are FB3 particle_core → RULE1 particle_core, and B4 polytone → RULE1 polytone (jar bytes). All recipe lines are unchanged.
3. Console lines for a later browser test:
   - `[mods] Applied source compatibility port: Particle Core: ... {1024, 256, 16384} ... (RULE1, replaces FB3 entry)` once.
   - `... Polytone: ParticleGroupMixin shipped exactly as in polytone-fabric-26.2-5.10.2.jar ... (RULE1 ...)` once.
   - **No** `Polytone: 50x particle limit` line.
   - 0 `Critical injection failure` and 0 `left out` lines for `ParticleGroupCountMixin` or `ParticleGroupMixin`.
   - Particles look normal, and on a 4 GB device there is no heap jump when particle groups are first created.
4. Not changed, and a conductor/JJ call if wanted: the port's low-memory `add()` cap of 1024 / 768 / 256. It is a Webcraft engine memory value with no mod target on a PC. Normal mode matches a PC exactly.

Check-build pages (**check builds, not for testing**). Output is in `R\build`, made with `R\tools\build-rule1.ps1` (B33S `build.ps1` with output, log path and builder script changed):

| page | bytes | sha256 | recipes | ports | cache tag |
|---|---|---|---|---|---|
| `webcraft-v31-preview-b93-33s-rule1check-lithium.html` | 134,797,241 | `3A3DF3CD7DE8F812DB0CACD144D230E45AAFB134530C0645F9874F17F480E7DC` | 340 ok / 0 FAIL / 1 skip | 655 | `wc-b848a75de7` |
| `webcraft-v31-preview-b93-33s-rule1check.html` | 134,797,241 | `E958CB0A258682F24EA88F01F96805C89BB37848E2DC989D69E28F0A8AFC3279` | 340 ok / 0 FAIL / 1 skip | 655 | `wc-6a4a88a381` |

Page diff against B33S (`R\tools\b33s\pagediff-b33s.py`, `R\logs\pagediff-*.txt`), the same on both pages:
- Only `p-jvm` and `js_translator` differ.
- The bridge, inline scripts and js_all are equal.
- old == new after cache-tag and port-table normalisation: `True`.
- Ports 655 → 655, GPU relocations the same, `added []`, `removed []`, `changed` = exactly the 2 entries above.

Builder: `syntax check: ok 12 scripts`, and `weave tag: 292 of 341 recipes keyed, 14 neutral-listed left out` (the same as B33S). `R\logs\cmplog.txt`: lithium and plain each have 341 recipe lines, with 0 differing from B33S's logs.

Files and hashes are listed in `R\logs\sha256.txt`. Key entries:
- `R\ports\RULE1-ports.json` (2 entries, 8,286 bytes): `0BB10F5183F435AF49C85D508564FA063E5F6804A8DBB6F1EC9F0D30A8F5D007`
- particle_core original `6B1F038F...0CAC43` (from `particle_core-0.3.3+fix1+26.2.jar`) → RULE1 `02E41CFB25376F889930BF09473EA53DD639CBC7AAA04B7F449630FBDAE0A78E`
- polytone original = ported `52D9DE98222292E67BE0FA09D4E8948A680303B86569F156D67C9CF7F9F5AEEE`

## 7. Not checked, risks

- No browser run. The harness runs Webcraft's WebMixin on the JVM, not in the translator, and particle_core's conditional-mixin tester did not run (as in FB3).
- `check_rule1.py` interprets the woven bytecode. It reads the config value as the input `cfg`, and does not load fzzy_config.
- Memory went down compared with b93-33s. In normal mode the starting queue is cfg instead of cfg x50, so with JJ's cfg of 16384 the queue holds 16,384 slots instead of 819,200 per group. In low-memory mode the starting queue now follows cfg (16,384 by default) instead of 12,800, which is about the same size.
- On the plain page, whether Lithium's no_locking mixin applies to an early-defined `PalettedContainer` (the L2 topic) was not checked in a browser. Either way, `release()` ends in an empty body.
