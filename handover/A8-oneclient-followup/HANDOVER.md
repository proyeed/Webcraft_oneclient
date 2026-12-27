# A8: OneClient screens follow-up (item it_e24fadb5) - hand-over

**Current result (2026-12-26 15:30 PST):** all four PolyPlus gaps are closed, with static checks only (no browser tests while JJ is online).
- KEYSYM: ported in 2 classes.
- RealmsCompat links: ported.
- `Window.getRefreshRate`: covered by the world-loading task's recipe 030.
- The Realms code paths are proven never to run in Webcraft.
The Realms buttons PolyPlus showed in Webcraft (a click threw a ClassCastException) are fixed in the engine: `allowsRealms()` answers false (beta.70 recipe 170 + beta.88 patch, section 3). The a7s3 140-jar proof stays queued (section 4).

Everything before this item: `handover\A7-oneclient-v31-screens\HANDOVER.md` (and `TO-OVERFLOW.md` there). Budget 240 min from 14:00 PST, due about 18:00. Paths: WORK = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`, OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## 1. The four PolyPlus gaps from A7 (a7i's RefCheck3 list, `WORK\a7tools\a7i\REPORT.md` lines 119-125)
| # | Class / method | 26.2 member it uses | Status |
|---|---|---|---|
| 1 | `client/gui/OnboardingKeyCapture.capture(I)` | `InputConstants$Type.KEYSYM` | **ported** (a8a, section 1b) |
| 2 | `client/gui/screens/settings/KeyBindsPlatform.chordIds(KeyMapping)` (existing port `WORK\ports\A2-KeyBindsPlatform.json`) | `InputConstants$Type.KEYSYM` | **ported** (a8a, section 1b) |
| 3 | `client/utils/ClientPlatform.monitorRefreshRate` | `Window.getRefreshRate()I` | **covered, no new port** (section 2) |
| 4 | `client/gui/screens/realms/RealmsCompat` confirmLink / renew (existing entry `WORK\ports\A7-PolyPlus-RealmsCompat.json`) | `ConfirmLinkScreen.confirmLinkNow(Screen,String)`, `ConfirmLinkScreen(BooleanConsumer,String,Z)`, `CommonLinks.extendRealms(String,UUID,Z)String` | **ported** (a8a, section 1b) |

### 1b. Ports (sub-agent a8a, `WORK\a7tools\a8a\REPORT.md`; tools `A8aPort.java`, `KeyFlowCheck.java`, `CallerScan.java`). ASM BasicVerifier passes; RefCheck3 shows no KEYSYM or 26.2 Realms-link reference left.
- **`OnboardingKeyCapture.capture(I)`** -> new `WORK\ports\A8-PolyPlus-OnboardingKeyCapture.json`.
  - Its callers pass GLFW codes: Webcraft's ported `ComposeScreen.keyPressed` converts with `GlfwKeys.key(event.key())` before `handleKeyPressed`. So the Escape check `== 256` was already right.
  - `KEYSYM.getOrCreate(code)` (at run time Webcraft's alias to KEYBOARD, which is keyed by SDL scancode, so the wrong key) is now `GlfwKeys.displayKey(code)` = `KEYBOARD.getOrCreate(sdl scancode)`.
  - The pending callback then does `KeyMapping.setKey` / `resetMapping` / `options.save` (the same sequence as vanilla 26.3's key-binds screen). So the onboarding toggle binds to the real 26.3 key, the one `KeyboardHandler` matches through `InputConstants.getKey(event)`, and it shows the right name.
- **`KeyBindsPlatform.chordIds(KeyMapping)`** -> written into `WORK\ports\A2-KeyBindsPlatform.json` on top of its A2 port (an A8- file for the same class would never load: `tools\reapply.py` keeps the first entry by name). Backup: `WORK\a7tools\a8a\A2-KeyBindsPlatform.bak`.
  - The value at offset 220 is a OneConfig key code, which is GLFW in Webcraft (the OneConfig rebind port records `GlfwKeys.key`).
  - It is now `GlfwKeys.displayKey(code).getName()`, so the ids match the 26.3 names `keyLabel` and the modifier names (`key.keyboard.left.control` ...) use.
  - Mouse ids are unchanged: they are already 26.3 numbers.
- **`RealmsCompat`** -> written into `WORK\ports\A7-PolyPlus-RealmsCompat.json` on top of a7i's openUri port. Backup: `WORK\a7tools\a8a\A7-PolyPlus-RealmsCompat.bak`.
  - `confirmLink(Screen,String)` calls `ConfirmLinkScreen.confirmLinkNow(Screen, URI.create(link))`. Its only callers are `RealmsShellScreen.openNews` and `openNotice`.
  - `renew` calls 26.3 `CommonLinks.extendRealms(String, UUID, ExtensionReference)` -> URI. The 26.2 boolean maps as `expiredTrial ? EXPIRED_TRIAL : EXPIRED_REALM`, the same `&ref=expiredTrial` / `&ref=expiredRealm` link as 26.2. It uses `ConfirmLinkScreen(BooleanConsumer, URI, boolean)`.
  - The two stack-map frames in renew were written by hand. They were checked with `javap -v`, but no full verifier run was possible without the realmsclient classes.
- Shortcut (a8a): a GLFW code with no SDL entry in `GlfwKeys` (for example F25) becomes `InputConstants.UNKNOWN`. Every standard key is in the table.

## 2. Window.getRefreshRate (reused fix)
- The world-loading task found the removal first (`handover\E-world-stall\HANDOVER.md` line 23: "26.2 `Window.getRefreshRate()I` - removed; frame failure in E-r2 ... Callers: CWB, PolyCompose, PolyPlus, UniLib"). Its recipe 030 adds the 26.2 member back for mod code.
- The pinned copy in my build, `WORK\pinned\030-accessor-ifaces.E4-1838.json`, defines it as `Window.getRefreshRate()I` = `findBestMonitor().currentMode().getRefreshRate()F`, truncated to int (0 if no monitor or mode). That is the same value 26.2 returned from the monitor's current video mode. A2's hand-over (`handover\A2-oneclient-lobby\HANDOVER.md` line 17) records the run that read it: probe b1, `refreshRate 60` from the monitor.
- So `ClientPlatform.monitorRefreshRate` resolves at run time in every `a4-build-c6.py` build (030 is always in). RefCheck3 flagged it only because it reads class files, not recipe-added members. No port needed.
- The sibling `SettingsPlatform` reads `VideoMode.getRefreshRate()`, which is a different class, and 26.3 returns a float there. It was ported in A7 into `WORK\ports\A-SettingsPlatform.json`.

## 3. Realms in Webcraft: never-runs proof, and an open decision
**Proof that no other RealmsCompat / RealmsCompatKt method runs** (a8a REPORT section 2c, code citations there):
1. Webcraft ships no `com/mojang/realmsclient` classes: none in the 26.3 engine class list `WORK\x\eng70all.txt`. Log: `WORK\logs\a7s2.log` lines 409-411 (`@Mixin target com.mojang.realmsclient.RealmsMainScreen was not found`).
2. Every other RealmsCompat method takes or builds a realmsclient type: RealmsServer, RealmsClient, PendingInvite and the rest. `RealmsShellScreen` is the only caller of confirmLink and renew. It is built only in `RealmsRoutes.route`, and only when the screen being opened is a `RealmsMainScreen`.
3. Only two places create a `RealmsMainScreen`: `LobbyShell.openRealms` and the main menu's Realms button lambda. Both cast it to `Screen` first. Webcraft soft-stubs the missing class, and the cast fails: `WORK\logs\a7x3.log` lines 1835-1836, after `STEP ['click', 657, 62]`: `Soft-stubbing unknown class: com/mojang/realmsclient/RealmsMainScreen`, then `Compose scene for PolyPlusLobbyScreen failed and has been discarded ... ClassCastException: com/mojang/realmsclient/RealmsMainScreen cannot be cast to net/minecraft/client/gui/screens/Screen`.
4. So RealmsShellScreen, and everything in RealmsCompat past it, can never run in Webcraft. Outside Realms, RealmsCompat does nothing else.

**Engine fix (conductor ruling 15:05: "do your recommendation, as a Webcraft engine fix"):**
- Change: `Minecraft.allowsRealms()Z` answers **false** in Webcraft, because Webcraft ships no Realms client. It goes through Webcraft's own engine `replace()` (engine callers) and `answer()` (translated mod callers), the mechanism of A3 092.
  - Nothing else changes: `userProperties()`, its flags, `allowsMultiplayer()`, `allowsChat()` / chat and `multiplayerBan()`.
  - No mod class, mixin or injector is changed or switched off. PolyPlus hides Realms through its own `realmsSupported()` check, as on desktop for a player without Realms.
- **Why allowsRealms() and not the REALMS_ALLOWED flag:** Webcraft's offline `UserApiService.OFFLINE_PROPERTIES` (`target_teavm_263/src/main/java/com/mojang/authlib/minecraft/UserApiService.java:37-38`) carries REALMS_ALLOWED. NoChatRestrictions, which is in the 140 set, rebuilds the properties at `Minecraft.userProperties()` RETURN (`MixinMinecraft.onGetUserProperties`) through `WrappedUserProperties.of`. That builder adds CHAT_ALLOWED, SERVERS_ALLOWED, **REALMS_ALLOWED**, FRIENDS_ENABLED and ACCEPT_FRIEND_INVITES. So clearing the flag in Webcraft's offline properties would not hide Realms at 140 jars. The fix also leaves every user property exactly as it was (ruling condition 2).
- **beta.70 recipe:** `WORK\recipes\170-A8-realms-not-shipped.json`, made by `WORK\tools\make_170.py`.
  - It uses the same anchor as 092/094 and is added to `WORK\a4-build-c6.py` after 094.
  - Static checks: the anchor occurs once in beta.70's `js_translator.js`; `node --check` of the block passes.
  - Log lines: `[mods] A8: Minecraft.allowsRealms() is Webcraft's: false ...`, and the first call `[mods] A8: Minecraft.allowsRealms() answers false ...`.
