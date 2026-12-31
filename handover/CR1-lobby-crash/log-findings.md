# CR1 log findings: lobby growth in Webcraft Console logs

Read-only analysis. Line numbers are 1-based. No tokens appear in the quotes (the log itself prints `[auth-vault] ... redacted`).

- **A** = b93-19-lithium, WebGL2: 72,380 lines, 2,239,039 bytes. File `73e6dbf5...-1798415375437.log`. Ends while still loading (last console message line 72380), no lobby frames.
- **B** = b93-15-lithium, WebGPU: 118,642 lines, 3,577,342 bytes. File `e1a2e3ac...-1798413400883.log`. Lobby reached at about line 92,520 (`PolyPlusLobbyScreen`).

## 1. Volume by prefix (tenths of the log by line number)

About 97-99% of every log is stack-trace continuation lines (`name @ VMnn:nn`, `$funcNNN @ hash:0x..`), which carry no prefix. Only about 2,300 (A) and 1,600 (B) lines start with the `webcraft-...html:24` prefix. Counts below are lines containing the tag.

| Tag | A total | A tenths 1..10 | B total | B tenths 1..10 |
|---|---|---|---|---|
| other (mostly stack frames) | 70,803 | 6469, 7173, 7238, 7085, 6707, 7217, 7230, 7230, 7230, 7224 | 117,372 | 10787, 11850 x8 (about 11,840 each), 11851 |
| [E-0xx] | 520 | 104, 7, 0, 44, 353, 8, 0, 0, 0, 4 | 529 | 502, 0, 0, 1, 0, 1, 6, 9, 0, 10 |
| [mods] | 753 | 516, 39, 0, 44, 150, 2, 0,0,0, 2 | 381 | 362, 0, 0, 5, 0, 0, 8, 1, 3, 2 |
| OneConfig | 160 | 94, 12, 0, 15, 0, 11, 8, 8, 8, 4 | 140 | 98, 14, 14, 4, 0, 0, 5, 5, 0, 0 |
| auth / Mojang / reconnect / websocket | 56 | 30, 3, 0, 17, 3, 0,0,0,0, 3 | 84 | 34, 0, 0, 9, 14, 15, 7, 5, 0, 0 |
| PolyPlus | 22 | 4, 4, 0, 11, 2, 0,0,0,0, 1 | 50 | 19, 0, 0, 4, 7, 8, 6, 6, 0, 0 |
| [26.3-web] | 42 | 12, 0, 0, 22, 8, 0... | 49 | 42, 0,0,0,0,0, 5, 1, 0, 1 |
| [S11] | 7 | all in tenth 5 | 15 | 13, ..., 2 (tenth 7) |
| [LAG1] | 5 | 2 (t1), 3 (t5) | 11 | 4 (t1), 2 (t7), 5 (t8) |
| [B93-12] | 3 | all in t1 | 8 | all in t8 |
| [B93-16] | 4 | t1, t5 | 0 | |
| [B93-19] | 2 | t1, t5 | 0 | |
| [S14] | 4 | | 4 | |
| [S13], [S15], Polydium (as tag), 'Ticking' | 0 | | 0 | |

Time stamps: the [LAG1] lines carry "NN.Ns" window lengths, not absolute times, so tenths are by line number.
Observation: stack-frame volume is flat at about 7,200 (A) and about 11,850 (B) lines per tenth. Message volume is front-loaded (loading), then almost flat. The growth is in the stack depth and the number of repeated stacks, not in message count.

Nothing found for 'Ticking' in either log. No [S13]/[S15] lines exist, so only [LAG1], [B93-12] and [S11] give timing.

## 2. PolyPlus reconnect behaviour

Each attempt is a 3-message group (all with stack traces):
1. `[auth-vault] Blocked bridge_read (User.getAccessToken): redacted` (108 chars header)
2. `[mod:mod] Failed to authenticate with Mojang [java/lang/SecurityException: net/minecraft/server/Services.sessionService is not for mods]` (180 chars header)
3. `[mod:mod] Reconnecting to PolyPlus WebSocket in 37479 ms (attempt 8).` (113 chars header)

The auth-vault block and the failure are logged twice per attempt in the long run: line 42904 (vault), 43730 (fail), 44556 (reconnect), 44557 (vault)... Each message is separated by about 825 lines in B, so a message plus its stack is about 825 lines (about 25 KB at 30 bytes per line). That is about 1,650 stack lines per attempt, or 2,150 per attempt counting everything in B between attempt 8 (line 42,901) and 31 (line 92,497).

