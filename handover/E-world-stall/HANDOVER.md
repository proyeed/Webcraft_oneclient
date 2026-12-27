# Task E hand-over: the "Loading terrain..." stall with all 140 jars

Paths: `WORK` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `ET` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`.

## Status (21:00)
- **The cause of the stall is found and fixed in E-a4/E-a5.** With all 140 jars, LevelLoadingScreen now closes and the frame log reaches `frame 951 screen=- level=true player=true conn=true` (in the world) in E-r5 at 377.8 s (E-r4: frame 941 at 369.2 s). Before (E-r1 on E-a1, D-p3 on v30), presented frames stopped at ~258 and the screen never left LevelLoadingScreen.
- **Acceptance not met yet: the world does not keep running.** 0.3 s after entering it, Webcraft's frame guard opens WebModErrorsScreen because client frames keep failing with `net.minecraft.ReportedException: Ticking entity` (62 times in E-r5) and `java.lang.Error: dev/tr7zw/entityculling/access/EntityRendererInter.entityCullingGetCullingBox(Lnet/minecraft/world/entity/Entity;)Lnet/minecraft/world/phys/AABB;` (285 times in E-r5). No run has a world still running a minute later, so there is no screenshot of that.
- Newest build: `OUT\E-a5.html` (131,249,264 bytes, sha256 32D362BE...). Not copied to the Desktop.

## It is a real stop, not slow loading
- D's two v30 screenshots taken 60 s apart (`OUT\D-p3-v30-world1.png`, `-world2.png`) are byte-identical (sha256 8BEFCBC7...). The picture behind "Loading terrain..." is the title panorama, not the world.
- 26.3's `LevelLoadTracker` closes the screen after at most 30 s (`CLIENT_WAIT_TIMEOUT_MS` = 30 s, checked in `WaitingForPlayerChunk.isReady`) as long as `ClientPacketListener.tick()` runs, so a client that still ticks cannot sit there for 300 s.
- The frame loop is what stops. W-worldgen's 140-jar run (`handover\W-worldgen\logs\drive-c.out.console`, line 26825 on) and my E-r1 run show it:
  - `[26.3-web] frame attempt 201 failed (2 in a row ...; presented frames stuck at 199): java.lang.ClassCastException: net/minecraft/world/level/biome/Biome cannot be cast to net/mehvahdjukaar/polytone/mixins/accessor/BiomeAccessor` (580 times in the W log).

## Causes, in the order they appear on world join
Each one either breaks every frame or kills the integrated-server connection (`Local connection exception: side=CLIENTBOUND ... cause=...`), after which every frame throws an NPE and the screen never leaves LevelLoadingScreen.

1. **Mixin accessor interfaces missing on game classes defined before the mixin transformer arms.** Biome, GameRenderer, Window, Camera, LocalPlayer, Level, DimensionType ... are defined (from table/port bytes) before `Nl(...).arm()`. They never pass through the transformer, so the accessor interface Mixin would add (and the accessor bodies it would generate) never reach them. Casts such as `(BiomeAccessor) biome` (Polytone), `(GameRendererAccessor)` (OverflowAnimations, Gnetum) throw ClassCastException. Same root as B2's GameRendererAccessor row.
2. **JS-bridge class DustParticleOptions** (defined natively in js_bridge.js, field kept as `this._color`): `DustParticleOptions cannot be cast to ...polytone...DustParticleOptionAccessor` kills the connection (`E-r1-console.log` 384.0).
3. **26.2 constructor `TextureTarget(String,int,int,boolean,GpuFormat)`** - removed in 26.3 (now `(String,int,int,GpuFormat color,GpuFormat depth)`). `Local connection exception ... cause=java.lang.Error: com/mojang/blaze3d/pipeline/TextureTarget.<init>(Ljava/lang/String;IIZLcom/mojang/renderpearl/api/GpuFormat;)V` (E-r1, 383.9). Callers: Chatting, Gnetum Framebuffers, ImmediatelyFast SignAtlasRenderTarget, PolyBlur, PolyCompose, PolyPlus.
4. **26.2 `CommandSourceStack(CommandSource,Vec3,Vec2,ServerLevel,PermissionSet,String,Component,MinecraftServer,Entity)`** - 26.3 keeps the names in a `NamesProvider`. Connection killed in E-r2 (325.9). Callers: Collective, NBTac, Placeholder API (ServerCore), fabric-permission-api mixin.
5. **26.2 `Window.getRefreshRate()I`** - removed; frame failure in E-r2 (`frame attempt 272 failed ... java.lang.Error: com/mojang/blaze3d/platform/Window.getRefreshRate()I`). Callers: CWB, PolyCompose, PolyPlus, UniLib, WalksyLib.
6. **26.2 getters of `ClientboundUpdateAdvancementsPacket`** (now a record): `shouldShowAdvancements()Z` killed the connection in E-r3 (344.2).

## The fix (one recipe, applied after the mixin transformer arms)
`WORK\recipes\030-accessor-ifaces.json` (readable source: `ET\hook-accessor-ifaces.js`), target `jvm:js_translator.js`, anchor `(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()`. It runs once per side (client and server worker) right after `arm()`:
- For every Mixin target and every JS-bridge class that is already defined, each interface mixin that has `@Accessor`/`@Invoker` methods and is not in Mixin's left-out list gets what Mixin itself would have produced: the interface is added (`addInterface`), and each accessor/invoker method the class lacks is added on the real member: getter `getField`, setter `putField`, static `getStatic`/`putStatic`, invoker `invokeVirtual`/`invokeStatic`/`newInstance`. JS-bridge classes keep field `x` as `this._x`, so that slot is used there. A bridge class registered later (`registerNativeClass`) gets the same pass.
- It logs `[mods] Mixin accessor interfaces added to N early-defined game class(es), M accessor/invoker method(s): Biome<-BiomeAccessor, ...`. E-r1: 27 classes on the client, 6 on the server.
- The removed 26.2 members are added to the 26.3 classes, each rebuilt on the 26.3 code that replaced it (no value is forced):
  - `TextureTarget.<init>(String,int,int,boolean,GpuFormat)` -> `<init>(name,w,h,format, useDepth ? GpuFormat.D32_FLOAT : null)` (26.2 `RenderTarget.createBuffers` used D32_FLOAT for depth).
  - `Window.getRefreshRate()I` -> `findBestMonitor().currentMode().getRefreshRate()`, 0 when there is no monitor/mode (26.2 GLX._getRefreshRate returned 0 when there was no video mode).
  - `CommandSourceStack` 26.2 public constructor -> 26.3 private constructor with `NamesProvider.constant(displayName)`. shortcut: the 26.2 textName argument becomes displayName.getString(); upgrade to a two-name provider if a mod passes different names.
  - `ClientboundUpdateAdvancementsPacket.shouldShowAdvancements/getRemoved/getProgress` -> record accessors `showAdvancements/removed/progress`.
- `WORK\recipes\031-jso-null-functor.json` (`js_all:runtime.js`): `asFunction(e,t){if(null==e)return null;...`. A Java null passed where JS expects a function now arrives as JS null instead of throwing `TypeError: Cannot read properties of null (reading 'Symbol(functions)')`. That TypeError is the SelectWorldScreen "Rendering screen" crash and the Create New World "mouseClicked event handler" crash in B2's logs (`B-v29base-world.log` 1172-1178, `B-c3-world3.log` 105-110 and 243-248). Not reproduced in my runs (my world list was never empty), so untested.

## Builds
All from stock beta.70 (`OUT\D-webcraft-26.3.3-beta.70.html`) with D's `010-v29-hooks.json`, `020-updater-off.json`, D's 433 port entries and GPU relocations, plus mine:
`python WORK\tools\reapply.py OUT\D-webcraft-26.3.3-beta.70.html OUT\E-aN.html --recipes WORK\recipes\010-v29-hooks.json --recipes WORK\recipes\020-updater-off.json --recipes WORK\recipes\030-accessor-ifaces.json --recipes WORK\recipes\031-jso-null-functor.json --ports WORK\ports --gpu WORK\gpu-relocations.json --tag eN` (needs `NODE=C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe`).
- E-a1: accessor pass only. E-a2: + TextureTarget, bridge-field slot, 031. E-a3: + Window.getRefreshRate, CommandSourceStack. E-a4: + advancement packet getters, bridge classes by name and on later registration.

## Runs (headless Chrome, profile `ET\prof1`, world "New World" created by D-v30a with no mods, then opened with all 140 jars)
Driver: `WORK\tools\kiro-D-run.py` (my copy: adds `clickif:<Screen>:x,y`, `shots:N:gap`, `CONSOLE_LOG=<file>` full console log). Lock: `WORK\tools\locked.py` (my copy: ` pid=<N>` in the lock line, dead-pid removal, 6 GB floor, releases only its own lock).
- E-r1 (E-a1): `WORK\E-r1-console.log`, shots `OUT\E-r1-*.png`. Records 141: 94 active / 43 partial / 4 error. Biome cast gone; stalled on causes 2-3 (`OUT\E-r1-t615.png`).
- E-r2 (E-a2): `WORK\E-r2-console.log`. TextureTarget gone; causes 4-5, then WebModErrorsScreen.
- E-r3 (E-a3): `WORK\E-r3-console.log`. Causes 4-5 gone; cause 6 and the DustParticleOptions cast left.
- E-r4 (E-a4): `WORK\E-r4-console.log`, shots `OUT\E-r4-t*.png`. The connection is no longer killed. LevelLoadingScreen closes after the 30 s client timeout (340.5 s -> 369.2 s) and frame 941 has `screen=-`. Then WebModErrorsScreen opens (Ticking entity + EntityCulling, see Status). Polytone still logs the DustParticleOptions cast once (`Failed to apply some Polytone modifiers on world load`), but it no longer kills the connection.
- E-r5 (E-a5, adds a duck-interface pass): same result (`WORK\E-r5-console.log`, frame 951 `screen=-` at 377.8 s). The pass found 0 classes. EntityRenderer already lists EntityRendererInter, so the interface is there, but the **methods** that the class mixin `EntityRendererMixin` adds are missing.
- Once the guard trips, the screenshots show the last presented frame (panorama + "Loading terrain..."), so they don't show the real state. The frame log lines do.

## What is left (next step)
1. **Methods added by class mixins to engine/table classes are not installed.** EntityCulling's `EntityRendererMixin` (`implements EntityRendererInter`, adds `entityCullingGetCullingBox`, `entityCullingIgnoresCulling`, `shadowShouldShowName`) puts the interface on EntityRenderer but none of its methods. "Ticking entity" is most likely the same gap for an Entity duck method. The old audit `webcraft-D\missing-member-audit.json` lists `servercore$isInactive`, `overflowanimations$getHorizontalSpeed` and `noxesium$...` on Entity/LocalPlayer as missing. The JS stack has only wasm frames, so this is unconfirmed. The root is the engine `resolve()` in `js_translator.js` (the function containing `i=m.transform(e,i)||i` and `s=i?Qa(i):...`). For table classes it uses Mixin's edits only to hook methods that already exist, so methods that Mixin *adds* are lost. Next change to try: in `030-accessor-ifaces.json`, the duck pass fires only when an interface is missing; widen its `want` test to "the transform output has methods the class lacks". It already installs those methods from Mixin's own output with `q.compileMethod` and `q.addMethod`.
2. **DustParticleOptions** is a JS-bridge class that is neither defined nor registered through `registerNativeClass` when the pass runs (`dust: targeted=1 native=false defined=false`). It needs the same accessor at the point where js_bridge defines it (`m(Hm+"particles/DustParticleOptions",...)` in `js_bridge.js`), using the bridge field `_color`.
3. **More removed 26.2 members:** `webcraft-D\missing-member-audit.json` lists 374 methods and 40 fields that the 26.2 mods call and 26.3/Webcraft lacks. All 6 that broke world join here are on that list. Porting the list removes the next breaks before they surface one run at a time. The `__leg` table in my recipe shows the pattern: each member is rebuilt on its 26.3 replacement.
4. Other tasks' items, seen on the way: PolyCompose refuses StatusMessageScreen without AWT (task A); `FrontendGpuDevice.precompilePipeline` NoSuchMethodError (PolyCompose/PolyPlus warmup, caught); OneConfig `OptionsScreen.<init>(Screen,Options,Z)` (caught).

## Lock notes
- My `locked.py` writes `E <time> pid=<N>`, removes a lock whose pid is not running (once: W's `e-t2-worldgen pid=53444`, 18:47), waits for 6 GB free, and removes only its own line on release.
- Twice another task's tool took the lock while my run still held it (E-r2 at 20:05:51 by `W m-open-k`, E-r5 at 20:59:29 by `W w2a-6jars`), so two test browsers ran at the same time for a few minutes. W's lock tool may be treating my lock lines as dead.
- All my headless Chrome instances are closed (no chrome.exe with `E-tools` in its command line).

## Files
- Recipes: `WORK\recipes\030-accessor-ifaces.json` (source `ET\hook-accessor-ifaces.js`) and `WORK\recipes\031-jso-null-functor.json`. D's `010-v29-hooks.json` and `020-updater-off.json` are copied unchanged. There are no new port-entry files: the fixes are translator hooks, and `WORK\ports` holds D's 433 entries unchanged.
- Builds: `OUT\E-a1.html` to `OUT\E-a5.html`. Logs: `WORK\E-r1-console.log` to `WORK\E-r5-console.log`, plus `WORK\E-r*.out`.
- Not checked: the 031 fix on the empty-world-list and Create New World paths (my runs always had a world); the server side beyond its log lines; any build in JJ's own Chrome.
