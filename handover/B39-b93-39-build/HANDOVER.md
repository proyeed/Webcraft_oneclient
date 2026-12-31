# B39: b93-39 = b93-38 + SCN1 recipe 810 + CD2 recipe 781, item it_26040dea

Written 2026-12-28, about 9:10 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B39-b93-39-build`, `H` = `...\webcraft-goal\handover`.

**Offline build, delivered to the Desktop.** No browser, CDP, test Chrome, InitTest or engine build. No file in another hand-over was edited: the builder, diff tools and checklist maker are copies or new files in `B\tools`; the two recipes are byte copies in `B\inputs`. NET5's harness was run in place from `H\NET5-740-lobby-scenes\tools` (read only). Nothing is switched off, skipped, forced or stubbed. **Recipe 811 is not included** (checked in section 3: none of its markers are in either page).

## 1. Inputs (byte copies, `B\logs\inputs-sha256.txt`)

| copy in `B\inputs` | from | sha256 |
|---|---|---|
| `r781\781-CD2-countdown-f5.json` (13 entries, all `boot:4`) | `H\CD2-countdown-f5\recipes\` | `D566FC90991250DF33D7525A92395E1D9473A13B4D65AACC91C7CE13A20FC407` (= CD2 HANDOVER section 3) |
| `r810\810-SCN1-bel-same-thread-on-fibers.json` (1 entry, `jvm:js_translator.js`) | `H\SCN1-polyplus-lobby-3d-scene\recipes\` | `213F179E4D5EC0F043554533A4AF4F856A6B0091910FBF12EA4E5D9EB3E2ED7F` (byte-equal to SCN1's file at copy time) |

Everything else comes from the same paths as b93-38 (B38's own `inputs` for 740b, 800, 801 and the FRZ2 port).

## 2. Build

Builder `B\tools\split-b39.py b34 lithium|plain`, made by `B\tools\mk-split-b39.py` from B38's `split-b38.py` (each replacement asserted once). `fc` (`B\logs\fc-split.txt`) shows only these differences:
- `B\inputs\r781` then `B\inputs\r810` appended after `r801` in the recipe list, so 781 comes after 780 (INT1 r780) as CD2 requires;
- output `B\build\...-b93-39...`, tag `B93-39`.

Logs `B\logs\build-lithium.log`, `build-plain.log` (UTF-16, written by PowerShell `>`), `.err` files empty. Free memory before each build step: 9.72 GB / 9.81 GB (gate 2.5 GB). Summary by `H\B34S-b93-34-stage\tools\summ.py`:

| | b93-39-lithium | b93-39 (plain) |
|---|---|---|
| file | `B\build\webcraft-v31-preview-b93-39-lithium.html` | `B\build\webcraft-v31-preview-b93-39.html` |
| bytes | 134,818,484 (b93-38 +1,240) | 134,818,484 (b93-38 +1,244) |
| sha256 | `EEB2E136F300B6AE924132D640D19DB562EBBCD1934A05280246AD7E69F80EE1` | `FA20E01804FFEB6054D634A3828F9E8F767660171F890D517A2786949EE48A72` |
| ok / FAIL / skip | **380 / 0 / 1** (b93-38: 366 + 13 + 1) | **380 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (known) | same |
| CD2-781a..l (13) | all `boot:4 exact x1 renamed {}` | same |
| SCN1-810 | `jvm:js_translator.js exact x1 renamed {}` | same |
| ports / gpu / recipes | 656 / 56 / 381 | same |
| multi-site / fuzzy | 10 / 60 (as b93-38) | 10 / 59 (as b93-38) |
| weave tag line | `314 of 381 recipes keyed, 14 neutral-listed left out` (b93-38: 313 of 367; 810 is keyed, 781 is boot-only) | same |
| cache tag | `wc-f0c8132cf3` (b93-38 `wc-4619205b5c`) | `wc-fc18ac2340` (b93-38 `wc-a7bf615a13`) |
| syntax | `syntax check: ok 12 scripts` | same |

**Build log vs b93-38** (`B\tools\logdiff39.py` -> `B\logs\logdiff.txt`): after normalising build names and cache tags, the only differing lines per page are the arg count (362 -> 366), the recipe count lines (367 -> 381, keyed 313 -> 314), the 14 new `ok` lines (13 x CD2-781, 1 x SCN1-810) and the final `wrote` line. So every old recipe entry has the same status and match kind as in b93-38, and every new anchor matched exactly once.

The cache tag changes (810 is keyed), so the first load of b93-39 compiles cold. 781 alone would not have changed it (CD2 section 5).

## 3. Proof: the only difference from b93-38 is 810 + 781

`B\tools\diff39.py OLD(b93-38) NEW(b93-39) DUMPDIR SCN1-810only-page` over all 39 parts. Raw output `B\logs\diff39-lithium.txt`, `diff39-plain.txt`; both **`RESULT PASS`**:
- every non-container part is byte-equal to b93-38 except `jvm:js_translator` and `boot:4`;
- `jvm:js_translator`: b93-38's translator with 810's anchor (present exactly once) replaced by 810's replacement == b93-39's translator, after cache-tag normalisation;
- `boot:4`: b93-38's slot with 781's 13 anchors replaced in recipe order (each anchor present exactly once at its turn) == b93-39's slot, raw bytes. It is also byte-equal to CD2's `H\CD2-countdown-f5\src\slot4-patched.bin`, the slot CD2's replay (`t_cd2.js`, 120 runs) ran on; b93-38's slot is byte-equal to CD2's `slot4-b37L.bin`;
- each of the 14 replacements is in b93-39's part exactly once;
- 811 markers (`SCN1-811`, `scn2Fiber`, `_scn2Latch`) appear 0 times in b93-39's translator;
- b93-39's translator == SCN1's `webcraft-v31-preview-b93-38-scn1a-810only[-lithium].html` translator (the page SCN1's f1L run proved), tag-normalised;
- containers that differ: `chunk:p-boot`, `chunk:p-jvm`; ota-hash keys that differ: `p-boot`, `p-jvm` only.

## 4. Offline checks on b93-39

All with KiroCrew.exe and `ELECTRON_RUN_AS_NODE=1`. Scripts cut from the b93-39 pages by diff39 into `B\src\b39L|b39P\` (`inline_0.js`, `js_all_runtime.js`, `jvm_js_translator.js`, `boot_4.js`).

- **node --check** (`B\logs\nodecheck.txt`, exit codes via `Start-Process -Wait -PassThru`): 8/8 exit 0; control `B\logs\bad.js` exit 1.
- **NET5 740b harness** on the new translators (810 sits in the same translator), `H\NET5-740-lobby-scenes\tools\t740-net5.js <b39 translator> <B33S b33 translator> <NET3 b33+730 translator> --mutants` (`B\logs\t740-b39L.txt`, `t740-b39P.txt`): **18 pass / 0 fail, all 9 mutants caught** on both pages, the same as B38.
- 781: no new replay; `boot:4` is byte-equal to the slot CD2 replayed (section 3), so CD2's results apply as written.
- WGP1 (800) / FRZ2 (801): their parts other than the translator are byte-equal to b93-38; the translator differs only by 810's inserted block. Not re-run.

## 5. Checklist

`B\v31-preview-b93-39-WHAT-TO-TEST.txt` (21,504 bytes, sha256 `C6B008BD8C4F7A63CC80ADA9971D43E3733CD08B5407AF70A8EFC7EE5339478E`), made by `B\tools\mkcheck39.py` from B38's checklist with exact one-time replacements (it stops if an anchor is not found once):
- title, Desktop and build paths, intro (b93-39 = b93-38 + 810 + 781);
- two "What is new" bullets (custom panorama, countdown after F5);
- step 2d: "Start-up took" box goes away after about 8 s even if the lobby is busy;
- step 3: after F5, once "Compiling mods" is done, the countdown stays within a few seconds of the real time (at most about 10-15 s on a PC) and does not jump back up after a stall;
- new step 8d: after F5, PolyPlus's custom panorama (Alt Chaos Cubed) shows on the menu backdrop; 0 `getTextureManager` lines in the Console; `[mods] SCN1` lines expected; one `Failed to prepare ... Boolean.booleanValue() ... on null` line still expected (the 811 fault);
- Console list: `getTextureManager(...) must not be null` 0 times, `Failed to prepare the custom main menu panorama` at most once (Boolean one only), `[mods] SCN1` expected;
- two "If something fails" items (panorama missing / NPE; countdown off or box stays).

## 6. Desktop (`B\logs\desktop-sha256.txt`)

No file of these names existed in `C:\Users\JJ\Desktop\Webcraft\`, so nothing was overwritten (the copy step skips an existing name). sha256 read back from the Desktop:

| Desktop file | sha256 | = build |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39-lithium.html` | `EEB2E136F300B6AE924132D640D19DB562EBBCD1934A05280246AD7E69F80EE1` | yes |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39.html` | `FA20E01804FFEB6054D634A3828F9E8F767660171F890D517A2786949EE48A72` | yes |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-39-WHAT-TO-TEST.txt` | `C6B008BD8C4F7A63CC80ADA9971D43E3733CD08B5407AF70A8EFC7EE5339478E` | yes |

