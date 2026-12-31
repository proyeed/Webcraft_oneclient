# B41: b93-41 = b93-40 with LATCH1 recipe 811 v3 (replaces 811 v2), item it_ceaae6da

Written 2026-12-29, about 10:00 AM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B41-b93-41-build`, `H` = `...\webcraft-goal\handover`.

**Offline build, delivered to the Desktop.** No browser, CDP, test Chrome, InitTest or engine build was used. The running b93-40 test (its Chrome, locks and folders) was not touched. No file in another hand-over was edited. The builder, diff tools and checklist maker are copies or new files in `B\tools`, and recipe 811 v3 is a byte copy in `B\inputs\r811`. NET5's harness was run in place from `H\NET5-740-lobby-scenes\tools` (read only). Nothing is switched off, skipped, forced or stubbed.

## 1. What changed

b93-41 uses b93-40's full recipe line (382 recipe files, same order, same inputs) with one file swapped:

| | B40 (`H\B40-b93-40-build\inputs\r811\`) | B41 (`B\inputs\r811\`) |
|---|---|---|
| file | `811-LATCH1-countdownlatch-waits-on-fibers.json` (v2) | same name, **v3** |
| id / anchor | `LATCH1-811-countdownlatch-waits-on-fibers` | same id, same anchor (checked by diff41) |
| sha256 | `B2D7EA8C29E04D67F05FCE6D183925798AF1B297398D9FC17C962E0A6554FC62` | `A5682AD955D8F8CCB08582A992695F94A8662F710D2FB553C2C14F4470F881A0` (= LATCH1 `r811v3\` and `recipes\`, `B\logs\inputs-sha256.txt`) |

Why v3 exists (LATCH1 HANDOVER section 7): v2's native `CountDownLatch` entry had no `engine===true`, so Webcraft's engine attach deleted it and mod code got the engine latch again. v3 sets `engine=!0` on the entry returned by `registerNativeClass` (`latchDef.engine=!0`), so the native is kept.

## 2. Build

Builder: `B\tools\split-b41.py b34 lithium|plain`, made by `B\tools\mk-split-b41.py` from B40's `split-b40.py` (each replacement asserted once). `fc` (`B\logs\fc-split.txt`) shows only these changes: the r811 dir (`B40\inputs\r811` -> `B41\inputs\r811`), the output `B\build\...-b93-41...`, the tag `B93-41`, and a header comment.

Free memory before each step (`B\logs\mem-gate.txt`, gate 2.5 GB): Lithium build 3.97 GB at 9:49, plain build 5.12 GB at 9:51, diffs 3.88 / 4.14 GB. Logs: `B\logs\build-lithium.log`, `build-plain.log` (UTF-16); both `.err` files are empty, and both builds exited 0. The summary below comes from `H\B34S-b93-34-stage\tools\summ.py`:

| | b93-41-lithium | b93-41 (plain) |
|---|---|---|
| file | `B\build\webcraft-v31-preview-b93-41-lithium.html` | `B\build\webcraft-v31-preview-b93-41.html` |
| bytes | 134,819,788 (b93-40 +44) | 134,819,788 (b93-40 +40) |
| sha256 | `899D5BDB8F7ABFDB1272914463AF7C15470DA5323293CD1719AB43CA8B2C1C2F` | `2B04CFB189B4509446D4699174177E57739CBCBE20D4084C63A7AAC696B794E7` |
| ok / FAIL / skip | **381 / 0 / 1** (as b93-40) | **381 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| LATCH1-811 / SCN1-810 | exact x1 / exact x1 | same |
| ports / gpu / recipes | 656 / 56 / 382 | same |
| multi-site / fuzzy | 10 / 60 (as b93-40) | 10 / 59 (as b93-40) |
| weave tag line | `315 of 382 recipes keyed` | same |
| cache tag | `wc-f64eea7521` (b93-40 `wc-dc984fdcbe`) | `wc-9bd4c4dbfc` (b93-40 `wc-85a0eb52b6`) |
| syntax (builder) | `syntax check: ok 12 scripts` | same |

**Same bytes as LATCH1's reference pages:** both sha256 values are equal to `H\LATCH1-latch-await-fibers\build\webcraft-v31-preview-b93-40-latch1v3-lithium.html` (`899D5BDB...C2F`) and `...-latch1v3.html` (`2B04CFB1...94E7`).

**Build log vs b93-40** (`B\tools\logdiff41.py` -> `B\logs\logdiff.txt`): after normalising build names and cache tags, 387 lines per page and only 2 differ per page: the `wrote` line (size and key). Every recipe entry has the same status and match kind as in b93-40.

The cache tag changed (811 is keyed), so the first load of b93-41 compiles cold.

## 3. Diff against b93-40: only `jvm:js_translator` differs, by 811 v2 -> v3 alone

`B\tools\diff41.py OLD(b93-40) NEW(b93-41) DUMPDIR LATCH1-v3-page` over all 39 parts. Output is in `B\logs\diff41-lithium.txt` and `diff41-plain.txt`; both are **`RESULT PASS`**:
- The part sets are equal (39). Every non-container part (inline scripts, jvm members, js_all members, boot slots) is byte-equal to b93-40, except `jvm:js_translator`.
- v2 and v3 have the same id and anchor. v2's replacement is in b93-40's translator exactly once. b93-40's translator with v2's replacement swapped for v3's equals b93-41's translator (cache tag normalised).
- In the new translator, v3's replacement appears 1 time, v2's 0 times, and 810's 1 time (not doubled). The `latchDef.engine=!0` marker appears 0 times in b93-40 and 1 time in b93-41.
- b93-41's translator equals LATCH1's `b93-40-latch1v3[-lithium]` translator (tag-normalised).
- The only container that differs is `chunk:p-jvm`, and the only ota-hash key that differs is `p-jvm`.

## 4. Offline checks

These ran with KiroCrew.exe and `ELECTRON_RUN_AS_NODE=1`, on the scripts that diff41 cut from the b93-41 pages into `B\src\b41L|b41P\`.
- **node --check** (`B\logs\nodecheck.txt`, exit codes from `Start-Process -Wait -PassThru`): 8/8 exit 0. The control `B\logs\bad.js` (`function ( {`) exits 1 with a SyntaxError. The first control attempt ran on a missing file; it was rerun on the real file.
- **NET5 740b harness** (811 sits in the same translator): `t740-net5.js <b41 translator> <B33S b33 translator> <NET3 b33+730 translator> --mutants` -> `B\logs\t740-b41L.txt`, `t740-b41P.txt`: **18 pass / 0 fail, 9/9 mutants caught** on both pages, the same as B40.

## 5. Checklist

`B\v31-preview-b93-41-WHAT-TO-TEST.txt` (24,876 bytes, sha256 `0DFB04933C4173562135E3E31E43DBE17AA5C0BE89592B93A4D6640433A9C023`) was made by `B\tools\mkcheck41.py` from B40's checklist, using exact one-time replacements:
- title, Desktop and build paths, and the intro line (b93-41 = b93-40 with 811 v3, and why);
- a "What is new" bullet for 811 v3;
- new step **8f**, on a cold start AND after F5, on both files: `[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native`, `Custom main menu panorama loaded from PolyPlus/panorama/...`, 0 `Failed to prepare the custom main menu panorama`, 0 `getTextureManager`, and no freeze of about 30 s. The `CountDownLatch.await(30000 ms) on background thread ... waits for countDown()` line is also expected;
- Console list: the `[mods] LATCH1: CountDownLatch runs as ...` line is expected at least once per load, the `Custom main menu panorama loaded` line once per load, and `getTextureManager` 0 times;
- an "If something fails" item for a load with no `[mods] LATCH1` line.

## 6. Desktop (`B\logs\desktop-sha256.txt`)

None of these names existed in `C:\Users\JJ\Desktop\Webcraft\` before the copy (the copy step skips any name that already exists). Nothing else there was touched. The sha256 values were read back from the Desktop:

| Desktop file | sha256 | = build |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-41-lithium.html` | `899D5BDB8F7ABFDB1272914463AF7C15470DA5323293CD1719AB43CA8B2C1C2F` | yes |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-41.html` | `2B04CFB189B4509446D4699174177E57739CBCBE20D4084C63A7AAC696B794E7` | yes |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-41-WHAT-TO-TEST.txt` | `0DFB04933C4173562135E3E31E43DBE17AA5C0BE89592B93A4D6640433A9C023` | yes |

## 7. Not tested, risks

- **No browser run** (by instruction). 811 v3 has never run in a browser. It is unproven that engine attach now keeps the native, that mod code resolves `CountDownLatch` to it, and that the panorama failure line goes away. LATCH1's node test applies only the attach filter's predicate, not a real engine attach.
- LATCH1's risks apply: every mod's `CountDownLatch` is now the fiber-aware one. A fiber waiting on a game-thread task while the game thread waits on that fiber would end at the 30 s main-thread limit (watch for ~30 s freezes). A latch passed into engine code is copied, not shared.
- LATCH1's `t811-b40.js` node test was not rerun here. The b93-41 translator equals the translator of LATCH1's tested v3 pages (section 3), and the pages are byte-identical. WGP1's t800 and CD2's t_cd2.js were not rerun, because their parts are byte-equal to b93-40.
- Disk: `B\build` holds 2 x 135 MB, and `B\src` about 34 MB of dumps (these can be deleted).

## 8. Reproduce

```
cd B\tools
python mk-split-b41.py
python split-b41.py b34 lithium > ..\logs\build-lithium.log ; python split-b41.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python logdiff41.py > ..\logs\logdiff.txt
python diff41.py H\B40-b93-40-build\build\webcraft-v31-preview-b93-40-lithium.html ..\build\webcraft-v31-preview-b93-41-lithium.html ..\src\b41L H\LATCH1-latch-await-fibers\build\webcraft-v31-preview-b93-40-latch1v3-lithium.html
python mkcheck41.py
cd H\NET5-740-lobby-scenes\tools
cmd /c "KiroCrew.exe t740-net5.js B\src\b41L\jvm_js_translator.js H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js H\NET3-sync-xhr\work\translator-b33L-730.js --mutants > B\logs\t740-b41L.txt 2>&1"   (ELECTRON_RUN_AS_NODE=1)
```
For the plain page, run the same commands with `plain` / `b41P` / `b33P` and no `-lithium`.
