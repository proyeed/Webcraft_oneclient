# FB1 finding: net/minecraft/world/entity/Entity

## 1. Fallback
- Class: `net/minecraft/world/entity/Entity`. Restored (browser = harness, same set): `collide(Lnet/minecraft/world/phys/Vec3;)Lnet/minecraft/world/phys/Vec3;`.
- Culprit: Lithium, `lithium.mixins.json:entity.collisions.movement.EntityMixin`, handler `collectEntities(List, @Share("requireAddEntities") LocalBooleanRef)List`, `@ModifyVariable(method="collide(...)", at=@At(value="INVOKE", target="Entity;collectCollidersIgnoringWorldBorder(Entity;Level;List;AABB;)List;", shift=BEFORE))`, no `name`/`ordinal` (implicit: the single `List` local in scope).
- Error: `InjectionError: Critical injection failure: Variable modifier method collectEntities(Ljava/util/List;LocalBooleanRef;)Ljava/util/List; ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now on the restored Mojang body (WOVEN section): same mixin `postponeGetEntities` (`@Redirect` INVOKE `Level.getEntityCollisions(Entity;AABB;)List`) and `collideMovementWithPostponedGetEntities` (`@Redirect` INVOKE `Entity.collideBoundingBox(Entity;Vec3;AABB;Level;List;)Vec3`), plus its `@Overwrite` of `collideBoundingBox`.

## 2. Why it failed on the port body
- The `at` target `collectCollidersIgnoringWorldBorder(...)Ljava/util/List;` is not called in the port's `collide`. The port replaced it with `INVOKESTATIC Entity.collectCollidersInto(Entity;Level;List;AABB;ArrayList;)V` (diff lines 237 vs 241), so the injector finds no injection point.
- The two Redirect targets are still present in the port body (`getEntityCollisions` at port L8, `collideBoundingBox` at port L9).

## 3. What the port body does that Mojang's does not
All differences are speed-ups; no browser hook, no `net/minecraft/client/web/*` call:
- Early exit: `if (movement.lengthSqr() == 0) return movement;` moved before `getBoundingBox()` / `getEntityCollisions(...)` (diff line 19 vs Mojang line 38). Mojang queries entity collisions first and then takes the same zero result.
- Scratch list: step-up branch uses a shared static `COLLIDER_SCRATCH` (guarded by `COLLIDER_SCRATCH_IN_USE.compareAndSet(false,true)`, diff line 211) filled by `collectCollidersInto(..., colliders)`, released in a try/finally via `releaseColliderScratch` (three exit paths, diff lines 338, 353, 361). Mojang allocates a new list per step-up attempt via `collectCollidersIgnoringWorldBorder`.
- Same calls, same order otherwise: `collectCandidateStepUpHeights`, `collideWithShapes`, the step-up loop and returns are unchanged.
- Dependencies: `COLLIDER_SCRATCH`/`collectCollidersInto` are also used by other port methods (port patch inserts 10-16, 19-43), but each acquires and releases the scratch itself. Mojang's `collide` never touches the scratch, so the restored body cannot leave it held. `collectCollidersIgnoringWorldBorder` still exists in the woven class (javap of `h\Entity-client-out.class`), so the Mojang body links.

## 4. Ruling: (a) nothing functional lost; negligible (b-perf)
- Early exit: superseded by Lithium. In the woven body `getEntityCollisions` is redirected to `postponeGetEntities`, which returns without querying and only sets `requireAddEntities`; entity collisions are fetched later only if Lithium's own sweep needs them. So a zero move costs no entity query with or without the port's early return.
- Main collision path: Lithium `@Overwrite`s `collideBoundingBox` and routes it through `lithium$CollideMovement` (its own sweeper and `LazyList`), so the port's list handling never ran there anyway.
- Remaining cost: one `ArrayList` allocation per step-up attempt (entity with `maxUpStep() > 0` blocked horizontally while on ground). Small and bounded; no hang, no browser feature.
- Optional port plan, if the scratch reuse is wanted back:
  - `collectEntities`: change `at.target` from `Lnet/minecraft/world/entity/Entity;collectCollidersIgnoringWorldBorder(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/level/Level;Ljava/util/List;Lnet/minecraft/world/phys/AABB;)Ljava/util/List;` to `Lnet/minecraft/world/entity/Entity;collectCollidersInto(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/level/Level;Ljava/util/List;Lnet/minecraft/world/phys/AABB;Ljava/util/ArrayList;)V`, keep `shift=BEFORE`, and add `name="entityColliders"`.
  - It then hits the single `INVOKESTATIC collectCollidersInto` in the port body (PORT section line 577) and modifies slot 3 (`entityColliders Ljava/util/List; L9 L42 3`), whose value is passed straight into `collectCollidersInto`, matching what Mojang's body does with `collectCollidersIgnoringWorldBorder`. The `name` avoids any implicit-type ambiguity with `colliders` (slot 12, LVT type `ArrayList`, already stored at that point).
  - Not worth doing unless a profile shows step-up allocation on the browser.

## 5. Evidence
- `work\h\Entity-client.txt` / `-server.txt`: `[FB1 culprit]`, `[FB1 cause]`, `[FB1 step]` lines.
- `work\diff\Entity.txt`: lines 19/38 (early exit), 211 (scratch acquire), 237/241 (call swap), 338/353/361 (release paths), PORT section 406+ (line 577 `collectCollidersInto`), WOVEN 690+ (line 870 `collectCollidersIgnoringWorldBorder`; `redirect$...postponeGetEntities`, `localvar$...collectEntities`, `redirect$...collideMovementWithPostponedGetEntities`).
- `javap -p -v` of `net/caffeinemc/mods/lithium/mixin/entity/collisions/movement/EntityMixin.class` from `work\modcp-noplugin.zip` (annotations quoted above).
- `javap -p` of `work\h\Entity-client-out.class` and `work\cls\Entity-port.class` (method lists).
- `webcraft-b93src\patches\port263\net\minecraft\world\entity\Entity.json` (inserts 4, 10-56, 17).
