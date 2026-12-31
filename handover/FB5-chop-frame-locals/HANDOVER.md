# FB5: CHOP-frame locals: Webcraft matches a PC; inventory of affected injectors; fix C (retry frame metadata)

Written 2026-12-28 (item it_881cab51, conductor ruling: A + C, B out). `F5` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB5-chop-frame-locals`, `F2` = `...\handover\FB2-server-fallback-ports`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.
Offline only (JJ online): no browser, no CDP, no InitTest, no engine build. Nothing written outside `F5`. No mixin switched off, no `require=0`, no mixin skipped.

## 0. Result

1. **The CHOP math matches a PC (ruling A).** Webcraft's Mixin `Locals.class` (sha256 `3B8B34FF567F911BB691A2C33665D39BA61ED92A0D34B5E96C3A379502751C23`) and `ClassInfo$FrameData.class` (`1F8350A441BF9DEC5966C045FE51BB8E1E2B22ADD4297D085E3ECA656372E9C4`) are byte-identical to Fabric's `sponge-mixin-0.17.5+mixin.0.8.7` in the Prism libraries. Both Mixin services read class metadata the same way: `MixinServiceKnot.getClassNode(name, rt)` uses flags 0, and so does `WebMixinService`. `ClassInfo.forName` adds expanded frames only when `CLASSREADER_EXPAND_FRAMES` is on, which it is not by default on either. So for the same bytes, the locals Mixin computes after a CHOP frame are the same on JJ's PC and in Webcraft. FB2's 1.2 loop shape stays, because it is the port shape for the one affected injector (section 2).
2. **Inventory (step 2): one injector is affected.** Across all 140 jars plus Webcraft's Fabric API, 191 handlers read locals into 74 classes that Webcraft ports: 181 use MixinExtras `@Local` and 10 use `@Inject(locals=CAPTURE_*)`. I ran each of those 74 classes (client and server, 99 runs) twice: once with Mixin's stock frame math and once with a correct-math oracle. Exactly one result changes: **Lithium `world.explosions.block_raycast.skip_air.no_air_counting.ServerLevelMixin.runDelayedExplosionWithoutCountingBlocks`**, an `@Local(name="explosion")` at the final RETURN of `ServerLevel.explode`. On the 26.2 Mojang body (JJ's PC) the method ends without a CHOP frame, so `explosion` is visible; on the port it is not. FB2's 1.2 loop shape fixes it (rerun here, 2.3). No other injector needs a port shape.
3. **Fix C is done and proven in the harness. It ships as an engine patch** to `SRC\scripts\mod_engine\mixin\WebMixin.java`, which is compiled into `mixin-classes.zip` (page chunk `p-engine-mixins`). Neither a recipe nor a port entry can reach it (section 4). The harness sees a Mojang-body retry in 37 class/side runs. C changes the result of **one**: the ServerLevel retry for that same Lithium mixin, which in b93-32 only worked by accident. With FB2's ServerLevel port shape in place, C changes **nothing** (0 of 107 class/side runs differ). So C may only ship together with FB2's ServerLevel engine patch, or after it.
4. **A deliberately broken C was caught.** In the broken version the frames are rebuilt from the right bytes but with expanded frames, which gives CHOP math a PC does not use. It makes the ServerLevel retry succeed where a PC 26.3 run rejects the mixin.
5. **Check builds of both b93-32 pages pass** (b93-32 line plus FB2's ports; FB5 adds no page entries): 310 ok / 0 FAIL / 1 skip on each, details in section 6.

## 1. Where Webcraft's frame metadata comes from (the trace)

- `ClassInfo` is cached per class name, and the first creator wins (`ClassInfo.forName` / `fromClassNode`, decompiled in `F5\work\decomp\out\ClassInfo.java`). The harness printout (`F5\work\h\base\ServerLevel-server.txt`, `[FB5 frames]` lines) shows that ServerLevel's ClassInfo is not cached before `WebMixin.transform`. It is created during the transform by `forName`, from the host's bytes, read without expanded frames: `FrameData[... type=CHOP, locals=2 size=17], FrameData[... type=CHOP, locals=1 size=17]`.
- `FrameData.size` is `max(rawSize, firstNonArgLocalIndex)`, and for a CHOP frame `Locals.getAdjustedFrameSize` subtracts that size. So every local past the parameters is reset at a CHOP frame. This is upstream Mixin 0.8.7 / Fabric 0.17.5 behaviour and is identical on a PC.
- Desktop reference: Mixin's own `Locals.getLocalsAt`, with ClassInfo built from the same bytes the way Knot builds it (`F5\evidence\locals-final-return-26.2-26.3-port.txt`):

| bytes | locals at the final RETURN of `explode` (slots 17+) |
|---|---|
| 26.2 client jar (JJ's PC) | `17=blockInteraction 18=center 19=explosion 20=blockCount 21=explosionParticle 22=var22 23=player 24=playerKnockback` |
| 26.3 client jar | all lost |
| Webcraft port (b93-32) | all lost |
| Webcraft port with FB2's 1.2 loop shape (javac-built) | `17=blockInteraction 18=center 19=explosion 20=blockCount 21=explosionParticle 22=playerIterator 23=player 24=playerKnockback` |

With FB2's shape, the Lithium injector sees what it sees on JJ's 26.2 PC.

## 2. Inventory method and output (step 2)

- `F5\tools\scan.py` indexes every mixin of every config: 3,629 mixins, written to `F5\work\index-all.json`. It also lists the local-reading handlers whose target Webcraft ports (`F5\work\locals-handlers.json`; per-class counts in `F5\logs\scan.txt`).
- `F5\tools\run5.py` runs FB1/FB2's harness on any class. The harness is Webcraft's own WebMixin on the JVM, with every config into the class, trimmed to that class and with plugins removed. Two passes over the 74 classes, fix C off:
  - `stock`: Mixin as shipped.
  - `truth`: an oracle only. The target's ClassInfo is pre-built from expanded frames (`-Dfb5.truth=true` in `F5\tools\src\Harness.java`), which gives the correct CHOP arithmetic.
- `F5\tools\cmp5.py stock truth` compares the result line, culprits, `[FAILED]` mixins and every woven method body (`F5\logs\cmp-stock-truth.txt`):
```
== net.minecraft.server.level.ServerLevel-client / -server
  stock: restored=[explode(...)V]   culprits stock: ['lithium.mixins.json:world.explosions.block_raycast.skip_air.no_air_counting.ServerLevelMixin']
  truth: restored=null              culprits truth: []
