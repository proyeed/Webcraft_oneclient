# P90-4: b90-3 run with all 140 jars, start blockers, OneConfig on Right Shift -> preview b90-4 (item it_9b65106a)

Written 2026-12-27 about 2:40 AM PST. `W` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P90-4-b90-start`.

## Result

- **b90-3 already started cleanly.** With all 140 jars + `handover\P1-preview\webcraft-awt-standins.jar`, from a clean profile, it reached the OneClient lobby (`PolyPlusLobbyScreen`) in every run (r1b-r8b), first start and after F5: no "failed to load"/restart line, no automatic reload (the only navigations in the Console are the first open and my own F5), no mod held back. No start fix was needed.
- **The one thing that failed was Right Shift**: OneConfig never opened in the lobby, silently. Cause and fix below. Fixed in **b90-4**, checked in run **r9**: OneConfig opened on Right Shift before and after F5; the Agree card stayed gone after F5.
- Mod records (r3/r9 `probe-records2.js`): everything active except `nbtac:partial` (Realms patch, allowed), `modernfix:partial`, `polycompose:partial`, `polydium:partial`, `polyplus:partial` (left-out mixins, not start blockers; see "Not done"), and `iris/sodium/sodium-extra/sspb:error` (Webcraft refuses them, allowed).

## Files

| what | path | check |
|---|---|---|
| **Preview b90-4** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-4.html` (134,666,144 bytes, sha256 `63A1060F28D57C8F...`) | b90-3's recipe set (`P90-3-zipentry\p3\recipes`, 143 ok, 0 failed) + B90 `p1\ports` + `W\ports\P90-4` = 573 ports; `syntax check: ok 9 scripts`; log `W\p4\build.log`; run r9 |
| **Lithium variant** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-4-lithium.html` (134,667,424 bytes, sha256 `42C1CBC925C82BF9...`) | `P90-3-zipentry\p3L\recipes` (144 ok) + same ports; syntax ok; log `W\p4L\build.log`; **not run in a browser** |
| Notes for JJ | `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-4-WHAT-TO-TEST.txt` | what Kiro ran, the Right Shift fix, the first-start click path, then the b90-3 checklist moved to b90-4 |
| Port | `W\ports\P90-4\P90-4-OneConfig-FramebufferRenderEvent.json` | made by `W\tools\mk-fbevent-port.py` |
| Build | `python W\tools\build4.py <recipedir> B90-beta90\build\stock-b90-ota.html <out>` | = P90-3 `build3.py` + `--ports W\ports\P90-4` |

b90-1, b90-2, b90-3 (+ -lithium) are untouched.

## Cause and fix (OneConfig on Right Shift)

Static (javap of the jars in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods`, dumps in `W\scan`) plus runtime probes (r7, r8b):

