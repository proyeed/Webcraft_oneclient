# B40: b93-40 = b93-39 + LATCH1 recipe 811, item it_34675e1e

Written 2026-12-28, about 10:45 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B40-b93-40-build`, `H` = `...\webcraft-goal\handover`.

**Offline build, delivered to the Desktop.** No browser, CDP, test Chrome, InitTest or engine build. No file in another hand-over was edited: the builder, diff tools and checklist maker are copies or new files in `B\tools`; recipe 811 is a byte copy in `B\inputs\r811`. NET5's harness was run in place from `H\NET5-740-lobby-scenes\tools` (read only). Nothing is switched off, skipped, forced or stubbed. LATCH1's copy of 810 was **not** added (810 comes from `H\B39-b93-39-build\inputs\r810`, as in b93-39).

## 1. Recipes

b93-40 = b93-39's full recipe line (382 recipe files with 811; same order, same inputs) + one recipe after 810:

| copy in `B\inputs` | from | sha256 |
|---|---|---|
| `r811\811-LATCH1-countdownlatch-waits-on-fibers.json` (1 entry `LATCH1-811-countdownlatch-waits-on-fibers`, target `jvm:js_translator.js`) | `H\LATCH1-latch-await-fibers\recipes\` | `B2D7EA8C29E04D67F05FCE6D183925798AF1B297398D9FC17C962E0A6554FC62` (byte-equal to LATCH1's file, `B\logs\inputs-sha256.txt`) |

## 2. Build

Builder `B\tools\split-b40.py b34 lithium|plain`, made by `B\tools\mk-split-b40.py` from B39's `split-b39.py` (each replacement asserted once). `fc` (`B\logs\fc-split.txt`) shows only: `B\inputs\r811` appended after `B39\inputs\r810`; output `B\build\...-b93-40...`; tag `B93-40`; header comment.

Free memory before each build step: 5.26 GB (Lithium), 5.52 GB (plain); gate 2.5 GB. Logs `B\logs\build-lithium.log`, `build-plain.log` (UTF-16), `.err` empty. Summary by `H\B34S-b93-34-stage\tools\summ.py`:

| | b93-40-lithium | b93-40 (plain) |
|---|---|---|
| file | `B\build\webcraft-v31-preview-b93-40-lithium.html` | `B\build\webcraft-v31-preview-b93-40.html` |
| bytes | 134,819,744 (b93-39 +1,260) | 134,819,748 (b93-39 +1,264) |
| sha256 | `7C407A48D3A3F75797510DAF7FE807A18264F154104F2ADE0437DE4CA6368F66` | `27E453492D5F6CE98FF473B6EED2BFEB9FB3001C9CC6DFB4E7EBAAA1FAFE61A1` |
| ok / FAIL / skip | **381 / 0 / 1** (b93-39: 380 / 0 / 1) | **381 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| LATCH1-811 | `jvm:js_translator.js exact x1 renamed {}` | same |
| SCN1-810 | `exact x1` (unchanged) | same |
| ports / gpu / recipes | 656 / 56 / 382 | same |
| multi-site / fuzzy | 10 / 60 (as b93-39) | 10 / 59 (as b93-39) |
| weave tag line | `315 of 382 recipes keyed` (b93-39: 314 of 381; 811 is keyed) | same |
| cache tag | `wc-dc984fdcbe` (b93-39 `wc-f0c8132cf3`) | `wc-85a0eb52b6` (b93-39 `wc-fc18ac2340`) |
| syntax (builder) | `syntax check: ok 12 scripts` | same |

**Build log vs b93-39** (`B\tools\logdiff40.py` -> `B\logs\logdiff.txt`): after normalising build names and cache tags, 9 differing lines per page: arg count 366 -> 368, the two recipe count lines (381 -> 382, keyed 314 -> 315), the one new `ok LATCH1-811 ... exact x1` line, and the `wrote` line (size/key). Every older recipe entry has the same status and match kind as in b93-39.

The cache tag changes (811 is keyed), so the first load of b93-40 compiles cold.

## 3. Diff against b93-39: only `jvm:js_translator` differs, by 811 alone

`B\tools\diff40.py OLD(b93-39) NEW(b93-40) DUMPDIR LATCH1-page` over all 39 parts. Output `B\logs\diff40-lithium.txt`, `diff40-plain.txt`; both **`RESULT PASS`**:
- part sets equal (39); every non-container part (inline scripts, jvm members, js_all members, all boot slots incl. 781's `boot:4`) is byte-equal to b93-39 except `jvm:js_translator`;
- `jvm:js_translator`: 811's anchor is in b93-39's translator exactly once; b93-39's translator with it replaced by 811's replacement == b93-40's translator (cache tag normalised);
- 811's replacement is in the new translator exactly once; 810's replacement is still there exactly once (not doubled); `LATCH1` marker 0 times in b93-39, 4 in b93-40;
- b93-40's translator == LATCH1's `webcraft-v31-preview-b93-38-latch1[-lithium].html` translator (b93-38 + 810 + 811, the page LATCH1 built), tag-normalised;
- containers that differ: `chunk:p-jvm` only; ota-hash keys that differ: `p-jvm` only.

## 4. Offline checks

With KiroCrew.exe and `ELECTRON_RUN_AS_NODE=1`, on the scripts cut from the b93-40 pages by diff40 into `B\src\b40L|b40P\`.
- **node --check** (`B\logs\nodecheck.txt`, exit codes via `Start-Process -Wait -PassThru`): 8/8 exit 0; control `B\logs\bad.js` exit 1.
- **NET5 740b harness** (811 sits in the same translator), `t740-net5.js <b40 translator> <B33S b33 translator> <NET3 b33+730 translator> --mutants` -> `B\logs\t740-b40L.txt`, `t740-b40P.txt`: **18 ok / 0 fail, all mutants caught** on both pages, same as B39.

## 5. Checklist

`B\v31-preview-b93-40-WHAT-TO-TEST.txt` (22,969 bytes, sha256 `74B42B7B7B727705446C14A4CF530DD6E9C0B7C3A1700C0BAAB05D0B68F563CC`), made by `B\tools\mkcheck40.py` from B39's checklist with exact one-time replacements:
- title, Desktop and build paths, intro line (b93-40 = b93-39 + 811);
- "What is new" bullet for 811;
- step 8d: the Boolean.booleanValue line is no longer expected (points to 8e);
- new step 8e: **0 `Failed to prepare the custom main menu panorama` lines on the first (cold) start and after F5**, both files; `[mods] LATCH1` lines expected; `Custom main menu panorama loaded from PolyPlus/panorama/...` expected; report any ~30 s freeze;
- Console list: `Failed to prepare the custom main menu panorama` 0 times (was "at most once"); `[mods] LATCH1` expected;
- "If something fails" item for the panorama line / 30 s freeze.

## 6. Desktop (`B\logs\desktop-sha256.txt`)

None of these names existed in `C:\Users\JJ\Desktop\Webcraft\` (the copy step skips an existing name); nothing else there was touched. sha256 read back from the Desktop:

| Desktop file | sha256 | = build |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html` | `7C407A48D3A3F75797510DAF7FE807A18264F154104F2ADE0437DE4CA6368F66` | yes |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html` | `27E453492D5F6CE98FF473B6EED2BFEB9FB3001C9CC6DFB4E7EBAAA1FAFE61A1` | yes |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-40-WHAT-TO-TEST.txt` | `74B42B7B7B727705446C14A4CF530DD6E9C0B7C3A1700C0BAAB05D0B68F563CC` | yes |

