# Repro: OverflowAnimations handler in Minecraft.<init> gets null (for the Polydium task's constructor-handler fix)

Folder `H4` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers`. Build `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B4-4e.html` (v29 translator + entries + recipes, see below).

## Jar set (subset d3, `H4\subsets\d3.json`, 12 jars)
modernfix, polytone, asynclogger, debugify, overflowanimations, cwb, quick-pack, ukulib, fabric-api, OneConfig, fabric-language-kotlin, polycompose (all from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods`).

## Entries and recipes in 4e
- Entries: B3's 96 (`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods\all-entries.json`) minus quick-pack-FileResourcesSupplierMixin and polytone-RenderPassMixin (a measure_time entry is not in it). Built with `EXCLUDE=modernfix-ModernFixEarlyConfig-measure_time,quick-pack-FileResourcesSupplierMixin,polytone-RenderPassMixin python H4\tools\port.py 4e`.
- Recipes: B3's 8 (`H4\recipes\030-b3-hooks.json`), applied by `python H4\tools\apply_test.py`.
- What matters: the entries `overflowanimations-ItemInHandRenderer-HeldItemArmLogic` and `overflowanimations-ItemInHandRenderer-SwingLock` (OA config mixins 57 and 58, see below). Removing SwingLock only (build `B4-4d`) or both (`B4-4a`) makes construction succeed.

## Run
`powershell -File H4\tools\run-subset.ps1 4e H4\subsets\d3.json` (repacks `webcraft-B\patched-js` into `outputs\B4-4e.html`, takes the lock, runs `kiro-D-run.py` with VERBOSE=1 to the title screen). Or, on an existing build: `powershell -File H4\tools\run-html.ps1 <html> H4\subsets\d3.json <name>`.

## Result
Log `H4\logs\B4-4e-d3.log`: `[ERROR] 26.3-web - Minecraft construction failed`, `java.lang.NullPointerException`, then Webcraft's fallback shows the mod-errors screen and writes no mod records (`RECORDS 0`).
Same failure with a fuller frame list in B3's `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods\logs\B3-3b-d2.log`:

```
FAIL DETAIL java.lang.NullPointerException (at net.minecraft.client.gui.screens.LoadingOverlay.registerTextures
  <- net.minecraft.client.Minecraft.mixinextras$bridge$registerTextures$311)
frames: LoadingOverlay.registerTextures, Minecraft.mixinextras$bridge$registerTextures$311,
        Minecraft.mdaf1873$overflowanimations$lambda$overflowanimations$disableVanillaLoading$0$3
```

The handler is OA `v1.gui.loading_screen.MixinMinecraft_LoadOverlayTextures.overflowanimations$disableVanillaLoading`, a `@WrapOperation` on `LoadingOverlay.registerTextures(TextureManager)` in `Minecraft.<init>`. It captures `textureManager` in a lambda and calls `original.call(textureManager)`; `registerTextures` then dereferences a null TextureManager. So the argument the handler receives in `<init>` is null, as with Polydium's MixinAutoVulkan (null bridge receiver, `@Local(argsOnly)` GameConfig with null fields). The OA mixin is the mod's own class, unchanged (no port).

## Why it only shows now: mixins 57/58
`overflowanimations.mixins.json` lists 148 client mixins. Mixin 57 `MixinItemInHandRenderer_HeldItemArmLogic` and 58 `MixinItemInHandRenderer_SwingLock` target `net.minecraft.client.renderer.ItemInHandRenderer`, which 26.3 does not have. Their InvalidMixinException at prepare time drops every later mixin of the config without a log line (only the first one is logged as left out). So up to B2 (and in B4-4a/4d), mixins 59-147 never ran, `MixinMinecraft_LoadOverlayTextures` (index 89) included. B3 ported 57 and 58; now the whole config is prepared, LoadOverlayTextures runs and hits the null, and 12 more OA mixins show their own apply errors (`H4\logs\B4-4e-d3.log`).
