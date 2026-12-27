# Task E5 hand-over: past the OneClient LoadingOverlay with 140 jars, early-class injectors, then 60 s in a joined server

Paths: `WORK` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `ET` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, `A2` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`.
Start: E4 hand-over (`handover\E4-world-wait\HANDOVER.md`). E-c7, with 140 jars, holds the OneClient/PolyPlus LoadingOverlay at 52%.

## Status at the due time (00:36): part 1 done; parts 2 and 3 not done, with the exact next steps in "Not done at the due time"

## Status (23:50)
1. **52% overlay: solved, no recipe needed.** The build has to ship the OneClient task's whole stand-in jar (AWT, java.text, OutputTargets), not only its STB part. With the whole jar, E-c7 passes the overlay in 110 s and reaches `PolyPlusLobbyScreen`.
2. **Early-class injectors: cause found, not yet working.** No `early-class-ready.txt` yet.
   - In beta.84, every PolyCompose GuiRenderer/GuiRenderState target already has an engine hook point except `GuiRenderer.executeDraw`. The patch for that one is `ET\beta84-patch\E5-hook-points.patch`, with `NOTE.md` beside it.
   - The kept-meshes mixins still never apply. PolyCompose lists them only through its IMixinConfigPlugin, and the OneClient task's recipe 070 forwards only a plugin's interface mixins.
   - Under test in E-c11:
     - `WORK\recipes-test\070b-plugin-mixins-all.json`, which forwards all of the plugin's mixins.
     - My recipe `WORK\recipes\034-early-class-inject-watches.json`, which attaches non-cancellable @Inject HEAD/TAIL handlers to engine-run early classes through `preWatch`/`postWatch`, as ruled at 23:22.
3. **Joined server: not yet.**
   - The PolyPlus lobby is reached. A scripted connect is refused by Webcraft's mod sandbox (`SecurityException ... ReportEnvironment.thirdParty is not for mods`), so the join goes through the UI.
   - On E-c7, Decline on the Terms card leaves every next page blank.
   - On A2-all15, Agree draws the onboarding (`OUT\E-mp-m6b-o2.png`, "Look & Feel", with "Skip setup" at 142,547). The join scripts now use Agree, then Skip setup, then Multiplayer, Direct Connection, `127.0.0.1:25599`.
- **Live 030 is unchanged: the E4 version** (sha256 DFDD9291...). The 030 E5 draft (`WORK\recipes-test\030-e5-draft-accessor-ifaces.json`) is not for builds; see part 2's table.

## 1. The 52% LoadingOverlay
PolyPlus's `MixinLoadingOverlay` draws its branded startup overlay (`StartupOverlay.frame`) and cancels vanilla's `extractRenderState`. The bar is `reload.getActualProgress()`, so 52% is the resource reload's own progress: the reload has not finished.

| Run | Build / profile | Result |
|---|---|---|
| E-fp3-o1 (21:09-21:18, slot 3, `ET\prof1-s3`) | E-p3 = E-c7 + test probe `WORK\recipes-test\900` (030 pinned to its E4 version, `WORK\recipes-test\030-e4-accessor-ifaces.json`), `ET\stepc16.ps1` | Stop reproduced: `136.5 frame 9 screen=Screen overlay=LoadingOverlay`, `177.8 Unable to play empty soundEvent`, then `UNTILJS {"ready": false, "screen": ".../PolyPlusOnboardingScreen", "overlay": ".../LoadingOverlay"}` at ~390 s. Shots `OUT\E-fp3-s3-o1-t197.png`..`t377.png`. The fiber dumps every 20 s (`WORK\E-fp3-s3-o1-console.log`) show **no frozen fiber**. `vnow` advances, and coroutine workers park and wake. One coroutine worker (`DefaultDispatcher-worker-12`) runs SmartSearch's index build in the translator's interpreter: `ArcticEmbedXs.load`, then Lucene `StandardTokenizer`/`IndexingChain.invert`, with its frames changing between dumps. `DefaultDispatcher-worker-15` is PARKED in `BlockingCoroutine.joinBlocking`. |
| E-fa15-a1 (21:20-21:30, slot 3, `ET\prof1-s3`) | The OneClient task's `OUT\A2-all15.html` (read-only), with A's full stand-in jar (`ET\standin-full\webcraft-stb-standin.jar` = a copy of `webcraft-A\standins\webcraft-awt-standins.jar`, seeded under my jar's name so it replaces my copy), `ET\stepc17.ps1` | **The overlay closes on my profile**: `120.1 frame 0 GenericMessageScreen overlay=LoadingOverlay`, `174.6 frame 12 screen=Screen overlay=LoadingOverlay`, `175.1 frame 13 screen=Screen overlay=-` (`WORK\E-fa15-a1-console.log`). The A2 log `A2\logs\all15.log` shows the same order, with SmartSearch finishing in the background after the overlay ("Added 2443 ... documents in 159718ms"). So **profile state is not the cause, and SmartSearch is not what the overlay waits on**. The difference is in the build: my 033, my ports-extra (B2/W), or my STB/compat-only jar instead of A's full jar. |
| E-fc7j-j1 (21:35-21:41, slot 1, `ET\prof1-s3`) | E-c7 unchanged, with A's full stand-in jar, `ET\stepc18.ps1` | **Passes the overlay.** `109.6 frame 9 screen=Screen overlay=LoadingOverlay`, `110.2 frame 10 screen=Screen overlay=-`, then `UNTILJS {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}` (`OUT\E-fc7j-j1-end.png`, `WORK\E-fc7j-j1-console.log`). |

**Cause of the 52% stop:** my build used a stand-in jar with only the STB and webcraft/compat classes (`ET\standin-stb2`, made under the earlier "STB part only" rule). The OneClient task's ports also use the rest of its jar. The 52% run logs `Applied source compatibility port: PolyCompose: offscreen canvas target goes to webcraft.render.OutputTargets` (a class only in A's full jar), then `123.8 Soft-stubbing unknown class: java/awt/Cursor` and `124.1 Soft-stubbing unknown class: java/text/BreakIterator`, and the reload never finishes. With A's full jar (AWT, java.text, GLFW key table, OutputTargets, STB, compat) the same build passes in 110 s. **This is not an engine wait and not PolyPlus code:** the build has to ship the OneClient task's whole stand-in jar, as its own builds do. No recipe was needed; 033 and ports-extra are not involved (E-c7 kept both).

## Not done at the due time, and the next steps
1. **60 s in a joined server: not reached.**
   - With E-c12, the OneClient menu draws after Agree and Skip setup (E-mp-m9), but my clicks after it did not reach Multiplayer.
   - The next run, E-mp-m10, restarted without mods, because my own stopped runs had used up three starts. The mods then loaded late, from the world list, and that time the OneClient LoadingOverlay stayed at ~61% (`OUT\E-mp-m10-vanilla.png`), so whether the overlay closes depends on how the mods were loaded.
   - E-mp-m11 (00:24-00:34, slot 3, same script): mods started directly and the overlay closed in 106 s (`UNTILJS {"ready": true, "screen": ".../PolyPlusLobbyScreen"}`). The profile had already done onboarding, so the OneClient menu came up at once, and my fixed-position clicks opened a mod's config screen ("LambdaBetterGrass configuration", `OUT\E-mp-m11-vanilla.png`) instead of the vanilla title. Stopped 00:34; no test browser of mine is left.
   - Next click path from the OneClient Play page (`OUT\E-mp-m9-skip.png`): Multiplayer tab (921,467), then "Add server" (880,550), or "Use vanilla..." (179,132) followed by the vanilla Multiplayer and Direct Connection path.
   - Boot a fresh copy of a working profile, so it starts with mods directly. The relay settings and player name are already in my harness.
2. **Kept meshes / early-class injectors:**
   - Ask the OneClient task to change its recipe 070 so it forwards all of a plugin's mixins: drop `0!=(512&__cc.accessFlags)&&`. My test copy is `WORK\recipes-test\070b-plugin-mixins-all.json`.
   - The beta.84 task adds the `GuiRenderer executeDraw` hook point: `ET\beta84-patch\E5-hook-points.patch`, explained in `NOTE.md`.
   - My 034 has to be limited to methods outside the engine hook list and has to resolve mixin statics before it can ship. It is not in the build list.
3. **Lithium vicinityCache (field initializers on early classes):** not fixed. The draft in `recipes-test` cannot register them (`isMixinFieldInitializer` rejects parsed mixin bytes), and the engine runs these classes' constructors itself. That needs the engine's own field-init hook or a constructor hook point.

## Build list at the hand-over (E-c12, for the v31 integrator)
Built by `WORK\tools\reapply.py` from `OUT\D-webcraft-26.3.3-beta.70.html`; the exact command is in `ET\stepc25.ps1`.
- Recipes:
  - D: `010`, `020`.
  - Mine: `WORK\recipes\030-accessor-ifaces.json` (the E4 version, sha256 DFDD9291...), `031`, `032`, `033`.
  - OneClient task: 040, 050, 060, 080.
  - **070b** in place of the OneClient task's 070 (`WORK\recipes-test\070b-plugin-mixins-all.json`; better, the OneClient task's 070 with the change in step 2).
- Ports: `WORK\ports`, `ET\ports-extra`, `webcraft-A2\ports`. GPU relocations: `WORK\gpu-relocations.json`.
- Stand-in: **the OneClient task's whole jar**, `webcraft-A\standins\webcraft-awt-standins.jar` (my copy, under the seed name: `ET\standin-full\webcraft-stb-standin.jar`).
- Not in the list: `034` (not ready), `recipes-test\900` (probe), `recipes-test\030-e5-draft` (broken), `recipes-test\033b` (test).

## 3. Joined server (multiplayer task's server, read-only use)
- Server 127.0.0.1:25599 (pid 26824, listening) behind the relay ws://127.0.0.1:8765/socket/ (pid 33904). Neither is stopped or changed by me.
- My harness (`WORK\tools\kiro-D-run.py`, env `E_RELAY`, `E_NAME`) writes Webcraft's own relay settings before the page loads, using the same localStorage keys its Relays screen writes, as the multiplayer task's driver does: `minecraft_web:relays.custom`, `relay.selected`, `relay.transport=websocket`. It also sets player name `KiroE5` (`minecraft_web:account.name`). It lets only http/ws to 127.0.0.1:8765 through; everything else stays blocked.
- E-mp-m1 (22:10-22:18, slot 3, E-c7 + A's full jar): reached `PolyPlusLobbyScreen` (OneClient's "Welcome / Agree to the Terms" dialog, `OUT\E-mp-m1-lobby.png`). A scripted `ConnectScreen.startConnecting` from the page is refused by Webcraft's mod sandbox: `java.lang.SecurityException: net/minecraft/client/multiplayer/chat/report/ReportEnvironment.thirdParty is not for mods`. So the join goes through the UI: Decline (online features off), onboarding, title, Multiplayer, Direct Connection, `127.0.0.1:25599`, Join (`ET\stepc20.ps1`).

## 2. Early-class injectors: results so far (23:20)
**Not working yet. Live 030 is still the E4 version** (`WORK\recipes\030-accessor-ifaces.json`, sha256 DFDD9291...). The draft is only at `WORK\recipes-test\030-e5-draft-accessor-ifaces.json`, from `ET\hook-accessor-ifaces.js`; the E4 hook source is kept as `ET\hook-accessor-ifaces.e5.js` (copied at 21:38, before the later edits).
| Test | Draft | Result |
|---|---|---|
| E-fc9-k1/k2 (21:45-22:05) | merge every early-class method whose length changed; field initializers by `_resolveClassNoInit(mixin)` | **Bad.** `mixins left out 950` (E4: 59). Resolving a mixin class directly makes Mixin refuse it. This is also the most likely source of the start-up task's left-out mixins: the draft was the live 030 from 21:15 to 21:38. Mods failed to start three times, so the profile then started without mods. |
| E-mp-m3 (22:38) | merge only methods a class mixin's injector names, all early classes; mixin classes not resolved | `mixins left out 59` (fixed), but 1,654 methods merged and Minecraft construction fails: `IllegalStateException: Adding duplicate key 'ResourceKey[minecraft:recipe_serializer / minecraft:crafting_shaped]' to registry`. Some early classes' methods are Webcraft's own versions, so the merged desktop bodies run registration twice. |
| E-mp-m4 (23:00) | only `net/minecraft/client/gui/*` (269 methods) | Breaks screens: `[fabric-screen-api-v1] The current screen (GenericMessageScreen) has not been correctly initialised`. |
| E-mp-m5 (23:12) | only GuiRenderer + GuiRenderState (11 methods: `GuiRenderer.render`, `addElementToMesh`, `endFrame`, ...) | Boots fine, but the OneClient task's `probe-kept.js` reads `{"alive":0,"arenas":0,"dirty":0,"byDraw":0,"frame":0,"pass":0,"submitted":1}`: the merged bodies never run. |

**Why it cannot work from the translator side:** GuiRenderer and the other early game classes run as engine (Wasm) code. `q.overwriteMethod` changes only the translator's method table, which mod-side calls use; the engine's own calls (`Minecraft` -> `GuiRenderer.render`) never see it. The engine API in beta.70 offers:
- `replace(cls, nameDesc, fn)`, only for predeclared hook points: it throws `no hook for <cls>.<method>` unless the method's hook bit is set.
- `preWatch`/`postWatch`/`watchCall` observers around engine calls. These have no way to cancel the call or wrap it.

So `@Inject(HEAD/TAIL)` without cancel could be ported with pre/post watches. PolyCompose's `executeDraw` HEAD cancellable and `@WrapMethod executeDrawRange` need hook points in the engine build itself.

The field initializers (lithium `vicinityCache`) are not registered either. `isMixinFieldInitializer` rejects methods parsed from the raw mixin bytes (`TypeError: e.charCodeAt is not a function`, 2,538 warnings).

## 2b. Hook points, the plugin mixins, and recipe 034 (23:20-00:05)
- **Engine hook points.** Webcraft's hook list is `scripts/mod_engine/mixins.txt` in the beta.84 source (U1 checkout `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src`). It already lists GuiRenderer `render`, `prepare`, `addElementToMesh`, `executeDrawRange` and `draw`, and GuiRenderState `findAppropriateNode` and `blurBeforeThisStratum`. **Only `GuiRenderer.executeDraw` is missing**, and the cancellable `polycompose$drawKept` needs it. Patch: `ET\beta84-patch\E5-hook-points.patch` (one line in mixins.txt). Note with the full table: `ET\beta84-patch\NOTE.md`. Not built: the beta.84 task applies it, then reruns `index_hooks.py --corpus` over the 140 jars.
- **Why the kept-meshes injectors never ran:** PolyCompose lists `Mixin_GuiRendererKeptMeshes` only through `PolyComposeMixinPlugin.getMixins()`. The OneClient task's recipe 070 forwards only the plugin's interface mixins (`__cc&&0!=(512&__cc.accessFlags)&&l.push(...)`). My test copy without that condition is `WORK\recipes-test\070b-plugin-mixins-all.json`. **The change for the OneClient task's 070: drop `0!=(512&__cc.accessFlags)&&`.** With it (E-c11, E-mp-m8, 23:53-00:00), the OneClient task's `probe-kept.js` reads `{"frame":10,"pass":10,...}` (it was frame 0 / pass 0 before), so `KeptMeshes.endFrame` now runs every GUI render.
- **Recipe 034** (`WORK\recipes\034-early-class-inject-watches.json`, from `ET\hook-early-injects.js`, ruling 23:22 item 1) attaches non-cancellable @Inject HEAD/TAIL handlers to engine-run early classes through `preWatch`/`postWatch`. In E-c11 it attached 938 handlers and listed 200 that need hook points. It is **not ready and not in any build list**:
  - The handlers are the mixins' own methods, compiled without Mixin merging their static fields into the target, so they fail on null statics (`[E-034] handler ...Bootstrap.bootStrap()V<-...BootstrapMixin.doModernFixBootstrap failed: NullPointerException ... Logger.info ... on null`; `KeyMappingCategoryMixin.onReturnRegister ... List.sort ... on null`).
  - Many of those methods are already engine hook points, where Webcraft's weaver applies the same mixin, so 034 would run them twice.
  - With 034 in the build, the OneClient LoadingOverlay did not close within 300 s (`UNTILJS {"ready": false, ... "overlay": ".../LoadingOverlay"}`).
  - To work, 034 needs to run only for methods that are **not** in the engine hook list, and to resolve mixin statics on the target, as Mixin does.
- **E-c12** = E-c7 + 070b, without 034 (`ET\stepc25.ps1`, E-mp-m9, 00:05-00:12). Overlay closes in 109 s and `PolyPlusLobbyScreen` is ready. probe-kept reads `{"alive":1,"arenas":1,"dirty":1,"byDraw":0,"frame":0,"pass":0,"submitted":1}`. With 070b alone, the kept-meshes mixin is now known (an arena exists), but `render` HEAD/TAIL do not fire. In E-c11 they fired through 034's watches (frame/pass 10), so engine weaving does not apply this plugin mixin to the hook-listed `render` on beta.70 either. Next step: 034 limited to methods that are not already woven, with mixin statics resolved.
- **The OneClient menu draws** after Agree and **Skip setup** (`OUT\E-mp-m9-skip.png`). It shows the Play page with Singleplayer/Multiplayer tabs, "Add server", "Choose a server", and a "Prefer vanilla Minecraft? Keep OneClient / Use vanilla..." card. My clicks after that were for the vanilla title, so they missed. E-mp-m10 (`ET\stepc26.ps1`) clicks "Use vanilla..." and then the vanilla Multiplayer path.

## 2a. Early-class injectors: the draft (what the code does)
Written in `ET\hook-accessor-ifaces.js` and built into `WORK\recipes\030-accessor-ifaces.json` (21:15, 23,719 bytes body; the previous file is kept as `030-accessor-ifaces.json.bak-2115`). Not in a test build yet.
- **Injectors merged into existing methods.** In the early-class duck pass, each method whose instruction length changed in Mixin's output (`V.transform` on the class bytes) is compiled from that output and replaces the old body (`q.overwriteMethod`). This covers GuiRenderer `render`, `executeDraw`, `addElementToMesh`, `prepare` and `executeDrawRange` for PolyCompose's `Mixin_GuiRendererKeptMeshes`. A method Webcraft implements in JS (not compiled from bytecode) is left as it is and logged. Log: `[mods] E5 early classes: injectors merged into N existing method(s): ...`.
- **Mixin field initializers on early classes.** For each class mixin on an early class, the mixin's `<init>()V` is registered in the class's `_mixinFieldInits` when `isMixinFieldInitializer` says it is one. It is registered the way js_bridge does it for its own classes: compiled with the mixin class from `_resolveClassNoInit(mixin)`, run once per object under the same `__mxInit_<mixin>` key. Webcraft's allocator runs these for new objects, and recipe 032 runs them for engine-made objects. This covers lithium's `EntityMixin.vicinityCache`.
- **Accessor targets the engine owns but has not defined at arm time** (PostChain for PolyCompose's `PostChainAccessor`) are resolved at arm time without running their static initializer (`_resolveClassNoInit`), so the passes reach them. Log: `[mods] E5 accessor targets resolved at arm time: N (...)`.
