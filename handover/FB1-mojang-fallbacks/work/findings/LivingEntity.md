# FB1 finding: net/minecraft/world/entity/LivingEntity

## 1. Fallback
- Class: `net/minecraft/world/entity/LivingEntity`. Restored (browser = harness, same set): `hurtServer(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/damagesource/DamageSource;F)Z`.
- Culprit: Fabric API `fabric-entity-events-v1`, `fabric-entity-events-v1.mixins.json:LivingEntityMixin`, handler `afterDamage`, `@Inject(method="hurtServer", at=@At("TAIL"))` with two MixinExtras locals: `@Local(name="originalDamage") float` and `@Local(name="blocked") boolean`. In the shipped mod copy (modcp-noplugin.zip) these are already `@Local(name=...)`, not `LocalCapture`.
- Error: `InjectionError: Critical injection failure: Callback method afterDamage(...CallbackInfoReturnable;FZ)V ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers that now inject into the restored Mojang body (from the WOVEN section): fabric `beforeDamage` (Inject at INVOKE `isSleeping()Z`, cancellable), fabric `beforeEntityKilled` (Redirect INVOKE `isDeadOrDying()Z` ordinal=1), architectury `MixinLivingEntity.hurtServer` (Inject HEAD, cancellable), collective `LivingEntityMixin.LivingEntity_hurt` (Inject HEAD, cancellable).

## 2. Why it failed on the port body
- Mojang's body has `float originalDamage = damage;` (LVT `originalDamage F L6 L44 4`, diff line 536), stored right after the `damage < 0 -> 0` clamp.
- The port body has no local named `originalDamage`. The decompiled source the port is built on (`webcraft-b93src\build\raw\...\LivingEntity.java`, line 1281/1288) already lost it: it reads `CriteriaTriggers.ENTITY_HURT_PLAYER.trigger(serverPlayer, source, damage, damage, blocked)`. The port patch (`patches\port263\net\minecraft\world\entity\LivingEntity.json`) does not touch this, so the port bytecode has `FLOAD 3; FLOAD 3` where Mojang has `FLOAD 4; FLOAD 3` (diff lines 458-470, 509-520).
- The only port float locals live at TAIL are `damage` (3, a parameter) and `damageBlocked` (5); `modDmg` (4) is scoped `L5..L4` only. So `@Local(name="originalDamage")` matches nothing and the TAIL callback fails. `blocked` exists in the port (`blocked Z L13 L46 6`) and is not the problem.

## 3. What the port body does that Mojang's does not
- Browser hook (the only intended change, port patch insert at 48912): before `isSleeping()`:
  ```
  GETSTATIC LivingEntity.webServerDamageHook ; IFNULL L4
  ... INVOKEINTERFACE LivingEntity$WebServerDamageHook.onDamage (ServerLevel,LivingEntity,DamageSource,F)F
  FSTORE 4 ; if (modDmg < 0) return false ; if (!NaN) damage = modDmg
  ```
  The hook is set by `target_teavm_263\src\main\java\net\minecraft\client\web\WebWorkerServerHostV2.java:143` when JS mods register the server-damage event (hook bitmask bit 4); it calls `jsDispatchServerDamage(...)` so a JS mod can see, change or cancel damage.
- Decompiler artefact (not intended): the two advancement triggers pass `damage` twice instead of `originalDamage, damage`. Mojang's body is the correct one here.
- No threading, cache or speed-up changes. Non-restored port methods do not depend on this body: `webServerDeathHook` lives in `die()` (patch insert at 59596), which was not restored.

## 4. Ruling: (b-func)
- Lost: the browser JS-mod server-damage event (`webServerDamageHook`). With Fabric API's entity-events module loaded (almost every modpack), JS mods' damage listeners never fire and cannot modify or cancel damage. The woven body has no `webServerDamageHook` reference (grep of the WOVEN section). Nothing hangs; the feature is silently gone.
- Side effect of the fallback that is a gain: advancement triggers get the real `originalDamage` again.
- Port plan (port-side, because no mod-side `@Local` can capture a value the port body never stores):
  1. In `patches\port263\net\minecraft\world\entity\LivingEntity.json`, re-add Mojang's local right after the clamp `if (damage < 0.0F) { damage = 0.0F; }`: `float originalDamage = damage;`, and change the two trigger calls from `(…, source, damage, damage, blocked)` / `(…, this, source, damage, damage, blocked)` to `(…, originalDamage, damage, blocked)`. Keep the web hook where it is (before `isSleeping()`), so `originalDamage` records the hook-modified damage, as Mojang records the post-clamp value.
  2. Result: port LVT gains `originalDamage F` live to the end, `blocked Z` already there, the single final `IRETURN` is the TAIL. `afterDamage`'s `@Local(name="originalDamage")` and `@Local(name="blocked")` then resolve on the first try, and the other handlers' targets are unchanged in the port (`isSleeping()Z` once, after the hook; `isDeadOrDying()Z` ordinal 1 at the post-knockback check, same as Mojang; HEAD).
  - Mod-side alternative if the port must not change: split `afterDamage` into an extra `@Inject(at=@At(value="INVOKE", target="LivingEntity;getUseItem()Lnet/minecraft/world/item/ItemStack;"))` that stores `@Local(argsOnly=true) float damage` into `@Share("originalDamage") LocalFloatRef`, and make `afterDamage` read the share instead of `@Local(name="originalDamage")`. This is more code to keep; the port-side fix is simpler and also fixes the trigger values.
- Not checked: that architectury/collective HEAD injects pass on the port body (the harness only reports the first culprit; HEAD has no body dependency, so low risk).

## 5. Evidence
- `work\h\LivingEntity-client.txt` (`[FB1 culprit]`, `[FB1 cause]`, `[FB1 step]` lines); same in `-server.txt`.
- `work\diff\LivingEntity.txt`: lines 20-27 (hook), 458-470 / 509-520 (trigger args), 536 (`originalDamage` LVT, Mojang only), 965+ (WOVEN, handlers listed above, `originalDamage F L8 L46 4` at 1415).
- `javap -p -v` of `net/fabricmc/fabric/mixin/entity/event/LivingEntityMixin.class` from `work\modcp-noplugin.zip`: `afterDamage` `@Inject(method=["hurtServer"], at=[@At(value="TAIL")])`, params 4/5 `@Local(name=["originalDamage"])`, `@Local(name=["blocked"])`.
- `webcraft-b93src\build\raw\net\minecraft\world\entity\LivingEntity.java:1281,1288` and `port263\java\...\LivingEntity.java:1298,1305` (`damage, damage`).
- `webcraft-b93src\target_teavm_263\src\main\java\net\minecraft\client\web\WebWorkerServerHostV2.java:143-148,254`.
