# B25: b93-25 = b93-24 + QP1 recipe 450 + FPS1 recipe 440 (item it_212be918)

Written 2026-12-27, about 10:05 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B25-b93-25-build`, `H` = `...\webcraft-goal\handover`.
Nothing was copied to the Desktop. No recipe was edited, and no mixin, mod feature or mod was switched off or left out. Nothing from `H\FPS1-b93-23-lobby-fps\diag` (449d/e/f) and no earlier 440 draft was used.

## 1. Final pages

| | b93-25 (plain) | b93-25-lithium |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-25.html` | `D\build\webcraft-v31-preview-b93-25-lithium.html` |
| bytes | 134,729,946 | 134,729,946 |
| sha256 | `A881668481391432BF83B2B4E8E36437C86D2F282B99759957694E9916E2F4BF` | `1466592CDFECA402C2F6B3FE8CBE8F974EE4B2165DFA1795792370EB5A47CC65` |
| recipes ok / FAIL / skip | **250 / 0 / 1** (`S1-023-remap-scan-indexof`, the same skip as b93-21 to b93-24) | **250 / 0 / 1** (same) |
| fuzzy (old recipes) | 59 (as b93-24) | 60 (as b93-24) |
| ports | 646 | 646 |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| cache key | `6bbaf340813e34a771ba33b3b1081f25_4d2122b3bc310732_sound` | `6bbaf340813e34a771ba33b3b1081f25_c34f4abaa0fce04f_sound` |
| build log | `D\p25\build.log` | `D\p25L\build.log` |

New entries, each `jvm:js_translator.js exact x1 renamed {}` in both logs: `QP1-450a-bg-step-time-record`, `QP1-450b-bg-time-since-loop-start`, `QP1-450c-loop-budget-own-time`, `FPS1-440a-thread-unique-id-at-start`, `FPS1-440b-thread-ids-from-3`. No anchor ports were needed.

Interim pages (450 without 440, built 8:23 PM, kept for reference, not for testing): `D\build\webcraft-v31-preview-b93-25-pre440.html` (`AFD05366...FBEE81`) and `...-lithium-pre440.html` (`DFDE54C7...1D2F`), 248/0/1, logs `D\p25\build-pre440.log`, `D\p25L\build-pre440.log`.

## 2. How they were made (from `H`)

Same script and stock as b93-23/b93-24. FPS1's dir is the last extra dir, as FPS1 HANDOVER section 5 says:

```
$env:SRC3_STOCK = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;D\recipes;H\FPS1-b93-23-lobby-fps\recipes"
$env:SRC3_TAG = "B93-25"
$env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-25%s.html"
python H\SRC3-b93-source-190\tools\build22.py lithium  > D\p25L\build.log
python H\SRC3-b93-source-190\tools\build22.py plain    > D\p25\build.log
```

Free memory before the final builds was 16.9 GB.

## 3. Recipes on top of b93-23

| order | ids | source | sha256 |
|---|---|---|---|
| 1 | `PP3-385-mod-session-service` | `H\PP3-mojang-retry\recipes\385-PP3-mod-session-service.json` (copy in `D\recipes`) | `8D1DD9F332F78310724D7D0FC69F22B88F3EDA8432592C23BD54CDC15DA0D72F` |
| 2 | `PP5-411-canblock-reads-fiber-depth` | `H\PP5-polyplus-bg-fiber\recipes\411-...json` (copy) | `27B40FBB4F54A9B8C101B2A0CCC3A6BF69804B9965A88B95F6BD846161B1942F` |
| 3 | `S16-420-trip-bg-step-pacing` | `H\S16-lithium-section-init\recipes\420-...json` (copy) | `FBCF79F910364FD0DE2ADC8826C45A93BF405F4966D97749C5EC3A3B8DECF4D1` |
| 4 | `STJ1-430a`, `STJ1-430b` | `H\STJ1-standins-precedence\recipes\430-...json` (copy) | `4364BB6ABB23DF3F891E3310D8CBA8A63DAA4090BBD142EADB2FFF51E4511439` |
| 5 | `QP1-450a/b/c` | `H\QP1-quickpack-loop-budget\recipes\450-QP1-loop-budget-own-time.json` (copy), after 420 as QP1 section 5 says | `4F941779CBC152060FE7469066973A07A5C3FCFC472F531EBD71D808D84C6AC2` |
| 6 | `FPS1-440a/b` | `H\FPS1-b93-23-lobby-fps\recipes\440-FPS1-unique-thread-ids.json` (read in place, last dir) | `69AA076D1D1F8155A3D2606EE8F5F7F59F5060C05DDE4426512E1CCB685D055B` |

