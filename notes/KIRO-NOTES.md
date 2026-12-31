# Kiro's continuation notes (2026-12-22)

Picked up from Codex's v16 (beta.54 ports). The folder name `con` is reserved on Windows, so use full paths, never `cd`.

Pipeline (unchanged from Codex):
- Edit `patched-js/*.js`. Class ports go into `webcraftSourcePorts` in `patched-js/js_translator.js` as base64 original/ported pairs.
- Bump the `vNN-beta54-...:` translator cache keys whenever a port changes.
- Pack: `python <full path>\repack.py pack <full path>\outputs\webcraft-beta54-ports-vNN.html`
- Test: `python test-subset.py <html name> <subset.json | --all>`
- `kiro-test.py` is the same test, plus `MF_PROPS=<file>` to seed `/config/modernfix-mixins.properties` (handy for bisecting ModernFix's patch groups).

## v17 - v20
- v17: the Polydium model-warning port runs inline instead of on its daemon-thread executor (`PortPolydiumModelWarningsInline`). This was harmless, but it wasn't the cause of the hang.
- v18: ModernFix `perf.dedicated_reload_executor` falls back to the game's executor (`PortModernFixReloadExecutor`). Not the cause either, but kept because its ForkJoinPool threads can't run in the browser.
- Bisection: the v16 hang on the Mojang screen came from ModernFix alone, and more narrowly from **`mixin.feature.measure_time`**.
  - Its ProfiledReloadInstance listener wrapping keeps the loading overlay open forever.
  - Removing only the wrapping (v19) caused NPEs on every frame.
- v20 (current): `measure_time` is added to ModernFix's own DEFAULT_SETTING_OVERRIDES as false (`PortModernFixDefaults`). This is built on the v18 translator. The v19 change is not included, and its backup is `js_translator.v19-backup.js`.
  - With fabric-api, kotlin and modernfix, the game reaches the title screen.
  - The 14-mod `subset-v9.json` set reaches the title screen and the integrated server, and loads into a world (screenshot: `webcraft-beta54-ports-v20-modtest.png`).
  - The OpenAL "Failed to open OpenAL device" errors happen because the test is headless with no user gesture. They are expected.
- Full pack (`--all`, 140 jars / 361 mods): construction fails with `java.lang.Error: net/minecraft/server/packs/repository/Pack.open()Lnet/minecraft/server/packs/PackResources;`. Some mod calls `Pack.open()`, which doesn't fit Webcraft's Pack.
  - Related: subset `kiro-split-a.json` (OneConfig, PolyCompose, Polydium, PolyTime) fails with `ClassCastException: Stream cannot be cast to PackResources`.
  - NotEnoughCrashes' entrypoint fails because NecPlatform has no implementation (getGameDirectory on null).
## v21 - v23 (current: v23, clean translator saved as `js_translator.v23.js`)
- v21: `PortPackOpen262` rewrites the 26.2 `Pack.open()PackResources` call sites to 26.3's `open()Stream` plus a helper.
  - The helper returns the single element, or an `OverlayedPackResources` when there are several, or null when empty.
  - Classes changed: Respackopts PackRepositoryMixin (this was the construction crash) and FallbackI18n, Packed Packs PackNode$Leaf, EvergreenHUD ResourcePackHud$Companion, and PolyPlus PackSession.
- v22: `PortOneConfigAnnotations`. OneConfig utils' `MHUtils.getAnnotationValues` now builds its map from the annotation's element methods instead of `Proxy.getInvocationHandler`. This fixed the "not a proxy instance" errors in BehindYou, DamageTint and Freelook.
- To find a null call with no usable stack: build a trace copy that adds `[owner=.. caller=..]` to the "Cannot invoke X on null" message in function `ya`. The v22-trace build does this.
- v23: `PortPolyPlusQuickPlay`. PolyPlus lobby MixinMinecraft read `config.quickPlay.isEnabled()`, but Webcraft passes null quickPlay. It is now null-safe.
- Result: the full pack (`--all`) reaches TitleScreen with the engine running. Records: 92 active, 45 partial (some mixins left out), 4 error.
  - The 4 errors are Sodium, Sodium Extra, Iris and Sodium Shadowy Path Blocks, which Webcraft refuses by design.
  - The headless screenshot taken at the moment the title is reached is black. v15's was the same.
- Still open: NotEnoughCrashes' main entrypoint fails (no NecPlatform implementation), and the "partial" mods have mixins that were left out.

## v24 - v26: blank screen with the full pack (current: v26, `js_translator.v26.js`)
- Probe tools:
  - `kiro-blank-probe.py <tag> <prefixes-to-remove...>` runs the full pack minus those jars and reports BLACK or PICTURE. Set the `PROBE_HTML` env var to choose the build.
  - `kiro-keep-search.py` narrows down a set of jars that stays black.
  - `kiro-test2.py` / `kiro-test3.py` take post-title screenshots (`POST_WAIT`) and accept `SEED_JSON` for config files.
- Trace builds:
  - Map the browser stack to Java with `nn` (jvm__N -> class.method). Expose it as `globalThis.__kiroNN`, then log from `wrapException` (stack overflow), `makeException`, or the checkcast sites.
- v24: Codex's ETFManager port (PortETF.java) recursed forever: getInstance -> ensureErrorTexture -> getErrorETFTexture -> new ETFTexture -> setupEmissives -> getInstance. I added a `webcraft$ensuring` re-entry guard. The entries use unquoted keys (`ported:"..."`).
- v25: fabric-resource-loader-v1 PackMixin.onCreateResourcePack cast Pack.open()'s return value to PackResources. It now tags each element of the 26.3 stream (`PortFabricPackMixin`, original hash `d8aee731b3`, shared by every embedded copy).
- v26: wWaypoints ships its own `net/minecraft/client/gui/GuiGraphics` wrapper. The translator's 26.2 rename GuiGraphics -> GuiGraphicsExtractor turned `new GuiGraphics(extractor)` into a missing constructor and froze the GUI on PolyPlus's startup overlay. The rename is now skipped for classes containing `com/wwaypoints/` or `guiRenderStateField`.
- Result: the full pack draws a picture (end-of-test screenshot `webcraft-beta54-ports-v26-modtest.png` shows the menu's background world). No frame failures.
  - BUT the GUI (buttons, text) was missing. My "black screen" check only tested for darkness, so it missed this.

## v27 - v28: missing buttons (current: v28, `js_translator.v28.js`)
- GUI check: `kiro-gui-check.py` looks for the gray buttons along the bottom of the mod-errors screen. To make that screen always appear, include sodium-shadowy-path-blocks in the test set.
- Search tools:
  - `kiro-gui-search.py` / `kiro-gui-ddmin.py` narrow down which jars hide the GUI.
  - `kiro-trio-check.py <html> [subset]` checks one build.
  - `kiro-pd-variant.py <tag> <MixinNames...>` builds v27 with those Polydium perf mixins left out.
- The minimal set that hides the GUI is OptiGUI + PolyCompose + Polydium (with fabric-api, kotlin and OneConfig). The set is in `kiro-gui-trio.json`.
- v27: Polydium MixinAudioDeviceReuse and MixinAudioDeviceReuseLibrary are left out (`PortDisableMixin`). With them in, an AbstractMethodError on ChannelPool.cleanup made the whole reload fail, including the GUI atlas. The GUI was still hidden after this fix.
- v28 = v27 plus all 371 Polydium `mixin/client/perf` mixins left out (list in `kiro-pd-all.json`). The trio and the full pack both show the GUI.
- Not done: finding the exact Polydium perf mixin(s). The single-culprit bisection was inconclusive: switching off only MixinWorldBorderInset doesn't fix it, so several mixins interact.
  - `kiro-pd-ddmin.py`, with state in `kiro-pd-dd.json`, is shrinking the set that must stay off. 104 left so far, inside the first half of `kiro-pd-all.json`.