- **A**: attempts 1..7. Back-off grows: 740 ms, 1519, 3935, 5492, 13685, 27946, 49768 ms (lines 25740, 26832, 27644, 27915, 28186, 34469, 72377). Stack per message is short here (about 135 lines).
- **B**: attempts 8..31 are in view (from line 42,901 to 92,497; attempt 1-7 happen earlier). Delays are 31-57 s and no longer grow: 37479, 37901, 55301, 51138, 39687, 33405, 47213, 53765, 43933, 42498, 46016, 47195, 40389, 34963, 57177, 31469, 38949, 33657, ... last: attempt 31 "in 45783 ms" at line 92,497. Attempts in B take place about once every 40-50 s of lobby/loading time (about 1.4 per minute); line spacing is exactly 1,652 lines per attempt.
- Not per frame, not per second. Auth failure never changes (SecurityException, `Services.sessionService is not for mods`). The count is still growing at the end of B: attempt 31 at line 92,497, then three more attempts fall in the final 30% (line numbers up to about 92,500 for the last html-prefixed Reconnecting message). The very last lines after 92,530 are 26,000 unlabelled stack frames, so the last visible message is not a reconnect.
- The mod keeps a delay between 31 and 57 s (jittered cap about 60 s). Even at that slow rate the growing thing is stack memory per message, because B's stacks are about 6 times deeper than A's (826 lines vs 135).

## 3. Memory, GPU, texture and atlas lines

