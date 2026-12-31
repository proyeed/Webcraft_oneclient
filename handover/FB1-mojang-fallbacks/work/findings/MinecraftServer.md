# MinecraftServer

## 1. Fallback
- Class `net/minecraft/server/MinecraftServer`. Restored (browser = harness): `runServer()V` only.
- Culprit: modernfix, `modernfix-common.mixins.json:core.MinecraftServerMixin`, `trackTickTime(CallbackInfo)V`,
  `@Inject(method="runServer", at=@At(value="INVOKE", target="Lnet/minecraft/server/MinecraftServer;processPacketsAndTick(Z)V"))`.
  Error: `Callback method trackTickTime(...) failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now woven into the Mojang body (WOVEN listing): modernfix-fabric `core.MinecraftServerMixin.changeServerReference` (HEAD),
  fabric-lifecycle-events-v1 `MinecraftServerMixin.beforeSetupServer` (before `initServer`), modernfix-fabric `hookServerStarted` (`Util.getNanos` ordinal 0),
  modernfix-fabric `core.ClientMinecraftServerMixin.markServerStarted`, fabric `afterSetupServer` (before `buildServerStatus`), modernfix `trackTickTime` (before `processPacketsAndTick`),
  notenoughcrashes `client.MixinMinecraftServerClientOnly` `@Redirect` `disableIntegratedServerWriteToFileOnCrash` on `CrashReport.saveToFile` (crash block).

## 2. Why it failed on the port body
The port `runServer` (136 lines) has no tick loop: `initServer`, then `while (running && !web263FrameDriven) runServerFrame(true)`. The call
`processPacketsAndTick(Z)V` moved into the port-added `runServerFrame(Z)V` (source `port263\java\net\minecraft\server\MinecraftServer.java:830-889`). 0 targets in `runServer`.

## 3. What the port body does that Mojang's does not
- Port `runServer` (lines 758-797): the loop body is factored into `runServerFrame(boolean idleUntilNextTick)` and the shutdown `finally` into `exitServerLoop()`.
  With `web263FrameDriven` set it only runs `initServer` (+ `nextTickTimeNanos`, `statusIcon`, `status`), stores a failure in `web263InitFailed` / a throwable in `web263StartError`
  (rethrown by `startServerLoop`), skips the loop and skips `exitServerLoop`. Mojang's restored body is the full blocking loop: `processPacketsAndTick`, then
  `waitUntilNextTick()` (blocking managed wait), forever while `running`, then `stopServer`/`onServerExit` in `finally`.
- What the browser actually runs (this answers the hang question): Mojang's restored body is never executed.
  - Integrated server runs in the worker (`WebWorkerServer extends MinecraftServer`; `WebServerPump.install()` at `WebWorkerServer.java:491` sets `MinecraftServer.loopHost`).
    `MinecraftServer.spin` (line 317) hands to `WebServerPump.spin`, which calls `startServerLoop()` then `runServerFrame(false)`; later frames call `runServerFrame(false)` (`WebServerPump.java:93,319`). No server thread.
  - Translator `ownLoops(rt)` (`target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js:86119`, called at 88182 for every side) sets `MinecraftServer.web263SkipRunServer = 1`
    when `rt._engine.restored(MinecraftServer, "runServer()V")`. `startServerLoop()` (line 799) then calls `initServer()` itself and never calls `runServer()`.
    So no blocking `waitUntilNextTick` on the page or worker; the server keeps ticking through the port's `runServerFrame` (not restored, not affected).
  - `serverLoopHooks(rt,warn)` (js:86129, called at 88184 for `side==="server"` with mods) scans the restored body and replays the `(CallbackInfo)V` `handler$...` calls around the port:
    before-init handlers (changeServerReference, beforeSetupServer) before `startServerLoop`, after-init handlers (hookServerStarted, markServerStarted, afterSetupServer) after it succeeds,
    and stop-phase handlers around `exitServerLoop`. Handlers in the loop phase (`trackTickTime`) or crash block are not run: they go to `mixins.unhooked` with the warning
    "A mod's hook into the server loop did not run here". `redirect$` handlers (notenoughcrashes) are ignored; that crash block never runs in the browser anyway (port catches into `web263StartError`).
    Covered by `scripts\mod_engine\server_start.test.mjs` (tests "replays SERVER_STARTING/SERVER_STARTED ...", "reports unhooked loop ...").
- No other port method depends on the restored body: `runServerFrame`, `exitServerLoop`, `startServerLoop` are separate methods; `web263StartError`/`web263InitFailed` are only used
  on the frame-driven `runServer` path, which the skip flag replaces with an equivalent direct `initServer` call (same three fields set; exceptions propagate instead of being stashed and rethrown).
- Small ordering difference in the replay: Mojang runs `afterSetupServer` (SERVER_STARTED) before `buildServerStatus`; the replay runs it after `startServerLoop` returned (status already built).

## 4. Ruling: (a) nothing functional or perf lost in the browser; one modernfix diagnostic is inert
- No hang: the restored blocking loop is dead code (skip flag). Integrated server still ticks via `runServerFrame(false)`.
- Startup/shutdown lifecycle hooks still run through `serverLoopHooks`.
- Lost: modernfix `trackTickTime` never updates `mfix$lastTickStartTime` (initialised to `-1L` in the mixin constructor). Its only reader is `org/embeddedt/modernfix/world/IntegratedWatchdog`
  (started by `ModernFixClient.onServerStarted` when `feature.integrated_server_watchdog` is on): with a value < 0 its `run()` just sleeps 10 s and loops (`lcmp; ifge 35` else `sleep(10000)`),
  so no false "A single server tick has taken ..." reports; it only never reports a real >40 s tick. Diagnostic only, and the port body would have lost it too (no loop in `runServer`).
- Optional port plan (keeps the watchdog and lets `runServer` stay on the port body, so `ownLoops`/`serverLoopHooks` are no longer needed for it and the lifecycle handlers weave natively):
  modernfix-common `core.MinecraftServerMixin.trackTickTime`: change `method="runServer"` to `method="runServerFrame(Z)V"`, keep
  `at=@At(value="INVOKE", target="Lnet/minecraft/server/MinecraftServer;processPacketsAndTick(Z)V")`. It hits the single `this.processPacketsAndTick(sprinting)` call in `runServerFrame` (source line ~855), 1 target, once per tick.
  Before relying on that, confirm the other runServer handlers (fabric before/afterSetupServer, modernfix-fabric HEAD/`getNanos` ordinal 0, notenoughcrashes redirect of `CrashReport.saveToFile`) apply to the port body:
  the log shows only `trackTickTime` failing, and the port has `initServer`, `Util.getNanos` (first, after init), `buildServerStatus` and `CrashReport.saveToFile`. Note `afterSetupServer` would then also run in frame-driven mode only after a successful init, as now.

## 5. Evidence
- `work\h\MinecraftServer-client.txt` ([FB1 culprit]/[FB1 cause]/[result] lines).
- `work\diff\MinecraftServer.txt`: PORT `runServer` (`web263FrameDriven` checks, `runServerFrame(Z)V`, `exitServerLoop`); WOVEN `runServer` (handler order, `waitUntilNextTick`, `handler$zbc000$modernfix$trackTickTime` before `processPacketsAndTick`).
- `webcraft-b93src\port263\java\net\minecraft\server\MinecraftServer.java` lines 306-333 (`loopHost`, `spin`), 758-828 (`runServer`, `startServerLoop`), 830-902 (`runServerFrame`, `exitServerLoop`).
- `webcraft-b93src\target_teavm_263\src\main\java\net\minecraft\client\web\WebServerPump.java` lines 72-95, 319; `WebWorkerServer.java:57,491`.
- `webcraft-b93src\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js` lines 86117-86245 (`ownLoops`, `serverLoopHooks`), 88182-88184 (calls).
- `scripts\mod_engine\mixins.txt:2923-2924` (runServer listed as a mixin target).
- Mod bytes from `work\modcp-noplugin.zip`: `org/embeddedt/modernfix/common/mixin/core/MinecraftServerMixin.class` (field init `-1L`, Inject target),
  `org/embeddedt/modernfix/world/IntegratedWatchdog.class` (`run()`), `org/embeddedt/modernfix/ModernFixClient.class` (`onServerStarted` starts the watchdog),
  `org/embeddedt/modernfix/fabric/mixin/core/MinecraftServerMixin.class` (HEAD / `getNanos` ordinal 0 handlers).