- **beta.88 patch:** `170-A8-realms-not-shipped.beta88.patch` (this folder, made by `WORK\tools\make_170_b88.py`). It inserts the same block in readable source before `const MC_C="net/minecraft/client/Minecraft",MC_RT=...` in `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js`.
  - Checks: **`git apply --check --cached` clean on 13d9d33** (`C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src`, index = 13d9d33; its unrelated working-tree edit was not touched), and `node --check` of the patched 13d9d33 translator passes.
  - Variant for B88's integration branch `b88-source` (HEAD d4195d9, where A3/A6 sit on the same line): `170-A8-realms-not-shipped.beta88-on-d4195d9.patch`, `git apply --check --cached` clean there.
- **Every caller of allowsRealms()** (byte scan of all 26.3 engine classes `WORK\x\eng70all` + Webcraft port classes `WORK\x\eng70port`, and every class in the 140 jars including nested jars):
  - 26.3 engine: none besides `Minecraft.allowsRealms()` itself (Mojang's and Webcraft's port `Minecraft`). Vanilla's title screen: Mojang's 26.3 `TitleScreen.createNormalMenuOptions` builds the Realms button (`menu.online`, lambda$4 -> `new RealmsMainScreen`) without asking allowsRealms(). **Webcraft's port `TitleScreen` has no Realms button at all** (no `menu.online` / `RealmsMainScreen` in its bytecode), so the vanilla title screen shows no Realms button before or after.
  - 140 jars: only PolyPlus `PolyPlusMainMenuConfig.realmsSupported()`. Through it: `LobbyRealms.getVisible()` (the lobby Realms group, also needs signed in), the server list's Realms icon (657,62), and the main-menu and Multiplayer-page Realms buttons (a8a REPORT 2c). All of these hide.
  - REALMS_ALLOWED readers other than allowsRealms(): NoChatRestrictions `WrappedUserProperties` (copies it, above). Unchanged.