== net.minecraft.world.entity.ai.Brain-client / -server
  restored sets equal, listed in a different order; woven bodies identical
classes/sides that differ: 4   (2 real: ServerLevel; 2 order-only: Brain)
```
- **26.2 check for the one hit:** 26.2's `explode` ends with `same` frames (no CHOP), so `explosion` is visible (table in section 1). The port shape is FB2's 1.2 patch, `F2\patches\port263\net\minecraft\server\level\ServerLevel.json` (sha256 `442301EE40AD57A0434939A5068CAE75BD07135AB082907FF5167FC4B6225644`).

### 2.3 Harness proof for the port shape, with C on

`run5.py c-fb2` uses FB2's javac-built port classes and FB2's three mod entries, with C on (`F5\logs\run-c-fb2.txt`):
```
c-fb2 net.minecraft.server.level.ServerLevel client exit 0 [result] transformed=true failures=0 restored=null
c-fb2 net.minecraft.server.level.ServerLevel server exit 0 [result] transformed=true failures=0 restored=null
c-fb2 net.minecraft.world.entity.LivingEntity client/server ... restored=null
c-fb2 net.minecraft.server.level.ChunkMap client/server ... restored=null
c-fb2 net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator client/server ... restored=null
```
The same holds with the exact engine-patch WebMixin on the classpath: `enginepatch-fb2 ServerLevel client/server ... failures=0 restored=null`.

## 3. Fix C (step 3)

- **Bug:** `WebMixin.transform` retries a failing mixin on Mojang's bodies (`Official.with`/`without`). But `ClassInfo`, including its `FrameData` per method, still describes the bytes it was first built from, which are the port's. `Locals.getLocalsAt` pairs FrameData with the woven body's frames by index, so on a restored body a mod can get a wrong local with no error. That is how b93-32's Lithium retry "worked": the port's 17 frame entries were applied to Mojang's 16 frames.
- **Fix:** before every `apply`, if the bytes differ from those the metadata was built from, each method's FrameData is rebuilt from the bytes about to be woven. They are read the way `ClassInfo.forName` reads them (same flags), so the math is the same as Fabric Loader's. The fix calls `ClassInfo.Method.gatherFrames` through reflection and sets `ClassInfo.Method.frames`. Nothing else in ClassInfo changes.
- **Retries whose result changes with C** (`F5\logs\cmp-stock-c.txt`, every class/side the harness runs, b93-32 inputs):
```
== net.minecraft.server.level.ServerLevel-client / -server
  stock: failures=0 restored=[explode(...)V]
  c:     failures=1 restored=[]     failed c: ['net.caffeinemc.mods.lithium...no_air_counting.ServerLevelMixin']
