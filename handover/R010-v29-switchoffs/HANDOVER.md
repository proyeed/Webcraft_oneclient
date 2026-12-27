# R010: real ports for recipe 010's v29 switch-offs (Ixeris incl. ixeris.core, RSLS sound executor, ImmediatelyFast font atlas)

Final test run: **r10** (`build\r10.html`) is LO1's b90-5b recipe set plus R010's filter, recipe 201, and the R010 ports, built by `tools\build5.py`. It seeded 141 jars (the 140-mod pack plus `P1-preview\webcraft-awt-standins.jar`, same as LO1's runs), and its Console was read through CDP.
- Logs: `logs\r10.console.log` (full Console), `logs\r10.stdout`, and the evidence digest `logs\r10.r010.txt` (`tools\summarize.py r10`).
- Screenshots: `shots\r10-lobby.png`, `shots\r10-oc.png`, `shots\r10-l2a.png`, `shots\r10-l2c.png`, `shots\r10-oc2.png`.
- **Lobby / OneConfig / F5: pass.**
  - First start: PolyPlusLobbyScreen at 301.7 s. Right Shift opened `OneConfigUIScreen` at 338.4 s, and Escape went back to the lobby.
  - After F5: lobby at 603.2 s (253 s after the reload). Right Shift opened `OneConfigUIScreen` at 620.9 s.
  - Frame loop: 0 failed frame attempts and 0 "FRAME LOOP STOPPED". The run ended with errors=508, pruned=54, leftout=164. LO1's lo5b baseline was 550 / 82 / 188.
- **No Ixeris, RSLS or ImmediatelyFast mixin is filtered, "left out", "does not fit" or "Pruned"** in r10. The v29 lines "RSLS uses Webcraft's cooperative sound executor in place of ...", "ImmediatelyFast font atlas resizing is disabled" and "Ixeris browser port uses SDL cursor-queue cleanup" are gone. See `logs\r10.r010.txt`, sections 1 and 2.

## What the builder folds in (all paths under this folder)
| What | Path | Note |
|---|---|---|
| Replacement 010 (whole file) | `recipe\01__010-v29-hooks-C.R010.json` | Same as `LO1\recipes5\01__010-v29-hooks-C.json`, except entry `tr-mixin-config-filter`. That entry keeps v29's BOM-tolerant JSON read (`At`) and drops no mixin, no plugin and no list. Written by `tools\mk010.py`. |
| Replaced entry only | `recipe\010-R010-mixin-config-filter.entry.json` | The same entry, alone. |
| Recipe 060 re-anchored | `recipe\10__060-A2-native-nbt-alloc-mixins.R010-anchor.json` | **Required with the new 010.** A2's 060 anchored on v29's RSLS rule, which no longer exists. The rules are the same, anchored on the loop's `var n=t[e];var r=(`. Written by `tools\mk060.py`. |
| New recipe 201 | `recipe\R010-201-mixinphase-mathutil-pot.json` | **Required for ImmediatelyFast.** See row IF-1. |
| Ports (14 entries) | `ports\R010-*.json` | Put this folder **first** in `--ports`: R010 entries replace D's and X3's entries for the same original class. Built by `tools\mkports.py` from `src\` (javac `--release 21`) plus `src\swaps.json` (method swaps onto older ports with `tools\MethodSwap.java`). |

## Per mixin
"Applied" means: no left-out, does-not-fit, Pruned or filter line in the r10 Console, plus the named runtime evidence.

### Ixeris 4.6.11 `ixeris.mixins.json` (11)
| Mixin | Status / target in 26.3 or Webcraft | Port | Evidence |
|---|---|---|---|
| MainMixin | Applied to `net.minecraft.client.main.Main`. **The handler cannot run:** Webcraft never calls `Main.main`. Its JS boot builds `Minecraft` (same finding as v30's NotEnoughCrashes port; r10 log "Fabric platform created on first use (Webcraft never runs Main.main ...)"). Ixeris's split (event thread polls OS input, render thread runs the game) is how Webcraft already works: browser events are queued by the page's event loop into Webcraft's SDL shim, and the game runs as a fiber that polls them. See "Threading" below. | none | r10: no left-out. Probe `mainThread: null`. |
| MinecraftMixin | Applied by LO1's port `LO1\ports\11-sa-rf\LO1-rf-Ixeris-MinecraftMixin.json` (web263RenderFrame), which v29's filter already let through. Not R010's. | LO1 | r10: no Pruned line for `ixeris$replayQueue` (lo5a had one). |
| MouseHandlerAccessor | Applied as shipped. | none | r10 |
| MouseHandlerMixin | Applied (D's port "original grab/release motion-queue cleanup"). | D | r10 |
| RenderSystemMixin | **Ported.** 26.2 `RenderSystem.pollEvents()` is 26.3 `pollEvents(SDLEventHandler)`. Same @WrapMethod with the new argument. r1, unported: "invalid signature ... expected SDLEventHandler". | `ports\R010-ixeris-me.decce.ixeris.mixins.RenderSystemMixin.class.json`, `src\ixeris\...\mixins\RenderSystemMixin.java` | r10 |
| TitleScreenMixin | Applied as shipped (`TitleScreen.init` HEAD). | none | r10 |
| WindowMixin | **Ported.** The 26.2 target `Callbacks.glfwFreeCallbacks(J)` in `Window.close()` is 26.3 `SDLVideo.SDL_DestroyWindow(J)` on the same handle (javap eng90 `Window.close`). The body is unchanged. It runs only when the window closes, which never happens inside a page. | `ports\R010-ixeris-me.decce.ixeris.mixins.WindowMixin.class.json` | r10. r1, unported: "Scanned 0 target(s)". |
| enhanced_fps_limiter.RenderSystemMixin | Empty mixin. Applied. | none | r10 |
| macos.MacosUtilMixin, macos.MinecraftMixin | **Not applied, by Ixeris's own rule.** `MixinHelper.shouldApply` keeps `macos` mixins only when `PlatformHelper.isMacOs()`, and the browser is not macOS (D's port "browser platform classification"). v29 had replaced the plugin's rule with "enabled only". With that bypass (r1, r3b) both failed against 26.3 anyway: `@Shadow toggleNativeFullscreen(Lca/weblite/objc/NSObject;)V ... not located in MacosUtil`, and `Window.updateDisplay(TracyFrameCapture)` was "Scanned 0 target(s)". | `ports\R010-ixeris-me.decce.ixeris.IxerisMixinPlugin.class.json` restores Ixeris's own `shouldApplyMixin(String)` | r1 / r3b lines in `logs\r1.console.log`, `logs\r3b.console.log` |
| workarounds.WindowAccessor | **Ported.** 26.2 field `Window.minimized` is 26.3 `Window.iconified` (javap eng90: `private boolean iconified`, set by `onIconified`). The setter keeps its name `setMinimized(Z)`. | `ports\R010-ixeris-me.decce.ixeris.mixins.workarounds.WindowAccessor.class.json` | r10. r1, unported: "No candidates ... minimized:Z". |

### Ixeris `ixeris.core.mixins.json` (plugin `IxerisCoreMixinPlugin`, 17 names)
- **Plugin kept.** v29 had deleted the plugin and both lists.
- `RuntimeBackend` port (`ports\R010-ixeris-me.decce.ixeris.core.RuntimeBackend.class.json`):
  - Ixeris tests for a backend with `getResource("org/lwjgl/sdl/SDL.class")`. Webcraft serves LWJGL 3.4.3-browser-shim from its engine, so that resource is missing (Console: "Backend library: LWJGL version 3.4.3-browser-shim", "Created window using SDL video driver: browser").
  - The port also counts SDL as present when `org.lwjgl.sdl.SDL` loads.
  - GLFW keeps the resource test. 26.3 runs on SDL, and Webcraft's `org.lwjgl.glfw.GLFW` is a stand-in for older mods.
- With the port, Ixeris's own rule returns 9 mixins. r10 Console 10.2 s: "[E-070] ixeris.core.mixins.json: 9 mixin(s) from its plugin ...: sdl.threading.SDLErrorMixin, ... sdl.SDLInitMixin, sdl.SDLEventsMixin".
- The 8 `glfw.*` mixins are not applied, by Ixeris's own `MixinHelper` rule: there is no GLFW backend (HAS_GLFW is false).

| Mixin | Status | Evidence |
|---|---|---|
| sdl.SDLInitMixin | Applied as shipped to Webcraft's `org/lwjgl/sdl/SDLInit` (`SDL_Init` TAIL, `SDL_Quit`). **The handler runs.** | r10 probe: `sdlInit: 1`, `handler: me/decce/ixeris/core/sdl/SdlEventHandler`. Before R010 the probe showed 0 / DummyEventHandler (r2, r7). |
| sdl.threading.SDLInitMixin | Applied as shipped. | r10 |
| sdl.SDLEventsMixin, sdl.threading.{SDLErrorMixin, SDLEventsMixin, SDLKeyboardMixin, SDLMessageBoxMixin, SDLMouseMixin, SDLVideoMixin} | **Ported (retargeted).** These handlers sat on LWJGL JNI natives `nSDL_X(long ...)`, which Webcraft's SDL does not have. r1: "could not find any targets matching 'nSDL_GetError' / 'nSDL_PollEvent' / 'nSDL_WaitEvent' / 'nSDL_GetKeyboards' / 'nSDL_ShowMessageBox' / 'nSDL_GetMice' / 'nSDL_GetVideoDriver'". Each handler now sits on the public `SDL_X` overloads that Webcraft's SDL implements; on desktop each of those calls its `nSDL_X`. The body keeps Ixeris's own dispatch (query / run / runNow / state cache), and `SDL_PollEvent`, `SDL_SetTextInputArea`, `SDL_GetCurrentDisplayMode` and `SDL_GetWindowFullscreenMode` were written by hand from Ixeris's bodies. There are 60 native handlers. 22 found a Webcraft overload. 38 handlers target SDL functions that Webcraft's SDL does not implement under any descriptor (e.g. `SDL_PeepEvents`, `SDL_GetTextInputArea`, `SDL_GetDisplayProperties`, the EGL calls). No Java code in Webcraft can call those, so their handlers carry `require = 0` and inject wherever the function exists. The per-handler list is `IXERIS-CORE-TARGETS.tsv`; Webcraft's SDL method list is `work\sdl-table.txt` (from the engine-table dump `webcraft-X\tools\table-classes.txt`, beta.70). Generated by `tools\gen_ixeris_core.py` into `src\ixeris\me\decce\ixeris\core\mixins\sdl\`. | r10: no left-out. r5, before the table filter, showed which overloads were missing. |

**Threading.**
- Ixeris dispatches an SDL call to its event thread only when `!Ixeris.isOnMainThread()`, and that test is `mainThread == null || current == mainThread`.
- Webcraft runs every Java thread as a cooperative fiber on the page's single JS thread. Webcraft's SDL shim and the browser event queue live on that same thread. So in Webcraft every SDL call is already on the event thread.
- Ixeris's `mainThread` stays null because `Main.main` never runs, and Ixeris's own state then says exactly that: every handler passes through and runs the SDL call inline. Probe: `mainThread: null`.
- Setting `mainThread` to a fiber would make other fibers spin in `MainThreadDispatcher.query` waiting on a polling loop (`MainMixin`'s) that does not exist in the browser.
- `SdlEventHandler` is live (probe), so Ixeris's `MinecraftMixin.updateTextInputArea` and D's motion-queue cleanup use the real SDL handler.

### RSLS 1.3.1 (`rsls.mixins.json`)
| Mixin | Status / target | Port | Evidence |
|---|---|---|---|
| MixinSoundExecutor | **Ported.** Webcraft replaces `SoundEngineExecutor` (eng90 `port\...\SoundEngineExecutor`) with a plain `Executor` whose `execute(Runnable)` runs the task at once unless `shutdown` is set. It is not a `BlockableEventLoop`, so the 26.2 superclass check failed (r1: "Super class 'BlockableEventLoop' ... was not found"). The port moves RSLS's `pollTask` job onto `execute(Runnable)`, the one place Webcraft runs sound tasks: tasks still run after `shutDown()`, as RSLS's `pollTask` drains them. It also adds the field `thread` (the thread that built or restarted the executor) at priority 900. | `ports\R010-rsls-com.ishland.fabric.rsls.mixin.MixinSoundExecutor.class.json`, `src\rsls\...\MixinSoundExecutor.java` | r10 Console: "[R010] RSLS MixinSoundExecutor ran sound task #1 ..." (82.7 s) and "#100" (223.0 s), and again after F5 (417.3 s, 526.3 s). |
| access.ISoundExecutor | Applied as shipped. `@Accessor("thread")` reads the field that the MixinSoundExecutor port adds. r1, without that port: "No candidates were found matching thread:Ljava/lang/Thread;". | (needs the port above) | r10 probe: `executor.getThread()` returns a thread (`rslsThread`). |
| MixinSoundManager (side fix) | `rsls$shouldRunOffthread` is RSLS's own test again (`currentThread != ISoundExecutor.getThread()`). v29/X3 had forced it to `false`. This is built on X3's entry (`LO1\ports\11-U1-40-X3\40-X3.json`) with only that method swapped. | `ports\R010-rsls-com.ishland.fabric.rsls.mixin.MixinSoundManager.class.json` | r10 probe `rslsOffthread: 0` on the game thread. |

### ImmediatelyFast 1.16.5 `font_atlas_resizing.MixinFontTexture`
| | Status | Evidence |
|---|---|---|
| IF-1 | **Applied as shipped.** 26.3 `FontTexture` still has the 256 int and float constants and `<init>` (javap eng90). **Webcraft fix needed, recipe 201:** the translator's own LWJGL `MathUtil`, which is used while mod mixin plugins run, had no `mathIsPoT` / `mathRoundPoT`, so they were soft-stubbed to false / 0. ImmediatelyFast then logged "Font atlas size 1024 is not a power of two!" and set its font, map and sign atlas sizes to 0; this was also true in every earlier b90 build. With the mixin let through, that made a 0x0 FontTexture (r1: "Minecraft construction failed: mipLevels must be at most 0 for a texture of width 0 and height 0"). Recipe 201 adds the two methods with LWJGL's bodies. | r10: no "not a power of two" warning. Probe `isPoT1024: 1`, `roundPoT1000: 1024`, `ifFont: 1024`, `ifMap: 2048`. Text draws in `shots\r10-oc.png` and `shots\r10-lobby.png`. |

## Runs (all logs in `logs\`)
| Run | What | Result |
|---|---|---|
| r1 | filter only | construction failed (0x0 FontTexture); left-out list for every admitted mixin |
| r2 to r8 | ports and bisect builds, **140 jars (stand-ins jar not seeded)** | All reached the lobby. The frame loop stopped about 9 s after the lobby appeared ("Cannot wait on a fence for the current submit"), including r7, which is LO1's own recipes plus recipe 201 only. The cause was the missing 141st jar, not R010: fixed in `tools\run.ps1` (`EXTRA_JARS`). r8 was stopped by the conductor at 5:41 (`logs\r8-stopped.*`). |
| r9 | diag build | built, not run |
| **r10** | **final candidate, 141 jars** | **pass**, see top |

Diagnostic builds (`diag-*`, `tools\mkdiag.py`, `R010_SKIP` / `R010_NOPORTS` in `tools\build5.py`) held mixins out only for bisecting. They are not deliverables.

## Not done / risks
- Ixeris `MainMixin`'s handler never runs (no `Main.main` in Webcraft). The 38 `require = 0` core handlers have no Webcraft target, because Webcraft's SDL lacks those functions. Adding those SDL functions to Webcraft's shim would be a separate item.
- `Thread.currentThread()` on Webcraft's game thread reports "ModMenu/Update Checker/Fabric Loader" (r10 RSLS lines, and crash heads in r2). RSLS compares the executor thread with the current thread, and both sides read the same value, so the result is consistent. The thread name is still wrong, which is a Webcraft bug outside this item.
- `work\sdl-table.txt` comes from the beta.70 engine-table dump. r10 shows no left-out on beta.90, so it matched.
- The builder must take `recipe\10__060-...R010-anchor.json` together with the new 010. Without it, 060 fails to apply (r1 build log).