- `heap` / `memory`: A lines 341 and 2289 (heap), 60, 308, 309, 28678, 29606; B lines 103, 132, 918, 1446. All are loading-time text, none is a runtime memory counter. No line has JS heap numbers.
- `out of memory`, `Aw, Snap`, `context lost`, `contextlost`, `device lost`: 0 in both logs. (Chrome's own OOM page is not in the Console.)
- `oom`: A 9, B 106 hits, but B's 99 in tenth 7 are substrings in class names (not real OOM). Not evidence.
- `gpu`: A 49, B 563. In B the hits are the pacer frames `gpu.paceResume` / `gpu.paceDone` (532 lines), spread evenly over all tenths (43-66 per tenth).
- `texture` A 160, B 153; `atlas` A 23, B 19; stitch 1 each; `upload` A 4, B 1. Almost all are in the loading phase (A tenth 4 for Missing sprite lootr:textures, 111 lines; B tenth 1). Only 2 texture lines in A's last tenth and 0 in B's. No repeated atlas creation in the lobby.
- `Reloading ResourceManager`: exactly 1 per log (A line 24,487, 3,720 chars; B line 693, 3,468 chars). Not repeated.
- Longest lines are those resource lists (A 5,638 chars at line 219), not growth.

## 4. Top repeated messages in the last 30%

Last-30% volume is almost entirely stack frames. Top counts after normalising numbers to #:

| A (lines 50,666-72,380) | count | B (lines 83,060-118,642) | count |
|---|---|---|---|
| `(anonymous) @ VM#:#` | 6,907 | `(anonymous) @ VM#:#` | 13,262 |
| `$func# @ #f#b#e#a:#x#a#e#` | 1,477 | `$func# @ ...x#a#e#` | 2,950 |
| `$func# @ ...x#aa` | 1,477 | `$func# @ ...x#aa` | 2,950 |
| `$func# @ ...x#d#e` | 1,457 | `T @ VM#:#` | 2,950 |
| `$func# @ ...x#ed#da` | 1,452 | `$func# @ ...x#d#e` | ~2,950 |
| `T @ VM#:#` | 1,452 | `$func# @ ...x#ed#da` | 2,949 |
| `n @ VM#:#` | 726 | `n @ VM#:#` | 1,482 |
| `$func# ...x#e#` | 693 | `$func# ...x#e#` | 737 |
| `jvm__# @ VM#:#` | 577 | `run @ VM#:#` | 737 |
| `$func# ...x#daa#` | 459 | `$func# ...x#e#d#` | 737 |
| `run @ VM#:#` | 458 | `$func# ...x#d` | 722 |
| `eval @ VM#:#` | 403 | `$func# ...x#daa#` | 428 |
| `$func# ...x#f#` | 281 | `setTimeout` | 324 |
| `IndexedDB` | 275 | `$func# ...x#daa#e` | 309 |
| `cur.onsuccess` / `scanNext` | 250 each | `eval @ VM#:#` | 288 |
| `ch.port#.onmessage` / `postMessage` | 243 each | `window.requestAnimationFrame` | 258 |
| `poll` | 241 | `requestAnimationFrame` | 243 |
| `requestAnimationFrame` | 216 | `ch.port#.onmessage` / `postMessage` | 170 |
| `finishWait` | 193 | `jvm__# @ VM#:#` | 140 |
| `icVirt#` | 192 | `gpu.paceResume`, `gpu.paceDone` | 86 each |
| `lambdaBound` | 133 | `Promise.then` | 70 |
| `invokeVirtual`, `_callFound` | 57 | `icVirt#` | 61 |
| `r @ VM#:#` | 53 | `e @ VM#:#` | 31 |
| `setTimeout` | 48 | `lambdaBound` | 29 |
| `_invokeMethodHandle` | 38 | `a @ VM#:#`, `ih.params.length.t.__direct` | 27 each |

Real messages in B's last 30% (88 html-prefixed lines): 8 `[B93-12] view: ...`, 3 Failed to authenticate, 3 Reconnecting, 3 `Generating YACL screen`, 15 headless `t @ ...html:24` frame lines. In A: 19 `wWaypoints config field 'singleWaypointDefaults' not found`.

The tail of B (lines 92,530 to 118,642, 26,100 lines, 22% of the log) has no message head at all: it is a repeating frame group `(anonymous) @ VM1182:3` -> `VM52:4` -> `$func132238` -> `$func261889` -> `$func178062` -> `$func6124` -> `VM307:5` -> `T @ VM19:39` -> `n @ VM19:27` -> `gpu.paceResume @ VM1067:3` -> `gpu.paceDone @ VM1067:3`. `VM1182` occurs 8,756 times in B (0 in A). It is the Chromium dump of a single very deep async stack (or one long group of console messages whose head line is missing), repeated about 2,950 times, i.e. the WebGPU frame pacer re-entering itself. This is the biggest repeating structure in the whole log.

## 5. Last frame/counter lines

**A** (WebGL2, still loading, no lobby frames):
- line 29279 [LAG1] `78.8s (tab hidden): browser frames 1 (0/s), canvas updates 1 (0/s), GPU tasks 2 (0/s) ... long frames 2 worst 19674 ms`
- line 30996 [LAG1] `7.2s: browser frames 2 (0.3/s), canvas updates 2 (0.3/s), GPU tasks 10 (1.4/s); worst gap: frame 308 ms ... canvas 971x911`
- line 29280 [B93-19] `gpu 79 s: backend WebGL2 | canvas aspect 1.435 | projection uploads 0 | buffer writes 12 (7 KB), submits 0 | ... browser frames 2`
- [B93-12] only at lines 10-13 (start up). No [S15] in the log.

**B** (WebGPU, lobby):
- line 88216 [LAG1] `59.4s (tab hidden): browser frames 0 (0/s), canvas updates 0 (0/s), GPU tasks 6 (0.1/s)`
- line 92501 [LAG1] `10.7s: browser frames 2 (0.2/s) ... worst gap: frame 999 ms ... canvas 1332x911 ... webgpu`
- line 92516 [LAG1] `2.2s: browser frames 7 (3.2/s), canvas updates 7 (3.2/s), GPU tasks 6 (2.7/s); worst gap: frame 2131 ms; frames >50ms 7; long frames 4 worst 71416 ms (blocking 71365 ms, top script 71322 ms FrameRequestCallback)`
- line 92502 [B93-12] `view: canvas backing 1332x911 ... last 11 s: game 0 FPS, browser frames 2` (also 88214: `last 12 s: game 0 FPS, browser frames 0`; 92495: `last 59 s: game 0 FPS, browser frames 0`)
- No [B93-19] or [S15] in B. The last [LAG1] line is line 92516, then 26,100 lines of stack frames only: no later counters exist, so the log cannot show the final seconds of the lobby, only that it went into a very long uncounted stretch.

## Ranked: what grows in the lobby (by evidence)

1. **WebGPU pacer stack (B only):** about 2,950 repeated `gpu.paceResume`/`paceDone` frame groups, 26,100 unlabelled stack lines after line 92,530, with no [LAG1] after line 92,516. Strongest sign of something that does not stop, and it appears only on the WebGPU path. Each repetition holds the same closure chain `VM1182/VM52/VM307/VM19`.
2. **PolyPlus reconnect storm:** attempt count 31 by line 92,497 and still rising (about 1.4 per minute). Each attempt logs 3 messages with 800+ stack lines in B (about 135 in A). A fixed failure (`Services.sessionService is not for mods`) never recovers. Total stack text from this is roughly half of B's log (about 1,650 lines x 24 attempts, about 40,000 lines).
3. **Stack depth per message** (A 135 lines, B 826 lines per auth message): the async chain behind a message gets longer, meaning retained frames or promises (`stepBgFiber`, `stepBackgroundThreads`, `computeIfAbsent`, `supplyAsync`) accumulate over time.
4. **Search / config rebuild:** `[mod:OneConfig/Search] Rebuilt corpus ... added 2438` and `SmartSearchClient Added 0 and updated 0 documents in 10044 ms` / 11269 ms appear with each reconnect and after opening a screen (lines 42902-42903, 92518). 10-11 s per run, repeated.
5. **Notification / config noise:** `wWaypoints config field 'singleWaypointDefaults' not found` (32 per log, 19 in A's last 30%), `Pushed notification #N (ERROR)` (A line 34468).
6. **Not growing (ruled out in these logs):** `Reloading ResourceManager` (1), atlas/texture creation (none in the lobby), `Created: ...x... atlas` (0 hits), 'Ticking' (0), any out-of-memory / context-lost / device-lost text (0). No numeric heap counter exists, so memory growth itself is not measured in either log.
