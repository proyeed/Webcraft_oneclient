# Joining a server from the OneClient lobby: SecurityException "ReportEnvironment.thirdParty is not for mods" (A3, 2026-12-25 22:35 PST)

## Repro
- Build: `OUT\A2-a3m2.html`. Jars: the 6-jar set `WORK\webcraft-A2\a-pp6.json`. Steps: `WORK\webcraft-A2\steps-m2.json`. Relay: `RELAY_URL=ws://127.0.0.1:8765/socket/` (M1's offline 26.3 server at 127.0.0.1:25599 behind it). The same failure appeared in a3m1 on `OUT\A2-a3c3.html`.
- Lobby, then **All servers**, then **Add server**. Name "Webcraft Test", then Ctrl+A and "Relay Test", then the relay URL, then Enter. This saves "Relay Test" and the lobby panel shows it with "Checking status..." and **Play** (`shots\a3m2-add3.png`).
- Clicking **Play** (872,599) logs `[mod:PolyPlus/Lobby] Depart`, then
  `frame attempt N failed ... java.lang.SecurityException: net/minecraft/client/multiplayer/chat/report/ReportEnvironment.thirdParty is not for mods`
  (`logs\a3m2.log` line 1405, `logs\a3m1.log` line 1396). The screen turns white (`shots\a3m1-join2.png`) and stays that way. No connection reaches the relay.

## Cause
- PolyPlus 2.4.1 `mixin.client.MixinConnectScreen` adds two `@Inject(HEAD)` handlers and one `@WrapWithCondition` (on `Minecraft.disconnectWithProgressScreen(Z)V`) to the static `ConnectScreen.startConnecting(Screen, Minecraft, ServerAddress, ServerData, boolean, TransferState)`.
- Because a mod mixes into that method, Webcraft runs Mojang's 26.3 body of `startConnecting` as translated mod code. That body calls `ReportEnvironment.thirdParty(String)`. For mod code, Webcraft's translator answers that engine member with a thrower: `js_translator.js` `compile()`, `if(0==(1&a))return ...za(i.name+"."+l.name)`, and the member table marks it `blocked`.
- This is the same pattern as A's `Gui.addInitialScreens` / `Minecraft.multiplayerBan()` case (`PortRemoveInjector` / `PortInitialScreens`). There, the PolyPlus hook moved off the method so it kept Webcraft's own body.

## Tried
- `WORK\webcraft-A2\recipes-dropped\090-A3-unexported-static-bytecode.json`: run Mojang bytecode for unexported static engine methods. It never fired (the engine method def carries no bytecode), and that path would also loosen a member Webcraft marks blocked. **Dropped; not in any build.**

## Options (a decision is needed)
1. Port PolyPlus: take the three handlers off `startConnecting` (so it keeps Webcraft's body). Redirect PolyPlus's 6 own `ConnectScreen.startConnecting` call sites (PolyPlusMainMenuScreen, LobbyShell, DisconnectedShellScreen, SessionRefresh, P2PSessionManager, PartyJoin) to a stand-in helper that runs the same HEAD logic first: the cancel while PolyPlus's ConnectingScreen is up, `ConnectionTarget.note`, `SessionRefresh.onConnectStarted`, and the recent-servers record. Limits: vanilla callers of `startConnecting` (vanilla multiplayer screens, which OneClient routes into its shells) would not get the hooks. The `holdForJoin` lobby-scene hold during `disconnectWithProgressScreen` has no clean call site outside the method.
2. A Webcraft runtime change so mod-translated vanilla bodies can call `ReportEnvironment.thirdParty` (it only builds a record from the server address; it is not in Webcraft's auth class or auth member lists). This touches Webcraft's own blocked-member table, so its owner or the conductor has to approve it.
