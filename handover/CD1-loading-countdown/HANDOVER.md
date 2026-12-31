# CD1: loading-screen countdown in b93-34s, checked offline and fixed (item it_6afb8c9f)

Written 2026-12-28, about 2:00 PM PST. `C` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CD1-loading-countdown`, `H` = `...\webcraft-goal\handover`.
**Offline only.** No browser, CDP, test Chrome or Desktop copy. Nothing in another hand-over was edited. No mod feature is touched: recipe 780 changes only Webcraft's own countdown arithmetic (S10-215) in boot slot 4.

## 1. Verdict

The countdown in b93-34s was **wrong on every first start** and slightly wrong after the lobby freeze. Recipe **780** fixes it. With 780, the offline harness passes every check on both pages. Without it, the same harness fails.

## 2. Where the countdown is and where its numbers come from

- Code: boot slot 4, the same bytes in both b93-34s pages (sha256 `594BBD90...6EB6D`). It is S10's `s10.js` byte for byte (`H\S10-countdown`, recipe 215), plus S11-290, which paints the digits as CSS "wheels" so they keep counting while the main thread is frozen. No later recipe changed S10's code (searched every recipe json for `__s10`).
- Steps and their ends come from Console lines: `Compiling mods` ends at `[mods] client mixin timing:`, `Starting Minecraft` at the first `Reloading ResourceManager:`, `Loading resources, pass 1` at the first `Resource reload finished`, and `Building the menu` at the lobby, when Webcraft's `W()` sets `C.titleSeen` on the first lobby frame. `pass2` and `finish` are added only when pass 2 is expected.
- Stored timings: localStorage `webcraft.s10.eta`. It holds one cold record and one warm record per build cache key, plus the device's last cold start and last start of any build. Only the newest 4 builds are kept.
- **First start with nothing stored:** it shows `estimating time left` until compile ends. After that it uses a built-in step shape, scaled by this device's compile time.
- **After F5:** it uses this build's warm record, or if there is none, its cold record. It is rescaled every second by how fast this start's finished steps went.
- **New build:** it uses the device's last cold start, from the other build.

## 3. What was wrong (from the code, confirmed in T25/T29 logs)

1. **It expected a resource pass 2 that b93 no longer has.** `S.p2=!S.om||...` assumes a pass 2 whenever options.txt has no mod packs, which was true on b90. Since S8, b93 runs one pass even on a fresh profile: each of the 4 cold starts in T25 and T29 has exactly one `Reloading ResourceManager` before the lobby. So on a first start, it added pass 2 and finish (72 s + 33 s on our PC) to the estimate. At the lobby it then kept a number on screen for 30 s while it waited for a pass 2 that never came. The S11 summary lines show this happening: in T29L it ended at 2:19 although the lobby was at 1:44.
2. **The built-in first-start shape came from b90** (CHK-b90-4: menu 97 s). On b93 the menu step takes about 29 s. Together with point 1, a first start showed 2:57 with 1:02 really left, and 2:02 left when the lobby appeared. On a Chromebook (x4) it showed 11:51 with 4:10 really left.
3. **Going from a cold history to a warm start read low.** A warm compile reuses the Mixin cache and is about 25% shorter, so it pulled the speed factor down for every later step, even though those steps are not faster. On a Chromebook F5 it sat at 0:00 or "almost done" for 42 s.
4. **"Start-up took" was up to 22 s too long.** The lobby build freezes the main thread for 14-20 s right after the first lobby frame (T29P: a 14.1 s stall at 102.5 s). The 1 s timer only saw the lobby once that freeze ended.

Not wrong: it never shows a negative time, and it never jumps up by more than 3 s per second. The warm F5 case was already within 0-2%.

## 4. Recipe 780 (`C\recipes\780-CD1-countdown-b93.json`, boot:4, 4 entries, all exact x1; generator `C\tools\mk_cd1.py`)

sha256 `8386E23CA41B9FD68967AE14F5D3C14B3DDA1EDB5B7FB3BC0D96BEED35F50A53`. It anchors on S10-215's text, so it must come after 215 and S11-290 (put it last).

| id | change |
|---|---|
| `CD1-780a-b93-step-shape` | built-in shape = mean of T29 b93-29 starts. Cold: 23.1/17.5/32.6/29.5 s. Warm: 17.8/14.4/31.6/24.6 s. pass2/finish keep b90's numbers and are used only if a pass 2 line really comes |
| `CD1-780b-no-pass2-by-default` | `S.p2=!!(S.hist&&S.hist.om&&S.hist.p2)`: pass 2 is expected only when this device's last start really had one. An unexpected pass 2 is still added when its line arrives, using S10's existing path |
| `CD1-780c-speed-without-cold-warm-compile` | the compile step is left out of the speed factor when this start and the history differ in cold/warm |
| `CD1-780d-lobby-time-from-console` | the lobby time is taken on the first Console line after `C.titleSeen` is set. Lines keep coming during the freeze, so the countdown ends at the real lobby time. Wrapped in try, so it cannot break the console hook |

Records that b93-8 to b93-34 already stored stay valid: their first-start records have `p2:false`.

## 5. Offline harness (`C\tools\t_cd1.js`)

It replays the real b93 140-jar Console logs T25L, T25P, T29L and T29P (each a cold first start on an empty profile, then F5). The log time maps 1:1 to a PC (x1) and is stretched x4 for a Chromebook. Each simulated device gets its own fake localStorage, and the timer ticks once per second. **The timer does not run inside any main-thread block** listed in that page's `[S11] stall` lines. During a block, the screen shows S11's wheel counting the last painted value down to 0:00 and holding there, as in the real page. The hook runs before `W()`, as in the real page.

There are 4 cases per log and speed, 32 runs in all:
- first start on an empty device
- F5 (history from that cold start)
- second F5 (warm history)
- a new build, replaying the other log's cold start on that device

The T29 runs are circular for the first-start shape, because 780a takes its shape from T29. The T25 runs are the fair test.

Checks:
- no negative time
- it never rises more than 3 s in one tick
- after the lobby, no non-zero time stays for more than 1 s on a free tick, or more than 10 s frozen inside a block
- before the lobby, it never sits at 0:00 or "almost done" longer than max(15 s, 15% of the start)
- the median error on first starts is at most 35%
- `Start-up took` is within 2 s of the real lobby time

| | old b93-34s (`C\t_cd1-old-b93-34s.txt`) | with 780 (`C\t_cd1-new.txt`, `t_cd1-built-lithium.txt`, `t_cd1-built-plain.txt`) |
|---|---|---|
| result | **FAIL** | **ALL PASS** |
| first start, median error | 233-331% | 15-26% (T25, fair: 20 / 22 / 24 / 26%) |
| first start, T29L PC: shown at 40% / at the lobby | 2:57 (true 1:02) / 2:02 | 1:08 (true 1:02) / ends, "Start-up took 1:44" |
| first start, Chromebook T29L: shown at 50% | 11:09 (true 3:28) | close (median 15%) |
| non-zero time after the lobby (free ticks / frozen) | up to 30 s / 82 s | 0 s / at most 6 s, on 1 run, while the lobby itself is frozen |
| "Start-up took" off by | up to 22 s | 0 s in all 32 runs |
| F5 from a cold history, Chromebook, at 0:00 before the lobby | 42 s | 21 s |
| second F5 (warm), median error | 0-2% | 0% |
| negative / rise > 3 s per tick | none / none | none / none |

Known limit (`shortcut:`): a new build, or a cold-to-warm F5, on a slow device can still sit at 0:00 or "almost done" for up to 52 s of a 7 min start (12%). This happens when the new build's menu step is slower than the old build's, which the countdown cannot know in advance. It corrects on the next start, once this build has its own record.

Run: `$env:ELECTRON_RUN_AS_NODE='1'; & "C:\Program Files\KiroCrew\KiroCrew.exe" C\tools\t_cd1.js <slot4.bin> [out.txt]`. Step times per log: `tools\steps.js`.

`H\S10-countdown\tools\t_note.js` (S10's note-box test) fails the same way on the old b93-34s slot 4 and on the new one. S11-290 now paints through child spans, so its fake element's `textContent` stays empty. The test is out of date, not broken by 780. Not fixed here.

## 6. Check builds (not delivered)

- Builder: `C\tools\split-cd1.py b34 lithium|plain`. It is B34S's `split.py` with `C\recipes` added after `r740`, output to `C\build`, and tag `B93-34S-CD1`.
- Commands (from `C\tools`): `python split-cd1.py b34 lithium > ..\logs\build-lithium.log` and `python split-cd1.py b34 plain > ..\logs\build-plain.log`. Both exit 0.

| | lithium | plain |
|---|---|---|
| file | `C\build\webcraft-v31-preview-b93-34s-lithium.html` | `C\build\webcraft-v31-preview-b93-34s.html` |
| bytes | 134,801,937 (b93-34s +64) | 134,801,937 |
| sha256 | `99A532841D92851952D54CF2CA13566D16D06F80D34F8F499DE268989F3C4FD7` | `82E98DA2BB4FAA32580F7B77AA50623432E4D247B678331ACC472737E8684418` |
| recipes ok / FAIL / skip | 360 / 0 / 1 (b93-34s 356/0/1, +4 CD1-780, all `exact x1`) | 360 / 0 / 1 |
| syntax | `syntax check: ok 12 scripts`. Slot 4 also passes a `vm.Script` check (`C\tools\check.js`) | same |
| cache tag | `wc-e2dffaff55` (same as b93-34s) | `wc-c59a2ec6b6` (same) |
| extracted vs b93-34s (`C\xL`/`xP` vs `C\nL`/`nP`) | only `boot\slot4.bin` differs. It is byte-equal to `C\slot4-patched.bin` (sha256 `79CC5917...EEE83`), and the harness gives ALL PASS on it | same |

Fold-in: copy `C\recipes\780-CD1-countdown-b93.json` into a recipe dir placed after `r740` (or anywhere after S10-215 and S11-290) on both lines. Then expect +4 `ok CD1-780* boot:4 exact x1`, still 0 FAIL, and an unchanged cache tag. If 780 is already taken on that line, rename the file and ids; nothing depends on the number.

## 7. Checklist step for JJ (for WHAT-TO-TEST)

```
Countdown on the loading screen (the small box at the top of the page)
1. Open the new page. For the first ~25 s the box says "Start-up: estimating time left". That is normal.
2. After that it shows "about M:SS left" and counts down. Now and then it may freeze for a bit and then jump; that is the game being busy, also normal.
3. It should reach 0:00 (or say "almost done") about when the OneClient lobby appears. It should NOT still show a minute or more once the lobby is on screen.
4. When the lobby appears, the box says "Start-up took M:SS" for 8 s, then goes away. Tell us that time, and roughly what number the countdown showed when the Mojang loading bar first appeared.
5. Press F5. This time a number shows almost at once, and it should be close (within about 10-15 s on a PC) all the way to the lobby.
```

## 8. Not checked / risks

- Not seen in a real page, because JJ is online and is the only tester. The fix rests on 4 kept b93 logs from one PC, and the Chromebook case is those logs stretched x4.
- The shape in 780a is from b93-29. Newer recipes that speed up a step make the first-start number read a little high until the device's own record exists, which is after one start.
