# B38: b93-38 = b93-37 with NET5's recipe 740b in place of NET4's 740, item it_5b2597af

Written 2026-12-28, evening PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B38-b93-38-build`, `H` = `...\webcraft-goal\handover`, `N` = `H\NET5-740-lobby-scenes`.

**Offline build, delivered to the Desktop.** No browser, CDP, test Chrome, InitTest or engine build. No file in another hand-over was edited: the builder, diff tool, checklist maker and WGP1's harness are copies or new files in `B\tools`; the fix inputs are byte copies in `B\inputs`. NET5's harnesses were run in place from `N\tools` (read only; they write nothing there). Nothing is switched off, skipped, forced or stubbed.

## 1. Inputs (byte copies, `B\logs\inputs-sha256.txt`)

| copy in `B\inputs` | from | sha256 |
|---|---|---|
| `r740b\740-NET4-gate-async-futures.json` | `N\recipes\` (same name) | `F84E489F4DABC5C361F8EBBFE165149E8515D128D525ABB2C5BE98C908E95E08` (= NET5 section 3) |
| `r800\800-WGP1-webgpu-security-fallback.json` | `H\B37-b93-37-build\inputs\r800` | `630906520C6ACE5C2D98D5A6DFE35EC58960A2D72E120B13A42151030B31843D` (= B37) |
| `r801\801-FRZ2-null-js-throw.json` | `H\B37-b93-37-build\inputs\r801` | `99A6797F6413339C611DA08A7026D5A91DF62E553649F986F16B54FB92C3E3E7` (= B37) |
| `ports\FRZ2\FRZ2-ports.json` | `H\B37-b93-37-build\inputs\ports\FRZ2` | `36B36C7EC24D24DB811DFE5C656E4B0E71D44F1E5B5299F6406F37B13B30A8B8` (= B37) |

## 2. Build

Builder `B\tools\split-b38.py b34 lithium|plain` = B37's `split-b37.py` with exactly these changes (`fc` checked, each replacement asserted to match once):
- the `r740` entry of the `b34` recipe list resolves to `B\inputs\r740b` (740b) instead of `B34S\inputs\r740` (740). Same position in the line, so 740 is not applied at all;
- r800 / r801 and the FRZ2 ports dir point at B38's byte copies (same sha256 as B37's);
- output `B\build\...-b93-38...`, tag `B93-38`.

Recipe order is unchanged from b93-37: `... r721, r740 (now 740b), r780, r790 (BLK2), r800 (WGP1), r801 (FRZ2)`; FRZ2 port is still the first `--ports` dir. Logs `B\logs\build-lithium.log`, `build-plain.log`, empty `.err`. Summary by `H\B34S-b93-34-stage\tools\summ.py`:

| | b93-38-lithium | b93-38 (plain) |
|---|---|---|
| file | `B\build\webcraft-v31-preview-b93-38-lithium.html` | `B\build\webcraft-v31-preview-b93-38.html` |
| bytes | 134,817,244 | 134,817,240 |
| sha256 | `AF19BD95979606F98836F304CA499D6C9CCBDBE211736169D1385A692C7D05A4` | `4EEEC1388700F77EE38A746F23AB9CD23B24ADFC39196B859107BC9BCFA8D92A` |
| ok / FAIL / skip | **366 / 0 / 1** (as b93-37) | **366 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| NET4-740-a..p | all 16 `exact x1 renamed {}` | same |
| ports / gpu / recipes | 656 / 56 / 367 (as b93-37) | same |
| multi-site / fuzzy | 10 / 60 (as b93-37) | 10 / 59 (as b93-37) |
| weave tag line | `313 of 367 recipes keyed, 14 neutral-listed left out` | same |
| cache tag | `wc-4619205b5c` (b93-37 `wc-c47b1474a1`) | `wc-a7bf615a13` (b93-37 `wc-507bbc2bf8`) |
| syntax | `syntax check: ok 12 scripts` | same |

**Build log vs b93-37** (`B\tools\logdiff.py` -> `B\logs\logdiff.txt`): after normalising build names, the r740 dir path and cache tags, the 372-line logs differ only in the final `wrote ... <bytes> ... key ...` line on each page. So every recipe entry has the same status and the same match kind (exact x1 / fuzzy / multi-site) as in b93-37: every anchor that matched once still matches once.

The cache tag changes (740's entry is keyed), so the first load of b93-38 compiles cold.

## 3. Proof: the only difference from b93-37 is 740 -> 740b

`B\tools\diff38.py OLD(b93-37) NEW(b93-38) DUMPDIR` over all 39 parts (chunks, inline scripts, jvm members, js_all members, boot slots). Raw output `B\logs\diff38-lithium.txt`, `diff38-plain.txt`; both `RESULT PASS`:
- 740 and 740b have the same 16 ids, anchors and targets; only `NET4-740-a-helper`'s replacement differs (matches NET5 section 3);
- every non-container part is byte-equal to b93-37 except `jvm:js_translator`;
- `jvm:js_translator` of b93-38 = b93-37's translator with the one 740 a-helper replacement (present once in b93-37) swapped for 740b's, after cache-tag normalisation;
- all 16 740b replacements are in the b93-38 translator exactly once; the old 740 a-helper text is in it 0 times; `net5Peek` 0 -> 3 and `net5Is` 0 -> 5 occurrences;
- only container differing: `chunk:p-jvm`; ota-hash keys that differ from b93-37: only `p-jvm`.

## 4. Offline checks on b93-38

All with KiroCrew.exe and `ELECTRON_RUN_AS_NODE=1`. The scripts were cut from the b93-38 pages by diff38 into `B\src\b38L|b38P\` (`inline_0.js`, `js_all_runtime.js`, `jvm_js_translator.js`).

- **node --check** (`B\logs\nodecheck.txt`): 6/6 exit 0; control `B\logs\bad.js` exit 1.
- **NET5: NET4's harness on 740b**, `N\tools\t740-net5.js <b38 translator> <B33S b33X translator (old)> <NET3 b33X+730 translator> --mutants` (`B\logs\t740-b38L.txt`, `t740-b38P.txt`): **18 pass / 0 fail, all 9 mutants caught** on both pages. Same as NET5 section 4 (`N\logs\t740-b33L-740b.txt`): same 18 ok lines, same mutant list and failed-check counts (timings and mock-server ports vary per run).
- **NET5: real runtime test**, `N\tools\t740b-real.js <B33S translator (old)> <b93-37 translator> <b93-38 translator>` (`B\logs\t740b-real-b38L.txt`, `-b38P.txt`):
  - old: stubs [], moved 0;
  - b93-37 (740): chains ok, 3 network tasks moved and answered, **FAIL** "gate created no new class stub" (`java/util/concurrent/AbstractExecutorService`) — the defect NET5 found in 740;
  - **b93-38 (740b): all three ok** (chains equal old, 3 network tasks moved to fibers and answered, no new stub).
  - Same pattern as NET5's `t740b-real-b33L/P.txt` (740 FAIL with that stub, 740b all ok). The overall `RESULT: 1 failed check(s)` line is the intended b93-37 control failing, exactly as in NET5's log.
- **WGP1** `t800.js --mutants` (copy `B\tools\t800.js`, reads `B\inputs\r800`, same sha256): `B\logs\t800.txt` = `shipped: 14 pass, 0 fail`, `mutants caught 5 of 6`, `RESULT PASS` (as B37 section 5). Its page parts (inline 0, translator entry 1) are unchanged per section 3.
- **FRZ2**: ports 656, `FRZ2-800a/b/c exact x1`, `syntax check: ok 12 scripts` (build logs); More Culling port in each b93-38 translator exactly once (`B\logs\frz2-port-count.txt`); `js_all:runtime` byte-equal to b93-37.

## 5. Checklist

`B\v31-preview-b93-38-WHAT-TO-TEST.txt` (18,612 bytes, sha256 `53B12A20CA5E0AF4080BFEC55C5A51F9B67B9C32D908E6B65FCBB8FF46DCC13E`), made by `B\tools\mkcheck38.py` from B37's b93-37 checklist with exact one-time replacements (it stops if an anchor is not found once):
- title, Desktop and build paths, intro (b93-38 = b93-37 + 740b);
- new "What is new" bullet (PolyPlus lobby on a first start, recipe 740b);
- new step 8c (NET5's check): cold start reaches the PolyPlus lobby, 0 `did not load`, 0 `lobby can't run`, no `Soft-stub` for SessionService/ProfileResult, and the `[net] NET3 ... -> background fiber` / `NET4 ... -> background fiber` lines still show (downloads still off the main thread), on both files;
- Console list: `did not load` 0, `The lobby can't run` 0, SessionService/ProfileResult soft-stubs 0;
- new "If something fails" item (vanilla title screen or scene `did not load`).
Everything else is unchanged from b93-37's file.

