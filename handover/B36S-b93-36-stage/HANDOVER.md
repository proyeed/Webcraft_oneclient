# B36S: b93-36s = b93-35s + BLK2 recipe 790 (both pages), item it_7875374e

Written 2026-12-28, 2:22 PM PST (PC clock, file time). `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B36S-b93-36-stage`, `H` = `...\webcraft-goal\handover`.

**Offline only, stage build, NOT delivered.** No browser, CDP, test Chrome, InitTest or engine build. Nothing copied to the Desktop. No file in another hand-over was edited (INT1's builder is run as a patched copy in `S\tools`; BLK2's `h790.js` is run in place, read-only). Nothing switched off, skipped, forced or stubbed.

## 1. Inputs (sha256 checked against their hand-overs)

| input | sha256 | hand-over value |
|---|---|---|
| `H\INT1-b93-35-stage\build\webcraft-v31-preview-b93-35s-lithium.html` | `99A532841D92851952D54CF2CA13566D16D06F80D34F8F499DE268989F3C4FD7` | INT1 section 2: same |
| `H\INT1-b93-35-stage\build\webcraft-v31-preview-b93-35s.html` | `82E98DA2BB4FAA32580F7B77AA50623432E4D247B678331ACC472737E8684418` | same |
| `H\INT1-b93-35-stage\v31-preview-b93-35-WHAT-TO-TEST.txt` | `C3CDC8661BE09E2B20E4D04046E132619B41039F5D435B58F3AD568F44378C3F` | INT1: `C3CDC866...8C3F` |
| `H\BLK2-black-screen-message\recipes\790-BLK2-black-screen-message.json` (byte copy in `S\inputs\r790`, same sha256) | `DF427177005379BA75FE1E90170D156CCC7EC029FC04DBF885C3E4F94D50C5EE` | BLK2 section 2: same |
| `H\BLK2-black-screen-message\tools\blk2.js` | `91C24BDEA0CFB5B12B66A916842ABA0B2EF8278812A71B666225DE909AB6F086` | BLK2: `91C24BDE...F086` |
| builder base `H\INT1-b93-35-stage\tools\split-int1.py` | `500BD645...0A96` | the file INT1 built b93-35s with (unchanged since 2:08 PM) |

## 2. Build

**Builder:** `S\tools\split-b36.py b34 lithium|plain`, made by `S\tools\mk.py` from INT1's `split-int1.py` (itself B34S's `split.py` + r780). Diff (4 lines + 1 header comment): `H\B36S-b93-36-stage\inputs\r790` added as the **last** recipe dir, after INT1's `r780`; output `S\build\...-b93-36s...`; tag `B93-36S`. Both builds ran in parallel, about 72 s, logs `S\logs\build-lithium.log`, `build-plain.log`, empty `.err`.

