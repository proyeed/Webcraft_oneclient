# B24: b93-24 = b93-23 (hybrid page, patch 190) + 385 + 411 + 420 + 430 (item it_650b7311)

Written 2026-12-27, about 7:48 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B24-b93-24-build`, `H` = `...\webcraft-goal\handover`.
Nothing was copied to the Desktop. No recipe was edited, no mixin or mod feature was switched off, and no mod was left out.
FPS1 (recipes 440-449) had not landed when this was written; it is not in this build.

## 1. Builds

| | b93-24 (plain) | b93-24-lithium |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-24.html` | `D\build\webcraft-v31-preview-b93-24-lithium.html` |
| bytes | 134,729,262 | 134,729,262 |
| sha256 | `ACD7C387FB98CC663B9484392A23CC0EAD08E3F077DE578A8F7E04D301D95C26` | `176940E2B0403E9CCED15D1B3D200B028C3F20267F8A28F23A5057C2B783AD5A` |
| recipes ok / FAIL / skip | **245 / 0 / 1** (`S1-023-remap-scan-indexof`, the same skip as b93-21/22/23) | **245 / 0 / 1** (same) |
| fuzzy (old recipes) | 59 | 60 |
| ports | 646 | 646 |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| cache key | `6bbaf340813e34a771ba33b3b1081f25_220ce991e5d112df_sound` | `6bbaf340813e34a771ba33b3b1081f25_d736cd675000f509_sound` |
| build log | `D\p24\build.log` | `D\p24L\build.log` |

The engine part of the cache key (`6bbaf340...`) is the hybrid's source-built engine, the same as b93-23. The recipe part is new, so a browser starts these pages cold.

## 2. How they were made

Same script and stock as b93-23 (SRC3 HANDOVER section 10), with one more recipe dir. From `H`:

```
$env:SRC3_STOCK = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;D\recipes"
$env:SRC3_TAG = "B93-24"            # tag B93-24 / B93-24L
$env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-24%s.html"
python H\SRC3-b93-source-190\tools\build22.py lithium   > D\p24L\build.log
python H\SRC3-b93-source-190\tools\build22.py plain     > D\p24\build.log
```

Free memory before each build: 13.1 GB (first Lithium), 12.7 GB (Lithium with 430), about 12.5 GB (plain).

## 3. Recipes added on top of b93-23 (`D\recipes`, byte copies of the sources)

| order | id (build log line) | source file | sha256 | result on the hybrid |
|---|---|---|---|---|
| 1 | `PP3-385-mod-session-service` | `H\PP3-mojang-retry\recipes\385-PP3-mod-session-service.json` | `8D1DD9F332F78310724D7D0FC69F22B88F3EDA8432592C23BD54CDC15DA0D72F` | `jvm:js_translator.js exact x1` (both pages) |
| 2 | `PP5-411-canblock-reads-fiber-depth` | `H\PP5-polyplus-bg-fiber\recipes\411-PP5-canblock-reads-fiber-depth.json` | `27B40FBB4F54A9B8C101B2A0CCC3A6BF69804B9965A88B95F6BD846161B1942F` | `exact x1` (both) |
| 3 | `S16-420-trip-bg-step-pacing` | `H\S16-lithium-section-init\recipes\420-S16-trip-bg-step-pacing.json` | `FBCF79F910364FD0DE2ADC8826C45A93BF405F4966D97749C5EC3A3B8DECF4D1` (= S16 HANDOVER) | `exact x1` (both) |
| 4 | `STJ1-430a-standins-keep-going`, `STJ1-430b-standins-newest-wins` | `H\STJ1-standins-precedence\recipes\430-STJ1-standins-newest-wins.json` | `4364BB6ABB23DF3F891E3310D8CBA8A63DAA4090BBD142EADB2FFF51E4511439` | `exact x1` each (both) |

- PP5's `410-PP5-diag-canblock.json` is diagnostic only (PP5 HANDOVER section 2) and was **not** copied.
- Order rules met: 385 runs after PP2's 362 (its anchor); 411 after NET1's 280; 430 after B93-10's 260 and FRZ1's 390. All of those are in the base line, which runs before `D\recipes`.
- **Anchor ports made: none needed.** Every new entry matched exactly once on the hybrid page, with no fuzzy match, in both pages. The anchors are all translator (`js_translator.js`) code, which the hybrid takes unchanged from the release page.

## 4. Base line check (b93-22's additions are still in)

