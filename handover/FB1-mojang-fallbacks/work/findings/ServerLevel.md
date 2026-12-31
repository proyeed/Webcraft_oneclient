# FB1 finding: net/minecraft/server/level/ServerLevel

## 1. Fallback
- Class: `net/minecraft/server/level/ServerLevel`. Restored (browser = harness, same set): `explode(Entity, DamageSource, ExplosionDamageCalculator, DDD F Z, Level$ExplosionInteraction, ParticleOptions, ParticleOptions, WeightedList, Holder)V`.
- Culprit: Lithium, `lithium.mixins.json:world.explosions.block_raycast.skip_air.no_air_counting.ServerLevelMixin` (priority 10000), handler `runDelayedExplosionWithoutCountingBlocks`, `@Inject(method="explode(...)V", at=@At("RETURN"))` with `@Local(name="explosion") ServerExplosion` and `@Share("explodeOperation") LocalRef`.
- Error: `InjectionError: Critical injection failure: Callback method runDelayedExplosionWithoutCountingBlocks(...CallbackInfo;ServerExplosion;LocalRef;)V ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now on the restored Mojang body (WOVEN section): same mixin `delayExploding` (`@WrapOperation` INVOKE `ServerExplosion.explode()I`) and `runDelayedExplosion` (`@ModifyVariable name="blockCount"` at INVOKE `ServerExplosion.getHitPlayers()Ljava/util/Map;`); architectury `MixinServerLevel.explodePre` (`@Inject` at INVOKE `ServerExplosion.explode()I`, cancellable).

## 2. Why it failed on the port body
- `@At("RETURN")` selects every `RETURN`. Mojang's body has one (diff line 137). The port body has two: the web-hook early return (diff line 251, before `L10`) and the normal one (line 342).
- At the early return, `explosion` (slot 19, LVT `explosion ... L12 L25 19`) is not yet in scope, so `@Local(name="explosion")` cannot resolve at that target and the whole injector fails its check.
- Everything else in the port body is byte-identical to Mojang apart from label numbering (diff lines 1-180).

## 3. What the port body does that Mojang's does not
- One browser hook (port patch insert at 49450), after the `blockInteraction` switch and before `new Vec3(x,y,z)`:
  ```
  GETSTATIC ServerLevel.webExplosionHook ; IFNULL L10
  ... INVOKEINTERFACE ServerLevel$WebExplosionHook.onExplosion (ServerLevel,Entity,DDDFZ)Z
  IFEQ L10 ; RETURN
  ```
  Set in `target_teavm_263\src\main\java\net\minecraft\client\web\WebWorkerServerHostV2.java:225` when a JS mod registers the server-explosion event (bitmask bit 13); calls `jsDispatchServerExplosion(dim, srcId, x, y, z, r, fire)`. A `true` result cancels the explosion.
- No threading, cache, speed-up or workaround changes. Other port additions in ServerLevel (spawn/chunk/save hooks, tick probes, `Web263ServerLoad.shouldSkip`) are in other methods and do not read anything `explode` maintains.

## 4. Ruling: (b-func)
- Lost: the JS-mod server explosion event and its cancel. With Lithium loaded (this mixin is on by default), the woven `explode` has no `webExplosionHook` reference (grep of the WOVEN section), so JS listeners never fire and cannot stop an explosion. No hang.
- Port plan (mod-side, retarget the Inject so it only sees the real end):
  - `runDelayedExplosionWithoutCountingBlocks`: change `at=@At("RETURN")` to `at=@At("TAIL")`.
  - On the port body TAIL is the final `RETURN` after the player loop (diff line 342, label `L18`), where `explosion` (19) is live, so `@Local(name="explosion")` resolves. The hook's early return gets no callback, which is correct: no `ServerExplosion` was built or delayed on that path, so there is nothing for Lithium to run.
  - On Mojang's body TAIL is the same single `RETURN`, so desktop behaviour is unchanged. Equivalent alternative: `@At(value="RETURN", ordinal=1)` (port only; breaks on Mojang's one-return body), so prefer TAIL.
  - The two other handlers need no change: `ServerExplosion.explode()I` and `getHitPlayers()` each appear once in the port body (diff lines 275 and 308, PORT section) and `blockCount` (slot 20) has the same name. architectury's `explodePre` targets the same `explode()I` call, after the hook, so a JS cancel also skips architectury's pre-event, which matches cancel semantics.

## 5. Evidence
- `work\h\ServerLevel-client.txt` / `-server.txt`: `[FB1 culprit]`, `[FB1 cause]`, `[FB1 step]` lines.
- `work\diff\ServerLevel.txt`: lines 30-42 (hook + early `RETURN`), 137 (Mojang's only `RETURN`), 239-251 and 342 (port's two `RETURN`s), port LVT `explosion ... L12 L25 19`, WOVEN from line 366 (handlers listed above; no `webExplosionHook`).
- `javap -p -c -v` of `net/caffeinemc/mods/lithium/mixin/world/explosions/block_raycast/skip_air/no_air_counting/ServerLevelMixin.class` from `work\modcp-noplugin.zip`: `@Inject(method=["explode(...)V"], at=[@At(value="RETURN")])`, param 1 `@Local(name=["explosion"])`, param 2 `@Share("explodeOperation")`.
- `javap -p -v` of `dev/architectury/mixin/fabric/MixinServerLevel.class`: `@Inject(method=["explode"], at=@At(value="INVOKE", target="...ServerExplosion;explode()I"), cancellable=true)`.
- `webcraft-b93src\patches\port263\net\minecraft\server\level\ServerLevel.json` (insert at 49450).
