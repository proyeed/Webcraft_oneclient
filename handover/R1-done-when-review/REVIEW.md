# R1: Done-when review against the newest verdicts and hand-overs

Reviewer: kirocrew-worker (item it_05887a38), 2026-12-28 from 10:28 AM PST. Report only. No browser was started, InitTest was not run, and nothing outside this folder was changed. `H` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`.

Evidence kinds used below:
- **[T]** = independent tester's verdict (a tester who did not build the page).
- **[W]** = a worker's own claim, or a build log.
- **[L]** = a raw log line I read myself (from a tester's run).

Newest builds: b93-29 is tested and on the Desktop (`C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-29*.html`, 04:25-04:27 AM). b93-30 and b93-31 are built but not browser-tested. `H\B32-b93-32-build` was being written while I worked (build/ and logs/ changed at 10:29-10:30 AM, no HANDOVER.md yet), so I did not review it.

## 1. Done-when conditions

| # | condition | rating | evidence |
|---|---|---|---|
| 1 | JJ's own test reaches the OneClient lobby, at the right size and smooth, with only the 5 allowed outs | **open** | No record of JJ testing b93-29 exists. The newest file JJ uploaded is `C:\Users\JJ\.kiro\crew\uploads\73e6dbf5a92445049674270a0e17884e_-1798415375437.log` (12-27 3:50 PM, b93-15/16 era). The technical half is met [T]: `H\T29-b93-29-test\VERDICT.md` line 1 `verdict: pass`, lines 43-57 (lobby `PolyPlusLobbyScreen` at 120.4 s Lithium / 118.3 s plain, cold), lines 94-95 (10-minute lobby at 47.7-57.1 and 48.4-56.6 FPS). "Right size" was not checked as such: the tester used one 1016x780 window and changed guiScale (check 2, `guiScale 0 -> 1`), with no check of how the lobby draws at JJ's screen size. The "only 5 outs" part is not met as written; see section 2. |
| 2 | join localhost:25599, ground, stays connected | **met** [T] | `VERDICT.md` lines 100-112: joined at 998.2 s, `level: true, connection: true` at 1301.4 s (line 109), `lost connection 0` (line 110), shot `shots\t29L-mp5.png` with stone/dirt ground. Lithium page only; the plain page's join was not run. |
| 3 | no injector pruned on 26.3 without proof it has no target | **open** | Prunes in the b93-29 log are covered: `H\T29-b93-29-test\logs\t29L.console.log` line 913 (Mod Menu `adjustRealmsHeight`, a Realms injector; Webcraft has no Realms screen) and line 489 (Skyboxify's four draw hooks moved to the SkyRenderer mixin by a port). But the same log has **4 Critical injection failures** that no verdict or hand-over explains (section 2), and `mixins left out 1, dormant hooks 30` (line 948) with no list of the 30 dormant hooks anywhere I could find. |
| 4 | loading screen shows a per-device countdown, F5 needs one resource pass | **half met** | F5 one pass: **met** [T], `VERDICT.md` line 53 and 57: `before F5: Reloading ResourceManager 1 ... whole run 2`, so the F5 start ran exactly one pass. Countdown: **unknown**. Recipe 215 is in b93-29 [W] (`H\B29-b93-29-build\logs\build-lithium.log` lines 172-174, `S10-215-countdown-*` ok), but S10 was static-only (`H\S10-countdown\HANDOVER.md` line 4: "Static only. No browser run"), and no T* verdict mentions the countdown text, its accuracy, or the per-device record (`webcraft.s10.eta`). The note box is not in the Console, so the T29 logs cannot show it either. |
| 5 | PolyPlus's online service connects | **open** | [L] `t29L.console.log` line 1239: `PolyPlus WebSocket disabled: the Terms of Service and Privacy Policy were not accepted.` Lines 6110 and later: `[PP2] relay forward not reachable at http://127.0.0.1:8766/fwd` (35 lines), and line 6128-6132: `tos.json` fetch failed (CORS, as NET1 found). The testers' counts `Reconnecting 0` / `Failed to authenticate 0` (`VERDICT.md` lines 115-121) show that PolyPlus stopped trying, not that it connected. No run in T25-T29 accepted the ToS and saw a WebSocket connect. |

