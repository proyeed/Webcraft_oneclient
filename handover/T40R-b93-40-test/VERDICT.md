verdict: fail

# T40R: independent browser rerun of Webcraft b93-40 (Lithium, then plain), item it_931486a4

Tester: T40R, 2026-12-29 1:16 AM-7:10 AM PST (PC clock). I built none of b93-40 and changed no build or recipe. I copied nothing to the Desktop and did not touch llama-server, Ollama or JJ's Chrome.

**Why it fails:** no check could run because of host memory. The memory gate (JJ's rule: at least 7 GB RAM free for 60 s in a row before a test browser starts) never opened between 1:16:49 AM and 7:10:12 AM. In 2,089 gate samples (one every 10 s), free RAM was 4.82-6.74 GB, average 6.04 GB. **Not one sample reached 7 GB.** `locks=0` the whole time, so no other test browser held a slot. I stopped waiting at 7:10 AM because a full Lithium run takes about 30 minutes (cold start, 10-minute lobby, hide, F5, join, 5-minute server stay) and could not finish before the 7:45 AM stop. No browser was started, so every check is **not run (host memory)**, on both pages. This says nothing about the build itself.

## Builds (sha256 read 1:16 AM and again 7:10 AM, both equal to `B40-b93-40-build\HANDOVER.md` and the brief)

| run | page | sha256 | result |
|---|---|---|---|
| t40L | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html` | `7C407A48D3A3F75797510DAF7FE807A18264F154104F2ADE0437DE4CA6368F66` | queued 1:16:48 AM behind the gate, **never started**, stopped 7:10 AM |
| t40P | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html` | `27E453492D5F6CE98FF473B6EED2BFEB9FB3001C9CC6DFB4E7EBAAA1FAFE61A1` | **not run** (it was to follow t40L) |

```
Get-FileHash C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40*.html
```

## Host memory evidence

- Gate log: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T40R-b93-40-test\logs\t40L.gate.txt`. Its first wait line is `gate wait 01:16:49 locks=0 free=5.69` and its last is `gate wait 07:10:12 locks=0 free=6.5`.
- Summary over the gate log: `Count 2089, Minimum 4.82, Maximum 6.74, Average 6.04` (GB free, `Win32_OperatingSystem.FreePhysicalMemory`). Samples at 7 GB or more: 0. Samples with a lock held: 0.
- Largest processes at 7:10 AM: `llama-server` pid 21508 (8,848 MB) and pid 39324 (3,123 MB), about 12 GB together. They are not mine and were left alone, as the brief says.
- Last lock event in `locks\lock-events.log`: `2026-12-28T21:03:59 P4 released browser.lock: ... LATCH1-l1L pid=19256`. No test browser ran on this PC during the whole wait.
- The earlier T39 attempt (`T39-b93-39-test\VERDICT.md`) had the same cause from 9:54 PM to 1:15 AM: 4.64-6.19 GB free. Counting both items, the gate has not opened for about 9 h 15 min.
- Test server 127.0.0.1:25599 (java pid 28728) and relay ws://127.0.0.1:8765 (python pid 21764) were listening at 1:16 AM, so check 7 was ready to run.

## Checks: all not run (host memory)

| # | check | t40L Lithium | t40P plain |
|---|---|---|---|
| 1 | WebGPU on cold start and after F5, no WebGPU error | not run (host memory) | not run (host memory) |
| 2 | PolyPlus 3D lobby scene (vs `T29-b93-29-test\shots\t29L-lobby5.png`), 0 `did not load`, 0 `lobby can't run` | not run | not run |
| 3 | 0 `Failed to prepare the custom main menu panorama` cold and after F5, the panorama showing, `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native`, `Custom main menu panorama loaded`, `cubeMapReady=1`, 0 `getTextureManager`, no 30 s game-thread stall | not run | not run |
| 4 | countdown after F5 within a few seconds of the real time; `Start-up took` box hides after about 8 s (cold too) | not run | not run |
| 5 | settings kept after F5; Right Shift opens OneConfig | not run | not run |
| 6 | lobby keeps drawing after a 60 s hide; 10-minute lobby FPS, minimised seconds left out | not run | not run |
| 7 | 5-minute stay on 127.0.0.1:25599 with 0 disconnects (OneConfig screens closed during the stay) | not run | not run |

No console log, stdout or screenshot exists for any check: `logs\t40L.stdout` and `logs\t40L.console.log` were never created, and `shots\` is empty.

## Harness (ready for a rerun, test side only)

`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T40R-b93-40-test\tools\` is a copy of `T39-b93-39-test\tools`, with `run39.ps1` pointed at T40R. It contains:
- T37's tools.
- SCN1's `p4-run.py`: only `cdn.modrinth.com` reaches the network (`SCN_ALLOW`), and every other host is blocked as before.
- FPS2's `wstay`/`min`/`osmin` steps, plus a `[FPS2win] windowState=...` line with every memory line, so minimised seconds can be left out of FPS.
- A soak that closes OneConfig screens with Escape and goes on.
- FPS2's `locked.py`, which stops a run when free memory stays below 1.5 GB.
- `gate.ps1`, which opens at 7 GB for 60 s with 0 locks and uses testpack-jj (148 jars plus the FRZ1 stand-ins jar).
- `count.py`, with LATCH1, panorama and SCN1 patterns added.
- `an39.py`, which reports countdown error after "Compiling mods", how long the `Start-up took` box stays, and LAG1 FPS counted only while the window is normal and visible.

Rerun:
```
cd C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T40R-b93-40-test
powershell -NoProfile -File tools\run39.ps1 -tag t40L -html C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html *> logs\t40L.gate.txt
powershell -NoProfile -File tools\run39.ps1 -tag t40P -html C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html *> logs\t40P.gate.txt
```

## Not checked, clean-up

- No browser check on either page. With about 12 GB held by the two llama-server processes, the PC sits at about 6 GB free, so this gate cannot open until they exit.
- After stopping at 7:10 AM, nothing of this test was left running: 0 `chrome.exe` with `T40R` in its command line, 0 leftover T40R processes, no `browser*.lock`, and no `prof-t40L` folder (it was never made).