## 7. Not checked, risks

- No browser run (a separate test chat tests b93-40). 811 itself has never run in a browser (LATCH1 section 5: its l2L run never started), so it is unproven that the panorama failure line goes away.
- LATCH1's risks apply: a fiber now really waits for a game-thread task (deadlock would end at the 30 s main-thread limit); mod code gets the JVM-native `CountDownLatch`, and a latch handed to engine code is copied, not shared.
- LATCH1's node tests (`L\work\t1`) were not re-run; the translator is equal to LATCH1's tested page translator (section 3). WGP1's t800 and CD2's t_cd2.js were not re-run (their parts are byte-equal to b93-39).
- Disk: `B\build` 2 x 135 MB, `B\src` about 34 MB of dumps (can be deleted).

## 8. Reproduce

```
cd B\tools
python mk-split-b40.py
python split-b40.py b34 lithium > ..\logs\build-lithium.log ; python split-b40.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python logdiff40.py
python diff40.py H\B39-b93-39-build\build\webcraft-v31-preview-b93-39-lithium.html ..\build\webcraft-v31-preview-b93-40-lithium.html ..\src\b40L H\LATCH1-latch-await-fibers\build\webcraft-v31-preview-b93-38-latch1-lithium.html
python mkcheck40.py
cd H\NET5-740-lobby-scenes\tools
cmd /c "KiroCrew.exe t740-net5.js B\src\b40L\jvm_js_translator.js H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js H\NET3-sync-xhr\work\translator-b33L-730.js --mutants > B\logs\t740-b40L.txt 2>&1"   (ELECTRON_RUN_AS_NODE=1)
```
Same with `plain` / `b40P` / `b33P` (no `-lithium`).