## 2. Mods still left out, stubbed or failing in the newest tested build (b93-29)

All from `H\T29-b93-29-test\logs\t29L.console.log` [L]:

Allowed outs, present as expected (lines 1705 and the `translation error` group at 64.3 s): Iris, Sodium, Sodium Extra, Sodium Shadowy Path Blocks, and NBT Autocomplete's `RealmsMainScreenMixin` (lines 592, 933, 949).

Not allowed, or not proven:
1. **Fabric API `fabric-mod-protocol-api-v1`**, `ServerSelectionListOnlineServerEntryMixin`, `@ModifyArg markAsIncompatibleIfModsAreWrong`: `could not find any targets matching 'lambda$extractContent$2'` (line 863). This is the server-list "incompatible mods" marker. Line 864 says the translator then runs Mojang's body for `extractContent`, but nothing shows the injector applied after that.
2. **Architectury** `MixinServerPlayerGameMode` `@Inject onBreak`: LVT mismatch in `destroyBlock` (lines 879-883; 26.3 swapped the BlockState/BlockEntity locals). Architectury's block-break event may not fire.
3. **Lithium** `ai.task.launch.BrainMixin` `removeStoppedTask` and `removeTaskIfStopped`: LVT mismatch in `Brain.stopAll` and `tickEachRunningBehavior` (lines 886-894; 26.3 uses an array and int index, not an Iterator). The same lines repeat in the server worker (lines 2266-2277, 5948-5955).
4. **Lithium** `memory_changes.BrainMixin` and `chunk.no_validation.SimpleBitStorageMixin` are rows marked `not covered` in `H\X3-unowned-ports\AUDIT-X3.md` lines 1145 and 1147. Line 885 of the log shows SimpleBitStorage falling back to Mojang's bodies.
5. **30 client and 12 server "dormant hooks"** (lines 948, 2673). No hand-over lists them or says why each is dormant.
6. **C2ME** `ioSystem.gcFreeChunkSerializer` is disabled by C2ME's own check against Architectury (line 553). This is the mod's own logic, same as on a PC, so it is probably not a Webcraft out, but nobody has recorded that.
7. OneConfig's remote data is blocked by the page: `Offline sandbox: unreachable remote URL: https://data-v2.polyfrost.org/...` (line 1183, 109 polyfrost.org lines in all). This is a forced network answer, not the mod's own behaviour.

Items 1-3 are Critical injection failures that have been in every test log, and they never show up in the testers' `errdiff` check, because that check only compares a build with the one before it (`VERDICT.md` section 5c). They should be checked against the done-when bar on their own.

## 3. Three largest remaining costs between page open and the lobby (b93-29 or close to it)

No profile of the full b93-29 start exists. The only whole-start CPU profile is `H\S21-b93-startup-profile\logs\s21prof1.cpuprofile` (b93-27-lithium, profiled, about 1.2-1.35x slower than an unprofiled start; `S21\HANDOVER.md` lines 8 and 28). b93-29 = b93-27 + 540, so the windows are the same. The unprofiled b93-29 lobby time is 105.7-112.1 s with DevTools closed [T] (`VERDICT.md` line 188).

