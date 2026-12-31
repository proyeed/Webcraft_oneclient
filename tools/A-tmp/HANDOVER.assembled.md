# Task A hand-over: OneClient UI (PolyPlus lobby) in Webcraft

Worker: kirocrew-worker, item it_dca1cc5a, 2026-12-24 14:05-21:05 PST. Base: Webcraft v29 (beta.54), translator `UPSTREAM\js_translator.v29.js`.
Work folder: `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A`. Builds: `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\A-t*.html`.
Everything here is source ports (class byte pairs) plus one stand-in jar. No hook edit in Webcraft's JS was made.

## Result in one paragraph

With the 25 source ports below and `webcraft-awt-standins.jar`, PolyPlus's OneClient lobby screen (`PolyPlusLobbyScreen`) opens as the main menu on every boot and after a page reload, and PolyCompose draws it with OneClient's own TrueType fonts (Inter / Poppins / Outfit through a pure-Java `STBTruetype`). The lobby's 3D backdrop scene now loads and enters (registries, chunks, player, camera and sky colours ported to 26.3), and the lobby hooks run every frame, but the world itself still renders black. No "the UI has been disabled" line appears; no AWT `NoClassDefFoundError` appears. What is left is listed in "Still open".

## Test subset (important)

`a-pp6.json` = fabric-api, fabric-language-kotlin, OneConfig, PolyCompose, PolyPlus **and Resourcify**, plus the stand-in jar.
Without Resourcify, Webcraft sets the user's `fabric-api-0.161.0+26.2.jar` aside ("Made for Minecraft ~26.2-; this is 26.3") and only adds its own bundled Fabric API when some mod depends on a Fabric module directly (`lacksFabric`, log line "adding Fabric API: resourcify depends on fabric-resource-loader-v0"). OneConfig and PolyPlus then never load ("Needs Fabric API, which this version does not use"). In the full pack Resourcify triggers this, so the 5-jar set in the brief cannot work on v29 by itself. This is a Webcraft loader behaviour (integrator/D), not a PolyPlus bug.

## Source ports (25 entries)

Files: `ports\<stem>-original.class`, `ports\<stem>-port.class`, `ports\<stem>.json` (one `{original, ported, length, name}` entry each), all entries together in `ports\A-source-ports.json`. Tools (ASM, run with `java -cp .;engine-mixins-asm.jar <Tool> in.class out.class [args]`) are in `tools\Port*.java`; `tools\jobs-final.json` is the exact job list and `tools\a-build.py` rebuilds every pair from the jars (`python a-build.py <tag> jobs-final.json --nopack`).

Entry 5 (BlazeBackdrop) is built on top of v29's entry "26.3 RenderPearl calls: BlazeBackdrop" (same original bytes; Webcraft uses the first matching entry). The integrator must **replace** that v29 entry with A's, not add a second one.

PORTS_TABLE