- The first 241 recipe ids of `D\p24\build.log` and `D\p24L\build.log` are the same, in the same order, as `H\SRC3-b93-source-190\p23\build.log` and `p23L\build.log` (checked by script: `prefix-same: True` for both). The 5 new ids follow them.
- In both b93-24 logs, `exact x1`: settings save `OPT1-330a`, `OPT1-330b`, `OPT1-331`, `OPT2-380a`, `OPT2-380b`; Lithium reload fix `RLD1-395` x2, `RLD1-396` x2 plus `SRC3-397` x3 (the hybrid engine signature); font speed-up `FRZ1-standins-fast-sdf-jar`, `FRZ1-standins-fast-sdf-log`.

## 5. Smoke run b24L (Lithium page, cold start)

- Harness: T23's `tools` copied to `D\tools` (p4go.py -> watch.py -> locked.py -> p4-run.py), not edited. Own headed Chrome, profile `D\prof-b24L`, clean at start and deleted after (`Test-Path` False).
- Start condition: 12.0 GB free and one other test browser running (FPS1's `prof-d1`). Lock: `19:42:25 took browser2.lock ... b24L`, `19:44:37 released`. Watcher `exit rc=0 after 252 s`.
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Relay `ws://127.0.0.1:8765/socket/`.
- Command: `python D\tools\p4go.py b24L D\build\webcraft-v31-preview-b93-24-lithium.html --all "until:D\tools\probe-ready.js:900" startup:first probe:probe-records2.js probe:probe-screen.js shot:lobby0` (env `EXTRA_JARS`, `T21_HEADED=1`, `M1_RELAY`, `P4_MAX=1500`).

| | b24L |
|---|---|
| **cold lobby** (`PolyPlusLobbyScreen`, overlay null, showing 1) | **125.0 s** |
| first screens | GenericMessageScreen 62.7 s, Screen 108.3 s |
| `Reloading ResourceManager` | **1** (43.6 s) |
| page loads (`navigated`) | **1**, so no reload to WebGL2 |
| peak memory | tree 5,806 MB, renderer 5,101 MB |
| Console | 6,197 lines, 48 errors (`RESULT ... errors=48 pruned=2 leftout=9`; I did not itemize the pruned/leftout lines against b93-23's; the mod probe reads `nbtac:partial iris:error sodium-extra:error sodium:error sspb:error`, which are the standing exclusions Sodium, Sodium Extra, Iris, SSPB and NBT Autocomplete's Realms patch) |

Lines that show each new fix ran (`D\logs\b24L.console.log`):
- 4.1 s `[RLD1] engine wasm: ... patched at byte 50630472`
- 4.4 s `[STJ1] stand-ins jar in mods storage: webcraft-awt-standins.jar is the same as this build's copy` (430 ran; the seeded jar is FRZ1's, the same bytes as the embedded one, so the "older copy" branch was not exercised here)
- 8.4 s `[S16] background threads are stepped from short main-thread loops at most once per 16 ms ...` (420)
- 35.7 s `[webmods] A11/S8: 4 extracted resource pack(s) in the first resource load` (patch 190)
- 41.4 s `[PP3] mods get Services.sessionService(): joinServer goes to the sealed sign-in store only ...` (385)
- 78.8-80.5 s `[FRZ1] stbtt_GetGlyphSDF: 282 call(s), computed 282 ... 3315 ms`
- None of: `construction failed`, `Repeated startup`, `LinkError`, `CompileError`, `WebGPU failed`, `was started on the render thread`, `Failed to authenticate with Mojang`.
- Longest stall: `[S11] stall 40261 ms at 68.1 s, step: Loading resources, pass 1`.
- Shot: `D\shots\b24L-lobby0.png`. Logs: `D\logs\b24L.stdout`, `b24L.console.log`, `b24L.mem.tsv`.

For comparison, T23's headed cold starts of b93-23-lithium were 177.7 s and 179.7 s. Only one b24L run was made and the PC load differs between runs, so the 125 s is not a measured speed-up.

## 6. Not checked, risks

- Smoke test only: the plain page was not started; no F5, consent, OneConfig, settings, world join or multiplayer; PolyPlus consent was not clicked, so 385's offline `joinServer` and 411's off-render-thread HTTP were not driven in this run (they were in PP3 r3 and PP5 r3 on the official page). A separate chat does the full test.
- 430's "replace an older stored copy" path was not exercised (same jar seeded).
- FPS1 (440-449) is not included yet; folding it is the same step: copy the recipe(s) into `D\recipes`, rerun both builds as in section 2, and redo the smoke run.
- Did not run InitTest (per the brief).