Entries 1-4 are b93-24 (see `H\B24-b93-24-build\HANDOVER.md`). b93-23's base line, including OPT1/OPT2, RLD1 + SRC3-397 and FRZ1, comes first and is unchanged.

## 4. Smoke run b25L (Lithium page, cold start, 3 min lobby)

- Harness: B24's copy of T23's tools in `D\tools`, with **FPS1's `locked.py`**, which includes the gate-race fix: after taking a lock it waits 10 s and recounts the `browser*.lock` files, and gives the lock back if more than 2 are held. T23's original is kept as `D\tools\locked-t23.py.bak`.
- Gate: at 21:53:55 there were 16.9 GB free, no `browser*.lock` held and no other test Chrome. So no other test browser ran beside it at the start. Lock `21:54:03 took browser.lock ... b25L`, `21:59:59 released`. Watcher `exit rc=0 after 477 s`. Profile `D\prof-b25L` was deleted (`Test-Path` False).
- Seed: all 140 jars from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (`seeded 141 jars`). Own headed Chrome, relay `ws://127.0.0.1:8765/socket/`.
- Steps: `until:probe-ready.js:900`, `startup:first`, probes, PolyPlus consent clicks as in FPS1 p3 (Agree 499,418 / Skip 142,547 / Skip 574,646), `stay:180:lobby`, shots and probes.

| measure | b25L |
|---|---|
| **cold lobby** (`PolyPlusLobbyScreen`, overlay null, showing 1) | **124.5 s** (GenericMessageScreen 59.3 s, Screen 107.8 s) |
| `Reloading ResourceManager` | **1** |
| page loads (`navigated`) | **1** (no reload to WebGL2) |
| `Resource reload failed, restoring` | **0** |
| `Compose scene for PolyPlusLobbyScreen failed` | **0** |
| `Deque is too big` / `CompletionHandlerException` / `CoroutinesInternalError` | **0 / 0 / 0** |
| `JVM loop time budget exceeded` / `[QP1] loop in` | 0 / 0 |
| `construction failed` / `Repeated startup` / `LinkError`,`CompileError` / `WebGPU failed` | 0 / 0 / 0 / 0 |
| `was started on the render thread` / `Failed to authenticate with Mojang` | 0 / 0 |
| `Mojang rejected` lines | 18 (PolyPlus's offline path from 385, as in PP3 r3) |
| **lobby RAF-FPS, every 30 s over the 180 s stay** | **41.4, 48.4, 54.8, 55.6, 53.7, 55.5** |
| stay result | `STAY completed`, still on `PolyPlusLobbyScreen` at the end |
| peak memory | tree 6,380 MB, renderer 5,840 MB |
| Console | 6,485 lines, `errors=86 pruned=2 leftout=10` |

Note on the counts: a plain case-insensitive search for "Resource reload failed" finds 1 line. That line is the text of a PolyPlus port description at 7.7 s ("...the resource reload failed"), not a failure. The real failure line, `Resource reload failed, restoring`, appears 0 times.

Startup lines from the folded fixes: `[RLD1] engine wasm ... patched` (4.0 s), `[STJ1] stand-ins jar in mods storage: ... the same as this build's copy` (4.3 s), `[S16] background threads are stepped ...` (8.1 s), `A11/S8: 4 extracted resource pack(s)` (33.2 s), `[PP3] mods get Services.sessionService()` (38.9 s).

Logs: `D\logs\b25L.stdout`, `b25L.console.log`, `b25L.mem.tsv`, `b25L.cmd.json`. Shots: `D\shots\b25L-lobby0.png` (after consent), `D\shots\b25L-lobby3.png` (end of the stay).

For comparison: T23's b93-23-lithium lobby ran at 17.1-22.3 FPS with 1,518 Compose scene failures. FPS1's p3 (plain b93-23 + 440) ran at 33-54 FPS with 0. This is a single run, and no other test browser was running, so the lobby time and FPS are not a measured gain under load.

## 5. Not checked, risks

- Smoke only: the plain page was not started. F5 and second start, Settings, OneConfig, world join and multiplayer were not run. A separate chat does the full test.
- QP1's own branch did not run: there were no loops near the 12 s budget and no `[QP1]` line. Its case is a busy later reload, such as F3+T or a resource-pack change.
- 430's "older stored copy" path was not exercised, because the seeded jar is the same as the embedded one.
- FPS1's noted risk still applies: a mod that reads `Thread.getId()` before `start()` still sees 2.
- InitTest was not run, per the brief.
