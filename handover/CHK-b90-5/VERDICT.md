verdict: pass

# CHK-b90-5: independent check of webcraft-v31-preview-b90-5.html (item it_9ea72a1f)

Checked 2026-12-27 by kirocrew-worker (not the author). One run, tag `chk5`, from a clean profile. `C` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CHK-b90-5`.

- Build: `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5.html`, sha256 `3168D6E11CFB5AEF615AF71C9F6A50ACCAC42A7D816417E8AB16425102D47EEF` (matches the HANDOVER's `3168D6E11CFB5AEF...`). Not edited.
- Jars: all 140 in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` + `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar` (EXTRA_JARS).
- Harness: `handover\LO1-leftout-mixins\tools` copied unchanged into `C\tools`, so logs, shots and the profile (`C\prof-chk5`, deleted before and after by the harness) are mine. The author's lo6 results were not used.
- Free RAM before start: 13.7 GB. Slot: `lock held: slot 1, free 18.01 GB, commit free 110.13 GB`. Started 7:01 AM PST, `WATCHER exit rc=0 after 1681 s` (about 7:29 AM, before the 7:45 cutoff; wall time includes the harness's lock and post-run steps, the game steps ended at 660.4 s). Only the harness's own headless Chrome with its own `--user-data-dir` was started and closed. JJ's Chrome was not touched.
- Logs: `C\logs\chk5.console.log` (25,819 lines, every CDP console/Log/page-error/navigation line), `C\logs\chk5.stdout`, `C\logs\chk5.cmd.json`, `C\logs\chk5.mem.tsv`, left-out list `C\logs\chk5.leftout.txt`.

## Commands (PowerShell, cwd `C`)

```
$T="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CHK-b90-5\tools"; $env:E_LOCK_FIRST=""; $env:EXTRA_JARS="C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar"; $env:P4_MAX="2400"
python "$T\p4go.py" chk5 "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5.html" --all "until:$T\probe-ready.js:600" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" sleep:5 click:499,418 sleep:8 click:142,547 sleep:8 click:574,646 sleep:5 shot:lobby "probe:$T\probe-screen.js" key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc key:Escape sleep:5 "probe:$T\probe-screen.js" shot:esc sleep:30 reload "until:$T\probe-ready.js:600" startup:reload "probe:$T\probe-consent.js" "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" sleep:5 shot:l2a click:590,547 sleep:5 click:590,547 sleep:5 shot:l2c "probe:$T\probe-screen.js" key:ShiftRight sleep:4 "probe:$T\probe-screen.js" sleep:6 "probe:$T\probe-screen.js" shot:oc2 key:Escape sleep:5 "probe:$T\probe-screen.js" shot:esc2
python tools\leftout.py chk5
Select-String logs\chk5.console.log -Pattern "restarting without|held back|construction failed|Repeated startup|RENDERER CRASH|failed to load - restarting"   # 0 matches
Select-String logs\chk5.console.log -Pattern "frame failed|failed frame|Frame failed"   # 0 matches
```

Same step list as CHK-b90-4's chk1. Clicks on the 1000x680 window: Agree (499,418), Skip setup (142,547), Skip tour (574,646), Got it after F5 (590,547).

## Check 1: OneClient lobby, no mod skipped, no restart: PASS

```
  307.2 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
  307.2 STARTUP first first-screens(s)={"GenericMessageScreen": 80.6, "Screen": 193.9} peak_tree_MB=7240 peak_renderer_MB=6533
  308.5 PROBE "nbtac:partial iris:error polydium:partial sodium-extra:error sodium:error sspb:error"
```

- Non-active records: only nbtac (Realms patch, allowed), polydium (partial: the 3 left-out + pruned rows below), and the four refused mods (Sodium, Sodium Extra, Iris, SSPB). PolyCompose, PolyPlus and ModernFix are active (in b90-4's chk1 they were partial). Same string after F5 (`626.2 PROBE`).
- Navigations in the whole Console log: only the first open and my own F5:
  `2.2 navigated file:///C:/Users/JJ/Desktop/Webcraft/webcraft-v31-preview-b90-5.html`, `4.1 load ...`, `384.5 navigated ...`, `385.9 load ...` (F5 sent, `385.8 reloaded`).
- Restart / held-back / construction-failed / Repeated startup / renderer crash strings: 0 matches.
- Screenshot: `C\shots\chk5-lobby.png`.

## Check 2: Right Shift opens OneConfig: PASS

```
  315.0 clicked 499.0 418.0
  323.7 clicked 142.0 547.0
  332.5 clicked 574.0 646.0
  337.9 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "level": false, "connection": false, "lt": null}
  337.9 key ShiftRight
  341.9 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  348.0 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  348.3 SHOT ...\CHK-b90-5\shots\chk5-oc.png
  348.5 key Escape
  353.5 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
```

- `C\shots\chk5-oc.png`: OneConfig Mods page. `C\shots\chk5-esc.png`: lobby after Escape.
- Port line: `10.7 info [mods] Applied source compatibility port: OneConfig: Mixin_FramebufferRenderEvent posts FramebufferRenderEvent Start/End around GpuSurface.present in Webcraft's frame body Minecraft.web26...` (again at 391.0 after F5).

## Check 3: after F5, lobby again, Agree card gone, Right Shift opens OneConfig again: PASS

```
  385.8 reloaded
  623.3 UNTIL {"ready": true, "screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", "overlay": null, "showing": 1}
  623.3 STARTUP reload first-screens(s)={"GenericMessageScreen": 64.0, "Screen": 138.2} peak_tree_MB=7584 peak_renderer_MB=7128
  625.6 PROBE {"allows": 1, "needsPrompt": 0, "state": "ACCEPTED", "file:/polyplus/privacy.json": "{\n    \"state\": \"accepted\", ... \"recorded_at\": 1798384783646\n}"}
  627.0 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  633.3 clicked 590.0 547.0
  639.0 clicked 590.0 547.0
  644.5 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  644.5 key ShiftRight
  648.5 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  654.5 PROBE {"screen": "org/polyfrost/oneconfig/internal/ui/compose/impls/OneConfigUIScreen", ...}
  654.9 SHOT ...\CHK-b90-5\shots\chk5-oc2.png
  654.9 key Escape
  659.9 PROBE {"screen": "org/polyfrost/polyplus/client/gui/PolyPlusLobbyScreen", ...}
  660.4 RESULT last=Screen errors=517 pruned=54 leftout=164 screens=["GenericMessageScreen", "Screen"]
```

- `C\shots\chk5-l2a.png` (first screen after F5): the "Where to change this later / Better Grass" guide card with "Got it". Not the Agree card; consent `ACCEPTED`, `needsPrompt: 0`.
- `C\shots\chk5-l2c.png`: lobby after Got it. `C\shots\chk5-oc2.png`: OneConfig Mods page (sidebar Mods/Profiles/Keybinds/Screenshots, OneClient General/Cosmetics/Lobby/..., mod cards Screens (OneClient), Screenshots, Chat Visuals, ...). `C\shots\chk5-esc2.png`: lobby after Escape.

## Check 4: 0 failed frames: PASS

- `frame failed|failed frame|Frame failed`: 0 matches. No `error`/`log-error` line containing "frame" at all, and no line mentioning a frame together with fail/exception/threw/caught/error other than port-applied and mixin-list info lines.
- The harness's `errors=517` counts red lines across both starts and client+worker (b90-4 chk1: 541). Their content (network-blocked fetches such as cloudflare beacon and `WalksyLib ... HTTP 503`, SmartSearch onnx `Unsupported arch:wasm`, etc.) was not grouped in this check.

## Left-out / pruned list (`python tools\leftout.py chk5` -> `C\logs\chk5.leftout.txt`)

Left out: 19 distinct. 16 are C2ME (7 c2me-base accessors, 6 c2me-opts-dfc, 3 c2me-opts-natives-math). Non-C2ME: **3**:

```
mixins.polydium.json:org.polyfrost.polydium.mixin.client.perf.MixinCuboidItemSharedQuads -> net.minecraft.client.renderer.item.CuboidItemModelWrapper (InjectionError)
mixins.polydium.json:org.polyfrost.polydium.mixin.client.perf.MixinEntityOutlineGate -> net.minecraft.client.renderer.LevelRenderer (InvalidInjectionException)
mixins.polydium.json:org.polyfrost.polydium.mixin.client.perf.MixinItemLayerSharedQuads -> net.minecraft.client.renderer.item.ItemStackRenderState$LayerRenderState (InvalidMixinException)
```

Pruned injectors: **11** distinct mixins:

```
dev/microcontrollers/overlaytweaks/mixin/GameRendererMixin: keepHand (1)
dev/microcontrollers/shaketweaks/mixin/GameRendererMixin: disableHandBobbing, disableHandDamageTilt (2)
org/polyfrost/polydium/mixin/client/perf/MixinBobbySkyFog: polydium$keepFogUnlessUpdated (1)
org/polyfrost/polydium/mixin/client/perf/MixinScissorRenderAreaY: polydium$offsetByAreaY (1)
org/polyfrost/polydium/mixin/client/perf/cirrus/MixinCirrusSkyRenderer: polydium$keepCirrusDepth (1)
org/polyfrost/polydium/mixin/client/perf/iris/MixinGlCommandEncoder: polydium$readCustomPass, polydium$customPassFirst, polydium$cachedCustomPass, polydium$dropLastPass, polydium$drawBuffersOncePerPass (5)
org/polyfrost/polydium/mixin/client/perf/opengl/MixinGlBlendEnableIndexed: polydium$enableIndexed, polydium$disableIndexed (2)
org/polyfrost/polydium/mixin/client/perf/opengl/MixinGlRenderPassDirty: polydium$invalidateBindings (1)
org/polyfrost/polydium/mixin/client/perf/sodium/MixinQuadParticleBatchWrite: polydium$reuseRotatedCorner (1)
org/polyfrost/polyplus/mixin/client/MixinConnectScreen: polyplus$blockWhileConnecting, polyplus$keepLobbyScene, polyplus$trackConnectAttempt (3)
org/polyfrost/polyplus/mixin/client/lobby/MixinGameRenderer: polyplus$hideLobbyHand (1)
```

Translation-error lines: 6 distinct: NBTac RealmsMainScreenMixin (allowed), Iris, Sodium, Sodium Extra, SSPB (refused, allowed), and Polydium MixinScissorRenderAreaY (`@Mixin target type mismatch: com.mojang.renderpearl.api.commands.R...`, the same mixin as the pruned row; the HANDOVER's row 23 lists it as "26.3 does the job").

### Comparison with the HANDOVER's claim

| claim (LO1 HANDOVER, lo6) | chk5 | match |
|---|---|---|
| non-C2ME left out 3 | 3 (the same three Polydium perf mixins, HANDOVER rows 2-4) | yes |
| pruned 11 | 11 (the same set as HANDOVER rows 15-18, 23-29 and LO1's lo6.leftout.txt) | yes |
| no Ixeris / RSLS / ImmediatelyFast mixin left out, pruned or filtered | 0 left-out/Pruned lines name Ixeris, RSLS or ImmediatelyFast; the only regex hit on "filter" was ImmediatelyFast's own port line (`SignText.messages / filteredMessages`), not a filter; 48 `Applied source compatibility port: (Ixeris|RSLS|ImmediatelyFast)` lines across both starts | yes |
| total left out 19 | 19 | yes |

My list is identical to `handover\LO1-leftout-mixins\logs\lo6.leftout.txt`.

## Not checked

No world entered (IntegratedServer, CreateWorldScreen, NBTac suggestions not exercised); b90-5-lithium not run; the 517 red lines were not grouped or read one by one; ModernFix's `Skipping mixin ...: disabled by configuration` debug lines are ModernFix's own default config, not Webcraft filtering, and were not audited. Nothing was fixed.