| | b93-36s-lithium | b93-36s (plain) |
|---|---|---|
| file | `S\build\webcraft-v31-preview-b93-36s-lithium.html` | `S\build\webcraft-v31-preview-b93-36s.html` |
| bytes | 134,809,161 (b93-35s +7,224 = blk2.js) | 134,809,161 |
| sha256 | `32BE99E78DB8A9B09FC4D2D69292D5CE513951F03FC16A45906835F8DA0196AE` | `B4805EB6BAC850EA6646C8F0047E2E5C39EC430C5BB162E402DB205BD5661E82` |
| ok / FAIL / skip | **361 / 0 / 1** (b93-35s 360/0/1, +1) | **361 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof`, as b93-35s | same |
| 790 | `ok BLK2-790-black-screen-message inline:webcraft-auth-vault-v1 exact x1 renamed {}`, once per log | same |
| multi-site / fuzzy / ports / gpu | 10 / 60 / 655 / 56 (as b93-35s) | 10 / 59 / 655 / 56 |
| weave tag line | `309 of 362 recipes keyed, 14 neutral-listed left out` (790 is not keyed) | same |
| cache tag | `wc-e2dffaff55` (unchanged) | `wc-c59a2ec6b6` (unchanged) |
| syntax | `syntax check: ok 12 scripts` | same |

Both pages are **byte-identical to BLK2's own b93-35s check builds** (`H\BLK2-black-screen-message\build\blk2-check-b93-35s[-lithium].html`, same sha256). The `B93-36S` build tag does not reach the page bytes (as with INT1's `B93-35S`).

## 3. Page diff against b93-35s

`S\tools\diff36.py` (based on INT1's `diff35.py`), raw `S\logs\diff36-lithium.txt`, `diff36-plain.txt`; same on both pages:
```
chunks old 15 new 15 same ids True
chunks whose body differs: []
inline scripts 3 3 differ: [0]
ota-hash keys that differ: []
jvm members 2 2 differ: []
js_all members 12 12 differ: []
boot slots 7 7 differ: []
790 BLK2-790-black-screen-message target inline:webcraft-auth-vault-v1 anchor hits in old inline scripts (index, count): [(0, 1)]
790 applied to old inline 0: 1 | old+790 == new inline 0: True | equal after cache-tag normalisation: True
790 block in new x1; directly before the CR1 block: True
cache tags old ['wc-e2dffaff55'] new ['wc-e2dffaff55']      (plain: wc-c59a2ec6b6 both)
```
So the only change is inline script 0 (the auth-vault script) = b93-35s's + 790's one edit, placed directly before CR1's block. No chunk, ota hash, translator, bridge, js_all member or boot slot changed, and no build tag or cache tag changed. The cut 790 block (`S\src\b36L\cut790.js`, `b36P\cut790.js`) has sha256 `91C24BDE...F086`, equal to BLK2's source `blk2.js`.

## 4. Checks

- **node --check** (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`, `S\logs\nodecheck.txt`): new inline script 0 of both pages and both cut 790 blocks: exit 0 (4/4). Control `S\logs\bad.js` with a syntax error: exit 1.
- **BLK2 harness rerun** (`H\BLK2-black-screen-message\tools\h790.js <cut790.js> <out> --mutants`, run in place): `S\logs\h790-b36L.txt` and `h790-b36P.txt` say `shipped: 11 pass, 0 fail`, `mutants caught 9 of 9`, `RESULT PASS`, and both are **byte-identical** to all five of BLK2's logs (`h790-src.txt`, `h790-b34L/P.txt`, `h790-b35L/P.txt`, sha256 `0210583F7376C88696321AF0142F81598774B61FD41AFA88614391AD1B7E602A`).
- CD1's countdown harness was not rerun: boot slot 4, where 780 lives, is byte-equal to b93-35s, so INT1's `t_cd1` result stands.

## 5. Checklist

`S\v31-preview-b93-36-WHAT-TO-TEST.txt` (sha256 `FEBF8F994CC4E8A9590378237F16ADC9B02BC4383904E55CD09F83524DE2B8C3`), made by `S\tools\mkcheck.py` from INT1's b93-35 checklist with exact one-time replacements:
- title and both file paths now b93-36 / `B36S-b93-36-stage\build\...-b93-36s...` (no `b93-35s` left);
- intro: "b93-36 = b93-35 + a message card when the screen would go dark (recipe 790)", with the b93-35 line kept;
- "What is new" now says b93-33, b93-34 and b93-35 were never delivered, with a new first bullet for the card (it says what happened and what is safe to do, and never reloads by itself);
- at the top of "If the screen goes black": "if the screen goes dark, a message card should explain what happened. Write down or screenshot its text (the heading and the sentence under it) and send it to us ... If the screen goes dark and no card shows up, tell us that too." Checks A, B, C are unchanged.
The safe cold-start block (warning, A delete only `minecraft_web263_mxcache`, B separate Chrome profile) is unchanged. "Clear site data" still appears only once, in that warning. Nothing else in the file changed (the full diff is the lines above).

## 6. Still unverified, risks

- No browser run (JJ online): the card's look, the real engine's Console lines reaching 790's wrapper, and real WebGPU/WebGL loss events are proven only against BLK2's model and stand-ins. Every other step of the checklist (countdown, server, settings after F5) is also unproven in a real page for b93-35/36.
- 790 adds one pass-through wrapper on `getCurrentTexture` and on WebGL2 `clear` (a counter per call): its frame-time cost is not measured.
- A reworded engine Console line would leave that path without a card (no harm, just no message), as BLK2 section 6 says.
- No engine build: the `[ENGINE BUILD]` checklist lines still apply only after it.
- Disk: `S\build` 2 x 135 MB, `S\src` (inline dumps) small. BLK2's check pages are the same bytes and can be deleted once this item is closed.

## 7. Reproduce

```
cd S\tools
python split-b36.py b34 lithium > ..\logs\build-lithium.log ; python split-b36.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python diff36.py H\INT1-b93-35-stage\build\webcraft-v31-preview-b93-35s-lithium.html ..\build\webcraft-v31-preview-b93-36s-lithium.html ..\src\b36L
$env:ELECTRON_RUN_AS_NODE='1'; cd H\BLK2-black-screen-message\tools; & 'C:\Program Files\KiroCrew\KiroCrew.exe' h790.js S\src\b36L\cut790.js S\logs\h790-b36L.txt --mutants
```
Same with `plain` / `b36P`.

Skipped: CD1 harness rerun (slot 4 unchanged); no browser or timing checks (offline rule).