Notes per port group:
- 1 ComposeSupport: `probe()` only honours the `polycompose.ui.disable` / `oneconfig.ui.disable` flags. `recordSceneFailure()` is unchanged, so a real AWT LinkageError still switches the UI off and is logged.
- 2 GpuBackend: `getKind()` = OTHER, `isVulkan()` = true. Webcraft's RenderPearl device has no GL ids, so the render/blaze path (command encoders) is used; OffscreenTarget's FBO-id check and GL-only paths are skipped.
- 3 MixinInitialScreens: same behaviour as the 26.2 `@ModifyExpressionValue`, other hook. Transforming `Gui.addInitialScreens` makes Webcraft run Mojang's body as mod code, whose `Minecraft.multiplayerBan()` call is refused ("SecurityException ... is not for mods"); that aborted `buildInitialScreens`, so no title screen and no lobby ever opened. The mask now sits on `Gui.buildInitialScreens` HEAD (clear `onboardAccessibility` while PolyPlus's card replaces it) and RETURN (restore).
- 4/5/16 precompile: 26.3 RenderPearl has no synchronous `precompilePipeline`; pipelines compile on first use, so "usable" is true. Warm-up (16 + 17) now runs again; one warm-up step still fails harmlessly (PostChainAccessor, see Still open).
- 17 HostEvents: **Webcraft JVM bug, found here.** `Iterator.remove()` on a `ConcurrentLinkedQueue` does not remove the element in the browser JVM. PolyCompose's `afterFrames` tasks therefore ran again on every later frame (GpuWarmup stepped its index to 31,000+ and logged an exception per frame). The port removes with `ConcurrentLinkedQueue.remove(Object)`. Other mods that remove through CLQ iterators are likely affected too; the real fix belongs in Webcraft's runtime (D/integrator).
- 8-11 stacking: still a skip (see Still open). The cast now yields null when `GuiRenderState` lacks the mixin interface; nothing else is skipped.
- 12-15 lobby scene (26.2 to 26.3 API): `RegistryDataLoader.WORLDGEN_REGISTRIES` became `WORLD_REGISTRIES`, `RegistryLayer.WORLDGEN` became `WORLD`, `ClientChunkCache.replaceWithPacketData(x, z, buf, heightmaps, consumer)` became `(x, z, packetData)`, `MultiPlayerGameMode.createPlayer` gained an `ItemActivation` argument, `GameRenderer.extractCamera(DeltaTracker, float, float)` became `(DeltaTracker, float)`, and the SKY/FOG/SKY_LIGHT colour attributes are `org.joml.Vector3f` instead of ARGB ints.
- 18/19 TextureTarget: 26.3 `TextureTarget(name, w, h, colourFormat, depthFormat)`; `useDepth` maps to `D32_FLOAT` or null, as 26.3's own targets do.
- 20 MixinGameRenderer (player previews): 26.3 `GameRenderer.render()` has no arguments; a 26.3-shaped `@Inject` handler calls the original body.
- 21-25: `OptionsScreen(Screen, Options)` (26.2 had a third boolean) and `ConfirmLinkScreen` / `PrivacyConfirmLinkScreen` / `confirmLinkNow` taking `java.net.URI` instead of `String`.

Static check tool: `tools\MissingRefs.java` lists every 26.2 member a mod calls that the 26.3 engine classes do not have (`java -cp .;engine-mixins-asm.jar MissingRefs <engine-classes-dir> org/polyfrost <jars>`; extract the engine classes with `tools\a-list-engine.cjs "^(net/minecraft|com/mojang)/" engine-all`). Ports 12-15 and 18-25 came from it.

## Stand-in jar: `webcraft-awt-standins.jar` (deliver as a mod jar; integrator decides how it gets into the HTML)

