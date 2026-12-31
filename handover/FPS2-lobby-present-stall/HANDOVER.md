# FPS2: b93-37 Lithium lobby showed 1 frame a second for about 3 minutes while the game ran 50-65 FPS (item it_b400ed98)

Written 2026-12-28, about 7:25 PM PST. `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FPS2-lobby-present-stall`, `H` = `...\webcraft-goal\handover`. No page, recipe or folder of another item was edited. No engine build, no InitTest, nothing copied to the Desktop. One browser run (f1L), through `locked.py --slot1-only`, with only Chrome instances I started.

## 1. Result in one paragraph

The stall is **not a Webcraft present bug**. It is what Chrome does when the **test browser's OS window is minimised** while the page still says it is visible. The page says that only because the test harness keeps it visible. When a Chrome window is minimised, Chrome's display compositor stops drawing it and sends the page one animation frame a second. In JJ's own Chrome the same minimise makes the page `hidden`. Webcraft's hidden-tab path then runs, as a minimised game on a PC would. The test harness's Chrome never reports `hidden`, for three reasons: Playwright's `--disable-backgrounding-occluded-windows`, the harness's own `--disable-renderer-backgrounding --disable-background-timer-throttling`, and Playwright's `Emulation.setFocusEmulationEnabled`. So the game keeps drawing at full rate into a window nobody can see. As soon as the window is shown again, the browser presents every frame. **I wrote no game recipe.** Any recipe here would have to guess "minimised" from the frame rate, and that state only exists in the test browser. On JJ's Chrome it would change nothing, and on the test browser it would change only a window nobody is looking at. The fix belongs in the test harness (section 5).

## 2. The signature and where else it appears

The t37L lines (`H\T37-b93-37-test\logs\t37L.console.log`):
```
 652.1 [LAG1] 10s: browser frames 210 (21/s), canvas updates 210 (21/s), GPU tasks 674 (67.5/s); worst gap: frame 1016 ms
 662.1 [LAG1] 10s: browser frames 9 (0.9/s), canvas updates 9 (0.9/s), GPU tasks 445 (44.5/s); worst gap: frame 2794 ms
 722.1 [LAG1] 10s: browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 586 (58.6/s); worst gap: frame 1032 ms, canvas 1032 ms; frames >50ms 10; input->game n=0
 717.6 [B93-12] view: ... last 10 s: game 65 FPS, browser frames 10, frames that drew to the canvas 10 (WebGPU)
 721.9 [T36fr] t=720.0 frames=585 in 10.0s backend=webgpu vis=visible
```
What these lines show:
- **The game drew every frame.** `[T36fr]` (the T36 sampler, `T37\tools\t36-sampler.js`) counts every `getCurrentTexture` on `#game_frame` and saw 552-611 a second per 10 s window, the whole time. `[B93-19]` shows `submit->GPU done avg 33-41 ms`, the same as before the stall (25-36 ms). So the GPU queue was not backing up.
- **The browser stopped asking for frames.** `browser frames` is LAG1's own `requestAnimationFrame` loop (the browser's rAF, taken before Webcraft's wrapper; LAG1 HANDOVER section 2a). It ran at exactly 1 Hz. The harness's own rAF counter agrees: `RAF-FPS 1.0` at 688, 718, 748 and 778 s (`t37L.stdout`).
- **The main thread was not busy.** During the stall LAG1 reports no "long frames" at all, and `visibility` stays `visible` (`[T36fr] ... vis=visible`; no `[B93-9] tab hidden` line).
- A 1 Hz rAF with the page visible, with idle script and drawn frames that never reach the screen, is Chrome's throttle for a compositor frame sink whose frames are not being drawn. Chrome sends such a page one BeginFrame a second.
- **It ended at the harness's window restore.** At 778 s the harness's `bg:60` step minimised the window, which was already in this state. At 838.1 s it restored it with `Browser.setWindowBounds windowState normal` plus `page.bring_to_front()`. After that the window was back to 55-59 frames a second (LAG1 852 s onward, `RAF-FPS 55.9` at 936.9 s). The freeze and unfreeze themselves did not end it.

The same signature, searched across every `*.console.log` under `H` (LAG1 lines with `browser frames <= 20` and `GPU tasks >= 300`, page not hidden):

| run | window | when | what the harness did then |
|---|---|---|---|
| `FRZ2-b93-36-tab-return-freeze\logs\r1` | 215.7-275.7 s | `bg:60`: **minimise only, no freeze** (`BG hidden visible`) | `browser frames 10 (1/s) ... GPU tasks 741-805`, `game 69-82 FPS` (WebGL2) |
| `FRZ2...\r5` | 117.7-175.8 s | `bg:60` minimise only | `browser frames 10 (1/s), GPU tasks 331-340`, `game 33-34 FPS` (WebGL2) |
| `FRZ2...\r6` | 3 windows | each `bg:60` | same |
| `T36-b93-36-test\logs\t36L2` | 565.5-625.5 s | `bg:60` minimise only | `browser frames 10 (1/s), GPU tasks 567-596`, `game 59-61 FPS` (WebGPU) |
| `T36...\t36L3`, `T37...\t37P` | 60 s each | `bg:60` (minimise, then freeze) | same |
| `T36...\t36L` | 325-465 s (end of run) | **no harness step**, `stay` | same, `RAF-FPS 1.0` from 369 s |
| `T37...\t37L` | 650-838 s | **no harness step** until 778 s | the case in this item |