## 4. a7s3: the 140-jar server-list proof (queued, runs only when the conductor says tests resume)
1. Check M1's server and relay answer: `Test-NetConnection 127.0.0.1 -Port 25599` and `-Port 8765`.
2. Build: `python WORK\a4-build-c6.py a7b4 --s3` -> `OUT\A2-a7b4.html` (now includes recipe 170). This is the A7 port set plus A8's three ports (A8-PolyPlus-OnboardingKeyCapture, and A2-KeyBindsPlatform and A7-PolyPlus-RealmsCompat updated in place). The PolyCompose accessor ports stay in `WORK\ports-a7-hold\` for E9.
3. Steps and chain: `python WORK\tools\setup_a7s.py a7s3 --all A2-a7b4.html`. It writes `steps-a7s3.json` (Realms check first: shot `header` plus hover shots at 657/683/709 - expected: no Realms icon, Refresh moved from 683 to 657, Sort from 709 to 683, nothing else in the header moved; then Refresh clicked at 657, edit + rename, add "Delete Me" + delete via (589,364), direct connect localhost:25599, join, Respawn, Escape, Disconnect) and `steps-chain-a7s3.json` (DUMP_MIXINS on, filtered to the OneClient family).
4. Run: `python WORK\fair_chain2.py WORK\steps-chain-a7s3.json`, as a background job so its end wakes the chat.
5. Read: `python WORK\tools\a7_leftouts.py WORK\logs\a7s3.log` (the VERBOSE left-out / pruned / translation-error table). Then the counts ("is not for mods", "frame attempt N failed", "Ticking entity", "Client disconnected") and the shots `WORK\shots\a7s3-*.png`. Also check: the log has `[mods] A8: Minecraft.allowsRealms() is Webcraft's: false`; the lobby shows no Realms group; no `Soft-stubbing unknown class: com/mojang/realmsclient` line; the server join still works (allowsMultiplayer unchanged). Write `ready-server-list-140.txt` in this folder only if every step draws.