Sources: `standins\src-base`, `standins\src-desktop`, `standins\src-lwjgl`, `standins\src-glfw`; classes in `standins\classes\*`; build: `python standins\build.py` (javac with `--patch-module`; `src-lwjgl` compiles against the compile-only stubs in `standins\stub`, which are not packaged; `src-glfw` compiles against the extracted 26.3 engine classes; `FixDescriptor.java` gives `STBTTVertex$Buffer.get(int)` LWJGL's descriptor returning `org.lwjgl.system.Struct`). Webcraft loads these classes because it has no native class of the same name (mod-jar classes are visible; native classes always win).

| Class | Why | Browser feature it uses |
|---|---|---|
| `java.text.BreakIterator` (+ `CharacterIterator`) | Missing in Webcraft; its soft stub returned 0 from `next()`, looping `PolyParagraph.layout()` until the JVM loop budget killed the frame | rule-based char/word/line breaks (surrogates, combining marks, ZWJ, CJK) |
| `java.text.Bidi` | Missing; PolyParagraph uses it | strong-direction runs + standard reordering |
| `java.util.EventObject` | Missing; base of AWTEvent | - |
| `java.awt.AWTEvent`, `java.awt.event.ComponentEvent`, `InputEvent`, `KeyEvent` | Compose key events (ComposeScreen, HudKeys) | - |
| `java.awt.Component`, `Container`, `ComponentOrientation` | PolyCompose `DummyComponent` (event source only) | - |
| `java.awt.Cursor` | Compose `PointerIcon` | (shape ids; drawing goes through GLFW below) |
| `java.awt.Toolkit` | replaces the probe shim; `getLockingKeyState` = false | - |
| `org.lwjgl.stb.STBTruetype`, `STBTTFontinfo`, `STBTTVertex(+Buffer)`, `STBTTBitmap` | Webcraft has no native stb_truetype (and no FreeType; its own `drawString` is a no-op). Pure-Java port of the stb_truetype 1.26 functions StbFonts uses: glyf outlines incl. composites, cmap 0/4/6/12/13, hmtx, kern + GPOS pair kerning (same subset as stb, so text matches desktop OneClient), font-rs exact-area rasteriser, SDF | vertex structs live in Webcraft's `MemoryUtil.memAlloc` arena, so StbFonts' `memPutShort(address + X)` writes work |
| `org.lwjgl.glfw.GLFW` | 26.3 in Webcraft runs on SDL, so GLFW is absent and was soft-stubbed (mouse buttons always up, no clipboard, no cursors) | `glfwGetMouseButton` -> MouseHandler (browser pointer events); clipboard -> KeyboardHandler.get/setClipboard (Webcraft's browser clipboard bridge); cursors -> `Window.selectCursor(CursorTypes.*)` (canvas CSS cursor); content scale -> framebuffer/window size (devicePixelRatio); `glfwFocusWindow` no-op |

java.awt classes PolyCompose touches that are **Webcraft-native** (from the translator's class table): Color, Font, Graphics/Graphics2D, Image, Point, Rectangle, Dimension, Shape, Paint, Composite/AlphaComposite, RenderingHints, Transparency, GraphicsEnvironment/GraphicsDevice, color.ColorSpace/ICC_Profile, datatransfer.DataFlavor, geom.Point2D/Rectangle2D/Dimension2D/RectangularShape, image.BufferedImage/Raster/WritableRaster/ColorModel/DataBuffer(Int)/SampleModel/RenderedImage/ImageObserver. None of them was hit with a missing method in these runs (no NoSuchMethodError on java/awt). Webcraft's native `Graphics2D.drawString` is a no-op (relevant only if a mod draws text through AWT).
New (stand-in) AWT classes: AWTEvent, Component, Container, ComponentOrientation, Cursor, Toolkit, event.ComponentEvent, event.InputEvent, event.KeyEvent. The full static list of AWT references (797 members, mostly Compose's desktop window code that never runs here) is in `awt-refs.txt` in the work folder.
Not provided (soft stubs, unused in these runs): `com.ibm.icu.*` (PolyCompose's Icu wraps them in runCatching; Arabic shaping and bidi mirroring stay off: the browser has no ICU API to Java), `javax.xml` (SVG resources), `java.awt.event.MouseEvent/FocusEvent`, `java.awt.datatransfer.Clipboard` (PolyCompose uses GLFW for its clipboard).

## Tests (commands, subsets, screenshots)

Scripts in `tools\`: `a-test.py <html> <subset.json|--all> <tag>` (env `EXTRA_JARS`, `RELOADS`, `STEPS0`/`STEPS` step files, `DISMISS`, `DUMP_MIXINS`), `a-cycle.py <tag> <jobs|-> <subset> [K=V]` (build + test, for background runs), `a-build.py`. All heavy steps take `webcraft-goal\locks\browser.lock` with `pid=`, wait for 6 GB free and leave a 2-minute gap; leftover headless Chrome is killed at the end of each test. Logs: `webcraft-A\logs\<tag>.log` (full console), screenshots: `webcraft-A\shots\<tag>-*.png`.

TESTS_TABLE

## Create-world screen

CREATE_WORLD

## Still open (exactly what is left)

1. **3D lobby backdrop renders black.** The scene loads (`LobbyScene.enter`, "Lobby reveal: Wave"), terrain is active, and `onExtractEnd` / `extractScene` / `onRenderHead` / `onLevelRendered` run every frame (traces in `logs\t23.log`), but nothing of the world reaches the screen. The lobby renders its own client-side level through `mc.levelExtractor.extract(...)` and the vanilla `GameRenderer.render`/`renderLevel` path while `mc.level` stays null (`[26.3-web] frame ... level=false`). Webcraft's frame loop is its own port of `Minecraft.renderFrame` (log: "Mixins into net/minecraft/client/Minecraft fit Mojang's bodies, not the port's, for renderFrame(Z)V") and its chunk meshes come from mesh workers fed by its world pipeline; the next step is to find where Webcraft's renderer skips level rendering when `mc.level == null` and whether sections built through `ClientChunkCache.replaceWithPacketData` on a non-`mc.level` ClientLevel reach its mesh workers. That needs Webcraft-side work (hook/runtime), so it was not done as a source port.
2. **StackingGuiRenderState mixin is not applied.** `Mixin_GuiRenderStateStacking` (from `PolyComposeMixinPlugin.getMixins()`) never reaches `GuiRenderState`: no error is logged, its `@Inject` on `findAppropriateNode` never fires, and the class is absent from Webcraft's hooked-method list (`engine.runtime._engine.mixins.whole`). The same happens to `PostChainAccessor` (one warm-up step fails with a ClassCastException) and `RenderPipelinesAccessor` ("Illegal classload request ... missing from mixins.polycompose.json"). Other plugin-listed mixins (GpuDeviceAccessor, KeptMeshes) are processed. So Webcraft's mixin service does not apply some `getMixins()` entries or cannot add interfaces to these engine classes. Ports 8-11 keep the casts safe meanwhile (stacking only merges draw nodes; the UI draws correctly without it). Needs a look at Webcraft's mixin service (D/integrator).
3. **Lobby UI input**: see the interaction results above; the GLFW stand-in was added for mouse-button state.
4. Not ported (no browser equivalent or out of scope for the lobby): Realms screens and `RealmsClient` (no Realms in Webcraft), Mojang session/auth (`Services.sessionService`, `User.getAccessToken`), `com.mojang.text2speech.Narrator` in StartupAccessibility (Webcraft exposes `Narrator.EMPTY`; the browser's speechSynthesis could back it, not done), `Util.OS.openPath` (no file manager in a browser), LAN discovery (multicast unavailable), `MixinPauseScreen` / `MixinJoinMultiplayerScreen` / `MixinAbstractSignEditScreen` / `MixinIntegratedServer` left out by the mixin loader (26.3 target changes; not part of the lobby), `LobbyHerobrineLayer.submitModel` (26.3 signature), `EmoteConditions`/`PauseAvatar` field changes, `McItemAtlas` -> `VanillaRegistries.createLookup` (data-gen class absent in the client engine). All of these are listed by `MissingRefs`.
5. Full pack: see the tests table.
6. Layout: with the real fonts, the conductor's three defects from t13 change: "to use online features." now sits on its line and "Agree" fits (`shots\t14-boot0.png`, `t23-boot0.png`); "Decline" is still cut to "Decli.." and the card still sits left of centre at 1000x680. The card position is the lobby's own layout (the right half is reserved for the 3D scene); the cut label needs a comparison with desktop OneClient at the same GUI scale.

## Shortcuts and risks

- `shortcut:` STBTruetype has no CFF (.otf) outlines; OneConfig's Minecraft/unifont .otf fonts would draw empty. Upgrade by porting stb's CFF charstring interpreter if a UI uses them.
- `shortcut:` BreakIterator uses rules, not UAX #14/#29 tables (no dictionary breaks for Thai etc.).
- `shortcut:` Bidi does strong-direction runs only (no weak/neutral resolution).
- The tested builds A-t2x include extra `[kiro-trace]` logging ports (MixinGui, MainMenuReplacement, LobbyScene hooks) and the two fallback ports from earlier rounds (`PolyPlusLobbyScreen` keep-lobby, `LobbyScene.getOverlayAlpha`); the hand-over entries leave all of those out. With the scene loading, both fallbacks are inactive (they only act when the scene has failed), so the hand-over set behaves the same.