Every time the harness minimised the window, the symptom came. Every time it restored the window, the symptom ended. The two cases with no harness step (t36L, t37L) were runs in which JJ was using the PC (T37 VERDICT: idle time 0 s). They have the same signature, frame for frame. A headed test Chrome opens on JJ's desktop, so a minimise from JJ's side fits: a click on its minimise button, Win+D, or Win+M. I cannot prove after the fact who minimised it. Before FPS2 the harness logged no window state, which is why section 5 adds a window-state line.

## 3. Proof run f1L (cause shown on b93-37-lithium)

- **Page:** `H\B37-b93-37-build\build\webcraft-v31-preview-b93-37-lithium.html`, sha256 `955F9662...79BF`, the same file T37 tested.
- **Mods:** testpack-jj, 149 jars (148 plus `H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar`), fresh profile, headed, the same flags as T37.
- **Harness:** `F\tools` is a copy of `T37\tools` with two test-side changes:
  - `p4-run.py` has new steps `wstay`, `min` and `osmin`, which log `[FPS2win] windowState=<CDP Browser.getWindowBounds> visibility=<document.visibilityState> hasFocus=<document.hasFocus()>` every 5 s;
  - `locked.py` stops slot 1 at 1.5 GB (the brief's floor).
- **Command:**
  ```
  powershell -File F\tools\gate.ps1 -tag f1L -html <b93-37-lithium> -extra FRZ1\webcraft-awt-standins.jar -max 1500 -steps "until:F\tools\probe-ready.js:900|startup:first|wstay:60|min:90|wstay:60|osmin:90|wstay:90"
  ```
- **Steps:**
  - `min` minimises the window through CDP and does **not** freeze the page;
  - `osmin` minimises it with Win32 `ShowWindow(SW_MINIMIZE)`, as a user's click does, and restores it with `SW_SHOWNOACTIVATE`, so JJ's focus is not taken.
- **Logs:** `F\logs\f1L.console.log`, `f1L.stdout`, `f1L.mem.tsv`.
- **Browser slot:** 19:04:26-19:13:38 (lock-events.log). It did not share the PC with another test browser: SCN1's k38L2 ended at 19:04:22 and k38L3 started at 19:18:39. Lobby cold at 143.5 s. Watcher `WATCHER exit rc=0 after 753 s`. The profile was deleted afterwards, and no Chrome with `FPS2` in its command line is left.

```
 202.1 [LAG1] browser frames 399 (40/s), canvas updates 302, GPU tasks 302        [FPS2win] windowState=normal    visibility=visible hasFocus=True
 207.3 [FPS2] min start (window minimised, page not frozen)
 222.1 [LAG1] browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 320 (32/s); worst gap: frame 1039 ms     [B93-12] game 33 FPS, browser frames 10
 292.1 [LAG1] browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 282 (28.2/s)                              [FPS2win] windowState=minimized visibility=visible hasFocus=True
 299.1 [FPS2] min end (window restored)
 312.2 [LAG1] browser frames 473 (47.3/s), canvas updates 371, GPU tasks 371       [FPS2win] windowState=normal    visibility=visible hasFocus=True
 359.5 [FPS2] osmin start (window minimised, page not frozen)      (OSMIN windows [5705000])
 372.1 [LAG1] browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 386 (38.5/s)    [B93-12] game 40 FPS, browser frames 10
 402.1 [LAG1] browser frames 10 (1/s), canvas updates 10 (1/s), GPU tasks 817 (81.7/s)    [B93-12] game 86 FPS, browser frames 10, frames that drew to the canvas 10
 449.9 [FPS2] osmin end (window restored)
 462.1 [LAG1] browser frames 598 (59.9/s), canvas updates 598 (59.9/s), GPU tasks 769 (77/s)   [B93-12] game 82 FPS, browser frames 600, frames that drew to the canvas 600
```
- **Both kinds of minimise reproduce t37L's line exactly:** `browser frames 10 (1/s), canvas updates 10 (1/s)` while the game draws 33-87 FPS. Every `[FPS2win]` line during them reads `windowState=minimized visibility=visible hasFocus=True`. So the page has no way to know it is minimised.
- **The symptom ends within one 10 s window of the restore.** After the OS-style restore, the window ran at 59.9 frames a second, every one presented.
- **Something else, not this item:** between 233 and 282 s, during `min`, the game itself dropped to 1-2 FPS (GPU tasks 1.1-1.2/s). That is the start-up background work under the lobby (see section 6), not the present path. `osmin` ran with the game at 80-88 FPS and shows the same 1/s present.

## 4. Why this matches the PC game, and why no recipe

- **On a PC:** when Minecraft is minimised, GLFW reports the window iconified, and nothing is shown until it is restored. Minecraft's own frame limiter drops to its minimised rate.
- **In JJ's Chrome:**
  - minimising gives `visibilitychange` -> `hidden` and a blur;
  - Webcraft's `installVisibilitySync` and `trackedFramerateLimit()` (`H\B93-7\WebMain93.java.txt`: `FramePacer.backgroundLimit(limit, !minecraft.isWindowActive() || pageHidden())`) then lower the frame rate, and Chrome stops rAF;
  - when the window comes back, `reconfigureSwapchain()` runs and frames are presented again;
  - that is the PC behaviour, and FRZ2/T37's hide checks already pass on it.
- **In the test browser:** the browser hides both signals Webcraft would use, visibility and focus. It still stops drawing the window, so the game cannot match a PC there. Anything Webcraft did in this state would be a guess based on the rAF rate, not a port of what the game does.
- **The ask's other suspects, ruled out with numbers:**
  - WebGPU present or `getCurrentTexture`: called every game frame (`[T36fr]` 552-611 per 10 s);
  - GPU queue backlog: `submit->GPU done` unchanged at 33-41 ms, and Webcraft's pacer caps the frames in flight at 3;
  - rAF scheduling inside Webcraft: LAG1's rAF is the browser's own and was throttled too;
  - main-thread blocking: 0 long frames during the stall.
- **The WebGPU frame loop does not wait for rAF.** `scheduleFrame` -> `paceGpuFrame` -> `scheduleReadyFrame` uses a `MessageChannel` or `setTimeout` at the frame limit. That is why the game kept drawing 60+ FPS into a window that was not shown. On a visible window this costs nothing, because the browser presents the latest frame on every rAF. It is also why the counters read "game 65 FPS, browser frames 10".

## 5. What to change instead (test side; no build fold-in)

**No recipe number, no anchors, nothing to fold into b93-38 or the next build.** For the test chats (T38 onward), so this does not fail a lobby-FPS check again:

1. Use `F\tools\p4-run.py`'s `wstay:<secs>` (or copy its `[FPS2win]` block into `stay`) so every lobby stay logs `windowState` every 5 s.
2. For the lobby-FPS check, count only the 10 s `[LAG1]` windows where `[FPS2win] windowState=normal`. A 1/s window with `windowState=minimized` means "test window minimised". It is not a Webcraft fail.
3. If the 1/s signature shows with `windowState=normal`, that would be a new case. Report it with the `[FPS2win]` and `[LAG1]` lines, because this item did not explain it.
4. Optional, to keep JJ from minimising it by accident: tell JJ that headed test Chromes open on the desktop and should be left alone, or move the window off to a corner.

## 6. The plain page's shorter dip (t37P 255-305 s): noted, not the target

This is a different case: the game itself was slow, and nothing was lost in presenting.
- **Lines:** `[LAG1] browser frames 36-40 per 10 s, canvas updates 16-20, GPU tasks 16-20`, `long frames 28-35 worst 630-653 ms (top script MessagePort.onmessage)`, `[B93-19] submits 34-38, submit->GPU done avg 910-1099 ms`.
- **When it ended:** at 302.9 s, together with `[mod:SmartSearchClient] Added 4450 and updated 0 documents in 184636ms`, OneConfig Search's index build. Frames came back on the next line (`browser frames 370, GPU tasks 280` at 312.6 s).
- **So:** the main thread ran about 650 ms of work per frame while OneConfig Search built its index under the lobby. That fits FPS1's note that the lobby opens before the index rebuild finishes. It belongs to a start-up/lobby-work item, not FPS2.

## 7. Not done, risks

- **Who minimised t37L's and t36L's windows** is not proven. No window state was logged then, and JJ was active on the PC. The signature, the recovery on restore, and f1L's two reproductions are the evidence. The harness change in section 5 makes the next case clear.
- **Occlusion** (another window covering the test Chrome without minimising it) was not tested. I did not cover JJ's screen. If Chrome stops drawing a covered window with these flags, it would show the same signature with `windowState=normal`. Section 5 point 3 covers that case.
- **JJ's own Chrome** (no Playwright flags) was not run. The claim that it goes `hidden` on minimise is standard Chrome behaviour. The code that reacts to it is Webcraft's `installVisibilitySync`, and the hide checks in T37 and FRZ2 exercised it.
- **No game recipe written,** so there is no before/after pair of builds. f1L's normal / minimised / restored windows in one run, under the same PC load, are the before/after.
