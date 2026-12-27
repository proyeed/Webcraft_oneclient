# Task B5 hand-over: B4's three NOT DONE rows

Task B5, item it_cc680a2e, 2026-12-25 17:26-20:26 PST. Base: B4's v30 build `OUT\B4-v4.html`.
Paths: `H5` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows`, `H4` = `...\handover\B4-b3-leftovers`,
`H3` = `...\handover\B3-last-mods`, `C2` = `...\handover\C2-polydium-rest`, `D` = `...\handover\D-beta70`,
`OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`. B4's files are unchanged.

## What the integrator applies, in this order

1. **Recipes** (`D\tools\reapply.py` format), after everything B4-v4 used: `D\recipes\010-v29-hooks.json`, `020-updater-off.json`, `H3\recipes\030-b3-hooks.json`, `H4\recipes\045-b4-asynclogger.json`, `046-b4-cwb-query.json`, `047-b4-zip-engine.json`, `C2\recipes\040-ctor-wrapop.json`, `041-gameconfig-gamedata.json`, then **`H5\recipes\048-b5-cwb-screens.json`** (4 recipes; they anchor on text B3's `b3-cwb-sdl-fullscreen` adds, so 048 goes after 030).
2. **Entries:** **`H5\entries\b5-entries.json`** (11 entries) BEFORE `H4\all-entries.json` (157) and `D\ports` (reapply.py keeps the first entry it reads for an original class).
   - `cwb-WindowMixin` replaces B4's (and B3's) entry of the same name: same original bytes, B5 adds cwb's fullscreen type and placement.
   - New: `polytone-GlProgramMixin`, `cwb-WindowPlacementStrategies`, `cwb-WindowHints`, and the 7 scancode entries (table below).
   - Per entry: `H5\entries\<id>.json`, `H5\ports\<id>-original.class`, `-port.class`; sources `H5\ports\src\...`.
3. Build used for the evidence: `H5\tools\build-v30.ps1 a3` (exactly the list above, `--ports H5\entries-build` then `H4\entries-b4` then `D\ports`, `--gpu D\gpu-relocations.json`), reapply log `H5\logs\B5-a3-reapply.log`.

Tools: `H5\tools\build-src.ps1` (javac, 2 GB RAM floor), `make-entries.py`, `make_cwb_recipe.py`, `anchorcheck.py` (anchors x1 and syntax on v30's scripts), `make-polyprobe.py` (test-only jar), `monprobe.js` (runtime probe), `lock.py` (three slots, 7 GB, 30 s RAM checks), `run-html.ps1`, `run-full-html.ps1`.

## Rows

| mod | mixin / class | status | port id or evidence |
|---|---|---|---|
| polytone | GlProgramMixin (PolyGlobals built-in uniform block) | ported | `polytone-GlProgramMixin` |
| cwb | WindowPlacementStrategies (`Monitor.monitor()`, `MonitorManager.monitors`) | ported, wired to the browser's screens | `cwb-WindowPlacementStrategies`, `cwb-WindowHints`, `cwb-WindowMixin` (replaces B4's), recipe 048 |
| debugify | MouseHandlerMixin (MC-59810) | never runs in Webcraft (evidence below) | no entry |

### KeyEvent.scancode() (added row, 5:53 PM)

- The failure: `java.lang.Error: net/minecraft/client/input/KeyEvent.scancode()I` on every key press (C2's r2 run, `webcraft-C\logs\C2-r2-all.log`). 26.2's record was `KeyEvent(key = GLFW key, scancode = platform scancode, modifiers)`; 26.3's is `KeyEvent(key, keycode, modifiers)`, built in `SDLEventHandler.handleKeyEvent` as `new KeyEvent(SDL_KeyboardEvent.scancode(), .key(), .mod())`. So 26.3's `key()` is the SDL scancode (the physical key; `InputConstants.getKey(KeyEvent)` is `KEYBOARD.getOrCreate(key())`) and `keycode()` is the SDL keycode. Webcraft's SDL layer fills the scancode from the browser `KeyboardEvent.code` (D's `webcraftLegacyInputMap` is the same GLFW-key-to-SDL-scancode table).
- Scan of all 140 jars, nested jars included (`H5\tools\scanjars.py net/minecraft/client/input/KeyEvent scancode`): 7 classes in 5 mods call it. Each is retargeted with B4's PortMixin (`insn` edit, run read-only from `H4\ports`; specs `H5\ports\<id>-spec.txt`, tool `H5\tools\make-scancode.py`):

| mod | class | 26.3 value | why | entry |
|---|---|---|---|---|
| WalksyLib | `mixin/events/KeyboardHandlerMixin` | `key()` | its key-input event and `WLKeys.keyOf(code, scancode)` use it as the physical key | `walksylib-KeyboardHandlerMixin` |
| EclipseUI | `gui/widget/AbstractWidget` | `key()` | passed as the widget's scanCode (physical key) | `eclipseui-AbstractWidget` |
| Skyboxify | `screen/DebugScreen` | `key()` | passed to its gidgets as scancode | `skyboxify-DebugScreen` |
| TCDCommons | `api/client/gui/screen/TScreenWrapper` | `key()` | stored in `TInputContext.scanCode` | `tcdcommons-TScreenWrapper` |
| Fzzy Config | `screen/widget/SuggestionBackedTextFieldWidget` | `keycode()` | the triple goes back into `new KeyEvent(key, scanCode, mods)` (`ValidatedIdentifier`, `ValidatedTagKey`), whose second component is 26.3's keycode | `fzzy-SuggestionBackedTextFieldWidget` |
| Fzzy Config | `screen/widget/custom/CustomWidget$KeyEvent` | `keycode()` | `new KeyEvent(key(), scancode(), modifiers())` must rebuild the same event | `fzzy-CustomWidget-KeyEvent` |
| Fzzy Config | `validation/minecraft/ValidatedIdentifier$PopupIdentifierTextFieldWidget` | `keycode()` | same as SuggestionBackedTextFieldWidget | `fzzy-ValidatedIdentifier-PopupIdentifierTextFieldWidget` |

- None of these classes had an entry in B4's all-entries.json or D's ports (`H5\tools\overlap.py`). They are in `H5\entries\b5-entries.json`; `H5\scancode-ready.txt` names the file for the other tasks.
- Check: on `OUT\B5-a3.html` with all 140 jars, key presses and F3+T gave 0 `KeyEvent.scancode()` errors; the WalksyLib, EclipseUI and TCDCommons ports logged "Applied source compatibility port" at start-up, and the Skyboxify and Fzzy classes are loaded when their screens open (not opened in the run). Before (C2's r2 on the same mods without these entries): `java.lang.Error: net/minecraft/client/input/KeyEvent.scancode()I` on every key press.

### Polytone GlProgramMixin

- 26.2: `GlProgram` kept a set of built-in uniform-block names any shader could declare without its pipeline listing them. Polytone wrapped it in `PolytoneBuiltInUniformsSet`, added `PolyGlobals` and its expression-uniform names, and `PostChainsManager.setupExtraUniforms` binds `PolyGlobals` on every pass whose pipeline has it (B3's `RenderPassMixin` on `FrontendRenderPass`).
- 26.3 (what Webcraft runs): Webcraft's `GlProgram` has no such set. `PipelineBuilder.generateBackendCreateInfo` reflects each compiled shader's descriptors and throws `ShaderCompileException` for any descriptor missing from `BindGroupLayout.flattenUniforms(pipeline.getBindGroupLayouts())`. That list also becomes `CreateInfo.uniforms()` (`GlPipelineRecompiler.compileProgram` -> `GlProgram.setupBindGroupLayouts`) and, in `lambda$compilePipeline$1`, the `FrontendRenderPipeline`'s uniforms; the reflected names fill `uniformIndices`, which `RenderPass.setUniform(name, ...)` and B3's `RenderPassMixin` read.
- Port: the same job on `PipelineBuilder`. Both `flattenUniforms` results get a `UniformDescription(name, UNIFORM_BUFFER)` for each block a shader declares whose name is in Polytone's own set (`PolytoneBuiltInUniformsSet` with `PolyGlobals` plus the dynamic names). Pipelines without such a block are unchanged.
- Proof with a shader that reads PolyGlobals: test-only jar `H5\logs\b5-polyprobe.jar` (`tools\make-polyprobe.py`, never shipped) overrides vanilla's `core/panorama.fsh` with one that declares `layout(std140) uniform PolyGlobals {mat4 PolyProjMat; mat4 PolyViewMat; float PolySunAngle; float PolyDayTime;}` and draws green at a quarter when `PolyViewMat[3][3] == 0.0` (Polytone's buffer is zero until `captureLevelRendererParams` runs in a level) and red at a quarter otherwise.
  - With the port, `OUT\B5-a1.html`, subset `H5\subsets\s1.json`: the title panorama is drawn magenta-cast, so the shader compiled with the block bound and read 0.0 from Polytone's buffer (`H5\logs\shots\B5-a1-s1-title.png`, log `H5\logs\B5-a1-s1.log`).
  - Control without the port, `OUT\B4-v4.html`, same subset: `minecraft:pipeline/panorama` fails: `ShaderCompileException: Unable to find shader defined uniform (PolyGlobals)` ("Couldn't compile pipeline", `H5\logs\B5-ctl-v4-s1.log`, shot `H5\logs\shots\B5-ctl-v4-s1-title.png`). The ported run has 0 such lines.
  - Not checked: a non-zero value (needs a level; the world-loading task owns world creation), so `update()`'s matrices, sun angle and day time are untested on screen.

### Cubes Without Borders WindowPlacementStrategies

- 26.2: cwb's `WindowMixin.enableFullscreen` took `monitorManager.findBestMonitor(window)`, picked the fullscreen type for the preferred mode and ran its hints and placement strategy (GLFW `glfwSetWindowMonitor` / `glfwGetMonitorWorkarea` / `glfwMaximizeWindow`; `Monitor.monitor()` was the GLFW handle, `MonitorManager.monitors` a `Long2ObjectMap`). B3/B4 routed fullscreen to the browser but never ran the placement.
- 26.3/browser port:
  - `cwb-WindowPlacementStrategies`: the five strategies keep the mod's rectangle math on the 26.3 `Monitor` record (`x()`, `y()`, `w()`, `h()`, `currentMode()`), OVERSCAN's neighbour test over every screen, the safe area from the screen's avail rectangle; each strategy hands its screen to the browser (`webcraft.fullscreen.screen`) and calls the 26.3 SDL window functions (`SDL_SetWindowFullscreen`, `SDL_SetWindowPosition`/`Size`, `SDL_MaximizeWindow`).
  - Screens: `monitorFor(window)` is the screen the page is on, from recipe `b5-cwb-screens-props`: `System.getProperty("webcraft.screens" | "webcraft.screen.current" | "webcraft.screen.api")` answers live from the Window Management API (`getScreenDetails()`: every screen, `currentScreen`, physical pixels, labels, avail rectangles) when granted, else from `window.screen` (one screen). Refresh rate: median `requestAnimationFrame` interval (browsers expose no refresh rate). Without the recipe it falls back to the game's own `findBestMonitor()`.
  - `cwb-WindowHints`: GLFW attributes become SDL calls (bordered, resizable, the `SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS` hint, raise + restore).
  - `cwb-WindowMixin`: B4's port plus 26.2's `enableFullscreen` flow: on entering fullscreen with a non-exclusive preferred type, save the windowed rectangle, disable the previous type, run `type.enable(window, monitorFor(window), preferred video mode)`; leaving fullscreen runs `disable`.
  - Recipe 048: `b5-cwb-sdl-window` adds `SDL_SetWindowResizable`, `SDL_RaiseWindow` (focuses the page), `SDL_MaximizeWindow` and an `SDLHints` class (a real hint store); `b5-cwb-fullscreen-screen` and `b5-cwb-f11-screen` pass `{screen}` to `requestFullscreen` in Webcraft's SDL path and in its own F11 key handler (which requests fullscreen inside the key event, as the browser requires).
- When the Window Management API is missing (Firefox, Safari) or denied: `webcraft.screen.api` is `unsupported` / `denied`, the mod sees one screen (`window.screen`, the one the page is on), and fullscreen goes to that screen, which is what cwb's placement picks anyway. When the permission is `prompt`, the browser asks once, from the first fullscreen key press; until it is granted the page's own screen is used.
- A page cannot move, resize, maximise, re-border or minimise the browser window, so those SDL calls succeed without effect in Webcraft's SDL layer; the rectangle cwb computes is kept on `Window` as the mod does. This is the browser's limit, not a skipped call.
- Evidence (`H5\logs\B5-a1-s1.log`, probe `tools\monprobe.js`): before F11 `webcraft.screens=0|Browser screen|0|0|1000|680|0|0|1000|680|0`, `webcraft.screen.api=none`, `webcraft.fullscreen.screen=null`; after F11 `webcraft.fullscreen.screen=0` (cwb's placement ran on screen 0), `webcraft.screen.api=prompt`, refresh measured 60, `document.fullscreenElement` set. Headless Chrome has one screen, so a second screen was not tested.

### Debugify MouseHandlerMixin (MC-59810): never runs in Webcraft

- Debugify's own code: `@BugFix(id = "MC-59810", enabled = false, os = OS.MAC)`. Its mixin plugin (`MixinPlugin.shouldApplyMixin`) returns false whenever `!bugFix.satisfiesOSRequirement()`, before it looks at the user's config, and only logs "Force disabled ..." when the user had enabled it. `BugFixData.satisfiesOSRequirement()` is true for a MAC fix only when `OS.getOperatingSystem()` is MAC (from `System.getProperty("os.name")`) or the system property `debugify.forceMacFixes` is true.
- Webcraft: `os.name` is the constant `"Linux"` in both its JVM property tables (`jvm:js_bridge.js` `sysProps` and `jvm:js_translator.js`), on every browser and OS, Mac included. Nothing sets `debugify.forceMacFixes` (no command line; B4's `webcraft.location.search` is a separate property). Runtime probe: `osName "Linux"`, `debugifyOS "LINUX"`, `forceMac null` (`H5\logs\B5-a1-s1.log`; full run below).
- So a user can tick the fix in Debugify's config screen, and Debugify itself still refuses the mixin in Webcraft. The bug it fixes does not happen there either: Webcraft's `InputQuirks.SIMULATE_RIGHT_CLICK_WITH_LONG_LEFT_CLICK` is `false` (js_bridge), so Ctrl+click is never turned into a right click; a Mac browser's Ctrl+left-click reaches the game as button 0 with Ctrl held (Webcraft's mouse handler maps `e.button`; its `contextmenu` listener only prevents the menu). That is what the fix's `return false` makes vanilla do on macOS.

## Final 140-jar run

Build `OUT\B5-a3.html` (`H5\tools\build-v30.ps1 a3`; reapply log `H5\logs\B5-a3-reapply.log`: every recipe `ok ... exact x1`, syntax check ok on 9 scripts). Run: `H5\tools\run-final.ps1 OUT\B5-a3.html B5-a3-all`, all 140 jars, VERBOSE; it ran in slot 2, so its files carry `-s2`: log `H5\logs\B5-a3-all-s2.log`, records `H5\logs\B5-a3-all-s2-records.json`, shots `H5\logs\shots\B5-a3-all-s2-errors.png`, `-title.png`, `-f3t.png`.

| | B4-v4 | B5-a3 |
|---|---|---|
| Minecraft construction | ok | ok, records written |
| active / partial / error | 129 / 8 / 4 | 129 / 8 / 4 (same 12 non-active mods: nbtac, modernfix, polycompose, polydium, polyplus, zfastnoise, zfastsurface, zmatcomp partial; iris, sodium, sodium-extra, sspb error) |
| kiro-gui-check (mod-errors screen) | GUI 0.86 | GUI 0.86 |
| left-out lines, Polytone / CWB / Debugify (+ the 5 scancode mods) | 0 | 0 (`H5\tools\leftout.py`) |
| Pruned lines, Polytone / CWB / Debugify | 0 | 0 |
| translation errors (`engine has no`, NoSuchMethod/FieldError, `java.lang.Error:`) naming those mods, SDL or KeyEvent | 0 | 0 |
| `KeyEvent.scancode()` errors after key presses | (no keys pressed) | 0 |

- Keys: after the mod-errors screen the run pressed Tab, Tab, ArrowDown, `a` and F3+T. The click meant for Done (740,641) did not leave the mod-errors screen, so the keys went to the game with that screen open; every key goes through `KeyboardHandler.keyPress`, where WalksyLib's ported mixin runs first. F3+T started a resource reload (shot `-f3t.png` shows the loading overlay 45 s later). No scancode error, no new error.
- Other lines in the run that are not B5's: 14 `Failed to save options` NullPointerExceptions (B4-v4's 140-jar run has 13, C2's r2 has 15, the 8-jar runs have 0); Skyboxify's `MixinLevelRenderer_SkyEvents` "Pruned 4 incompatible 26.3 injector(s)" line, identical in B4-v4 (that mixin is not one of B5's rows).
- Probe in the same run (`tools\monprobe.js`): `osName "Linux"`, `debugifyOS "LINUX"`, `forceMac null`; `webcraft.screens=0|Browser screen|0|0|1000|680|0|0|1000|680|30`, `webcraft.screen.api` `none` then `prompt`.
- Not repeated in the full run: the panorama shader proof and F11 (they use the 8-jar set s1 plus the test-only shader jar, which is not one of the 140).

## Nearby cases tested

- Subset s1 (Polytone, CWB, Debugify, Fabric API, Fabric Language Kotlin, YACL, MidnightLib + the test shader jar) on B5-a1: title reached, shader proof, F11 on and off, probe before and after.
- Control: the same subset on B4-v4 (no B5 ports): the PolyGlobals panorama pipeline fails to compile there.
- All 140 jars on B5-a3 (final), VERBOSE, with key presses and F3+T, compared with B4-v4. (B5-a2's 140-jar run never started: my run script put `--profile` before the jar list, which the driver reads as the list; fixed in `run-html.ps1` / `run-full-html.ps1`.)
- Recipe anchors: `tools\anchorcheck.py` applies 030, 045-047 and 048 to v30's scripts: every 048 anchor x1, js_bridge, js_translator and boot_4 syntax ok.

## Not done / limits

- Polytone: non-zero PolyGlobals values and post chains need a level (world-loading task).
- CWB: a second physical screen and a granted Window Management permission were not tested (headless Chrome, one screen).
- Window moves/resizes/maximise/borders: browser limit, documented above.
