# B7: preview b90-7 = b90-6 with C8's beta.90 C2ME MixinChunkBuilder port (item it_961cad4d)

Written 2026-12-27 about 8:05 AM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B7-b90-7`, `B6` = `...\handover\B6-b90-6`.
**Static checks only. b90-7 has not run in a browser** (JJ is online and tests himself).

## Files (Desktop, new; b90-1..b90-6 untouched)

| file | bytes | sha256 |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-7.html` | 134,799,404 | `F7CC0C5ED451283DC46454A4330996AB339C192C9170487048BA8681D4C8AE44` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-7-lithium.html` | 134,800,716 | `B75E3EDE5CCE1CC8A257B599402F8882F2CAB04987067202402E32AD09049891` |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-7-WHAT-TO-TEST.txt` | 16,753 bytes | step-by-step for JJ: not browser-run; the one change; MAIN TEST = relay `ws://127.0.0.1:8765/socket/`, Direct Connect `localhost:25599`, look for ground, F3 "C:" line, walk 30 s, Disconnect; then b90-6/b90-5's checklist |

Build copies: `B\p7\webcraft-v31-preview-b90-7.html`, `B\p7L\webcraft-v31-preview-b90-7-lithium.html`; logs `B\p7\build.log`, `B\p7L\build.log`.

## What changed vs b90-6

- `B\ports` = copy of `B6\ports` (b90-6's 9 port folders) with ONE file swapped in `02-c8`:
  `C8-C2ME-MixinChunkBuilder.json` (from `webcraft-C\ports-extra-c8`, beta.70 form; on beta.90 its `@Redirect` scanned 0 targets and the loader
  left the mixin out, per C8's HANDOVER "Finding A") **removed**, replaced by
  `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c8-b90\C8-C2ME-MixinChunkBuilder.b90.json` (4,520 bytes, 7:45 AM).
  Same original class (`c2me-fabric-base ... com/ishland/c2me/base/mixin/client/taskredir/MixinChunkBuilder`), so it replaces, not adds.
- Kept: `C8-C2ME-MixinChunkRenderingDataPreparer.json` and recipe `58__101-c8-c2me-fullupdate-dispatch.b90.json` (it needs it), recipes 100 and 102, Packed Packs, P6, all of b90-5.
- Recipes: `B6\recipes6` / `B6\recipes6L` unchanged (148 / 149). Build: `python B\tools\build7.py <recipedir> <out>` (= B6's build6.py with port root `B\ports`).

## Target count of the new builder port (static)

- Ported class (javap of the `ported` bytes, `B\chk\MixinChunkBuilder.class`): `@Redirect(method = "web263EnqueuePump", at = @At(value = "INVOKE",
  target = "Ljava/util/concurrent/Executor;execute(Ljava/lang/Runnable;)V"))`, handler `redirectExecutor(Executor, Runnable)`, require 1.
- Target (javap of beta.90's Webcraft port `LO1-leftout-mixins\eng90\engine-classes\port\net\minecraft\client\renderer\chunk\SectionRenderDispatcher.class`):
  method `web263EnqueuePump()` exists and contains **1** `java/util/concurrent/Executor.execute` call. So the redirect has **1 target (> 0)**, matching require 1.
  (C8: runTask and schedule both pump through this one site on beta.88+; BasicVerifier OK in C8's tool.)

## Static check results

| check | b90-7 | b90-7-lithium |
|---|---|---|
| reapply build | rc 0, `ports 604`, `recipes 148` | rc 0, `ports 604`, `recipes 149` |
| recipe lines ok / failed | 148 / 0 | 149 / 0 |
| C8 recipes | `C8-client-bg-work-epoch`, `C8-client-bg-frame-pump` (js_bridge), `C8-c2me-fullupdate-dispatch-b90`, `C8-S5-160-nest-scan-class-map-b90` (js_translator): each exact x1 | same |
| syntax check | `ok 9 scripts` | `ok 9 scripts` |
| portcheck (`B\ports\01-p6`, `B\ports\02-c8`) | 11 entries, 0 no match; the new builder entry matches the C2ME nested jar class | same ports |

Port count unchanged (604): one entry swapped for another with the same original class.

**Not run (needs a browser):** start-up; whether the builder mixin now applies (its "left out ... Scanned 0 target(s)" line should be gone and C2ME's
prioritizedScheduler should get the compile pump); terrain at 140 jars (C8's last 140-jar runs were sky-only from a different, still-open cause:
C8 HANDOVER "Ranked suspects", #1 Mojang's `SectionCompiler.compile` restored over Webcraft's port); everything else in b90-6. b90-5 is the last
build seen to reach the lobby and OneConfig (LO1 lo6, CHK-b90-5). C2ME worldgen and the sky-only cause go into a later build (other tasks).
