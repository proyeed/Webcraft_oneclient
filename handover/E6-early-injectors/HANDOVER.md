# Task E6 hand-over: early-class injectors for real (recipe 034), then 60 s in a joined server

Paths: `WORK` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `ET` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, `A2` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`.
Start: E5 hand-over. Base build `OUT\E-c12.html` = E-c7 + `WORK\recipes-test\070b-plugin-mixins-all.json` (the OneClient task's 070 without the interface-only condition), seeded with A's whole stand-in jar.

## Status (02:20): pass marks not met. 070 and 034 are written; the kept-meshes injectors still do not apply; no server join
| Pass mark (conductor 00:38) | Result |
|---|---|
| probe-kept frame/pass advance on E-c12 + 070 + 034 | **no**: frame 0 / pass 0. Cause narrowed down below. |
| LoadingOverlay closes | yes (E6-k1..k4, 105-110 s, `PolyPlusLobbyScreen` ready) |
| mixins left out not above E-c12's count | 034 alone: 59 = 59. With my 070: 64, the same 57 names plus accessor "Illegal classload request ... cannot be referenced directly" entries (they failed before too, with another message) |
| no new NPEs | none from 034 v2 (the E5 version's null-static NPEs are gone) |

Files:
- `WORK\recipes\070-plugin-mixins-config.json`: mine from 01:29, ready for others; see `ready-070.txt`.
- `WORK\recipes\034-early-class-inject-watches.json` (v2): safe to carry (no double runs, no NPEs), but it attaches nothing in this pack, because none of the 19 `unhooked` methods has a simple @Inject.
- Test builds: `OUT\E-c13.html` (E-c12 + 034), `OUT\E-c14.html` (E-c12 with my 070 instead of 070b, + 034).
- Step 2 (server join) was not started. The brief gates it on the multiplayer task reporting the join working, and I have no such report.

## Kept meshes: still open (02:20)
- E6-k4 (`ET\probe-kept3.js`): calling Mixin's `transform` on GuiRenderer's class bytes in the running game (E-c14) gives an output with **no** kept-meshes handlers (`hasBeginFrame false, hasDrawKept false, hasNoteKept false`). The optional config's `Mixin_ItemAtlasScissor` **is** in it (`hasScissor true`). So this is a Mixin selection problem, not an early-class timing problem: Mixin never selects the main PolyCompose config's GuiRenderer/GuiRenderState mixins (`Mixin_GuiRendererKeptMeshes`, `Mixin_GuiRendererLegacyTarget`, `Mixin_GuiRenderStateStacking`) for their target. It does apply the same config's `Mixin_HostReload`/`HostTick`/`HostKeyboard`/`HostMouse`/`FramePresentHooks` (APPLIED set).
- The two configs differ (`mixins.polycompose.json` in the jar): the main one is `"required": true` with `"injectors": {"defaultRequire": 1}`, and the optional one is `"required": false`, `defaultRequire 0`. With `defaultRequire 1`, one injector that finds no target makes Mixin reject the whole mixin for that class. In E-c4-era logs Webcraft pruned `polycompose$drawKept` from this mixin as "incompatible 26.3 injector". `Mixin_GuiRendererLegacyTarget` has @ModifyArg/@WrapOperation on `Projection.setupOrtho` and WindowRenderState fields. No log line names these three mixins, so the rejection is silent.
- **Next step:** run Mixin's apply for GuiRenderer with only `Mixin_GuiRendererKeptMeshes` selected (or turn on Mixin's verbose/debug export for that class) and read the InjectionError for each injector. Then port the injector that fails for real, the way the A2 port `A2-Mixin_GuiRendererKeptMeshes.json` already ports `executeDraw`'s 26.3 `GuiRenderer$Draw` argument. After that, the engine installs the merged `render`/`prepare`/`executeDrawRange` bodies through their hook slots, and `executeDraw` needs the beta.84 hook slot (`ET\beta84-patch\E5-hook-points.patch`).

## How Webcraft applies mixins to engine-run classes (read from beta.70 `jvm/js_translator.js`)
- When Mixin transforms an engine class, the engine compares the output with the class bytes. Changed methods are listed per class (`a.changed`), and the engine's `Za(class, changed)` installs each changed method body into the engine through that method's **hook slot** (`x_replace`). A method without a hook slot (hook bit 2 not set) is recorded in `_engine.mixins.unhooked` and logged as `no hook for <class>.<method>`. The changed body then never runs for the engine's own calls. Hook slots are made at engine build time from `scripts/mod_engine/mixins.txt`.
- Some hooks are held **dormant** (`_engine.mixins.dormant`) until an event wakes them (`wakeDormant`, for Fabric API event classes).
- Statistics are in `_engine.mixins`: `classes`, `methods`, `placed`, `whole`, `unhooked`, `dormant`, `woken`, `bytecodeOnly`, `left`, `held`.
- So "methods NOT in the engine hook list" in the brief is exactly `_engine.mixins.unhooked`. These are the methods 034 must cover. A method in the hook list already has Mixin's output installed by the engine, so 034 must not attach to it (no double runs).

## Test harness changes (test-only, never in a build)
- `WORK\tools\kiro-D-run.py`: an init script clears `localStorage['minecraft.webmods.engineTries']` before each test page load (env `E_RESET_TRIES`, on by default). Webcraft counts every start that does not end normally, and after three starts the game boots without mods ("The mods did not start 3 times in a row, so the game started without them"). Runs the harness stops counted as such starts (E6-p2 booted without mods for this reason).
- `ET\probe-engmix.js`: logs the engine's mixin statistics and every GuiRenderer/GuiRenderState entry (`[E6-engmix] {...}` in the console log).

## Runs
| Run | Build / profile | Result |
|---|---|---|
| E6-p1 (00:49-00:54, slot 3, `ET\prof-e6` = copy of `ET\prof1-s3`) | E-c12 | Lobby ready (`UNTILJS ready true, PolyPlusLobbyScreen`). Engine stats: `classes 1154, methods 2552, split 1176, placed 11 (all Minecraft.<init>), whole 1034, sitesWrong 0`. probe-kept: `frame 0, pass 0` both times, so the PolyCompose render HEAD/TAIL never ran. The harness cut the GuiRenderer entries (EVALF prints 1500 characters at most), so the probe now logs to the console. |
| E6-p2 | E-c12 | Void: booted without mods (start counter, see above). |
| E6-p3 (01:23-01:27, slot 3, `ET\prof-e6`) | E-c12, start counter cleared | Mods started directly, lobby ready. Engine GuiRenderer entries (`WORK\E6-p3-console.log`, `[E6-engmix]`): `whole` = `prepareItemElements`, its lambda, `addElementToMesh`, `preparePictureInPictureState`, `submitBlitFromItemAtlas`. `dormant`/`woken` = `addElementToMesh`. `unhooked` = none. **`render`, `prepare`, `executeDraw` and `executeDrawRange` are not changed at all**, so Mixin's output for GuiRenderer has none of PolyCompose's kept-meshes injectors. probe-kept: `alive 1, arenas 1, dirty 1, frame 0, pass 0`. |

## Why PolyCompose's kept-meshes injectors are missing even with 070b
- The console has: `Mixins of org/polyfrost/compose/minecraft/mixin/render/GameRendererAccessor failed: IllegalClassLoadError: Illegal classload request for accessor mixin ... The mixin is missing from mixins.polycompose.json which owns package org.polyfrost.compose.minecraft.` The same holds for `RenderPipelinesAccessor` and `GuiRenderStateBlurAccessor`.
- So recipe 070 (and my 070b) put the plugin's mixins into Webcraft's own targeting list (`mixinsTargeting`), but not into the mixin config that Mixin itself reads. Mixin then refuses them as unknown classes in a mixin package, and never applies `Mixin_GuiRendererKeptMeshes`. On desktop, Mixin calls `PolyComposeMixinPlugin.getMixins()` and adds the names to the config.
- **The fix is the OneClient task's** (owner of 070): add the names from the plugin's `getMixins()` to the config's own mixin list before Mixin parses the config, so Mixin applies them. After that, the engine installs the merged `render`/`prepare`/`executeDrawRange` bodies through their existing hook slots. `executeDraw` needs the beta.84 hook slot (`ET\beta84-patch\E5-hook-points.patch`), or, until then, a 034 watch: it is cancellable, so 034 cannot cover it.
- Reported to the conductor as a question at 01:32.

## Recipe 034 v2 (`WORK\recipes\034-early-class-inject-watches.json`, from `ET\hook-early-injects.js`)
- Attaches only to methods in `_engine.mixins.unhooked`, the engine-run methods whose Mixin output has no hook slot. Methods the engine already installs are never touched, so nothing runs twice.
- The handler is Mixin's merged `handler$<id>$<mod>$<name>` method on the target class, found by name and descriptor and compiled with the target class. Statics therefore resolve on the target as Mixin merged them; the E5 version compiled the mixin's own method and failed on null statics.
- Only non-cancellable @Inject at a single HEAD or TAIL/RETURN is attached. Everything else is logged as needing a hook slot.
- It scans `unhooked` every 500 ms for 5 minutes, since classes are transformed during start-up.
- Log line: `[E-034] unhooked engine methods seen: N; HEAD/TAIL handlers attached: M (...); injectors that need an engine hook slot: K (...)`.
- E6-k1 (01:33-01:40, `OUT\E-c13.html` = E-c12 + 034 v2): overlay closes, lobby ready. `mixins left out 59` (E-c12: 59), and no new NPEs. `[E-034] unhooked engine methods seen: 19; HEAD/TAIL handlers attached: 0; injectors that need an engine hook slot: 0`. The 19 unhooked methods (ClientBrandRetriever.getClientModName, Level.getChunk, ChunkSectionLayer.pipeline, BlockPos.east/west, ...) come from other injector kinds or overwrites, not simple @Inject. probe-kept: frame 0 / pass 0, because the kept-meshes mixin was still not applied (see 070 below).

## Recipe 070, mine from 01:29 (conductor's ruling): plugin `getMixins()` names in the config Mixin reads
- `WORK\recipes\070-plugin-mixins-config.json`, built by `ET\mkrecipe-070.py`. It replaces the OneClient task's `070-A2-plugin-mixins-targeting.json` and my `070b`; use only one of them. The anchor is the mixin system's config parser `Q(e)` (once in beta.70 `jvm/js_translator.js`).
- After a config JSON is parsed, if it names a `plugin`, the recipe instantiates the plugin class and calls its own `getMixins()`, as Mixin does on desktop. No names are written in by hand. Every name it returns that the config does not list yet is appended to the config's `mixins` list. From then on, the config's resource bytes are served with that list (`q.getResourceBytes` for that file name), so every reader of the config sees the same names.
- Log: `[E-070] <config>: N mixin(s) from its plugin <class>.getMixins(): ...`.
- E6-k2 (01:46-01:51, `OUT\E-c14.html` = E-c12 with my 070 instead of 070b, + 034):
  - Plugins answered for chatting (6), crashpatch (7), damagetint (2), ixeris (17), macos_input_fixes (6), oneconfigv1 (127), polycompose (18), polycompose.optional (12), polynametag (2) and slipstream (6). chatblock's plugin failed: `NoSuchFileException: /mods/ChatBlock-1.8.0-26.2+_fabric.jar`, which is chatblock's own jar lookup.
  - **`The mixin is missing from mixins.polycompose.json` is gone** (0 lines; E-c12 had them).
  - Overlay closes and the lobby is ready. `mixins left out 64` (E-c12: 59). The set of left-out mixin names in the log is the same 57 in both runs, so the summary counts 5 more entries (not yet checked which).
  - **But GuiRenderer's Mixin output is still unchanged** (engine `whole` list as before, `render` not touched), and probe-kept shows `alive 0, arenas 0, frame 0, pass 0`.
- E6-k3 (01:54-01:58, E-c14, `ET\probe-kept2.js`):
  - **PolyCompose's own plugin `APPLIED` set** (filled by its `postApply`) has 20 mixins. Among them are the main config's `Mixin_HostReload`, `Mixin_HostTick`, `host.Mixin_HostKeyboard`, `host.Mixin_HostMouse` and `render.Mixin_FramePresentHooks` (so my 070 does bring the main config's plugin mixins to Mixin), and the optional config's `render.Mixin_ItemAtlasScissor`, which targets GuiRenderer: its merged handler `handler$gak000$polycompose$targetScissorBeforeScalers` is on GuiRenderer.
  - **Not applied:** `render.Mixin_GuiRendererKeptMeshes`, `render.Mixin_GuiRendererLegacyTarget` and `render.Mixin_GuiRenderStateStacking`. No log line names them, and they are not in the dropped list.
  - `mixinsTargeting(GuiRenderer)` lists `Mixin_GuiRendererKeptMeshes`, so Webcraft's own map knows it.
  - New in the dropped list: `IllegalClassLoadError: Illegal classload request for org.polyfrost.compose.minecraft.mixin.render.RenderPipelinesAccessor. Mixin is defined in mixins.polycompose.json and cannot be referenced directly` (and the same for `GameRendererAccessor`). PolyCompose code loads these accessors before Mixin has applied them to their targets. These are probably the 5 extra entries in `mixins left out 64`.
- E6-k4: E-c14 with `ET\probe-kept3.js`, which runs Mixin's `transform` on GuiRenderer's class bytes in the running game and checks whether the output holds the kept-meshes handlers (`beginFrame`, `drawKept`, `noteKept`). This tells a Mixin selection problem from an early-class timing problem (GuiRenderer transformed and installed before the main config's plugin mixins were known). Queued 02:02.
