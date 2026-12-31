verdict: fail

# T39: independent browser test of Webcraft b93-40 (retargeted from b93-39), item it_436f38f1

Tester: T39, 2026-12-28 9:51 PM to 2026-12-29 1:15 AM PST (PC clock). I built none of it, changed no build or recipe, copied nothing to the Desktop, and did not touch llama-server, Ollama or JJ's Chrome.

**Why it fails:** no check could run because of host memory. The memory gate (JJ's rule: start a browser only when at least 7 GB RAM is free for 60 s in a row) never opened between 9:54 PM and 1:15 AM. Free RAM in all 1,082 gate samples (one every 10-20 s) was 4.64-6.19 GB, average 5.78 GB. The conductor's 10:57 PM ruling kept the gate as it is (no lowering) and said to write this fail if the gate had not opened by about 1:15 AM. No browser was started, so every check below is **not run (host memory)**.

## Builds and which run used which

| run | build | page | sha256 (checked) | result |
|---|---|---|---|---|
| t39L | b93-39 Lithium | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39-lithium.html` | `EEB2E136F300B6AE924132D640D19DB562EBBCD1934A05280246AD7E69F80EE1` = brief | queued 9:54 PM, **never started** (gate shut); cancelled 10:43 PM when the conductor retargeted to b93-40 |
| t40L | b93-40 Lithium | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html` | `7C407A48D3A3F75797510DAF7FE807A18264F154104F2ADE0437DE4CA6368F66` = B40 HANDOVER and brief | queued 10:43 PM, **never started** (gate shut); stopped 1:15 AM |
| t40P | b93-40 plain | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html` | `27E453492D5F6CE98FF473B6EED2BFEB9FB3001C9CC6DFB4E7EBAAA1FAFE61A1` = B40 HANDOVER and brief | **not run**: it was to follow t40L |
| - | b93-39 plain | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39.html` | `FA20E01804FFEB6054D634A3828F9E8F767660171F890D517A2786949EE48A72` = brief | not run (superseded by b93-40) |

The verdict is for b93-40 as the conductor asked. It is a fail because nothing ran, not because a check failed.

Hash command (9:52 PM for b93-39, 10:42 PM for b93-40):
```
Get-FileHash C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39*.html
Get-FileHash C:\Users\JJ\Desktop\Webcraft\*b93-40*
```

## Host memory evidence

- Gate logs: `T39-b93-39-test\logs\t39L-notrun.gate.txt` (9:54-10:43 PM; it first waited for LATCH1's memgate process until 10:41:42 PM, then waited at the memory gate) and `T39-b93-39-test\logs\t40L.gate.txt` (10:43 PM-1:14:39 AM). Each line reads `gate wait HH:mm:ss locks=0 free=<GB>`. The last line was `gate wait 01:14:39 locks=0 free=5.81`.
- Summary over both files: `Count 1082, Minimum 4.64, Maximum 6.19, Average 5.78` (GB free, `Win32_OperatingSystem.FreePhysicalMemory`).
- `locks=0` the whole time: no other test browser held a slot. The last lock event is `2026-12-28T21:03:59 P4 released browser.lock: ... LATCH1-l1L pid=19256`.
- Largest processes, read at 9:58 PM, 10:29 PM, 10:41 PM and 1:15 AM: `llama-server` pid 21508 (8,848 MB) and pid 39324 (3,123 MB), together about 12 GB. They are not mine and were left alone as the brief and the ruling say. JJ's Chrome used about 4.4 GB (9:58 PM) and was not touched either.

## Checks (both b93-40 pages): all not run (host memory)

| # | check | t40L Lithium | t40P plain |
|---|---|---|---|
| 1 | WebGPU on cold start and after F5, no WebGPU error | not run (host memory) | not run (host memory) |
| 2 | PolyPlus 3D lobby scene (vs `T29-b93-29-test\shots\t29L-lobby5.png`), 0 `did not load`, 0 `lobby can't run` | not run | not run |
| 3 | strict for b93-40: 0 `Failed to prepare the custom main menu panorama` cold and after F5, `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native`, `Custom main menu panorama loaded`, `cubeMapReady=1`, 0 `getTextureManager`, no 30 s game-thread stall | not run | not run |
| 4 | countdown after F5 within a few seconds; `Start-up took` box hides after about 8 s (cold too) | not run | not run |
| 5 | settings kept after F5; Right Shift opens OneConfig | not run | not run |
| 6 | lobby keeps drawing after a 60 s hide; 10-minute lobby FPS with minimised seconds left out | not run | not run |
| 7 | 5-minute stay on 127.0.0.1:25599 with 0 disconnects | not run | not run |

No logs or screenshots exist for these checks, because no browser started. `logs\t40L.stdout` and `logs\t40L.console.log` were never created, and `shots\` is empty.

## Harness prepared (ready for a rerun, test side only)

All in `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T39-b93-39-test\tools\`:
- A copy of `T37-b93-37-test\tools`, with `p4-run.py` replaced by SCN1's version: `SCN_ALLOW` hosts reach the network, and Playwright aborts every other https host, as before. FPS2's `wstay`/`min`/`osmin` steps were merged in.
- `patch39.py` (already applied):
  - `memline` logs a `[FPS2win] windowState=... visibility=... hasFocus=...` line with every memory line, so every stay, soak and idle period records the OS window state (FPS2 section 5).
  - `soak` closes a OneConfig screen that opens in-world with Escape and keeps going, instead of stopping (T37P's 220 s soak).
- `locked.py` from FPS2 (slot-1 stop floor 1.5 GB). `probe-scn.js` and `memgate.py` from SCN1.
- `gate.ps1`: waits for at least 7 GB free for 60 s in a row and 0 browser locks. It then sets `MODS_DIR=testpack-jj\mods` (148 jars, plus `FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar`), `SCN_ALLOW=cdn.modrinth.com` and the relay ws://127.0.0.1:8765 (pid 21764, listening), with server 127.0.0.1:25599 (pid 28728, listening, checked 9:55 PM).
- `run39.ps1 -tag <tag> -html <page>`: the launcher (cold start up to the lobby, then steps from `logs\<tag>.repl.txt`).
- `count.py`: added patterns for `getTextureManager`, `Boolean.booleanValue`, `[mods] SCN1`, `[mods] LATCH1: CountDownLatch runs as`, `CountDownLatch.await`, `Custom main menu panorama loaded`, `gave up after 30`, `[S11] stall`, `windowState=minimized`, `WebGL2 forced`, `Soft-stub` and `scn-net`.
- `an39.py TAG [from to]...`: checks countdown accuracy after "Compiling mods" for each start, counts jumps back up, and times how long the `Start-up took` box stays. It also reports `[LAG1]` FPS per time range, counting only windows where `[FPS2win] windowState=normal visibility=visible`. I tested it on T37's `t37L` log: it reproduced T37's 34 s F5 countdown error and the box that stayed 25 s.

Rerun command, once the gate can open:
```
cd C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T39-b93-39-test
powershell -NoProfile -File tools\run39.ps1 -tag t40L -html C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html *> logs\t40L.gate.txt
powershell -NoProfile -File tools\run39.ps1 -tag t40P -html C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html *> logs\t40P.gate.txt
```

## Not checked, clean-up

- Nothing in the browser was checked, on either build.
- After stopping at 1:15 AM: 0 `chrome.exe` with `T39-b93` in its command line, 0 leftover T39 processes, no `browser*.lock` held, and no profile folder `prof-t40L` (it was never made).
