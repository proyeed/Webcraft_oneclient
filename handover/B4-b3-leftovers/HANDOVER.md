# Task B4 hand-over: B3's leftovers as real ports

Task B4, item it_c5280432. Started 2026-12-24 23:15 PST; restarted 2026-12-25 11:40 PST and again 15:10 PST after the usage-limit stop (budget to about 20:25 PST).
Paths: `H4` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers`, `H3` = `...\handover\B3-last-mods`,
`D` = `...\handover\D-beta70`, `C2` = `...\handover\C2-polydium-rest`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`,
`WB` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B`.

## What the integrator applies

1. **Entries:** `H4\all-entries.json` (copy of `H4\entries\all-entries.json`), 157 entries. It is a superset of B3's 96: 94 of B3's entries are byte-identical, 2 are replaced by B4 ports of the same class (listed in `H4\logs\entries-vs-b3.md`), none is missing. Put it before `D\ports` (reapply.py keeps the first entry it reads for an original class).
2. **Recipes (hooks), reapply.py format:** `H4\recipes\045-b4-asynclogger.json` (1 recipe, `b4-asynclogger-props-bridge`, on `jvm:js_bridge.js`), `H4\recipes\046-b4-cwb-query.json` (1 recipe, `b4-cwb-launch-query`, on `jvm:js_bridge.js`) and `H4\recipes\047-b4-zip-engine.json` (3 recipes on `jvm:js_translator.js`: `b4-zip-engine-receiver`, `b4-zip-engine-path`, `b4-zip-engine-entry`; they anchor on text B3's `b3-zip-view-methods` adds, so they go after 030). B4 also needs B3's `H3\recipes\030-b3-hooks.json` (8 recipes, unchanged). C2's `C2\recipes\040-ctor-wrapop.json` and `041-gameconfig-gamedata.json` are used read-only (the constructor-handler fix, owned by the Polydium task).
3. **Build used for the evidence:** `H4\tools\build-v30.ps1 <tag> -Extra C2\recipes\040-ctor-wrapop.json,C2\recipes\041-gameconfig-gamedata.json` = `D\tools\reapply.py` on stock `OUT\D-webcraft-26.3.3-beta.70.html` with `D\recipes\010-v29-hooks.json`, `020-updater-off.json`, `H3\recipes\030-b3-hooks.json`, `H4\recipes\04*.json`, C2's 040/041, `--ports H4\entries-b4` then `--ports D\ports`, `--gpu D\gpu-relocations.json`. Reapply log: `H4\logs\B4-<tag>-reapply.log` (every recipe `ok ... exact x1`).

## Steps of the brief

| step | status | evidence |
|---|---|---|
| 1 start-up regression | not a port bug: OA config mixins 57/58 unblocked by B3 let mixin 89 (`MixinMinecraft_LoadOverlayTextures`, a handler in `Minecraft.<init>`) run, and the translator passed it null. Fixed by C2's 040/041 (Polydium task), used read-only. With them, construction succeeds on the v30 build (records written). | `H4\repro-oa-ctor-null.md`, `H4\logs\B4-4e-d3.log` (before), `H4\logs\B4-v4-all.log` (after) |
| 2 ModernFix measure_time | ported, v20's forced-off entry replaced | see "measure_time" |
| 3 Async Logger bootstrap | runs, queue on | see "Async Logger" |
| 4 zip view | see "Zip view" | |
| 5 audit rows | see "Audit rows" | |
| 6 pruned injectors | ported (OA 6 injectors in 4 mixins, Polytone 3 in 2 in B3's run) | `H4\logs\B4-v4-all.log` (leftout.py: 0 Pruned lines for my mods) |
| 7 leftout.py | changed (below) | `H4\tools\leftout.py` |

## measure_time

- Cause of the hang: ModernFix's `SimpleReloadInstanceMixin` ORs `modernfix.debugReloader` into `SimpleReloadInstance.create(..., profiled)`; Webcraft's `ReloadableResourceManager` passes `LOGGER.isDebugEnabled()`, which is true in Webcraft, so every reload is a `ProfiledReloadInstance`. ModernFix's `ProfiledReloadInstanceMixin` wraps the listener list at the HEAD of the constructor, but 26.3's `ProfiledReloadInstance.of` hands its own unwrapped list to `startTasks`: `preparingListeners` holds the wrappers, the barriers remove the unwrapped listeners, the set never empties and the loading screen hangs (B3-3d, B4 m2-m4c; diagnostic `H4\logs\B4-m4c-z2.log`: wrappers created for all 22 client listeners, no wrapper `reload` ever called).
- Port `modernfix-ProfiledReloadInstanceMixin`: wrap at the HEAD of `of`, so the constructor and `startTasks` share one list. Entry `modernfix-ModernFixEarlyConfig-measure_time` restores ModernFix's own early config (measure_time back to ModernFix's default), replacing v20's DEFAULT_SETTING_OVERRIDES switch-off.
- Evidence: `H4\logs\B4-v1b-mineoa.log` (v30 build B4-v1, 16 jars): both entries applied, the mod-errors screen and the title screen are reached, F3+T reload finishes (shot `logs\shots\B4-v1b-mineoa-f3t.png`). Full run: `H4\logs\B4-v4-all.log`.

## Async Logger

- Cause: the mod's bootstrap runs in Webcraft (pre-launch entrypoint, config, `LoggerConfigurator.configure()`), but its `System.setProperty` calls go through Webcraft's js_bridge (`E.sysProps`), not the translator native that B3's `b3-asynclogger-props` hooked, so the queue never turned on.
- Fix: recipe `b4-asynclogger-props-bridge` (`H4\recipes\045-b4-asynclogger.json`) on the js_bridge `setProperty`: the same `asynclogger.webcraft.*` / `log4j2.*` keys feed the same `globalThis.__webcraftAsyncLog` queue that B3's `b3-asynclogger-queue` reads (queue flushed on the next animation frame and on `pagehide`).
- Evidence: `H4\logs\B4-v1b-mineoa.log`, `tools\asynccheck.js` result: `{"queueDefined":true,"queueOn":true,"cap":16384,"asynclogger.webcraft.queue":"true","log4j2.asyncLoggerRingBufferSize":"16384","asyncLoggerClass":true}`.

## Zip view

- Webcraft packs each mod's assets as a zip resource pack (`/resourcepacks/__mcweb_mod_<mod>_assets.zip`, e.g. OneConfig's and OverflowAnimations'), opened through `FilePackResources` on every reload, so these are the real zip packs the two mods see. B3's zip recipes (`b3-zip-instanceof`, `b3-zip-init-arg`, `b3-zip-view-methods` in `H3\recipes\030-b3-hooks.json`) give mods a `java.util.zip.ZipFile` view over Webcraft's archive handle.
- v1b (16 jars incl. quick-pack and ModernFix with perf.resourcepacks on): start-up reload and an F3+T reload with no `ClassCastException` and no `ZipFile` error (B2 had 4 caught ModernFix zip-cast errors per full run). Quick-pack's `FileResourcesSupplierMixin` entry applied.
- A user zip pack written by the test driver (`putfile:/resourcepacks/b4-zip-pack.zip`, `H4\logs\b4-zip-pack.zip`, which renames the Singleplayer button) was NOT picked up: the game's file store keeps files chunked under `\u0001<path>\u0001<n>` keys, and options live in localStorage `mc:/options.txt`, so a plain IndexedDB key is not a file to the game. The title shot still says "Singleplayer". So the evidence is the mod asset zips, not a user-added pack.
- **`ZipFile.entries()` on a ZipFile the engine opened (4:52 PM note, recipe file `H4\recipes\047-b4-zip-engine.json`).** The Polydium task's r1z F3+T failed with `The engine has no java.util.zip.ZipFile.entries()Ljava/util/Enumeration; for mods (asked by org/polyfrost/polydium/client/perf/ZipPackIndex.<init>)`. Cause: B3's view only covered a ZipFile created by interpreted code (tagged `__wcAs` at allocation). `FilePackResources$SharedZipFileAccess` runs in the WASM engine, so its ZipFile carries no tag, and Polydium's `MixinZipPackIndex` (a WrapOperation on vanilla's own `zipFile.entries()` in `listResources`) hands that engine object to interpreted code. Fix:
  - `b4-zip-engine-receiver`: an engine object called as `java/util/zip/ZipFile` or `java/util/jar/JarFile` (call-site owner or resolved class) gets the same `entries()` / `stream()` / `size()` view.
  - `b4-zip-engine-path`: the archive path is the engine ZipFile's own `getName()` (the path it was opened on); the view then reads the central directory through Webcraft's `FileInputStream`, as B3's does.
  - `b4-zip-engine-entry`: each listed entry is the engine's own `getEntry(name)`, so vanilla `getInputStream(entry)` and `ZipEntry.getName()/isDirectory()` work on it.
  - Check: all three anchors apply exactly once after 030 on v30's translator (`tools\zipcheck.py`), and in build `OUT\B4-v4.html` (reapply log `logs\B4-v4-reapply.log`).
- **Trio F3+T** (OptiGUI, PolyCompose, Polydium; `webcraft-C\trio.json`) on `OUT\B4-v4.html`: start-up reload, page reload, F3+T, back on the title screen with no zip error (`H4\logs\B4-v4-trio.log`, shots `logs\shots\B4-v4-trio-errors.png`, `-title.png`, `-f3t.png`). Limit: in my build Task D's v29 port list leaves Polydium's `MixinZipPackIndex` out ("left out (browser GUI renderer)", and its injector is pruned), so this run does not call `entries()` through Polydium. The direct check is the Polydium task's own r1z build plus 047, which it owns. Quick-pack and ModernFix: no zip error in either full run (B2 had 4 ModernFix zip casts).

## Audit rows (AUDIT.json rows for my mods that B3's entries did not remove)

`H4\audit-rows.json` has 124 rows for my mods; `python H4\tools\rows.py` lists each with the job that covers its class. Rows covered by a B4 job are ported. The rest, one by one:

| mod | class | row | status |
|---|---|---|---|
| overflowanimations | MixinLevelRenderer_OldCloudRendering | `lambda$addCloudsPass$0` missing | ported `overflowanimations-LevelRenderer-OldCloudRendering`: 26.3 has no clouds pass; `prepareTranslucents` calls `CloudRenderer.prepare` with the same 7 arguments, so with old clouds on those go to the mod, vanilla `render`/`renderOit` are skipped, and `LegacyCloudRenderer.render` runs right after the main pass closes (26.2's clouds pass also ran after the main pass; 26.3 throws if a pass is opened while another is open, `FrontendCommandEncoder`). |
| overflowanimations | LegacyCloudRenderer | `LevelRenderer.cloudsTarget()` | ported `overflowanimations-LegacyCloudRenderer`: 26.3 has no clouds target (`LevelTargetBundle` lists none), so the mod takes its own fallback, the main target. |
| overflowanimations | RenderDescriptor (4 rows) | `RenderPassDescriptor.create/withColorAttachment/withDepthAttachment/withRenderArea` | ported `overflowanimations-RenderDescriptor`: the 26.2 mutable calls go to a 26.3 `RenderPassDescriptor.Builder` and the real descriptor is built at `createRenderPass` (helpers in the rewritten `RenderPipelineExtenstionKt`). |
| overflowanimations | RenderDescriptor$Builder (2 rows) | `RenderSystem.outputColor/DepthTextureOverride` | ported `overflowanimations-RenderDescriptor-Builder`: 26.3 removed the global output override (26.2 set it only for its GUI item atlas and picture-in-picture renderers), nothing sets one, so the mod always uses its own target. |
| overflowanimations | AbstractRenderer | `BindGroupLayout.flattenSamplers` | ported `overflowanimations-AbstractRenderer`: sampler names are the 26.3 layout's `COMBINED_IMAGE_SAMPLER` uniforms. |
| polytone | BlockParticleEmitter, ParticleParticleEmitter | `RuleTest.test(state, random)` | ported: 26.3 `test(state, pos, random)` with the emitter's block pos / the particle's `BlockPos.containing(x, y, z)`. |
| polytone | FogRenderer | `FogEnvironment.getBaseColor` returns int | ported `polytone-FogRenderer`: 26.3 returns a `Vector3fc`, converted with `ARGB.colorFromVector3f`. |
| polytone | ParticleGroupMixin | `EvictingQueue.create` not in `<init>` | ported `polytone-ParticleGroupMixin`: Webcraft's `ParticleGroup` uses `new ArrayDeque(16384)` and `add()` enforces 16384 / 12288 / 4096.0f; all four scaled 50x like the mod's queue. |
| polytone | OverlayEntryMixin, AttributeProbeMixin | `method_72312`, `method_75687` | no change needed: the mixins list both names and 26.3 has `lambda$listCodecForPackType$1` / `lambda$tick$0` with the same descriptors; no left-out line at run time. |
| quick-pack | FilePackResourcesAccessor | accessor field `lOGGER` | no change needed: the audit inferred `lOGGER`; Webcraft's accessor inference keeps all-caps names (translator: `/^[A-Z0-9_]+$/`), so `getLOGGER` reads 26.3 `FilePackResources.LOGGER`. |
| debugify | DensityFunctionsMixin (MC-159283) | target `DensityFunctions$EndIslandDensityFunction` | 26.3 fixed the bug itself: the class is now `densityfunction.generator.EndIslandFunction`, and its `getHeightValue` computes the island distances with longs (`i2l`/`lmul`, bytecode 45-75); the int `sectionX * sectionX + sectionZ * sectionZ` the fix casts no longer exists. Nothing left to port. |
| debugify | TelemetryEventInstanceMixin (MC-237493) | code class `TelemetryEvent` | no port needed: the fix ("telemetry cannot be disabled") turns `TelemetryEventInstance.export(TelemetrySession)` into an empty event when the player picks OFF. Webcraft's `port/net/minecraft/client/telemetry/ClientTelemetryManager` never exports (its bytecode has no `export` call and no `TelemetrySession`), and the engine has no authlib `TelemetryEvent` class, so no event ever leaves the browser whatever the option says. The mixin stays in the config (no left-out line); its handler has nothing to act on. |
| debugify | MouseHandlerMixin (MC-59810) | `simulateRightClick` | NOT DONE: Debugify ships this fix `enabled = false` and macOS only; Webcraft's MouseHandler port has no `simulateRightClick` (the browser maps Ctrl+click itself). |
| cwb | MainMixin | target `net.minecraft.client.main.Main` | ported `cwb-MainMixin` + recipe `b4-cwb-launch-query` (`H4\recipes\046-b4-cwb-query.json`): Webcraft has no `Main` or command line; its launch options are the page URL's query (`?webgpu=0`, `?scale=`, `?touch=1`, `?nomods=1` in its boot scripts). The recipe exposes `location.search` as the system property `webcraft.location.search`; the mixin reads the mod's two flags from it (`?borderless`, `?windowed`) at the end of the Minecraft constructor, before the mod's delayed fullscreen applies the mode. |
| cwb | WindowPlacementStrategies (2 rows) | `Monitor.monitor()`, `MonitorManager.monitors` | NOT DONE: monitor placement; the browser has one window on one screen. B3's `cwb-WindowMixin` routes fullscreen to the browser. |
| asynclogger | ClientMainMixin | target `Main` | nothing to apply: the mixin class is empty (no members); Webcraft has no `Main`. |
| polytone | GlProgramMixin | `Sets.newHashSet` in `GlProgram.<clinit>` | NOT DONE: 26.2's GlProgram kept a built-in uniform-block set (Projection, Lighting, Fog, Globals) and the mod added "PolyGlobals" to it. Webcraft's `com/mojang/renderpearl/backend/opengl/GlProgram` (`<clinit>` only sets LOGGER) has no such set: uniform blocks come from each pipeline's BindGroupLayouts (`setupBindGroupLayouts(List<UniformDescription>, boolean, long)`). The port has to add a PolyGlobals UniformDescription where Polytone's pipelines are built; not located yet. |
| polytone | ForwardAwareRegistryFixedCodec, LenientHolderSetCodec, CodecUtils, BiomeCompoundColorGetter | `RegistryOps.owner`, `core.RegistryCodecs`, `resources.RegistryFixedCodec` | ported `polytone-ForwardAwareRegistryFixedCodec` and `polytone-LenientHolderSetCodec` (26.3 `RegistryOps.getter`: a 26.3 `HolderGetter` extends `HolderOwner`, and 26.3's own `RegistryFixedCodec.encode` checks `canSerializeIn` against that getter), `polytone-CodecUtils` (26.3 `core.registries.codec.RegistryCodecs.holderSet`, same descriptor as 26.2 `homogeneousList`), `polytone-BiomeCompoundColorGetter` (26.3 `core.registries.codec.RegistryFixedCodec.create`). |
| polytone | Polytone | `Registries.BLOCK_TYPE` | not ported: only `scanAllRegistries` reads it, and the mod calls that only `if (isDevEnv)` (Fabric development environment), so it never runs in a player's pack. 26.3 also has no block-type registry key (`Registries` has BLOCK, BLOCK_ENTITY_TYPE, BLOCK_PREDICATE_TYPE, BLOCK_STATE_PROVIDER(_TYPE), BLOCK_TRANSFORMER). |
| polytone | NoiseManager, ExpressionUtils (+$24-26), RandomProxy | `PerlinSimplexNoise` class | ported `polytone-NoiseManager` (Java rewrite: 26.2 PerlinSimplexNoise's octave set, skipped-octave randoms, positive-octave seeding and `getValue(x, y, useNoiseOffsets)` on 26.3 `SimplexNoise`; 26.3 adds the random offsets inside `get`, so each octave is built twice from the same seed, with offsets and with `SimplexNoise(r, true)`, whose scale-0 offsets draw the same randoms) and `polytone-RandomProxy`, `polytone-ExpressionUtils`, `-$24`, `-$25`, `-$26` (noise retyped to Object, `getValue` through `NoiseManager.getValue`). 26.3 difference: SimplexNoise returns floats. |
| polytone | PostChainActivator, PostChainsManager, ShaderUniformsManager | `RenderPipeline.getFragmentShader/getVertexShader` | ported `polytone-PostChainActivator`, `polytone-PostChainsManager`, `polytone-ShaderUniformsManager`: inline `getShaders().get(ShaderType.FRAGMENT/VERTEX)`. |

## leftout.py (changed)

B/B2/B3's `leftout.py` read only the per-mod summary line (one left-out mixin per mod). `H4\tools\leftout.py` counts every VERBOSE `Applying Mixin ... left out` line and every `Pruned N incompatible 26.3 injector(s)` line per mod (jar found through `tools\class-index.json`): `python H4\tools\leftout.py <log> - <mod> ...`. `H4\tools\mixtable.py <log> [out.md]` gives per config: declared (the config's own lists, `tools\mixdecl.py`), taken (declared mixins Webcraft's loader holds against a target, `tools\mixcount.js` `targetNames`), dropped (loader's dropped list with reasons) and pruned.

## Final 140-jar run

Build `OUT\B4-v4.html` (`tools\build-v30.ps1 v4 -Extra C2\recipes\040-ctor-wrapop.json,C2\recipes\041-gameconfig-gamedata.json`; reapply log `H4\logs\B4-v4-reapply.log`, every recipe `ok ... exact x1`, syntax check ok on 8 scripts). Run: `tools\run-full-html.ps1 OUT\B4-v4.html B4-v4-all` (all 140 jars, VERBOSE), log `H4\logs\B4-v4-all.log`, records `H4\logs\B4-v4-all-records.json`, shot `H4\logs\shots\B4-v4-all-errors.png`.

| | B2 (B-c3) | B4 (B4-v4-all) |
|---|---|---|
| Minecraft construction | ok | ok, records written (RESULT last=WebModErrorsScreen assets_index_errors=0 console_errors=278 screens=["GenericMessageScreen", "TitleScreen", "WebModErrorsScreen"]) |
| active / partial / error | 120 / 17 / 4 | 129 / 8 / 4 (v3 without 047: 129 / 8 / 4) |
| kiro-gui-check | GUI | GUI (buttons=0.86) |
| left-out lines, my 10 mods | - | 0 |
| Pruned injector lines, my 10 mods | OA 6, Polytone 4 | 0 |
| zip errors (`engine has no java.util.zip...`, zip ClassCastException) | 4 caught ModernFix zip casts | 0 |

Not active: nbtac (partial), iris (error), modernfix (partial), polycompose (partial), polydium (partial), polyplus (partial), sodium-extra (error), sodium (error), sspb (error), zfastnoise (partial), zfastsurface (partial), zmatcomp (partial). None is one of my mods: NBTac's partial is its Realms mixin (allowed out), ModernFix's two left-out lines are `CreateWorldScreenMixin` and `NoiseChunkMixin` (rest of ModernFix / worldgen task), the z-mods are the worldgen task's, PolyCompose/PolyPlus/Polydium belong to their tasks, and the 4 errors are Sodium, Sodium Extra, Iris and SSPB (refused on purpose).

Async Logger in the same run: `{"queueDefined":true,"queueOn":true,"cap":16384,"policy":"","asynclogger.webcraft.queue":"true","log4j2.asyncLoggerRingBufferSize":"16384","modernfix.debugReloader":null,"asyncLoggerClass":true}`.

Per-config mixin counts (12:22 PM ruling, point 4): the 16 configs of my 10 mods plus ModernFix declare 502 mixins (`tools\mixdecl.py`, `logs\mixdecl.json`); the run shows 0 left-out lines, 0 entries in the loader's `dropped` list and 0 Pruned lines for my 10 mods' configs. ModernFix's config has its 2 named left-out lines (`CreateWorldScreenMixin`, `NoiseChunkMixin`, not mine). Webcraft's loader drops the rest of a config only after a mixin fails prepare, and that first failure is always logged as left out (B4-4e: OA mixin 57 logged, 58-147 dropped silently), so with no left-out line no mixin of these configs was dropped. Gap named: the loader's per-target map (`mixins.targets`) is empty by the mod-errors screen (`targetCount 0` in `tools\mixcount.js`), so a direct "taken" count per config is not readable at that point; `tools\mixtable.py` therefore shows "not taken" for every mixin, which is that empty map, not a drop. Whole pack: the loader prepared 1315 client mixins and counts 1313 applied.

## Nearby cases tested

- Same ports on small sets and on the full pack: d3 (12 jars) for the start-up bisect 4a-4e; z1/z2 for measure_time m1-m4c; 16-17 jars with OA, PolyCompose and ModernFix (v1b, v2 mineoa2: construction ok, OA active, 0 left-out, 0 pruned for my mods); all 140 jars on v3 (without 047) and v4 (with 047).
- With and without the zip-engine recipes: v3 (no 047) and v4 (047) full runs, so a regression from 047 would show as a difference.
- Reloads: start-up reload, page reload (trio `goto`), F3+T on the trio set and on v1b's 16 jars (measure_time on, ProfiledReloadInstance path).
- Async Logger queue state read in the full runs (`tools\asynccheck.js`).
- Not tested: anything in a world (the world-loading task owns world creation), and Polydium's `MixinZipPackIndex` calling the zip view (left out in my build by D's port list; the Polydium task's build runs it).

## Lock and memory

- `tools\lock.py` (two slots since 17:00 PST): slot 1 `browser.lock` at 6 GB RAM and 8 GB commit free, stopped under 2 GB commit; slot 2 `browser2.lock` at 9 GB RAM and 12 GB commit, stopped under 2 GB RAM or 3 GB commit. It tries slot 1 then slot 2, never holds both, removes only dead-pid locks, and logs take, release and removals in `locks\lock-events.log`; a slot-2 run gets `-s2` output names and its own profile dir (`H4\profiles\<name>`). Before that: 6 GB free RAM and 8 GB commit free before the lock; `watch <pid>` checks commit every 2 minutes and voids the run under 2 GB; each run releases and waits 2 minutes. Run logs are written line by line (`run-html.ps1`, `run-full-html.ps1`), so a run cut short keeps its log (v1-mine's log was lost when my turn stopped at 14:51).

## Not mine / not done

- Not mine (per brief): recipes 030/031 and the accessor-interface hook (world-loading task), the constructor-handler fix (C2's 040/041), Polydium, PolyPlus, PolyCompose, OneConfig, the worldgen mods and the rest of ModernFix (its `CreateWorldScreenMixin` and `NoiseChunkMixin` left-out lines in every run belong there).
- Not tested in a world: the cloud, particle, fog and swing ports only run in a world, which the world-loading task owns.
- NOT DONE rows are in the audit table above.
