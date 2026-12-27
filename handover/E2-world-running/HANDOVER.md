# Task E2 hand-over: the world keeps running with all 140 jars

Paths: `WORK` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `ET` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`.

## Update 14:00 PST: E-b9 ran (13:47-13:55)
- The pass added 34 interfaces and 94 methods on the client (`Class mixins on JS-bridge classes: 34 interface(s), 94 method(s): GuiGraphicsExtractor.polytone$renderInNode, Screen.polytone$getModifier, LocalPlayer.freelook$getPitch, ...`) and 14/23 on the server (`WORK\E-fb9-console.log` 28.0 s, 72.0 s). So **many class mixins were missing their interfaces and methods on defined classes**, not just Polytone's ItemMixin. The IPolytoneItem cast is gone.
- **(a) is still not met.** E-b9 goes from `LevelLoadingScreen ... level=true player=true conn=true` (249.2 s) straight to `frame 1103 screen=WebModErrorsScreen` (278.1 s), with no `screen=-` frame and no frame failure logged. The last mod error recorded (culprit eval in `WORK\E-fb9.out`) is WalksyLib's `RuntimeException: stbtt_InitFont failed (not a valid TTF/OTF?): walksylib:fonts/sfpro_display.otf` in `MsdfFont$Builder.buildFromFont` (227.2 s). That is at load time, so it may not be what opened the screen. Next step: find what opens WebModErrorsScreen at 278 s (log the mod-error record that triggers it), and port WalksyLib's OTF font load (stb_truetype in Webcraft does not take this .otf).
- Budget ended at 14:20; nothing else was run. Lock released (W took it at 13:55:27); no E-tools Chrome left running.

## Status (Dec 25, 13:20 PST)
- **(a) Not met yet.** With all 140 jars the world now opens and the client frames run in it with no frame failures. In E-b6 (`WORK\E-fb6-console.log`), `frame 1157 screen=- level=true player=true conn=true` appears at 366.4 s and no `frame attempt ... failed` follows. 0.3 s later Webcraft opens WebModErrorsScreen because of a mod error raised in the world: Polytone's `BlockItem cannot be cast to IPolytoneItem` in its item tooltip callback (details in item 1). No run has reached 60 s in the world, so there is no 60-second screenshot.
- The fix for that error is built into 030 (E-b9). E-b9 is queued for the lock behind 4 other tasks' steps (`WORK\E-fb9.out`) and was not run before my budget ran out (due 14:20).
- **(b) Met** on B2's 9-jar set without PolyPlus (item 4): empty world list -> Create New World -> the world runs (`OUT\E-s1-t241.png`).

## Builds and how to rebuild
All builds start from stock beta.70 (`OUT\D-webcraft-26.3.3-beta.70.html`) and add:
- D's recipes `010-v29-hooks.json` and `020-updater-off.json`, plus D's 433 port entries (`WORK\ports`). This is v30.
- My recipes `WORK\recipes\030-accessor-ifaces.json` (readable source `ET\hook-accessor-ifaces.js`, built with `ET\mkrecipe.py`) and `WORK\recipes\031-jso-null-functor.json`.
- From E-b2 on: the port entries of two closed hand-overs, copied unchanged into `ET\ports-extra`. These are `100-B2-all-entries.json` (B2's 80 entries) and `110-W-all-entries.json` (W's 19 entries). 531 entries remain after D's first-wins dedup.

Command (`ET\stepb3.ps1` with `E_TAG=<tag>`): `python WORK\tools\reapply.py OUT\D-webcraft-26.3.3-beta.70.html OUT\E-<tag>.html --recipes ...010 ...020 ...030 ...031 --ports WORK\ports --ports ET\ports-extra --gpu WORK\gpu-relocations.json --tag <tag>`.

## What each item turned out to be
### 1. Methods that class mixins add to engine/table classes; the real cause of "Ticking entity"
- **Webcraft already installs them.** I widened the E-a5 pass to cover every class mixin on early-defined classes. It compares Mixin's own transform output with the defined class: 509 client classes checked, **0** missing interfaces or methods (`WORK\E-s1-console.log` 13.9 s: `Mixin duck interfaces on early-defined classes: 0 interface(s), 0 method(s) in 509 class(es)`).
- **EntityCulling's error came from its mixin being left out.** The interface was added correctly; the mixin simply did not apply. The log line: `Mixin entityculling.mixins.json:...EntityRendererMixin does not fit net.minecraft.client.renderer.entity.EntityRenderer and is left out: InvalidMixinException: @Shadow method getBoundingBoxForCulling(Lnet/minecraft/world/entity/Entity;)Lnet/minecraft/world/phys/AABB;`. 26.3 has `getBoundingBoxForCulling(T, float)`. B2 had already ported this mixin ("EntityCulling: EntityRendererMixin uses 26.3 getBoundingBoxForCulling..."), but v30 does not carry B2's entries.
  - With B2's entries (E-b2), EntityRenderer has `ifaces=["dev/tr7zw/entityculling/access/EntityRendererInter", ...] modMethods=43` (`WORK\E-f2-console.log` 28.1 s).
  - In the E-b2 and E-b3 140-jar runs there are **no** `entityCullingGetCullingBox` and **no** `Ticking entity` failures any more.
- **"Ticking entity" had no Java frames to read.** The cause logged before it is `[26.3-web] frame trap: Error` from `decorateException`. That is the translator turning a mod-code exception into a wasm exception (translator source near `return new WebAssembly.Exception(s,[l])`), so no Java stack survives. The mod that threw it is recorded in `globalThis.__minecraftLastModCulprit`, and `kiro-D-run.py` now reads it with an `eval:` step at the end of each run. Since the error is gone together with the EntityCulling failure once B2's entries are in, it was most likely the same left-out mixins. I could not confirm this because no Java frames were available.
- **The next stop after that is in Webcraft's input code.** It is the one failure that sends the 140-jar world to WebModErrorsScreen in E-b2 and E-b3. The culprit eval (`WORK\E-f2.out`) gives `{"modId":"ixeris","frames":["net.minecraft.client.MouseHandler.grabMouse$mixinextras$wrapped$105",...],"detail":"java.lang.IndexOutOfBoundsException: Index -1 is outside of range [0;512) (at net.minecraft.client.MouseHandler.grabMouse$mixinextras$wrapped$105)"}`. Ixeris is only on the stack because it wraps grabMouse; the -1 key code is not its fault. The chain:
  - 26.3 `grabMouse` calls `KeyMapping.setAll()`, which calls `InputConstants.isKeyDown(key.getValue())`, which reads `SDL_GetKeyboardState().get(-1)` from the 512-entry state buffer.
  - The -1 comes from wWaypoints, a 26.2 mod: `new KeyMapping("key.wwaypoints.toggle_sneak", Type.KEYSYM, -1, ...)`. In 26.2, -1 is GLFW_KEY_UNKNOWN.
  - 26.3 has no KEYSYM. Webcraft aliases KEYSYM to KEYBOARD, which holds SDL scancodes, and 26.3's UNKNOWN is scancode 0. So -1 gets past `shouldSetOnIngameFocus`. wWaypoints' other default keys (GLFW 77/75/45) also land on the wrong scancodes.
  - Fix in 030: the `KeyMapping` constructors `(String,int,Category)`, `(String,Type,int,Category)` and `(String,Type,int,Category,int)`, plus Fabric's `KeyMappingHelper.registerKeyMapping`, convert the key code of a mapping built by a 26.2 mod with D's GLFW-to-scancode table (`webcraftLegacyScancode`, the same table D's shim uses for the String-category constructor). A 26.2 mod is one whose `minecraft` dependency names 26.0-26.2 and not 26.3. The mod is the one whose code is running (`currentModId`), or else the one named in the key (`key.<modid>.x` / `<modid>.key.x`). -1 becomes 0 (UNKNOWN); a mapping is converted once (marked). Each conversion is logged as `26.2 key code <v> -> ... for <name>`.
  - E-b6 (`WORK\E-fb6-console.log` 52-59 s) converts every 26.2 mapping, including all of wWaypoints' (`26.2 key code -1 -> scancode 0 for key.wwaypoints.toggle_sneak (ctor)`), Voice Chat, Zoomify, ukus-armor-hud, PolyCompose. In E-b6 the grabMouse IndexOutOfBounds is gone and no client frame fails in the world.
- **The next stop (E-b6) is Polytone's item duck interface.** WebModErrorsScreen opens 0.3 s after `screen=-`; culprit eval (`WORK\E-fb6.out`): `{"modId":"polytone","frames":["net.mehvahdjukaar.polytone.platform.PolytoneFabric.lambda$onInitializeClient$6","...FabricEvent$Invoker$229.getTooltip","net.minecraft.world.item.ItemStack.handler$bgm000$fabric-item-api-v1$getTooltip"],"detail":"java.lang.ClassCastException: net/minecraft/world/item/BlockItem cannot be cast to net/mehvahdjukaar/polytone/content/item/IPolytoneItem"}`.
  - E-b7's diagnostic (`WORK\E-fb7-console.log` 45.6 s, client): `Item: eng=9675 native=false table=true ... ifaces=[ItemLike, FeatureElement, InjectedItemExtension, FabricItem, ItemExtensions, ItemVariantCache] mixins=[..., "net/mehvahdjukaar/polytone/mixins/ItemMixin"]`. Polytone's `ItemMixin implements IPolytoneItem` (an `@Unique ItemModifier polytone$modifier` field plus its getter/setter) targets Item, but `Item` is an engine table class with **no class bytes**, so Mixin never transforms it and the interface, field and methods are never added. **This is the one case where my statement above ("Webcraft already installs them") does not hold**: it holds for classes with bytes, not for byte-less table classes or JS-bridge classes.
  - Fix in 030 (E-b8): for byte-less table classes and JS-bridge classes, each class mixin that adds interfaces gets them installed, together with its own non-injector, non-shadow, non-static methods (compiled from the mixin's bytecode) and its non-static fields. That is the same merge Mixin does for these members. Logged as `Class mixins on JS-bridge classes: <n> interface(s), <m> method(s): Item.polytone$getModifier, ...`.

### 2. DustParticleOptions accessor
- At arm time the class is neither defined nor in js_bridge's `nativeDefs` (`dust: targeted=1 native=false defined=false bridgeCtx=true inDefs=false`). js_bridge's `Wt.regClass` registers it later and then calls `registerNativeClass(name, spec)`.
- 030 now wraps `registerNativeClass`. Before the bridge class is registered, it adds the accessor interface to its spec, plus each `@Accessor` body as a bridge method on the bridge field (`this._color` for DustParticleOptionAccessor `setColor`). Logged as `Mixin accessor <mixin> added to JS-bridge class <name>`.
- Before this, Polytone logs `Failed to apply some Polytone modifiers on world load [ClassCastException: DustParticleOptions cannot be cast to ...DustParticleOptionAccessor]` (E-f2, E-fb3). That error does not stop the world.

### 3. 26.2 members hit by the 140-jar world run
- The KeyMapping key codes above. Nothing else from the audit list surfaced on world join in E-b2/E-b3. I added no audit rows; the X-audit task owns the rest.

### 4. Recipe 031 on the paths it was never tested on (empty world list, Create New World without PolyPlus)
- B2's 9-jar set (servercore, lithium, vmp, collective, architectury, respackopts, libjf, entityculling, fabric-api), fresh profile `ET\prof2`, build E-b1 (030 + 031), log `WORK\E-s1-console.log`, driver output `WORK\E-s1.out`:
  - Empty world list (`SelectWorldScreen`) -> Create New World -> `CreateWorldScreen` (`OUT\E-s1-create.png`) -> Create -> `LevelLoadingScreen` -> `screen=-`. The world is running: `OUT\E-s1-t241.png` shows the HUD, hotbar and water about 160 s after entering.
  - The run has 0 `Symbol(functions)` TypeErrors. B2 had them on SelectWorldScreen and on the Create click with the same 9 jars (`B2-remaining-mods\logs\B-c3-world3.log` 105-110, 243-248).
  - Terrain blocks were missing in that run because EntityCulling's left-out mixin failed frames. B2's entries were not in that build.

## Runs
All 140-jar runs use profile `ET\prof1` (world "New World", made by D-v30a with no mods, then opened with 140 jars), driver `WORK\tools\kiro-D-run.py`, logs `WORK\E-f<tag>-console.log` + `WORK\E-f<tag>.out`, shots `OUT\E-f<tag>-t*.png`.
| build | what changed | result in the world |
|---|---|---|
| E-b1 (9 jars, `ET\prof2`) | duck pass widened, 031 | Create New World works, world runs (`OUT\E-s1-t241.png`); EntityCulling Error per frame (mixin left out, B2 entries missing) |
| E-b2 | + B2 80 / W 19 entries | EntityCulling + Ticking entity gone; IndexOutOfBounds -1 in grabMouse (26.2 key codes) |
| E-b3/E-b4 | + key-code port via Fabric helper | same -1 (wWaypoints mappings not converted) |
| E-b5 | + ctor ports | same -1 (3-arg constructor not covered) |
| E-b6 | + 3-arg ctor, running-mod lookup | all mappings converted, no frame failure; WebModErrorsScreen from Polytone IPolytoneItem cast |
| E-b7 | + Item diagnostics (stopped early) | Item lacks IPolytoneItem though ItemMixin targets it |
| E-b8 | + class-mixin pass for byte-less table/bridge classes | pass did nothing (Item has class bytes); stopped once that was seen |
| E-b9 | pass applies to any defined target still missing a class mixin's interfaces | **not run** (lock queue) |
- The screenshot after WebModErrorsScreen opens shows the last presented frame (panorama + "Loading terrain..."), so the frame log lines are the evidence, not the screenshots.

## Not done / not checked
1. **(a) 60 s in the world with 140 jars:** not shown. Reason: the last stop (Polytone IPolytoneItem) has a fix in E-b9, but E-b9 did not get a lock turn before 14:20. Next step: run `ET\stepb3.ps1` with `E_TAG=b9` (the build is made at lock time) and check for `Class mixins on JS-bridge classes: N interface(s) ... Item.polytone$getModifier` and `screen=-` lines continuing for 60 s.
2. **Why Mixin skipped Polytone's ItemMixin on Item** is not found. Item has class bytes and other mixins (architectury, Fabric) apply to it, but IPolytoneItem is missing and no failure is logged. The E-b9 pass merges the mixin's interfaces, own methods and fields itself (marked `shortcut:` in the source). The real reason should still be found.
3. **DustParticleOptions accessor (item 2): not working.** Neither the `registerNativeClass` wrapper nor the `nativeDefs` slot watcher fired for it (no `added to JS-bridge class` / `put into JS-bridge spec` line, `slots watched: 16`). js_bridge probably registers it through its own `Gt` object, not the translator object my hook wraps. Polytone logs the cast once at world load (`Failed to apply some Polytone modifiers`); it does not stop the world.
4. The server-side slot pass logs `bridge slot pass failed: ... Cannot load class com.thecsdev.commonmc.api.client.gui.TElement in environment type SERVER` (reading a client-only mixin class on the server). Harmless, but the pass should skip client mixins on the server.
5. Lock overlaps: twice today another task's lock tool replaced my live lock line while my run held it (`C 13:01:20` and `C 13:16:02 pid=49404`, while my pids 79420 and 10324 ran). My `locked.py` now also checks commit free (8 GB before taking, stops below 2 GB while held) and releases only its own line.
6. The Polydium task's null-receiver bug in translated `Minecraft.<init>` did not show up in my runs; I did not touch that translator spot.
