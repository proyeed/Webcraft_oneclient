# B93-7: why b93-6 (beta.93) shows no OneClient lobby; b93-7 + Lithium (item it_dd5fa42f)

Written 2026-12-27, about 12:10 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-7`. Static only: no browser run (JJ is online and the only tester). JJ's failing run was `webcraft-v31-preview-b93-6-lithium.html`.

## 1. What was ruled out (static)

| check | result | evidence |
|---|---|---|
| 1. Refusal tables in the built b93-6 and b93-6-lithium | **clean**. No copy anywhere still holds PolyPlus, Polydium, WPB, CWB, MacOS Input Fixes or Slipstream. | Every script extracted (`B\x6`, `B\x6L`, `B\x7`, `B\x7L`, `extract.py`: js_all, jvm, boot slots, inline). Counts of the reason texts: stock beta.93 has `PolyPlus bundles` x2, `Iw9mZi4a:t.polyplus` x1 and so on. b93-6/-L/b93-7/-L: 0 for all six; `Sodium replaces` x2 is left, as allowed. No worker copy: the server worker uses the same translator. The dependency pass (`src93` line 85888) only skips missing soft renderer deps. PolyPlus's deps (`oneconfigv1`, `polycompose`, `fabric-language-kotlin`, fabric-api) are all in the pack and none is refused. |
| Lithium-only recipes (steering): 097 `fuzzy x1` in Lithium vs `exact x1` in plain | **no effect**. b93-6 and b93-6-lithium have byte-identical scripts except the Mixin cache tag. | `B\tools\cmp2.py B\x6\jvm\js_translator.js B\x6L\jvm\js_translator.js`: 1 region, `"B93-6-32b5778b7e-v15:"` vs `"B93-6L-2a556d208b-v15:"`. All other extracted members have the same sha256. This matches L2 section 4 (fuzzy 097 = L2's exact 097 once renamed). So whatever stops the lobby in the Lithium copy is in the plain copy too. |
| 2. beta.90 -> beta.93 diff (`B8-b93\build\translator.diff`, `js-other.diff`, `java.diff`) for title screen / menu takeover / mod init / mod list | Engine (Java) classes: only 4 port bodies changed, none a screen (B8 section 2). The "desktop menu takeover" filter that drops TitleScreen-replacing mixins has the **same predicate** in both (`Ue` in beta.90 at x90 offset 3476266 = `Je` in beta.93 at 3489400); beta.93 only adds a byte pre-check for `TitleScreen`/`PauseScreen`/`CreateWorldScreen` before parsing, which can only skip fewer. Realms pruning likewise only gained a pre-check. | translator.diff lines 845-935 |
| 3. PolyPlus's lobby path | `mixins.polyplus.json` `client.MixinTitleScreen`: `@WrapMethod(method="init")` on `TitleScreen` -> `MainMenuReplacement.replacesTitleScreen() && !alreadyOpen()` -> `setScreen(new PolyPlusLobbyScreen())`. A `@WrapMethod` is not one of the takeover patterns (Overwrite of init, Realms injects, Redirect of createPauseMenu/createNormalMenuOptions, cancellable HEAD Inject on init), so it is kept, as on b90-5 (chk5 shows only modmenu's MixinTitleScreen skipped). TitleScreen is unchanged on beta.93, and the 68 PolyPlus ports all match (B93-3 portcheck, 0 NO MATCH). | `C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\polyplus-2.4.1+26.2\src\org\polyfrost\polyplus\mixin\client\MixinTitleScreen.java`, `...\client\gui\MainMenuReplacement.java` |

## 2. Cause found: beta.93 keeps a mod switched off for good after one failed start

New in beta.93 (#162 "mod-compile failure reload loop (IDB quarantine + bounded retry guard)"), source `B\src93-translator.js` (git `ace3e3b`, `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js`):
- `persistDisabledModInStore(filename)` (diff lines 1517-1568) appends `disabled=<jar>` to IndexedDB `minecraft_web263` / `files` / `/config/mods/state.txt`.
- `engineRecoverFromFailure` calls it through `persistCulprit` on **both** paths, the isolate-and-reload path and the "start without mods" path, whenever a jar is blamed for a failed start (`newlyDisabled`, diff lines 1684-1745).
- `storedMods` -> `modFiles` (src93 85991, built anchor `startsWith("disabled=")&&_.add(...)`) drops every `disabled=` jar before planning. So the jar is not loaded, has no record, and any mod that needs it is refused.
- beta.90 kept the isolation in a one-launch session only (`readEngineSession` consumes it, with a 60 s expiry). Nothing persisted, which is why A15's "delete minecraft.webmods.session.fb" was enough there.
- The IDB store is shared by every preview file on `file://`. So one failed start in b93-3, b93-4, b93-5 or b93-6 that blamed PolyPlus, OneConfig, PolyCompose or Kotlin keeps that jar out of **every later build**, whatever we fix. That fits "still not OneClient" across builds. b93-3 was the first beta.93 build that loaded PolyPlus, so it was also the first one able to blame it.
- **Not proven:** we have no Console log or state.txt from JJ's profile, so I cannot show which jar, if any, is listed. The other possible cause is PolyPlus giving up on its lobby scene at run time (`MainMenuReplacement.fallBackToVanilla`, "The lobby can't run, using the vanilla title screen until the next launch"). A2 saw exactly this on beta.70, caused by a Lithium mixin field initializer that never ran on an early-defined class. b93-7 logs which of the two it is (section 3, line `[B93-7] lobby check`).
- Second suspect, for the next round: L3's recipe 230 (new in b93-6) stops A4 from running a mixin's field initializers on classes that 097 weaves, on the untested assumption that the woven constructor runs them for every object. If that is wrong for objects the engine builds itself, the fields stay null, which is the A2 failure mode. If the lobby check prints `lobbyFailed=true` with `polyplus=active`, the test is b93-7-lithium again with L3's 230 left out (a build of the same inputs minus `L3-b93-6\recipes`, named b93-8), compared on the same profile. I did not do this, because 230 was a fix for double initializers.