## 6. Desktop (`B\logs\desktop-sha256.txt`)

No file of these names existed in `C:\Users\JJ\Desktop\Webcraft\`, so nothing was overwritten. sha256 read back from the Desktop:

| Desktop file | sha256 | = build |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38-lithium.html` | `AF19BD95979606F98836F304CA499D6C9CCBDBE211736169D1385A692C7D05A4` | yes |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38.html` | `4EEEC1388700F77EE38A746F23AB9CD23B24ADFC39196B859107BC9BCFA8D92A` | yes |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-38-WHAT-TO-TEST.txt` | `53B12A20CA5E0AF4080BFEC55C5A51F9B67B9C32D908E6B65FCBB8FF46DCC13E` | yes |

## 7. Not checked, risks

- No browser run (b93-38 gets its own test chat). NET5's lobby proof (n5J) was on b93-36s + 740b, without WGP1/FRZ2; 740b touches only the translator's 740 helper, which neither WGP1 nor FRZ2 edits, but the combined page has not been loaded.
- NET5's open point still holds: with the old 140-jar test pack, the scene NPE also came with 740b (n5P); with JJ's pack (testpack-jj) the lobby loaded. The test chat should use JJ's pack and note which pack it used.
- 740b's gate misses network calls reachable only through classes not defined yet at probe time (NET5 section 7); those keep the inline path.
- Disk: `B\build` 2 x 135 MB, `B\src` about 34 MB of dumps (can be deleted).

## 8. Reproduce

```
cd B\tools
python split-b38.py b34 lithium > ..\logs\build-lithium.log ; python split-b38.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python logdiff.py
python diff38.py H\B37-b93-37-build\build\webcraft-v31-preview-b93-37-lithium.html ..\build\webcraft-v31-preview-b93-38-lithium.html ..\src\b38L
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' t800.js --mutants
cd N\tools
& 'C:\Program Files\KiroCrew\KiroCrew.exe' t740-net5.js B\src\b38L\jvm_js_translator.js H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js H\NET3-sync-xhr\work\translator-b33L-730.js --mutants
& 'C:\Program Files\KiroCrew\KiroCrew.exe' t740b-real.js H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js H\B37-b93-37-build\src\b37L\jvm_js_translator.js B\src\b38L\jvm_js_translator.js
python B\tools\mkcheck38.py
```
Same with `plain` / `b38P` / `b33P` / `b37P` (no `-lithium`). Note: KiroCrew.exe does not set `$LASTEXITCODE` in PowerShell; use `Start-Process -Wait -PassThru` to read exit codes.
