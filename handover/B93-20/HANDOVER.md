# B93-20: b93-19 + 320 hardening + S15 + OPT1 + MSA1 + MIX2; MSA1 relay started

Written 2026-12-27, about 4:00 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-20`. Static checks only: no browser run. Older Desktop files were not touched.

## 1. Re-read of recipe 320 (B93-19) for start-up blockers

- **`this` binding:** every wrapper calls `o.apply(this, arguments)` on the same object. Correct.
- **Promises:** the `onSubmittedWorkDone` wrapper returns the original promise (`p`). The extra `then` only reads the time. Correct.
- **Not configurable:** WebGPU and WebGL2 prototype operations are WebIDL operations, so they are writable and configurable. `wrap` also sits inside the install `try`. Not a blocker.
- **Exceptions in the matrix check:** this was the weak spot, now fixed.
  - In `writeBuffer` and `bufferSubData`, the diagnostic code ran before the real call without its own `try`.
  - `f32()` and `proj()` are mostly guarded, but anything they missed would have thrown out of the wrapper and skipped the real GPU write. That can stop a start.
  - **Fix:** `B\recipes\322-B93-20-harden-320.json` puts all diagnostic work in `try{...}catch(e){}`, so the original call always runs.
- **Extra work on a cold start:** 320 also ran its own endless `requestAnimationFrame` loop from page start. During start-up the loader's rAF shim (S1/S7) answers every call with a 20 ms timer race. That cannot stop the start, but it adds main-thread wakeups for the whole cold compile.
  - 322 removes that loop and counts frames from submits (`frames (submits) N` in the line).
- **Log volume:** one first-matrix line plus one line per 10 s, at most 90. Not a problem.
- **Conclusion:** nothing in 320 is a proven blocker. b93-19's first start is cold, about 3+ minutes to the lobby (new translator recipes change the cache tag), so "didn't wait long enough" is the likely reading. 322 removes the two risks above.

## 2. Folded in (order after b93-19's dirs: `B93-20\recipes` = S15 as 321 + my 322, then OPT1, MSA1, MIX2)

| item | entries in the build log (both copies) |
|---|---|
| S15 (`S15-71s-stall\recipes\320-S15-long-task-culprit.json`, copied unchanged as `B\recipes\321-S15-long-task-culprit.json`; ids kept; the original is untouched) | `S15-320-helpers`, `-trip`, `-bg-start`, `-bg-end`, `-clock`, all exact x1 |
| B93-20 322 (320 hardening) | 5 entries, exact x1 |
| OPT1 330, 331 | `OPT1-330a-resolver-gson-tojson`, `OPT1-330b-stubreturn-gson-tojson`, `OPT1-331-options-line` (boot:4), exact x1 |
| MSA1 340 | `MSA1-340-user`, `-engine-user`, `-local-player`, `-game-profile` (js_bridge), exact x1 |
| MIX2 350 + ports | `MIX2-350-plan-record-provides`, `-remember-client-deps`, `-pass-plan-1`, `-pass-plan-2`, exact x1. MIX2's ports dir goes first via a new `B93_FIRST_PORTS` in `B93-11\tools\build93_11.py` (placed before `B93-3\ports\*`, the same as MIX2's `build_mix2.py`). Ports 645 -> 646. |

## 3. Builds (free memory 13 GB before), `REAPPLY_TAG_MODE=jvm`

Logs: `B\p20\build.log`, `B\p20L\build.log`. These are b93-19's lines plus the 4 dirs in the order above.

| | b93-20 | b93-20-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-20.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-20-lithium.html` |
| bytes | 135,171,809 | 135,171,809 |
| sha256 | `978B5124551036CC6CBDB0FD2781DAF132D824DAB23A15F2377E38C54EA4EFAA` | `82AD5A582379E10EB69BB0DE9B5D2EEE37E9975C101D81A08E4BFF5EA73CC198` |
| recipes ok / FAIL / skip | **222 / 0 / 1** (`S1-023`) | **222 / 0 / 1** |
| ports | 646, all loaded | 646 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| cache tag | `wc-4f79cdcc41` | `wc-0869f7dde7` |

## 4. MSA1 relay

- Started detached: `Start-Process python "...\MSA1-microsoft-login\relay\msa1relay.py"` (no arguments, as its hand-over documents).
- stdout goes to `B\msa1relay.log`, stderr to `B\msa1relay.log.err`.
- **pid 29420**, listening on 127.0.0.1:8766.
- `/health`: `{"ok": true, "webrtc": false, "name": "MSA1 local relay", "auth": true, "forward": ["api.minecraftservices.com", "plus.polyfrost.org", "sessionserver.mojang.com"]}`.
- The log reads `MSA1 relay ws://127.0.0.1:8766/socket/ (flow wispcraft) ...`.
- M1's relay on 8765 (pid 21764) was not touched.
- It keeps running after this turn, and Kiro does not stop it. To stop it: `Stop-Process -Id 29420`.

## 5. Checklist

`C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-20-WHAT-TO-TEST.txt`:
1. Wait 3-4 minutes for the first start.
2. Still squished? Copy the `[B93-19]` lines.
3. Copy the `[S15]` lines if it freezes.
4. Set options, F5, check they stayed.
5. Optional Microsoft sign-in through relay `ws://127.0.0.1:8766/socket/`: Profile > Microsoft > Link, and JJ types the code at microsoft.com/link.

## 6. Untested

- No browser run.
- 322's guards and the folded recipes have only build-log and syntax checks here; each folded item's own offline tests are in its hand-over.
