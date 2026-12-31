# CR1: lobby lags, goes black, the tab dies: crash-safe Console log, memory tracking, b93-21

Written 2026-12-27, about 4:20 PM PST. `C` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CR1-lobby-crash`. Static checks and offline tests only: no browser run. b93-20 and older Desktop files were not touched. PP2's dir and the MSA1 relay were not touched.

## 1. Crash-safe Console log (recipe 370)

**Where it runs.** Webcraft's auth guard (the vault inline script, `webcraft-auth-vault-v1`) is the first script on the page. It binds `console.log/info/warn/error/debug/dir/table/trace` at start-up and redefines them as non-writable and non-configurable. Its own listener API (`onScrubbedConsoleLine`) only passes log, info and error. So 370 is **prepended to the vault script, before the guard**. The guard then binds CR1's wrappers as "the original console" and calls them with arguments it has already scrubbed. All levels arrive, and the guard still freezes `console` (tested). 370 uses PP2-360's exact target string (`inline:webcraft-auth-vault-v1`), so both edits land on one copy of the script.

Source: `C\tools\cr1.js`. Generator: `C\tools\mk370.py`. Recipe: `C\recipes\370-CR1-crash-log.json`.

- **Ring:** every console line, plus `error` events and `unhandledrejection`, goes into IndexedDB `webcraft-cr1-log`. Slots are keyed `seq % 20000`, so the newest 20,000 lines are kept at a fixed size. Lines over 2,000 characters are cut.
- **Cost:** strings are kept as they are. Objects are summarized shallowly (8 primitive fields), and Errors keep their stack (1,500 characters). Writes are batched, one transaction about every 500 ms, plus on pagehide and visibilitychange. At most 4,000 lines wait in RAM. Beyond that the oldest are dropped and counted, and the count appears in the 5 s line and the file header.
- **Two stores:** stores `a` and `b` alternate per session, so the previous session's log survives the next start.
- **Crash detection:** a session marker is kept in localStorage (synchronous, so it survives a dead tab). It holds the page, build, uptime, step, last line, heap and the last context loss. It is updated every 5 s and on visibility changes, freeze and context loss, and set `clean` on pagehide. On the next start, an unclean marker prints `[CR1] previous session ended without a clean exit at T s (last step ...; page ..., JS heap ..., WebAssembly ... MB; last line: "...")`.
  - The step is `screen X overlay Y`, taken from the last `[26.3-web] frame` line, or else the last `MinecraftWeb.marks` entry.
- **Download:**
  - A red button at the bottom left after a crash: `Last session ended without a clean exit at T s · Save its log`. It shows until 60 s after the title screen.
  - A small `Save log` button on the loading screen. It hides 10 s after the title screen.
  - `?crashlog` keeps the buttons visible and saves the previous session's log on its own.
  - `__cr1.save()` and `__cr1.save("prev")` work from the Console.
  - The file is `webcraft-console-<page>-<yyyymmdd-hhmm>-previous|now.log`, with a header giving the page, build, start time, last sign of life, clean exit and last step.
- **Every 5 s, saved to the ring; printed every 30 s, or at once when the heap passes 80% of its limit:**
  - `performance.memory` used, total and limit, plus the peak;
  - **WebAssembly memory MB**: Memory constructor and instantiate exports are remembered, the same objects are returned, and `instanceof` still works (tested);
  - step;
  - Console lines and KB in the last 5 s;
  - GL textures and buffers created/deleted, WebGPU textures and buffers created/destroyed with live MB, and texture upload MB (texImage2D, texSubImage2D, texStorage2D, writeTexture);
  - LAG1's mod debug.log buffer counts;
  - the top 3 Console line shapes by KB over 30 s.
- **Graphics events:** `webglcontextlost`, `webglcontextrestored` and `webglcontextcreationerror` (with `statusMessage`) are logged as `console.error` with the heap and step. So are WebGPU `device.lost` (reason and message) and the first 10 `uncapturederror` messages. Each one flushes at once.
- **Redaction (on top of the guard's):**
  - JWTs, `Bearer ...`, `token:<x>:<uuid>`, `XBL3.0 x=...;...`;
  - `key=value` and `"key":"value"` for access, refresh, id and session tokens, authorization, password, secret, cookie, device_code, user_code and code;
  - opaque runs of 120 characters or more.
  - Error and rejection text also goes through the guard's `scrubText`.
- **Recipe 371:** LAG1-281's mod debug.log buffer capped the line count (20,000) but not the line length. 371 caps each kept line at 2,000 characters. The `?moddebugconsole` Console copy is unchanged.

**Offline test:** `C\tools\t_cr1.js`. It runs in a vm with stand-ins for timers (virtual clock), localStorage, IndexedDB, DOM, WebGL/WebGPU and Blob. It also runs the **real guard** loaded after CR1. Result: **39/39 ALL PASS** on `tools\cr1.js` and on the code cut from both BUILT files (`C\tools\t_built.py` -> `C\work\built-plain\t_cr1.txt`, `C\work\built-lith\t_cr1.txt`; PP2-360 present in the cut guard). The test covers:
- pass-through (same arguments and return value);
- the ring keeping exactly the newest 20,000 lines in order;
- the pending cap with a drop count;
- 9 secret shapes redacted, with normal lines kept;
- uncaught error and rejection;
- WebGL context loss with reason and step;
- WebGPU device.lost;
- the heap sample;
- WebAssembly memory sampling with `instanceof` intact;
- crash detection on the next start (time, step, heap);
- store alternation;
- the red button;
- the previous log downloading as `.log` with a header and no secrets;
- pagehide giving a clean exit with no warning next time;
- `?crashlog` saving by itself;
- the guard still freezing `console`, and a line through the guard arriving scrubbed.

## 2. What can grow without limit in the lobby (static, b93-21 set)

Evidence: `C\log-findings.md`, the sub-agent's read of JJ's two logs. Log A is b93-19-lithium (WebGL2, still loading, 72k lines). Log B is b93-15-lithium (WebGPU, lobby, 118k lines). Neither log has a heap number and neither has OOM or context-lost text, so nothing below is measured. JJ's host lost about 8 GB twice, which is more than one tab's 4 GB JS heap limit. That points outside the JS heap: WebAssembly memory, ArrayBuffers, GPU buffers, or DevTools itself. CR1 now samples the first three every 5 s.

| rank | candidate | evidence | bounded? | action |
|---|---|---|---|---|
| 1 | **DevTools' async stack chains** while DevTools is open | Stacks per message grow from about 135 frames (A) to about 825 (B). B's tail is one async chain whose 11-frame group (`... T @ VM19 -> gpu.paceResume -> gpu.paceDone`) repeats about 2,950 times: the WebGPU frame pacer and rAF reschedule themselves, so the chain never ends. About 98% of both logs is stack-frame lines. | Only while DevTools is open; the chain depth grows with uptime | None needed in code. **Test once with DevTools closed**: CR1 now keeps the log without it. |
| 2 | **PolyPlus reconnect loop** (mod behaviour) | B reaches attempt 31 at about 1.4 per minute, with delays of 31-57 s from PolyPlus's own back-off. Each attempt runs a blocked `getAccessToken` read, `Failed to authenticate with Mojang [SecurityException: Services.sessionService is not for mods]` and `Reconnecting ... (attempt N)`, plus OneConfig search and SmartSearch rebuilds of 10-11 s. That is about 2,150 Console lines per attempt with stacks. S15 found 21 attempts packed into one frame because the background clock ran fast. | Attempts are rate-limited by PolyPlus's back-off. No retained per-attempt state is shown. | Not changed (mod code). PP2 (in b93-21) replaces the per-attempt auth failure with desktop's join or offline path. The fast clock is S15's item. |
| 3 | **WebGPU pacer and long frames** | B's last [LAG1] shows a 71,416 ms FrameRequestCallback. The last [B93-12] shows `game 0 FPS, browser frames 2`. | CPU stall, not proven growth | CR1 logs device.lost and WebGPU live buffer/texture MB to show whether GPU allocations climb. |
| 4 | Console output volume | B is 3.6 MB and 118k lines. In the renderer, V8's console store is capped (about 1,000 messages). CR1's ring is fixed at 20,000 x 2,000 characters in IndexedDB (on disk), with at most 4,000 lines in RAM. | Yes | Bounded by design |
| 5 | Our diagnostics | LAG1-280 resets every 10 s. LAG1-281 has 20,000 lines with an **uncapped line length** (**fixed by 371**) and a deferred queue of at most about 5,000 lines. S11 has a 16,384 x 110-character ring and a stall list until the lobby (or 30 min). S13 and S15 build one map per wait or task and stop after 300 and 200 lines. S14 has 2 lines per side. B93-12 and B93-16 stop at 60 and 120 lines. B93-19/322 reset each 10 s with keys by aspect and pass label. After 90 lines it keeps one `onSubmittedWorkDone` promise per submit, bounded by frames in flight. | Yes, after 371 | 371 |
| 6 | Lobby scene and texture/atlas re-uploads | One `Reloading ResourceManager` per log, and no repeated atlas creation in the lobby part. | Not seen | CR1 counts GL/WebGPU texture creates and upload MB |
| 7 | Polydium ring buffers | No Polydium-tagged lines in either log. The mod's classes were not decompiled in this item. | Not checked | Not checked, see section 6 |

**Most likely reading, not proven:** the renderer dies from memory outside the JS heap, or from DevTools' retained async chains while it is open, during the long WebGPU/WebGL frames. The first saved CR1 log after a black screen decides between these: watch whether the JS heap, WebAssembly MB or WebGPU live MB climbs in the `[CR1]` lines before the end.

## 3. Builds (`REAPPLY_TAG_MODE=jvm`)

The lines are b93-20's, rebuilt by `C\tools\build21.py`. `--verify-b93-20` first confirmed that the rebuilt lines give **the same 223 recipe ids in the same order** as `B93-20\p20(L)\build.log` (plain and Lithium). The env matches: `B93_EXTRA_PORTS=P1;NET1 ports` and `B93_FIRST_PORTS=MIX2-polydium-oneconfig\ports`. These dirs are added at the end: `PP2-polyplus-login\recipes` (after MSA1's), then `CR1-lobby-crash\recipes`. Logs: `C\p21\build.log` and `C\p21L\build.log`. Free memory before the builds was 12.9 GB and 12.8 GB (`free.txt`).

| | b93-21 | b93-21-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html` |
| bytes | 135,195,046 | 135,195,046 |
| sha256 | `FD420AB59AFB6EB0D50F27C024EC5E6E4404B16E4035DD0281DF895F2A732481` | `6D1E5C23FB529BA4FE281844B16B74A6B8FF42F2AD8B16445D53B3E1A24787EA` |
| recipes ok / FAIL / skip | **229 / 0 / 1** (`S1-023`, as before) | **229 / 0 / 1** |
| PP2 360-363 (5 entries), CR1 370, 371 | all `exact x1` | all `exact x1` |
| ports | 646 (same set as b93-20) | 646 |
| syntax check | `ok 11 scripts` | `ok 11 scripts` |
| cache tag | `wc-06c568839e` | `wc-bc1899ae9c` |