## 7. Not checked, risks

- No browser run (a separate test chat tests b93-39). 810 and 781 have never been loaded together in a page. They touch different parts (translator vs boot slot 4), so no interaction is expected, but the combined page is unloaded.
- 781 was never run in a real browser (CD2 section 7: the CSS hide during a long task and the block-end repaint timing are unproven).
- 810 is proven in SCN1's f1L/f3L/f3P2 runs, but the "Failed to prepare ... Boolean.booleanValue() on null" line still shows once per start (811's fault, not in this build). 810 now queues engine `execute()` calls from background fibers to the game thread; watch for a fiber that waits on a game-thread task while the game thread waits on it (SCN1 section 6).
- WGP1's t800 and NET5's t740b-real harness were not re-run (their parts are unchanged apart from 810's insert); CD2's t_cd2.js was not re-run (slot byte-equal to its input).
- Disk: `B\build` 2 x 135 MB, `B\src` about 34 MB of dumps (can be deleted).

## 8. Reproduce

```
cd B\tools
python split-b39.py b34 lithium > ..\logs\build-lithium.log ; python split-b39.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python logdiff39.py
python diff39.py H\B38-b93-38-build\build\webcraft-v31-preview-b93-38-lithium.html ..\build\webcraft-v31-preview-b93-39-lithium.html ..\src\b39L H\SCN1-polyplus-lobby-3d-scene\build\webcraft-v31-preview-b93-38-scn1a-810only-lithium.html
python mkcheck39.py
cd H\NET5-740-lobby-scenes\tools
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' t740-net5.js B\src\b39L\jvm_js_translator.js H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js H\NET3-sync-xhr\work\translator-b33L-730.js --mutants
```
Same with `plain` / `b39P` / `b33P` (no `-lithium`).
