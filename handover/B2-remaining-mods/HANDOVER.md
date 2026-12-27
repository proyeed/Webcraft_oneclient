# Task B2 hand-over: remaining partly working mods (Webcraft v29 + B → 26.3)

Task B2, item it_3b92de55, 2026-12-24 15:56–19:15 PST. Base: v29 translator (`webcraft-upstream\js_translator.v29.js`) plus B's 66 entries.
Paths: `H2` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods`, `WB` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Result

- **One file for the integrator:** `H2\all-entries.json` holds 80 entries = B's 66 (byte-identical, none replaced, checked by `H2\tools\final-entries.py`) + 14 new ones. Per-port files: `H2\ports\<id>-original.class`, `-port.class`, `-spec.txt`, rewritten Java in `H2\ports\src`, one JSON per port in `H2\entries\<id>.json`.
- **Hook edits: none in this hand-over.** One hook was tried for the OverflowAnimations cast (H1 in `H2\tools\hooks.py`) and had no effect, so it is not handed over (see "Left").
- **Full 140-jar run**, build `OUT\B-c3.html`, log `H2\logs\B-c3-world.log` (first part), records `H2\logs\B-c3-world-records.json`: it reaches WebModErrorsScreen, `kiro-gui-check.py` says `GUI buttons=0.93` (`H2\logs\shots\B-c3-errors.png`). Records are **120 active / 17 partial / 4 error**, against B-b13's 115 / 21 / 4 and v29's 94 / 43 / 4 (v29 control in the same harness: `H2\logs\B-v29base-world.log`).
- Newly fully active in the full run: lithium, servercore, vmp, collective, mountopacity, skyboxify (plus libjf's mixin now applies).
- Still partial in the full run: betterscreens, cwb, debugify, entity_texture_features, modernfix, nbtac, overflowanimations, polytone, quick-pack, smoothskies, ukulib (and polycompose/polydium/polyplus, which are other tasks; zfastnoise/zfastsurface/zmatcomp moved to the worldgen task).
- **World test** — see the "World test" section.

## How it is built (same tools as B, copied into H2\tools)

- `python H2\tools\port.py <tag>` builds every job in `H2\tools\jobs.py` (B's jobs + the B2 block at the end) with `H2\ports\PortMixin.java`, writes entries, and with a tag writes `WB\patched-js\js_translator.js` (v29 + entries, cache keys `v65/v66-beta54-<tag>:`) for test builds only.
- New PortMixin ops in B2: `atordinal`, `prepend`, `makestatic`, `hstr` (per-handler string replace), and `\s` in a spec field for a space. New job keys: `compiled` + `post` (compiled rewrite plus a spec pass, e.g. a field type javac cannot name).
- Java rewrites compile with `H2\tools\build-src.ps1` against Webcraft's 26.3 classes, the mod jars, their nested jars in `H2\ports\libs`, Sponge Mixin 0.17.5 and MixinExtras 0.5.4.
- 26.2 ↔ 26.3 mapping used the vanilla 26.2 and 26.3 client jars from Prism (`H2\tools\mc.py`, `jargrep.py`) next to Webcraft's own classes (`jp.py`, `q.py`).
- `H2\tools\checkrefs.py` passes for all 14 new ports (every Minecraft member they use exists in 26.3).
- Tests: `H2\tools\build-and-test.ps1` (subset, mod-errors screen) and `H2\tools\world-test.ps1` (full run + world test, or `-Subset` for a smaller set), using a copy of `D-tools\kiro-D-run.py`. Both use `H2\tools\lock.py` (4.5 GB, `pid=<N>` lock lines, dead-pid removal) and leave the lock free for 2 minutes after each step.

## Table: every mixin still left out after B2, and what B2 ported

Port ids are file stems in `H2\ports` and `H2\entries`. Evidence logs: subset logs `H2\logs\B-c1-c1.log`, `B-c3-c3.log`, full run `B-c3-world.log`.

| Mod | Mixin | Status | Port id / reason |
|---|---|---|---|
| servercore | features.activation_range.ServerLevelMixin | ported | servercore-ServerLevelMixin: 26.3 moved `tickCount++` (with setOldPosAndRot, invulnerableTime--) into `Entity.commonTick()`; the redirect wraps that call, runs it unchanged, then hands the tick to ServerCore's full-tick counter exactly as the 26.2 PUTFIELD redirect did |
| servercore | features.misc.ServerGamePacketListenerImplMixin | ported | servercore-ServerGamePacketListenerImplMixin: 26.3 `handleMovePlayer` delegates to `handlePlayerPositionChange(DDDFFZZ)`, which holds the same named locals (level, targetX/Y/Z, startX/Y/Z, target rots) and the `ServerPlayer.move` call |
| overflowanimations | MixinHumanoidModel (bow arm) | ported | overflowanimations-HumanoidModel: the 26.2 `CONSTANT 0.0F ordinal 1` in setupAnim is the swim check, which is ordinal 0 in 26.3 (compared on the vanilla 26.2 and 26.3 jars) |
| overflowanimations | MixinItemInHandRenderer_DamageTintItems | ported (rewritten) | overflowanimations-DamageTintItems: FirstPersonHandsAndItemsRenderer.submitArmWithItem, tint from `LivingEntityRenderState.hasRedOverlay` (vanilla's hurtTime>0 \|\| deathTime>0) |
| overflowanimations | MixinAvatarRenderer_HeldItemArmLogic, MixinItemInHandRenderer_HeldItemArmLogic, MixinLivingEntity_SwingLock | not done (surfaced in B2 tests) | same 26.3 moves as above (ItemInHandRenderer → FirstPersonHandsAndItemsRenderer, swing fields → LivingEntity$SwingState); not reached in the budget |
| overflowanimations | GameRendererAccessor cast (`GameRenderer cannot be cast to …GameRendererAccessor`) | moved to the world-loading task (conductor, 6:50 PM) | Cause found: Webcraft defines GameRenderer from the port bytes before the mixin transformer is armed, so the accessor interface is never added; later passes only patch methods. Trace: `H2\tools\trace-cce.py`, `H2\logs\B-c1u-oa.log` (the class definition carries only AutoCloseable, TrackedWaypoint$Projector, ResourceManagerReloadListener). The H1 attempt (`H2\tools\hooks.py`, log `H2\logs\B-c2v-oa.log`) sits on a loop that never runs. The same kind of cast (Polytone BiomeAccessor) blocks world loading. |
| libjf (respackopts) | data.manipulation RecipeManagerMixin | ported (rewritten) | libjf-RecipeManagerMixin: 26.3 recipes are a registry; RecipeManager's constructor builds the map in `RecipeMap.create(HolderLookup)` through `listElements().forEach`; same id filter and log line on that loop |
| lithium | entity.fast_hand_swing.LivingEntityMixin | ported (rewritten) | lithium-fast_hand_swing-LivingEntityMixin: onto `LivingEntity$SwingState.tick()`; returns early in the idle case (no swing, animation and oldAnimation already 0), where tick only rewrites the same values |
| lithium | minimal_nonvanilla.spawning.ServerChunkCacheMixin | ported | lithium-spawning-ServerChunkCacheMixin: 26.3 moved the `ServerLevel.getAllEntities()` call from tickChunks into `NaturalSpawner.createState`; same redirect there (handler made static) |
| betterscreens | MouseHandlerMixin | ported | betterscreens-MouseHandlerMixin: expression and definition retargeted to 26.3 `InputConstants.grabMouse/releaseMouse(Window, double, double)` |
| betterscreens | PauseScreenMixin (server list button) | not done | `openScreenButton(WORLD_OPTIONS, ?)` exists in Webcraft's PauseScreen port; why the MixinExtras expression finds 0 targets was not traced |
| debugify | mc116379 FishingHookRendererMixin | ported | debugify-MC116379-FishingHookRendererMixin (`Player.getSwingAnimation`) |
| debugify | mc46737 GameRendererMixin | ported | debugify-MC46737-GameRendererMixin (`setSpectatedEntityPostEffect`) |
| debugify | mc217716 GameRendererMixin | ported | debugify-MC217716-GameRendererMixin: the nausea factor moved to `LevelExtractor.extractPlayerState` |
| debugify | mc122477 MinecraftMixin | cannot run in a browser | Linux-only GLFW fix (`os = LINUX`: the X11/Wayland 't' typed into chat on polling); it hooks `RenderSystem.pollEvents()` in `Minecraft.run`; the browser has no GLFW event loop and Webcraft drives frames itself |
| debugify | mc8187 TreeFeatureMixin | not done | `getMaxFreeTreeHeight` still negates `r` in 26.3; the named-local expression (x, z, r) needs the 26.3 local names checked |
| mountopacity | EquipmentLayerRendererMixin, LivingEntityRendererMixin | ported | mountopacity-* (`submitModel(..., UvMapping, int)`) |
| skyboxify | MixinSkyRenderer_CelestialEvents | ported | skyboxify-CelestialEvents (`renderSun/Moon/Stars(RenderPass, ...)`) |
| smoothskies | AtmosphericFogEnvironmentMixin | not done | named locals in `getBaseColor` (skyColorMixFactor, fogColor, skyColor) not mapped |
| ukulib | MixinTitleScreen | not done | `numberOfButtons` local in Webcraft's TitleScreen port not mapped |
| entity_texture_features | MixinEnderDragonEntityRenderer, MixinShoulderParrotFeatureRenderer, Mixin_GuiEntityRenderer | not done | not reached in the budget |
| cwb | WindowMixin | not done | JJ's rule 2: wire to the browser fullscreen through Webcraft's window code; not reached in the budget |
| polytone | RenderPassMixin | not done | JJ's rule 2: port onto Webcraft's WebGPU render pass; not reached in the budget |
| quick-pack | FileResourcesSupplierMixin | not done (zip gap) | needs `java.util.zip.ZipFile.entries()` over Webcraft's archives. Finding: `SharedZipFileAccess.getOrCreateZipFile()` returns an engine object (`web/engine/Other$608`) from the WASM engine's own ZipFile, whose `entries()` is not in the engine ("The engine has no java.util.zip.ZipFile.entries()… for mods"), and which mods cannot cast to `java.util.zip.ZipFile` (ModernFix `perf.resourcepacks.FilePackResourcesMixin`). A hook would have to expose a mod-side ZipFile view over the same archive; not built in the budget |
| modernfix | perf.resourcepacks.FilePackResourcesMixin (ZipFile cast) | not done (zip gap) | same as quick-pack |
| modernfix | feature.measure_time (v20 override) and perf.dedicated_reload_executor (v18 port) | not done / unchanged | measure_time stays forced off by v20 (still a switch-off under JJ's rule); the v18 reload-executor port is kept: it runs ModernFix's reload work on the game's executor, the browser equivalent of its thread pool |
| asynclogger | (v29 PortAsyncLogger, idle) | not done | still idle as in v29; the brief's target (queue flushed on the game loop) was not built |
| nbtac | RealmsMainScreenMixin | out on purpose | Webcraft has no Realms screen (`com.mojang.realmsclient.RealmsMainScreen` is not in the engine) |
| nbtac | DecoratedPotRendererFields | out on purpose, feature ported in B | the field is gone in 26.3; its only caller (PotDecorationType) is rewritten in B |
| c2me, zfastnoise, zfastsurface, zmatcomp, modernfix NoiseChunkMixin | worldgen | moved | owned by the separate worldgen task (conductor, 5:55 PM) |

## World test

- With all 140 jars (`H2\logs\B-c3-world.log`): mod-errors screen → Done → Singleplayer, then the game crashes while rendering `SelectWorldScreen` (`ReportedException: Rendering screen`, `TypeError: Cannot read properties of null (reading 'Symbol(functions)')`) and returns to the mod-errors screen. **The same crash happens on v29 without any task B port** (`H2\logs\B-v29base-world.log`, attributed there to gnetum, here to nbtac: the attribution is just the mod whose code was on the stack). It belongs to the new world-loading task.
- Smaller set for the gameplay ports (servercore, lithium, vmp, collective, modernfix, architectury, respackopts/libjf, debugify, entityculling, fabric-api): see `H2\logs\B-c3-worldsub.log` — result below.

- The gameplay ports were tried on the smallest set without partial mods (servercore, lithium, vmp, collective, architectury, respackopts + libjf, entityculling, fabric-api; `H2\subsets\world2.json`): all 10 records active, no left-out line (`H2\logs\B-c3-world2.log`, `H2\logs\B-c3-world3.log`).
  - Singleplayer opens `SelectWorldScreen`, which throws the same `Rendering screen` / `TypeError: Cannot read properties of null (reading 'Symbol(functions)')` as the v29 full-pack run, then continues to `CreateWorldScreen`.
  - Clicking **Create New World** (at 340,647 in this layout, screenshot `H2\logs\shots\B-c3-create.png`) throws `ReportedException: mouseClicked event handler` with the same JavaScript `Symbol(functions)` TypeError (`B-c3-world3.log`), and the world is never created.
  - Control: v29 with the same 9 jars cannot reach the world screens at all, because 7 of those mods are partial there and the mod-errors screen stays up (`H2\logs\B-v29base-world3.log`). So the create-world crash could not be compared against v29 directly. It is the same engine-side JavaScript error as the v29 `SelectWorldScreen` crash, which happens without any task B port.
  - **Result: no world was loaded in the browser in this task, so the gameplay ports (servercore, lithium, vmp, collective, structure checks) are verified at mixin-apply level only, not in a ticking world.** The crash and the "Loading terrain" stall belong to the world-loading task (conductor, 6:21 PM).

## Nearby cases tested

- Each new port was checked by a subset run (records active or the mixin's left-out line gone): `B-c1-c1.log` (servercore, overflowanimations, libjf, lithium, respackopts), `B-c3-c3.log` (betterscreens, debugify, mountopacity, skyboxify, overflowanimations, servercore, lithium, libjf).
- Full 140-jar run with all 80 entries (`B-c3-world.log`) and the v29 control in the same harness (`B-v29base-world.log`).
- The OverflowAnimations cast with and without B's OverflowAnimations ports (B's control `B-b7-b5.log`) and with the H1 hook (`B-c2t-oa.log`, `B-c2v-oa.log`).

## Left

1. Not done rows above (OverflowAnimations ×3 + accessor interface hook, betterscreens PauseScreen, debugify Tree, smoothskies, ukulib, entity_texture_features ×3, cwb, polytone RenderPass, quick-pack and ModernFix zip gap, measure_time, Async Logger).
2. The interface fix for classes defined before mixins arm (now owned by the world-loading task) also fixes OverflowAnimations.
3. A world could not be loaded in the browser (create-world and SelectWorldScreen JavaScript TypeErrors). The gameplay ports still need a world test once that task fixes it.
4. Lock rules used from 6:50 PM: 6 GB floor, `pid=<N>` lock lines (dead pid removed), and a 2-minute gap after each step.