1. In the lobby, PolyPlus handles the key: `PolyPlusLobbyScreen.handleKeyPressed` -> `!lobby.getSetup() && !TextInputFocus.isTyping() && opensOneConfig(key)` -> `PolyPlusOneConfigIntegration.openSettingsReturning()` -> `SettingsMemory.openReturningTo` -> `OneConfigUI.open()` -> `OneConfigUIScreen$Companion.openLastSession()` -> `Platform.screen().display(screen)`. (OneConfig's own keybind handler, `OneConfig.openFromKeybind`, by design does nothing while any screen is open or no world is loaded.)
2. r7 (`probe-oc.js`): `setup=0`, `typing=0`, keybind keys `[344]`, `opensOneConfig(344,..)=true`; the browser sends `code=ShiftRight loc=2`. r8b (`probe-call1.js`): `GlfwKeys.key(229)=344` (PolyCompose's ported `ComposeScreen.keyPressed` maps the SDL scancode), `handleKeyPressed(344,344)` returns **true**, but the screen stays `PolyPlusLobbyScreen`. `ComposeSupport.unavailableReason()` = null. A direct `Minecraft.setScreen(OneConfigUIScreen.minimal())` **does** open OneConfig (`probe-call2.js`, shot `W\shots\r8b-c2.png`).
3. `ScreenPlatform.display(Object)` is `display(obj, 1)`, and `ScreenPlatformImpl.display(obj, ticks>=1)` queues the `setScreen` with `EventDelay.of(FramebufferRenderEvent$End, 1, ...)`. That event is posted only by OneConfig's `internal/mixin/events/Mixin_FramebufferRenderEvent`: two `@Inject(method="renderFrame", at=INVOKE "Lcom/mojang/blaze3d/systems/GpuSurface;present()V")` (Start before, End after).
4. In Webcraft `Minecraft.renderFrame` only wraps the frame body `Minecraft.web263RenderFrame` (C6's Polydium ports say so: `MixinFpsLimitMinecraft`, `MixinMinecraftPresentThread`; the latter already wraps `GpuSurface.present()V` inside `web263RenderFrame`). So the injector found no `present()` call, the event never fired, and every `EventDelay` job waited forever, silently.
5. **Fix (port, no mod code changed in behaviour):** `mk-fbevent-port.py` renames the `@Inject` method value `renderFrame` -> `web263RenderFrame` (one constant-pool Utf8; class 2034 -> 2040 bytes). Handler bodies and the `present()` target are unchanged. Console line: `[mods] Applied source compatibility port: OneConfig: Mixin_FramebufferRenderEvent posts FramebufferRenderEvent Start/End around GpuSurface.present in Webcraft's frame body Minecraft.web263RenderFrame ...` (once on the client and once on the worker, r9 9.8 s / 388.3 s).

Same pattern, not ported here (mixins that still name `renderFrame`; scan `W\scan\rf.py`): PolyCompose `Mixin_HostFrame` and `render/Mixin_FramePresentHooks`, Polydium `perf/gpuprofile/MixinGpuProfileFrame`, Ixeris `MinecraftMixin` (+ macos), WalksyLib `core/render/toast/PresentMixin` (and Sodium's, which Webcraft refuses). Each may be silently idle in Webcraft for the same reason; worth a check by their owners.

## Harness

- `W\tools\p4-run.py`: copy of M1's `m1-run.py` as of 10:54 PM (CDP `Log.entryAdded`, console, page errors, navigations, loads, renderer crash all go into `W\logs\TAG.console.log`, one file per run, kept across F5), plus: pylib from M1's folder; `probe:` steps never abort the run; crash line with peak memory; slower clicks (400 ms hover, 250 ms press); a `[P4-key]` keydown logger.
- `W\tools\p4go.py TAG HTML --all steps...` = `watch.py` (exit / 5 min silence / `P4_MAX` cap) around `locked.py` (M1's 3-slot tool, lock lines `P4 ... pid=`) around `p4-run.py`. Profile `W\prof-TAG` is deleted before and after each run (clean localStorage + IndexedDB).
- Jars: `--all` (140 jars in `input_mods`) + `EXTRA_JARS=...\P1-preview\webcraft-awt-standins.jar` ("seeded 141 jars").
- The harness aborts all http(s) (M1's rule), so PolyPlus online calls (ToS, cosmetics, news, WebSocket) fail with `Cannot invoke java/io/Closeable.close()V on null`. That is the harness, not Webcraft.
- Slot tool caveat: from r8 on I set `E_LOCK_FIRST=""`. r8 waited 10+ min with no lock held and 19 GB free because my tool and the in-world task's tool each counted the other's long-lived `powershell ... locked.py` shells as waiters.

Command (PowerShell, `$T=W\tools`):

```
$env:E_LOCK_FIRST=""; $env:EXTRA_JARS="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar"; $env:P4_MAX="2400"
python "$T\p4go.py" r9 "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-4.html" --all "until:$T\probe-ready.js:600" startup:first "probe:$T\probe-records2.js" sleep:5 click:499,418 sleep:8 click:142,547 sleep:8 click:574,646 sleep:5 shot:lobby key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc key:Escape sleep:5 "probe:$T\probe-screen.js" shot:esc sleep:30 reload "until:$T\probe-ready.js:600" startup:reload "probe:$T\probe-consent.js" sleep:5 shot:l2a click:590,547 sleep:5 click:590,547 sleep:5 shot:l2c key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc2
```

Every run's exact argv: `W\logs\<tag>.cmd.json`. Click path (1000x680): Agree (499,418); setup guide opens on page 2, "Skip setup" (142,547) (page 1's "Skip"/page 2's "Back" sit at 73,547); "Skip tour" (574,646); after F5 one "Got it" guide card (590,547).

## Runs (all on 140 jars + stand-ins, clean profile)

| run | build | steps | result |
|---|---|---|---|
| r1 (22:56) | b90-3 | lobby, RShift, F5 | **renderer crash at 98 s** (`RENDERER CRASH`, after `worker realm READY`, no JS error); another task's 140-jar run was going at the same time, so most likely memory. Log `logs\r1.console.log` |
| r1b (23:00) | b90-3 | same | lobby at 183 s, again 156 s after F5; records 142 = 133 active / 5 partial / 4 error; `[P90-197] engine ZipFile.getEntry ... answered by the zip view` fired; RShift did nothing (first-start Agree card up) |
| r2 (23:28) | b90-3 | Agree, RShift, F5 | lobby both starts; after Agree the setup guide captures keys (`OnboardingKeyCapture`) |
| r3 (23:41) | b90-3 | Agree, Skip(73,547) | click hit "Back"; F5 19 s after Agree showed Agree again |
| r4b (00:4x) | b90-3 | slower clicks, 40 s before F5 | same click miss; Agree card back after F5 |
| r5 (00:5x) | b90-3 | Agree, Skip setup(142,547), RShift, F5 + `probe-consent.js` | Skip setup works (full lobby, tour 1 of 4); consent before Agree: no `/polyplus/privacy.json`, `needsPrompt=1`; after Agree and after F5: `{"state":"accepted",...}`, `needsPrompt=0`; RShift: no OneConfig |
| r6 (01:20) | b90-3 | + Skip tour, Got it after F5, probes at 3/10/20 s | Agree card gone after F5, clean lobby; RShift: screen stays `PolyPlusLobbyScreen` at 3/10/20 s both times, no Console line except `[E-032] engine view of .../OneConfigUIScreen` |
| r7 (01:46) | b90-3 | `probe-oc.js` each step, keydown log | `setup` 1 -> 0 after Skip setup, `typing=0`, keys `[344]`, `opensOneConfig(344,..)=1`, `code=ShiftRight loc=2`; still no OneConfig |
| r8 | b90-3 | - | never got a slot (fairness loop above); killed |
| r8b (02:0x) | b90-3 | `probe-compose.js`, `probe-call1.js`, `probe-call2.js` | `unavailableReason=null`; `handleKeyPressed(344,344)=true` but no screen; `openSettingsReturning()` no screen; direct `setScreen(OneConfigUIScreen.minimal())` -> `OneConfigUIScreen` |
| **r9 (02:10-02:27)** | **b90-4** | full path (command above) | lobby at 305 s (first screens: GenericMessageScreen 79 s, Screen 192 s; peak renderer 6087 MB); records as above; **RShift -> `OneConfigUIScreen` at 4 s and 10 s** (shot `shots\r9-oc.png`, Mods page), Escape -> lobby; F5 -> lobby at 249 s (peak renderer 6637 MB), consent `ACCEPTED`/`needsPrompt=0`, Agree card gone, one "Better Grass - where to change this later" card (`shots\r9-l2a.png`), Got it; **RShift -> `OneConfigUIScreen` at 4 s and 10 s** (`shots\r9-oc2.png`). Navigations: only the first open and my F5. No `failed to load`/restart/construction failed line |

Raw Console lines that mattered:

```
r1    98.2 crash RENDERER CRASH
r1b   67.6 info [P90-197] engine ZipFile.getEntry(Ljava/lang/String;)Ljava/util/zip/ZipEntry; for mods answered by the zip view (call path without an inline cache)
r3   228.3 info [mod:PolyPlus/Privacy] Applying privacy consent: state=ACCEPTED, launcherManaged=false, onlineServices=enabled
r5   247.7 info [E-032] engine view of org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen runs 2 mixin field init(s)
r7   253.8 info [P4-key] down code=ShiftRight key=Shift loc=2 target=BODY
r8b  PROBE {"glfw_229": 344, "handle": 1, "before": ".../PolyPlusLobbyScreen", "after": ".../PolyPlusLobbyScreen"}
r8b  PROBE {"called": 1, "after": ".../PolyPlusLobbyScreen", "minimal": ".../OneConfigUIScreen", "afterSet": ".../OneConfigUIScreen"}
r9     9.8 info [mods] Applied source compatibility port: OneConfig: Mixin_FramebufferRenderEvent posts FramebufferRenderEvent Start/End around GpuSurface.present in Webcraft's frame body Minecraft.web263RenderFrame ...
r9   339.1 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
r9   655.4 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
```

## Not done / risks

- b90-4-lithium: built and syntax-checked only, no browser run.
- Left-out mixins and partial records (C2ME worldgen accessors, PolyPlus `MixinIntegratedServer` "Java mod translation error", ModernFix `CreateWorldScreenMixin`, Polydium/PolyCompose partials) and the Pride `flag_shape_circle` shader compile error (`int` -> `float`) are not start blockers and were not touched; they belong to the in-world / singleplayer items.
- The other `renderFrame` mixins listed above were not checked.
- All runs used blocked network, so PolyPlus online features were not exercised.
- Browser runs used `--use-angle=swiftshader` (about 10 FPS in the lobby), not JJ's GPU.
