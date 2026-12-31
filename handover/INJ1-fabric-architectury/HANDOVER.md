# INJ1: real 26.3 ports for Fabric protocol-api `markAsIncompatibleIfModsAreWrong` and Architectury `onBreak`

Written 2026-12-28, about 11:25 AM PST. `I` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INJ1-fabric-architectury`, `H` = `...\webcraft-goal\handover`.
Offline only (JJ online): no browser of any kind, no CDP, no InitTest. Nothing written outside `I`, nothing copied to the Desktop. INJ2's Lithium BrainMixin/SimpleBitStorage were not touched. No injector switched off, no call skipped, no value forced: both handlers are the mods' own bytecode, unchanged; only their injector annotations were ported.

## 1. What was really going on (important for the tester)

Webcraft's `WebMixin.transform` (`webcraft-b93src\scripts\mod_engine\mixin\WebMixin.java` + `Official.java`) first applies mixins to the **port's** class bodies. When a mixin does not fit, it retries with **Mojang's** bodies for the methods that mixin names. The two "Critical" lines in every log are Mixin's own log of that **first** try. On the retry both injectors did apply in b93-32, but only by replacing Webcraft's port bodies with Mojang's (the next log line, `Mixins into ... fit Mojang's bodies, not the port's, for ...`). That costs the port's own code:
- `ServerPlayerGameMode.destroyBlock`: the port's `WebServerBlockBreakHook.onBlockBreak` call was dropped (Mojang's body has none).
- `OnlineServerEntry.extractContent` and its lambdas: the port's browser server-ping lambdas (`lambda$extractContent$N$port(J)V`, `updateServerList(J)`) were bypassed for Mojang's.

The INJ1 ports make both injectors fit the **port** bodies on the first try. Then there is no Critical line and no Mojang fallback, and the port code stays. They also still fit Mojang's bodies, in case another mixin ever makes Webcraft restore them.

## 2. 26.3 targets (javap evidence in `I\evidence\`)

Class bytes come from `webcraft-b93src\build\mod-engine\engine-classes.zip`: `X.class` is Mojang's official file and `port/X.class` is Webcraft's port. I unpacked the b93-32 page's `p-engine-classes` / `p-engine-mixins` (WCP2, `I\tools\wcp_unpack.py`) and compared them: 36,227 / 4,702 files, **0 differ** from those zips. The page's `p-engine-fabric` sha256 `D8D7182B...CCEE0B` equals `webcraft-b93src\site\engine\fabric-api.jar`, so the failing mixin is **Webcraft's own Fabric API 0.169.0+26.3**, nested `fabric-mod-protocol-api-v1-1.0.2+35b73b605d.jar`. JJ's fabric-api 0.161.0+26.2 has no protocol module.

**Item 1: `ServerSelectionList$OnlineServerEntry`** (`javap-OnlineServerEntry-mojang263.txt`, `-port263.txt`)
- The mixin wants `@ModifyArg(method="lambda$extractContent$2", at=INVOKE ServerData.setState(State)V)`.
- Mojang 26.3 has `lambda$extractContent$0/1/2()V`. `$2` does `setState(protocol==current ? SUCCESSFUL : INCOMPATIBLE)` at offset 31.
- The port renamed those to `lambda$extractContent$0$port(J)V`, `$1$port(J)V` and `$2$port(J)V`. Mojang's `$2` code is the port's **`lambda$extractContent$3()V`**: `getfield protocol; getCurrentVersion().protocolVersion(); if_icmpne -> SUCCESSFUL / INCOMPATIBLE; invokevirtual setState` at offset 68. So on port bytes no method is named `lambda$extractContent$2` (the exact error).
- **Real 26.3 target: `lambda$extractContent$3()V`** on the port, plus `lambda$extractContent$2()V` on Mojang's body.

**Item 2: `ServerPlayerGameMode.destroyBlock(BlockPos)Z`** (`javap-ServerPlayerGameMode-*.txt`, LocalVariableTable)
- At the injection point `BlockState.getBlock()` ordinal 0:
  - Mojang has `blockEntity` in slot 2 and `state` in slot 5, so Mixin sees [BlockEntity, BlockState].
  - The port has `state` in slot 2 and `blockEntity` in slot 3, so Mixin sees [BlockState, BlockEntity]. That is the LVT mismatch.
- `onBreak(BlockPos, CIR, BlockEntity, BlockState)` used `CAPTURE_FAILHARD`, which matches by slot order.
- The target is still `destroyBlock` at the same `getBlock()` call. Only the capture method has to change.

## 3. The port (one new file, no recipe edited)

`I\ports\INJ1-ports.json`, sha256 `C4CD5A196E62C2713E132390369D6710E3C4A34F54A9BA35DEB4EF34BB533854`, 17,771 bytes. It holds 2 entries in reapply.py's port format `{original, ported, length, name}`. Built by `I\tools\PortInj1.java` (ASM, annotations only) and `I\tools\mkentries.py`.

| entry | original sha256 | ported sha256 | change |
|---|---|---|---|
| Fabric API `ServerSelectionListOnlineServerEntryMixin` | `40791ECB...93568E` | `1AC3469C...47BE14` | `method` = `["lambda$extractContent$3()V", "lambda$extractContent$2()V"]`; `at` and handler unchanged |
| Architectury `MixinServerPlayerGameMode` | `9C747CA6...6E0EE3` | `9382BA93...EF86AF` | `locals=CAPTURE_FAILHARD` removed; params 2/3 get `@com.llamalad7.mixinextras.sugar.Local` (CLASS retention, as Fabric API's own ServerPlayerGameModeMixin does on the same method); descriptor, param order and body unchanged |

Build line: `I\tools\build.ps1 -kind lithium|plain` runs B32's exact recipe dirs through `I\tools\build22-inj1.py`. That file is a copy of `SRC3\tools\build22.py` whose only change adds `I\ports` to `B93_EXTRA_PORTS`. To fold it into the next build, add `H\INJ1-fabric-architectury\ports` to that list.

## 4. Proof

**Offline WebMixin harness** (`I\tools\Harness.java`, `run.cmd`, `prep.py`) runs Webcraft's own `WebMixin.transform` on the JVM. It uses the b93 `mixin-classes.zip` (the same Sponge Mixin 0.8.7, MixinExtras 0.5.5 and Official fallback as the page), the b93 engine port and official bytes, and the mod files with all 646 b93-32 port entries applied. Logs are in `I\logs`, woven classes are in `I\evidence\javap-woven-*.txt`.

| run | result |
|---|---|
| base client (protocol + PolyPlus + betterscreens configs) | `Mixin apply for mod fabric-mod-protocol-api-v1 failed ... could not find any targets matching 'lambda$extractContent$2'`, then `restored=[extractContent..., lambda$extractContent$0/1/2()V]`. This reproduces the browser lines. |
| base server (fabric-events-interaction, collective, architectury) | `Critical injection failure: LVT in ...destroyBlock ... Expected [BlockEntity, BlockState] Found [BlockState, BlockEntity]`, then `restored=[destroyBlock(...)Z]`. The woven destroyBlock has **no** `WebServerBlockBreakHook` call. |
| INJ1 client | first try: `Mixing ServerSelectionListOnlineServerEntryMixin ...`, `restored=null`. Port `lambda$extractContent$3()V` offset 34 calls `modify$...$markAsIncompatibleIfModsAreWrong`. Port ping lambdas kept. |
| INJ1 server | first try: `Mixing MixinServerPlayerGameMode ...`, `restored=null`. Port destroyBlock offset 63 calls `handler$...$architectury$onBreak` with `aload_3` (BlockEntity) and `aload_2` (BlockState). `WebServerBlockBreakHook.onBlockBreak` is kept at offset 156, and Fabric's breakBlock/onBlockBroken handlers apply too. |
| INJ1 on Mojang bodies (`-Dinj1.official=true`) | both apply. Protocol hits `lambda$extractContent$2()V`. onBreak gets `aload_2` (BlockEntity) and `aload 5` (BlockState). |

The `failures=1` in every run is an unrelated prepare miss: PolyPlus `compat.oneconfig.MixinEventManager` (client) and Collective `AbstractFurnaceBlockEntityMixin` (server), both harness-only for lack of OneConfig and a running loader.

**Page builds** (`I\logs\build-*.log`):

| | lithium | plain |
|---|---|---|
| file | `I\build\webcraft-v31-preview-b93-32-inj1-lithium.html` | `I\build\webcraft-v31-preview-b93-32-inj1.html` |
| sha256 | `3A2B8C860BC7E8B461814004500029C6E8AF4B2B32104EF54E94F6C2E908D5F5` | `B90A698F6B656F7BCEE2C53404E6C955A9509C6A86AE3FF30B541D64146AC992` |
| ok / FAIL / skip | **310 / 0 / 1** (only `S1-023-remap-scan-indexof`, the known skip) | **310 / 0 / 1** (same) |
| recipe lines vs b93-32 | 0 differ (every anchor match count identical, incl. all `exact x1`) | 0 differ |
| ports | 648 (b93-32: 646); both INJ1 names found once each in the translator's port table | 648 / 2 found |
| syntax | `syntax check: ok 11 scripts` | same |

## 5. What a browser test should see (Console)

Client page start (lobby or server list):
- `[mods] Applied source compatibility port: Fabric API fabric-mod-protocol-api-v1 (Webcraft 0.169.0+26.3): ServerSelectionListOnlineServerEntryMixin.markAsIncompatibleIfModsAreWrong @ModifyArg retargeted to the 26.3 port lambda$extractContent$3()V (Mojang lambda$extractContent$2()V kept as 2nd selector); same handler (INJ1)`
- **0** lines containing `could not find any targets matching 'lambda$extractContent$2'`, and 0 lines with `Mixin apply for mod fabric-mod-protocol-api-v1 failed`.
- **0** lines `Mixins into net/minecraft/client/gui/screens/multiplayer/ServerSelectionList$OnlineServerEntry fit Mojang's bodies`. If PolyPlus's own mixin asks for Mojang's bodies, this line may stay. The protocol injector still applies then (2nd selector), with no Critical line.