| rank | cost | seconds | source | fixable without changing an answer? |
|---|---|---|---|---|
| 1 | Resource reload pass 1 (FontManager, Quick Pack, 4 extracted packs) | 28.5 s profiled, from 44.6 s (about 21-24 s unprofiled) | `S21\HANDOVER.md` line 28; FRZ1 glyph cache already makes F5 cheaper (`VERDICT.md` check 2b: `computed 0, read from config/webcraft-stbsdf-v1 282`) | Likely, and nobody has profiled it alone. It is the largest single window and no S-item since S16 has targeted it. |
| 2 | Mixin/ASM class setup at start | 26.1 s profiled, from 6.9 s (about 19-22 s unprofiled; the log's own figure is `client 25710 ms`, `t29L.console.log` line 948) | `S21\HANDOVER.md` line 28; inside it `jn` (method compile) 3.0 s, `resolveClassName` 2.05 s (143 M calls), class-file decode/parse `ae`/`cn` 1.6 s (`S21` section 2 table) | Likely. The warm start already shows the mixin work can be reused: `client 18264 ms` after F5 (line 7819) vs 25710 ms cold. A cross-start cache of the weave output with the same hashing as FRZ1 would keep answers equal, but that is a design call. |
| 3 | Lobby-build task (`naiveInitializeData`, Lithium block setup, menu build) | 23.4-25.3 s unprofiled [T] | `VERDICT.md` line 188 area (`[S15] lobby-build task`); S17/S18 split: about 7.1 s of it is resource lookups (`H\S18-b93-25-vfs-lookups`) | Partly. S17-S20 already cut lookups and stack recording. What is left is Lithium's own start-up work. |

Next after those: the YACL `createFromImageReader` task, 11.2-12.0 s (`H\S23-b93-yacl-task\HANDOVER.md` section 1). S23 found no exact cut there: its length is loop checks x the 4 ms slice (line 4 and the "No exact cut" bullet). SmartSearch's index build is 80-85 s of background time, but almost all of it falls after the lobby (`H\S24-b93-smartsearch-index\HANDOVER.md` line 31: lobby at 104.6 s, first ingest ends at 155.8 s).

## 4. Flaws and wrong premises in the current plan

1. **The Lucene/SmartSearch speed line cannot move time-to-lobby, by the plan's own evidence.** S22 (line 12) found that the frame-share cap sets the background time, not CPU. S23 found that the YACL task's length does not depend on how fast the background work runs. S24 found that the index work ends after the lobby. So recipes 570, 580, 590, 600b and 610 (S26-S31) can only help lobby smoothness after the lobby opens, or how soon search results are ready. None of the five done-when conditions asks for that. Stopping after S31 (-1.75% interpreted ops, `S31\HANDOVER.md` line 10) is right, but the whole line should have been weighed against the costs in section 3 earlier.
2. **Offline Node timing is not browser timing.** S30 (line 80) says it cannot claim the effect is Node-only: recipe 600 cost +11% on one translator text and 0% on another, as a JIT side effect. b93-30, b93-31 and now b93-32 stack recipes that have not been run in Chrome by anyone (`B31\HANDOVER.md` section 5). If b93-32 fails in a browser, about 10 untested recipes will need to be split apart to find which one caused it.
3. **Condition 1 needs JJ's own test, and nothing tracks it.** b93-29 has been on the Desktop since 4:27 AM, and there is no record of JJ's result. Building more previews while JJ tests means JJ may be testing a page that is already 3 builds behind.
4. **Conditions 3 and 5 have no active item.** The four Critical injection failures and the 30 dormant hooks (section 2) are in every log, and the testers' `errdiff` check is designed not to show old lines. PolyPlus has not connected in any test, because the ToS step is never accepted and the 8766 relay was not running in T29.
5. **The countdown (condition 4) has never been checked by a tester.** The checklist has no check for it.
6. **Timing noise is larger than the gains being measured.** Single cold starts vary by 5-11 s on this PC (`S22` section 1, `S21` section 5), while the recipes since S21 each claim about 1 s or less. Most speed claims since S21 are [W] Node or profiler numbers, not lobby times.
7. **Memory on Chromebooks is not tracked against the goal.** Peak renderer is about 6 GB and the browser tree peaks at 6.9 GB (`VERDICT.md` lines 50 and 55). JJ asked for fast start-up on Chromebooks (saved preference), and many Chromebooks have 4-8 GB of RAM. No item measures this.

Not checked: b93-32 (still being built), the plain page's server join, the old stand-ins jar path, and whether injectors 1-3 in section 2 apply after the translator falls back to Mojang's bodies. Seeing that needs a VERBOSE mixin log or a browser run, which this review was not allowed to start.
