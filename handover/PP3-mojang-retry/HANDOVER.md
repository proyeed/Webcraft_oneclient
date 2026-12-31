# PP3: PolyPlus's Mojang auth retry in b93-21, cause and real port (item it_19101c68)

Written 2026-12-27 at about 6:25 PM PST. `P` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PP3-mojang-retry`.
- Nothing under `C:\Users\JJ\Desktop` or in another chat's folder was changed, and no Desktop preview was built.
- The MSA1 relay (python pid 31528) was left running and untouched.
- No Microsoft sign-in was attempted.
- PolyPlus's coroutine and HTTP threading (the render thread) was not touched; per the ruling it belongs to another chat.

## Result (140 jars, not signed in, run r3)
In the 5 minutes after PolyPlus consent: **`Mojang rejected this session ...` 1**, **`Failed to authenticate with Mojang` 0**, `Reconnecting to PolyPlus WebSocket` 0, and Polyfrost `account/login` posts 0. PolyPlus then stops asking Mojang, as desktop offline PolyPlus does. Table in section 4.

## 1. Why PP2 (360-363 in b93-21) missed
- **All five PP2 entries applied.** `handover\CR1-lobby-crash\p21L\build.log` lists `PP2-360`, `-361-session-join`, `-361-token-per-account`, `-362` and `-363`, each `exact x1`.
- **The T21 run still failed.** `handover\T21-b93-21-test\logs\t21a.console.log` has 123 lines of `[mod:mod] Failed to authenticate with Mojang [java/lang/SecurityException: net/minecraft/server/Services.sessionService is not for mods]`, 39 of them in the 5 minutes after consent. It also has 51 reconnect attempts (12 in those 5 minutes, at PolyPlus's own back-off of 585 ms, 1.5 s, 3.2 s ... 54 s), and 0 `[PP2]` lines.
  - **Call site** (javap of `PolyAuthorization.authorizeSessionService`): `Minecraft.getInstance().services().sessionService().joinServer(uuid, token, serverId)`.
  - **How PolyPlus reacts to the exception:** an `InvalidCredentialsException` logs "Mojang rejected this session ...", remembers the token and stops. Any other `Exception` logs "Failed to authenticate", returns false, and the next caller retries.
- **Cause 1: 362's override is reached but finds nothing to return.**
  - The translator's `compile()` checks the override map before the engine gate, so the override does run. 362's body only returns `rt._pp2SessionService()`, which recipe 361 was supposed to set from the bridge's `(ot=>{...})` block.
  - Probe d3 showed `typeof rt._pp2SessionService === "undefined"`. The override then threw its own fallback, which has the same text as the old gate.
- **Cause 2: the bridge block never runs for the mods' runtime.** That block is the one that registers `MinecraftSessionService` and `SessionService`.
  - Probes d5 (b93-21-lithium) and d6 (b93-20-lithium, which has no PP2) both show the same state: `rt.nativeClasses` and `__bridgeCtx.nativeDefs` contain `net/minecraft/client/User` but neither session interface, and `__bridgeCtx._materializeLazyMc` (set at the end of that block) is `undefined`.
  - So 361's `joinServer` and the old "Direct session joinServer blocked" native never existed in the runtime. A mod's `SessionService` reference resolves to a translator soft stub (`Soft-stubbing unknown class: com/mojang/authlib/minecraft/SessionService`), and a method call on that stub returns without doing anything.
  - My first 385 (run r1, now superseded) showed exactly this. It returned the bridge context's object: 0 auth errors, but PolyPlus went on to 27 `account/login` posts because `joinServer` silently did nothing. That path is dropped (section 3).

## 2. The fix: recipe 385 (only recipe in this item; 386-389 not needed)
`P\recipes\385-PP3-mod-session-service.json` targets `jvm:js_translator.js`. It anchors on 362's inserted override function, `exact x1`, and replaces it. The source is `P\src\385-mod-session-service.js` and the JSON generator is `P\tools\mk385.py`.

When a mod calls `Services.sessionService()`, the override registers a narrow session service, once, **in the calling runtime `e`** (the runtime the translator passes to the override):
- **Interfaces.** `com/mojang/authlib/minecraft/MinecraftSessionService` and `SessionService` (which extends `MinecraftSessionService`) are registered as native interfaces with `fallbackOnly`. They are resolvable for mods the way `User` is, through the runtime's native classes. Reflection, `defineClass`, MethodHandle and Unsafe access stay blocked by the unchanged class and member guards (`ch`/`Pn`/`fh` and the vault's `isProtectedMember`).
- **Implementation class** `webcraft/pp3/ModSessionService`. It has exactly three methods (the offline test checks this):
  - `joinServer(UUID, String token, String serverId)`. Not signed in (`__webcraftAuthVault.getPublicProfile().linked` false): it throws `InvalidCredentialsException("Not signed in with a Microsoft account (Webcraft offline profile)")`, which is a desktop offline account's result. Signed in: it is 361's logic, ported to the calling runtime. It calls `__webcraftAuthVault.joinServerRaw(serverId, uuid)` (vaulted UUID only, 6 per 10 s, serverId `^[A-Za-z0-9_-]{1,64}$`; the token argument is never read). It waits by parking the calling background fiber (`e._bgActiveFiber._retryInvoke`, `e._bgYieldWait(record, 1000)`, `e._bgNotifyObject`), with `__waits` set and a 30 s real-time deadline. Mojang 401/403 gives `InvalidCredentialsException`, and anything else gives `AuthenticationUnavailableException`. On the main thread it throws `AuthenticationUnavailableException` at once and does not wait.
  - `hasJoinedServer` and `fetchProfile` return `null`.
  - Nothing else is defined.
- **Exception classes.** `com/mojang/authlib/exceptions/AuthenticationException` (extends `java/lang/Exception`), `InvalidCredentialsException` and `AuthenticationUnavailableException` (both extend `AuthenticationException`) are registered `fallbackOnly`. All exceptions are made with `e.makeException`, so their class identity is the mods' runtime.
  - Without this, r2 showed `InvalidCredentialsException` as a soft stub whose superclass is Object, so a `catch (Exception)` would miss it.
  - In r3 the probe reads `isInstanceOf InvalidCredentialsException / AuthenticationException / java/lang/Exception` = true / true / true, and `getMessage` returns the text above.
- **Logging and secrets.**
  - The only log lines are two one-time `[PP3]` info lines, plus `[PP3] session join ok/failed` with HTTP status and serverId length (signed in only).
  - No token, session id or vault value is read, passed to mod code, or logged. The offline test checks that the token argument never reaches the vault or a log.
  - The vault (`webcraft-auth-vault-v1`) is unchanged; it already has PP2's `joinServerRaw`.
- **PP2's bridge code (361) is still in the page but never runs**, because its block does not run for this runtime. Its `um()` token-per-account change and 363's Polyfrost forward are not affected.

## 3. Checks
- **Apply:** `python P\tools\apply_pp3.py P\build\b93-21-lithium-orig.html P\build\pp3c-b93-21-lithium.html P\recipes\385-PP3-mod-session-service.json` printed `ok PP3-385-mod-session-service jvm:js_translator.js exact x1` and `syntax js_translator ok` (KiroCrew.exe `--check`). It wrote 135,196,790 bytes, sha256 `69FD3A4F13C28A81EED0A5BFF1EFB4A06CC26C9A3A83E1E21536393A9FF76FB8`. The input is a byte copy of the Desktop `webcraft-v31-preview-b93-21-lithium.html`. Hashes and the cache key are refreshed (wc.py).
- **Offline test** `P\tools\t_pp3.js` runs on the code cut from the BUILT translator: **15/15 ALL PASS** (`P\work\t_pp3.txt`). It covers:
  - registration in the calling runtime, `fallbackOnly`, and the three-method surface;
  - the `__waits` flag, offline `InvalidCredentials`, null lookups, and the singleton;
  - main thread gives `AuthenticationUnavailable` without waiting;
  - the fiber park, notify and retry path ends in a join;
  - serverId and UUID reach the vault and the token does not;
  - 403 gives `InvalidCredentials`, 429 gives `AuthenticationUnavailable`, and no token appears in any log.
- **Subset probes** (6 jars, headless): d7 (first 385 version) and d8 (final). The returned object is `webcraft/pp3/ModSessionService`. `joinServer` through both interfaces throws `InvalidCredentialsException`, and `hasJoinedServer`/`fetchProfile` return `null`.
- **Superseded:** `P\superseded\pp3-b93-21-lithium-385a.html` is the soft-stub build from the first 385, kept only as r1's input. `build\pp3b-...` is r2's input (385 without the exception classes).

## 4. Browser proof (r3, final build)
- **Setup.** `P\build\pp3c-b93-21-lithium.html`, with all 140 jars from `OneClient_Decompile\input_mods` plus `P1-preview\webcraft-awt-standins.jar` (141 seeded). Headed Chrome on the real GPU, with its own `--user-data-dir` `P\prof-r3`, clean and deleted after the run. The harness was copied from T21 into `P\tools` (`p4go.py` -> `watch.py` [exit / crash / 300 s silence] -> `locked.py` -> `p4-run.py`).
- **Lock.** `locks\lock-events.log`: `18:08:43 took browser.lock ... r3 pid=18616 (RAM 12.0 GB)`, `18:18:16 released`. r2 used slot 2 from 17:53:16 to 18:02:57.
- **Steps.** Lobby (`PolyPlusLobbyScreen`) at 254.1 s, then Agree / Skip setup / Skip tour, consent at 259.6 s, then `stay:300` in the lobby and the probe. rc=0, no crash, errors 65 (r1 also had 65).
- **Logs.** `P\logs\r3.console.log` and `r3.stdout`; screenshots `P\shots\r3-*.png`.

| 5 min after consent | T21 t21a (b93-21-lithium) | r3 (385) |
|---|---|---|
| `Failed to authenticate with Mojang` | 39 | **0** |
| `Mojang rejected this session (offline account or expired token); PolyPlus sign-in waits for a new one` | 0 | **1** (at 267.9 s, right after the one-time `[PP3] SessionService.joinServer: not signed in ...`) |
| `Reconnecting to PolyPlus WebSocket ... (attempt N)` | 12 | **0** |
| Polyfrost `account/login?server_id=...` attempts | 27 | **0** |
| `Services.sessionService is not for mods` | 34 | **0** |
| `PolyAuthorization$SessionRejectedException: Mojang rejected the current session` | 0 | 22 |
| `[auth-vault] Blocked bridge_read (User.getAccessToken): redacted` | 34 | 79 |

- **After the one rejection, PolyPlus never calls `joinServer` again.** Its callers get `SessionRejectedException` from PolyPlus's own `isSessionRejected()` check, so Mojang is not contacted. That is desktop PolyPlus's offline path.
  - The friends, requests, blocked-players and account-status refresh fails every 61 s (328.8, 389.1, 452.0, 513.5, 573.9 s): 5 lines each time.
  - Player cosmetics failed twice at 269.4 s.
- **The `User.getAccessToken` reads (about 16 per minute) are PolyPlus comparing the current token with the rejected one.** Webcraft logs each read as redacted.
- r2 (first 385 version) gave the same counts: 1 / 0 / 0 / 0 / 0 / 22 / 80.

## 5. Other session-service users (ruling point 3)
- **Ported callers:** VanillaHUD (tab-list profile lookup), wWaypoints (shared-face lookup), Collective (player-head lookup), and PolyPlus `LocalAccountSkin`, `SessionRefresh`, `AccountSwitch` and `LobbyFriends$fetch$1`. All call `Services.sessionService()` and then `fetchProfile`/`joinServer`.
  - Before (t21a), the `sessionService()` call threw `SecurityException ... is not for mods`.
  - Now `fetchProfile` returns `null`. Desktop authlib's `fetchProfile` is `@Nullable` and returns null when the lookup fails, which is what an offline client gets.
- **No new error in r3** from these mods, compared with t21a over the whole run. The only matching warnings or errors in r3 were there before:
  - `OneConfig/wWaypoints-Compat ... 'singleWaypointDefaults' not found` (17 times; t21a had 81 over a longer run);
  - VanillaHUD's `tablist_uuids.json` fetch blocked by the offline sandbox (1);
  - the soft-stub warnings for `com/mojang/authlib/services/ServicesKeySet`, `GameProfileRepository`, `MinecraftProfileTexture$Type`, `services/FriendsService` and `services/response/PresenceResponse`, all also in r1 and t21a.
- t21a's `wwaypoints/vanillahud/collective` error lines are mod-list lines inside reports; r3 has none.
- `com/mojang/authlib/minecraft/SessionService` is no longer soft-stubbed (0 lines in r3).

## 6. Files and runs
- `P\recipes\385-PP3-mod-session-service.json` is the recipe to fold in. It goes after `PP2-polyplus-login\recipes` (it anchors on 362's text) on both build lines. The plain line was not checked here; its 362 text is the same recipe.
- Tools in `P\tools`: `apply_pp3.py` (exact-anchor applier on a built page), `mk385.py`, `t_pp3.js`, `dump.py`, and the probes `probe-pp3.js`, `probe-pp3b.js`, `probe-pp3d.js`, `probe-pp3e.js`, `probe-pp3f.js`, `probe-anyscreen.js`. Also `pp-subset.json` (6 jars; the mods themselves show `WebModErrorsScreen`, but the runtime and bridge load, which is enough for probes), plus the T21 harness.
- Runs:
  - d1: no jars, so no runtime; not usable.
  - d2: stopped by me. Its lock line `d2 pid=6648` was removed by me and logged.
  - d3-d8: subset probes.
  - r1: soft-stub 385, superseded.
  - r2 and r3: 140 jars.
- All runs went through `locked.py` at 7 GB or more free. Only the harness's own Chrome was started and closed. The `browser3.lock` line `d2 pid=9964` from 18:09 is another task's run, not mine.

## 7. Not done, risks
- **The signed-in path was only tested offline (t_pp3), not in a browser.** PolyPlus's auth runs on the render thread (`... was started on the render thread`), so signed in it would get `AuthenticationUnavailableException` until the threading item lands. PolyPlus would then log "Failed to authenticate" per call. That is the other chat's item.
- The bridge's `(ot=>{...})` block still does not run for the mods' runtime, so its other registrations (for example `AccountProfileKeyPairManager` and the lazy-MC materializer) are absent in b93-20 and b93-21 alike. I only replaced the session-service part. Why the block does not run was not traced.
- The plain b93-21 line was not built or run; only the Lithium copy was tested.
