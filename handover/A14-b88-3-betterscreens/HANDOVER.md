# A14: b88-3 after F5 said Better Screens failed (static only)

## Fix recipes for b88-4 / b90-1 (read this first)

1. `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A14-b88-3-betterscreens\194-A14-e095-keep-constructors.beta88.json`. **Main fix.** E-095 ("split callers of changed") no longer turns a **constructor** into a whole-body run.
2. `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A14-b88-3-betterscreens\193-A14-accessor-readd-fast.beta88.json`. **Second fix.** E-030 live re-checks late mixin accessor interfaces every 0.5 s instead of every 10 s, for the same 30 minutes. b88-2's E-030 did this every 2 s.

- Both target `jvm:js_translator.js`. Their anchors are the E recipes' own text (095 and 030-live), so they apply wherever those recipes apply: on b88-4, and on beta.90 once the beta.88 chat has ported 095/030-live.
- Checked on the b88-3 scripts (`p4\x-out`): each anchor is found once, and the patched translator passes `node --check` (rc 0).
- Better Screens and every other mod keep running in full. Nothing is held or replaced with a stand-in.
- Not proven: these are static fixes for the top two suspects below. JJ's Console log decides which one it was (see "Console lines").
- Numbers 193/194 do not clash with 160-162, 170, 180-182, 190, 191 or 192.
- A13's recipe 192 (per-page failure counter) is still wanted. The beta.88 version does not apply on beta.90, because beta.90 names the global `ln` instead of `nn`. A beta.90 version is written and checked against stock beta.90 (anchor found once, `node --check` rc 0): `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A13-b88-3-startup-failure\192-A13-engine-tries-per-page.beta90.json`. It is translator only, because stock beta.90 has no boot-script cleanup of that key.

## Steps for JJ (read first)

**What happened.** Webcraft's mod loader saw a mod fail while starting and blamed Better Screens. It then restarted the page once **without Better Screens**: "<mod> failed to load - restarting without it". It can do this at most twice in a row. If the game still does not start after that, it starts without any mods.

**Where the "off" is stored, and how to turn Better Screens back on.**
- Webcraft writes the mods to skip into this browser tab's sessionStorage, key `minecraft.webmods.session`. If that fails, it uses localStorage `minecraft.webmods.session.fb`.
- It is read **once**: the next start reads it and deletes it. It is also ignored if it is older than 60 seconds.
- So Better Screens is **not** turned off for good. The next start after the restart loads it again by itself, and so does opening the file in a new tab. You don't need to change anything.
- Your worlds, your settings (`mc:/options.txt`), your mod list and your mod configs are **not touched** by this.

**What "didn't work" probably looked like.** After the restart without Better Screens, one of these:
1. Another "... failed to load - restarting without it" naming a different mod. That points to a fault that is not really Better Screens' (see suspects below).
2. A long stall on the loader, or a black page. That is a start that never reaches the menu, and it adds 1 to the failure counter from A13.
3. Or the game started without any mods, if the second automatic restart also failed.

**Which file to test next, and when to clear the counter.**
- Until b88-4 exists, every Webcraft file on your Desktop shares one failure counter: localStorage `minecraft.webmods.engineTries`. 3 unfinished starts in a row on any file make the **next** file start without mods once.
- Before you switch to a different file, clear the counter: F12 → Application → Local Storage → `file://` → delete `minecraft.webmods.engineTries` (only that key). Also close the old tab and open the new file in a **new tab**, so a leftover "skip this mod" note in the old tab is not used.
- Next file to test: **b88-4**, when it comes. Until then do not keep retrying b88-3 or -lithium: every failed try adds to the counter.

## The -lithium file's "3 times"