## 3. Fix: `B\recipes\240-B93-7-auto-disabled-mods-retry-on-new-build.json` (3 entries, `jvm:js_translator.js`, sha256 `D2F207DE...404AC9`)

Generator `B\tools\mk240.py`. All anchors `exact x1` on stock beta.93, b93-6 and b93-6-lithium (`B\tools\anchors.py`).

| id | anchor | change |
|---|---|---|
| `B93-7-retry-auto-disabled-on-new-build` | `startsWith("disabled=")&&_.add(b.trim().slice(9).trim());` (state.txt read) | Main thread only. localStorage `minecraft.webmods.b937.autoOff` maps each jar Webcraft switched off to the build (`meta minecraft-cache-key`) it happened on. A jar marked from **another** build is loaded again on this start and its line is removed from state.txt (IDB rewrite, then the mark is cleared). A jar marked on this same build stays off, so there is no retry loop. On the first b93-7 start (`minecraft.webmods.b937.migrated` unset), every existing line counts as Webcraft's (`before-b93-7`), because only beta.93's recovery writes such lines in the b93 previews. Lines that appear later without a mark are the player's own and stay off. Logs `[B93-7] state.txt turns off N jar(s): ... | loaded again on this build ...: ... | still off ...: ...`. |
| `B93-7-mark-auto-disabled-with-build` | `n.has(m)\|\|r.push("disabled="+m);` (inside beta.93's `persistDisabledModInStore`) | Records the mark (jar -> this build) and logs `[B93-7] Webcraft writes disabled=<jar> ...`. beta.93's own write is unchanged. |
| `B93-7-lobby-check-log` | `engineTitle:function(){var e=` | When Webcraft reports the title: one line 4 s later and again at 60 s, `[B93-7] lobby check: screen=<class> \| polyplus=<status> oneconfig=<status> \| MainMenuReplacement replacesTitleScreen= enabled= lobbyFailed= mainMenu= \| not active: <records> \| state.txt off: <jars>`, plus `[B93-7] screen -> <class>` on every screen change for 10 min. Read-only calls (`invokeStatic`, `getStatic`, `getField`), each in its own try. |

This is Webcraft's own recovery made build-aware: no mod, mixin or port is switched off, stubbed or forced. Recovery still isolates a failing jar for the rest of that build.

- `shortcut:` on the first b93-7 start, a jar JJ had switched off by hand in the mod list before b93-7 is also switched back on (it cannot be told apart from Webcraft's lines). He can switch it off again and it stays off. Upgrade if JJ uses the mod list toggles.
- `shortcut:` if the game's own file system writes state.txt back from an older in-memory copy (for example, saving in the mod list during that same start), the line returns without a mark and is then respected. Upgrade by marking in the Java mod-list save path.

Offline test `B\tools\t240.js`, run on the three replacement texts cut from the BUILT translators (each found x1). **ALL PASS** on both: `B\t240-x7.txt`, `B\t240-x7L.txt`. It covers the first b93-7 start (2 old lines loaded again, state.txt rewritten, mark cleared), a second read in the same page, a player's own line staying off, a failed start on build K7 staying off on K7 and getting one more start on K8 (with only the player's line kept), the worker (no change), and the lobby-check line and screen log with a fake runtime.

## 4. S9's logging

Included: `S9-b93-join-reload\recipes\214-S9-log-pack-list-changes.json` was written and dry-run tested by S9 (`S9\t214.txt` ALL PASS). It applies `exact x1` (boot:4) in both copies, after S8's 213.

## 5. Builds (done about 12:05 PM PST, from `handover`)

- plain: `B90_TAG=B93-7 python B93-3\tools\build93_3.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-7.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes`
- Lithium: `B90_TAG=B93-7L python B93-3\tools\build93_3.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-7-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes`

These are L3's two lines plus `S9\recipes` and `B93-7\recipes` at the end. L1 and L2 are never in the same copy.

| | b93-7 | b93-7-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-7.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-7-lithium.html` |
| bytes | 134,970,293 | 134,970,293 |
| sha256 | `36E0B0F2021F8D8CBDEC415E766A4E08201C92666EBCDCC0E5329A841D5D017D` | `018BF5D8629E48D4B42DDC37B07C8E7317CC65BD32EB6FFA34E96507AA77AA7F` |
| cache key | `..._be790efe2222b58e_sound` | `..._08f67b22836e70a3_sound` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 168 / 0 / 1 (`S1-023`, as in b93-6) | 168 / 0 / 1 (same) |
| new entries | 240 x3 `exact x1`, S9-214 `exact x1` | same |
| 097 / L1-220 / L3-230 / S8-213 | as in b93-6 (097 plus 3 L1-097 entries, 230 x2, 213: all x1) | same |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| scripts vs b93-6 | only `jvm\js_translator.js` (240) and `boot\slot4.bin` (214) differ | same |
| log | `B\p7\build.log` | `B\p7L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-7-WHAT-TO-TEST.txt` (35,199 bytes, sha256 `FE29A8F36156B32651FE2D732A2C13B0353348198D46F92626A92F6E98C3323E`). First check: is it the lobby, then copy every `[B93-7]` line. If it is not the lobby, copy the "The lobby can't run" line and the 20 lines before it, the `polyplus`, `E-010`, `L3-230` and `Repeated startup` lines, and the mod-list rows for PolyPlus, OneConfig, PolyCompose, Kotlin, CrashPatch, Better Screens and every non-active row. It ends with how to read the lobby-check line, then S9's pack-screen check, then b93-6's checklist.

## 6. Untested

- No browser run of b93-7. Not shown: that JJ's profile has a `disabled=` line, the IDB rewrite in a real page, or the lobby-check line against the real runtime (field and method names are from the decompiled PolyPlus 2.4.1 and the CHK probes).
- If JJ's state.txt holds no line, 240 changes nothing, and the cause is a run-time lobby failure. Then the lobby-check line and the "The lobby can't run" line are the data for the next round, with L3-230 as first suspect (section 2).
- Tools: `B\tools\grep.py`, `jarscan.py`, `anchors.py`, `cmp2.py`, `mk240.py`, `mkcheck.py`, `t240.js`. Extracted scripts: `B\x6`, `x6L`, `x7`, `x7L`, `x905`, `x93stock`. beta.90/93 translator sources: `B\src90-translator.js`, `B\src93-translator.js`.