classes/sides that differ: 2
```
- **All other retries are unchanged.** C rebuilt their frame metadata (`[FB5 frames] ... rebuilt` lines in `F5\work\h5\c\*.txt`), yet they give identical results and identical woven bodies. They are the 37 class/side runs with `restored=[...]` in `F5\logs\run-stock.txt`:
  - client classes: Minecraft, Hud, PictureInPictureRenderer, PauseScreen, TitleScreen, ClientLevel, GameRenderer, LevelRenderer, BlockEntityRenderDispatcher, SectionCompiler, EntityRenderDispatcher, RenderTypeFeatureRenderer$Group, ClientLanguage, ModelManager, ParticleGroup, ServerSelectionList$OnlineServerEntry;
  - shared/server classes: MinecraftServer, ChunkMap, ServerPlayerGameMode, FolderRepositorySource, Entity, LivingEntity, Brain, StateDefinition, NoiseBasedChunkGenerator, SimpleBitStorage.
- **The accidental retry is covered.** With FB2's port classes, `cmp5.py stock-fb2 c-fb2` reports `classes/sides that differ: 0` (`F5\logs\cmp-stockfb2-cfb2.txt`), and ServerLevel no longer retries at all (`restored=null`). Brain and SimpleBitStorage (INJ2's classes) retry with identical results with and without C.
- **Order:** C must not ship before FB2's ServerLevel engine patch. Otherwise Lithium's no_air_counting mixin is left out (a reported failure) in the browser, just as it would be on a PC running 26.3. Shipped together, they change nothing except correctness.

## 4. What carries C, files

C is an **engine patch**. `WebMixin` lives in `SRC\scripts\mod_engine\mixin\WebMixin.java`, and the engine build compiles it into `mixin-classes.zip` (page chunk `p-engine-mixins`, a class zip). Recipes only patch JS members, and port entries only replace mod-jar files (`webcraftSourcePort` runs on mod bytes), so neither can carry it.

| file | bytes | sha256 |
|---|---|---|
| `F5\patches\scripts\mod_engine\mixin\WebMixin.java` (patched source; replaces `SRC\scripts\mod_engine\mixin\WebMixin.java`) | 11,799 | `3925BE98B664F24A23773D72999DCAA1B6B476542F667990CD5341E235021422` |
| `F5\patches\WebMixin-FB5.diff` (39 lines added) | 6,504 | `7F5B9BC7C19F00AACA789276A37FC60388870AEB1FFD07E946C4E7137C2B1387` |
| original `SRC\scripts\mod_engine\mixin\WebMixin.java` | 9,877 | `2611D77E594B51E8C2F259F0E33DE4C95AF5C06097818A136EC2B183D653FBD7` |
| compile check `F5\work\wmcheck\net\minecraft\client\web\mixin\WebMixin.class` (javac with the other 5 mixin sources, against the b93 mixin classes) | 12,597 | `B0F14A44B5C2BB6B6F5A4E1D27A5E3342777303DDDED4E47EDAA80807E7A1493` |

- **Harness copy:** `F5\tools\src\net\minecraft\client\web\mixin\WebMixin.java` has the same change, plus FB1's print lines and harness-only switches (`-Dfb5.c=false`, `-Dfb5.truth`, `-Dfb5.broken`, `-Dfb5.verbose`). The engine patch has none of these.
- **Engine-patch class in the harness:** the engine patch's own compiled class was also run (`run5.py enginepatch`, with `FB5_CPFIRST=F5\work\wmcheck`):
  - ServerLevel: `failures=1 restored=[]`, as with C.
  - Brain and SimpleBitStorage: unchanged.
  - with FB2's ServerLevel: `restored=null`.

## 5. Broken fix caught

`-Dfb5.broken=true` rebuilds the frame metadata from the right bytes but reads them with expanded frames. That is correct CHOP math, which is more permissive than a PC. From `F5\logs\cmp-c-broken.txt`:
```
== net.minecraft.server.level.ServerLevel-client / -server
  c:        failures=1 restored=[]            failed c: [...no_air_counting.ServerLevelMixin]
  c-broken: failures=0 restored=[explode(...)V]