JJ ran them in this order: b88-3 first, F5, the Better Screens failure, then -lithium.
- b88-3 first open: the counter was already 3 from b88-2's blank starts (A13), so it started without mods and reset the counter to 0.
- F5: the counter went to 1. Better Screens failed, Webcraft saved "skip Better Screens", set the counter to 0 and restarted.
- The restart without Better Screens: the counter went to 1. It "didn't work": if it stalled or went black, nothing reset the counter. Each further F5 or reopen added 1.
- -lithium: it reads the same counter. If that was already 3, -lithium started without mods on its very first open. That is **b88-3's failures counted against it**, not -lithium's own.
- The tell: whether -lithium showed "Compiling" and a long load before the message. If it went straight to the message quickly, it never tried its mods. Recipe 097 (Lithium pathfinding) cannot be judged from this run. It added nothing of its own that we can see.

## Why Better Screens fails at start in b88-3 (static, ranked)

What Better Screens does at start (`betterscreens-4.0.4+26.2-fabric.jar`, config `betterscreens.mixins.json`, `"required": true`, `defaultRequire: 1`):
- `GameRendererMixin.initNewRenderer` runs at `GameRenderer.<init>` TAIL. It builds its **own second `GuiRenderer`**: `new GuiRenderer(GuiRenderState, FeatureRenderDispatcher, List.of(GuiEntityRenderer, GuiSkinRenderer, GuiBookModelRenderer, GuiBannerResultRenderer, GuiProfilerChartRenderer))`. Then it calls Fabric's duck method `GuiRendererExtensions.fabric_onReady()` on it.
- Better Screens is the only mod in the 140 that constructs a GuiRenderer itself. It does this inside Minecraft's construction, so any fault there is charged to Better Screens and isolated as "failed to load".
- Its other hooks run later (frames, screens): `renderAndEnd` at `GuiRenderer.endFrame` in `GameRenderer.render`, which only does work when container scaling is on, plus the Gui, Screen and MouseHandler hooks.
- I checked every mixin a config plugin adds (PolyCompose, Chatting, OneConfig, CrashPatch, fidgetz, macos-input-fixes) for a Redirect or Overwrite on a Better Screens target. There are none, only Injects, so a plain mixin target clash is unlikely.

What b88-3 changed against b88-2 (`p4\recipes` vs `p3\recipes`): new 070, 095, 096, 180-182, 191 and live 030; 071 removed; S1-010 changed; new ports `00-E7` (PolyCompose GlDeviceAccessor, RenderTargetFbo). 097 is not in this file (JJ ran plain b88-3).

1. **E-095 split callers (top suspect) → fix 194.** E-095 takes a method out of the engine hook path and runs its **whole body interpreted** when that body calls a method that a mixin changed and the engine has no hook for. b88-3 adds many mixins to GuiRenderer/GameRenderer/Gui: PolyCompose kept meshes, UI blur, overlay pass and accessors, now also in the accessor pre-pass because E-070 replaced 071. That makes it likely that `GuiRenderer.<init>` qualifies. An engine class constructor run as an interpreted copy is exactly what Better Screens' `new GuiRenderer(...)` would hit first; the engine's own GuiRenderer is built by engine code and never goes through it. b88-2 had no E-095. Fix 194 keeps constructors on the engine path and leaves E-095 unchanged for every other method.
2. **E-030 live accessor timing → fix 193.** b88-2's E-030 re-added a late mixin accessor interface every 2 s from the moment the class was defined. The live version checks engine classes (GuiRenderer, GameRenderState and more) only every 10 s. Better Screens has accessors on both (`GuiRendererAccessor.betterscreens$setRenderState`, `GameRenderStateAccessor`), and so does PolyCompose (now active through the pre-pass). A call in that gap fails with AbstractMethodError or "does not implement". At start this needs container scaling to be on, so it ranks below 1.
3. **PolyCompose kept-mesh path turned on.** 071 (b88-2) left PolyCompose's `render.BufferBuilderAccessor` out of the accessor pre-pass. E-070 (b88-3) declares every plugin mixin, including it, and the E7 ports add the GL accessors. A7 found this path blanks the 140-jar UI. It can also break the first GuiRenderer built by mod code. On beta.90, upstream #154 makes `KeptMeshes.capture` a no-op, so most of this path no longer runs there.
4. E-096 (GuiRenderer `executeDrawRange` swap, every second after the mixin change), S6-180 (stack capture), S6-181/182, S1-010: none of them is specific to Better Screens or to construction. They rank low.
5. **Recipe 191 is not on this path:** no zip and no `ZipFile.entries()` in Better Screens or GuiRenderer.