Server worker (singleplayer/LAN host or any integrated server start):
- `[mods] Applied source compatibility port: Architectury: MixinServerPlayerGameMode.onBreak captures BlockEntity/BlockState with MixinExtras @Local (26.3 port destroyBlock keeps them in slots 3/2, so CAPTURE_FAILHARD order no longer fits); same handler, BlockEvent.BREAK fires (INJ1)`
- **0** lines `Critical injection failure: LVT in net/minecraft/server/level/ServerPlayerGameMode::destroyBlock`, and 0 `Mixins into net/minecraft/server/level/ServerPlayerGameMode fit Mojang's bodies ... destroyBlock`.
- Functional check: in a world, breaking a block still works and drops items. Architectury's `BlockEvent.BREAK` listeners (e.g. mods built on Architectury) fire on block break.
- `errdiff` will not show the removals (it only compares with the previous build), so grep for the strings above directly.

## 6. Not checked, risks

- No browser run (JJ online). The harness runs Webcraft's own Mixin code on the JVM, not in the translator. The JS-side weave and cache are unproven until a browser test.
- Harness `changed()` is computed from body differences. The page reads its list from `engine-table.json`. This only matters for the base runs, which matched the browser lines anyway.
- PolyPlus's `mixins.polyplus.json` plugin needs a live Fabric Loader. In the harness (both with and without the plugin) PolyPlus's `MixinOnlineServerEntry` did not take part, so its interplay is browser-only.
- Not combined with INJ2's Lithium ports. They touch other classes, so no overlap is expected.