```
The PC reference in section 1 (26.3 jar: `explosion` lost) says the mixin cannot apply on Mojang's 26.3 body. The broken version applies it anyway, so it accepts a mixin a PC rejects. Caught.

## 6. Check builds

`F5\tools\build.ps1 -kind lithium|plain` is FB2's check build: B32's exact b93-32 recipe line, with `F2\ports` first in `B93_FIRST_PORTS`. FB5 adds no page entry of its own. Logs are in `F5\logs\build-lithium.log` and `F5\logs\build-plain.log`.

| | lithium | plain |
|---|---|---|
| file | `F5\build\webcraft-v31-preview-b93-32-fb5-lithium.html` | `F5\build\webcraft-v31-preview-b93-32-fb5.html` |
| bytes | 134,747,799 | 134,747,799 |
| sha256 | `7E61427F80318BB1C339671086E3ADD9D8489B3CF182CB8152501C1D27BAB8C5` | `45C070A3DB901455C1610D449F748C3674DD326DAD0DF13799D8B503725C13D8` |
| ok / FAIL / skip | 310 / 0 / 1 (only `S1-023-remap-scan-indexof`, the known skip) | 310 / 0 / 1 |
| ports | 648 | 648 |
| node --check | `syntax check: ok 11 scripts` | same |
| time | 58 s | 63 s |

Both are byte-identical to FB2's check builds, as expected, because C does not touch the page. Nothing was copied to the Desktop.

## 7. Fold-in

1. **Engine build:** apply FB2's three port263 patches (`F2\patches\port263\...`, FB2 HANDOVER section 6) **and** `F5\patches\scripts\mod_engine\mixin\WebMixin.java` in the same build. Do not ship C alone (section 3, order).
2. **After that build, rerun the harness:** `python F5\tools\run5.py c <the classes in F5\logs\scan.txt>`, pointing `FB5_ENGINE` at the built engine classes, then run `cmp5.py`. Expect ServerLevel `restored=null`, and no `[FAILED]` that b93-32 does not already have.
3. **Page build:** put FB2's `ports` folder first in `B93_FIRST_PORTS`, unchanged from FB2.

## 8. Console lines for a later browser test

- **0** lines `Mixins into net/minecraft/server/level/ServerLevel fit Mojang's bodies`, and no left-out or failed line for `no_air_counting.ServerLevelMixin` (after the engine build with FB2 + FB5).
- The other `fit Mojang's bodies` lines that b93-32 prints stay the same set, because C changes no other retry.
- If a failure line for `lithium ... no_air_counting.ServerLevelMixin` appears, C shipped without FB2's ServerLevel patch, which is the wrong fold-in order.

## 9. Not checked, risks

- No browser run. C uses reflection inside WebMixin: `getDeclaredMethod`/`getDeclaredField`, `setAccessible`, and setting a final instance field. WebMixin already uses `setAccessible` reflection for `gotoPhase`, but setting a final field in the browser's JVM translator is not proven offline.
- The oracle covers the classes Webcraft ports that local-reading handlers target. Classes Webcraft does not port use Mojang's bytes, so they match a PC by construction. Mixins that only become active through config plugins (removed in the harness) were not run.
- The retry list is the harness's (37 class/side runs). It is broader than the 17 classes FB1 saw in the T29 browser logs, because the harness trims configs differently, and it includes all 17.