A note on E-070 (not mine, for the E task): beta.88's own translator (about line 82594) says Sponge already runs every plugin's `onLoad`, `shouldApplyMixin`, `acceptTargets` and `getMixins`, and warns "Never instantiate a second plugin". Webcraft's `WebMixin` uses real `Mixins.addConfiguration`. So E-070's copy of `getMixins()` into the config's `mixins` list repeats what Sponge does: Sponge skips names it already has. E-070 also creates a second plugin instance, before `onLoad` runs. It does not switch anything on that Sponge would not also apply. Its real effect is the accessor pre-pass in point 3.

## beta.90 (#154) and these suspects

- #154 (37be6ff) adds OneClient, OneConfig, PolyCompose, OverflowAnimations and Freelook support in the translator, makes PolyCompose's `KeptMeshes.capture` a no-op, and adds an STBTruetype rasterizer. It contains nothing about Better Screens, E-095-style whole-body runs, or the accessor re-add timing.
- Suspects 1 and 2 are in **our** recipes (095, 030-live), not in stock. They exist on beta.90 exactly when the beta.88 chat ports 095/030-live, and 193/194 then apply on top. #154 does not fix them.
- Suspect 3 is mostly defused on beta.90 by #154's `KeptMeshes.capture` no-op. Also, E-096 does the same job as #154 by another route (routing executeDrawRange through the mixin-changed executeDraw), so the two may draw twice. I recommend that the beta.88 chat check 096 against #154 before keeping both.

## Console lines that tell the suspects apart

Ask JJ for the saved log (Preserve log on). The lines to look for:
- The isolation line itself: `<file> failed to load - restarting without it`, and the red error just before it. The detail text says the stage (`Mod failed to load`, `Preparing mods`, or construction).
- **Suspect 1 (194):** `[E-095] net/minecraft/client/gui/render/GuiRenderer.<init>(...) runs whole: its body calls ...`, or the same for `GameRenderer.<init>`, followed by an error whose stack or text mentions `GuiRenderer`, `initNewRenderer` or `betterscreens`.
- **Suspect 2 (193):** `[mods] accessor interfaces still missing after the arm pass, retried later: GuiRenderer <- GuiRendererAccessor` (or `GameRenderState <- GameRenderStateAccessor`), later `[mods] Mixin accessor interface re-added to net/minecraft/client/gui/render/GuiRenderer`, and an `AbstractMethodError` / `IncompatibleClassChangeError` / "does not implement" naming `betterscreens$setRenderState`.
- **Suspect 3:** `[E-070] mixins.polycompose.json: N mixin(s) from its plugin ...`, then errors naming `KeptMeshes`, `BlazeRenderer$Mesh`, `BufferBuilderAccessor`, `GlDeviceAccessor` or `RenderTargetFbo`.
- **Duck interface:** an error naming `fabric_onReady` or `GuiRendererExtensions`. That is Fabric's GuiRenderer interface missing on the mod-built GuiRenderer: a duck-interface pass issue in E-030 (`[mods] duck-interface pass for net/minecraft/client/gui/render/GuiRenderer failed`).
- **Low suspects:** `[E-096] ...` lines with errors right after; `TypeError` from `runtime.js` near `decorateException` (S6-180); `Mixins of ... failed` for many mods at once (S1-010).
- **After the restart without Better Screens:** a second `failed to load - restarting without it` naming another mod points to suspects 1 or 3 (not Better Screens-specific). A stall with no error points to S6-181.