The first start is **cold**, because PP2's and 371's jvm recipes change the tag.

## 4. Checklist

`C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-21-WHAT-TO-TEST.txt`:
1. Wait 3-4 minutes with the tab in front.
2. If it goes black, close the tab, reopen the page and press the red button (or open it with `?crashlog`), then send the `.log` from Downloads.
3. If it doesn't go black, run `__cr1.save()` and send that file.
4. Optional Microsoft sign-in: relay `ws://127.0.0.1:8766/socket/`, then Profile > Microsoft > Link, and type the code at microsoft.com/link yourself.

## 5. Not covered by the ring

- Lines printed inside Web Workers (mesh worker and others): their `console` is separate. Webcraft's game log runs on the main thread.
- Two Webcraft tabs open at the same time share one marker and alternate the same two stores.
- A `pagehide` line may not reach IndexedDB on a real close. The clean flag lives in localStorage, which is synchronous, so detection does not depend on it.
- The WebGPU live MB count assumes `destroy()`. Objects left to garbage collection stay counted, so read it as a growth rate.

## 6. Untested, and risks

- No browser run: the IndexedDB path, the buttons and the downloads are tested only against stand-ins. One risk to watch: the WebAssembly constructor Proxies (`WebAssembly.Memory` and `WebAssembly.Instance`) are new on the real page. They return the same objects and `instanceof` holds in the test, but if the page fails to start at that point, the `[CR1]` start line will be the last line before the failure.
- Polydium's own buffers were not decompiled or checked.
