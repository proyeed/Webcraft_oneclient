# S12 finding: the frame loop already yields every frame under LoadingOverlay (the premise from S11 section 4 item 1 is wrong)

Written 2026-12-27, about 1:50 PM PST. Source: `S12\src` is a sparse worktree of `C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src` at ace3e3b (Release 26.3.3-beta.93). It checks out only `target_teavm_263/src/main/java/net/minecraft/client/web/`. Run `git -C S12\src sparse-checkout disable` before any build.

## The code, beta.93 `WebMain.java`

- `pumpFrame()` (about line 760) runs one frame, then returns to the browser.
  - It runs: net drain, then `drainDeferredWork`, then mesh, then `minecraft.runFrame()` (795), then mods' `onFrame`, then saves.
  - At its end it calls `scheduleFrame()` + `armWorkPump()`.
  - `scheduleFrame` hands the next frame to the browser: `requestAnimationFrame`, a `MessageChannel` post, `setTimeout(delay)`, or the GL/GPU pacers. This holds on every screen, the loading overlay included. No `while` loop runs frames back to back.
- Deferred Trampoline work is already sliced:
  - `drainDeferredWork` uses `LOADING_DEFERRED_BUDGET_MS` / `DEFERRED_BUDGET_MS`.
  - `pumpBackgroundWork` runs 28 ms slices (`LOADING_WORK_SLICE_MS`) between frames, each from a fresh `MessageChannel` task.
- The resource-load executor `resourceLoad` is `WebYieldingExecutor`, which uses `Trampoline.defer`. So it is drained in those budgeted slices.

## What the logs then say about the 100 s block (chk1, `CHK-b90-4\logs\chk1.console.log`)

- `82.1 Minecraft constructed in 35534ms; starting frame loop`. The constructor itself is one synchronous call of 35.5 s (46.5 to 82.1 s) before the first frame.
- `82.7 frame 0`, then `89.1 background work drained between frames`. Frames are being scheduled and yielded normally here.
- Next status line: `193.5 frame 15 screen=Screen overlay=LoadingOverlay`. Worker relays held since about 90 s all arrive at 193.5.
- Pass 1 ended at 96.9 s. So from roughly 97 s to 193.5 s, **one single frame (or one deferred task inside one slice) runs for about 96 s**. TeaVM cannot interrupt a running Java call, so no budget or yield between frames can split it.
- What it contains (page Console lines in that window):
  - the LoadingOverlay finish callback and the menu/title build, which includes the mods' client init;
  - SmartSearch `Added 2440 ... documents in 43362ms` (ends 143.4 s);
  - `sounds_index.json` (156.0 s);
  - the Lithium BlockStateBaseMixin failure burst, then 21.6 s with no line (166.6 to 188 s);
  - `/polyplus/lobby/datapacks` (165.2 s).

## Consequence

A patch that "returns to the browser after each runFrame under LoadingOverlay" changes nothing: that is already what the code does. To shorten the freeze, the long call inside the one frame must be found, then split or moved at its own level. Candidates:
- SmartSearch's index build, if it runs on the main thread, could go to a yielding executor;
- the PolyPlus lobby setup;
- Lithium's NPE path (S6's open item).

That needs a profile of the 97-193 s window, which neither the source nor the old logs give.
