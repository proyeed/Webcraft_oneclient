# B37: b93-37 = b93-36s + WGP1 (recipe 800) + FRZ2 (More Culling port + null-throw recipe), item it_0a2eafe4

Written 2026-12-28, about 5:16 PM PST (PC clock, file time). `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B37-b93-37-build`, `H` = `...\webcraft-goal\handover`.

**Offline build, delivered to the Desktop.** No browser, CDP, test Chrome, InitTest or engine build. No file in another hand-over was edited: the builder, diff tool, checklist maker and WGP1's harness are copies in `B\tools`, and the fix inputs are byte copies in `B\inputs`. Nothing is switched off, skipped, forced or stubbed. NET5's 740b is not in this build.

## 1. Inputs (byte copies, sha256 equal to their hand-overs)

| copy in `B\inputs` | from | sha256 |
|---|---|---|
| `r800\800-WGP1-webgpu-security-fallback.json` | `H\WGP1-webgpu-security-fallback\recipes\` (same name) | `630906520C6ACE5C2D98D5A6DFE35EC58960A2D72E120B13A42151030B31843D` |
| `r801\801-FRZ2-null-js-throw.json` | `H\FRZ2-b93-36-tab-return-freeze\recipes\800-FRZ2-null-js-throw.json` (renamed only) | `99A6797F6413339C611DA08A7026D5A91DF62E553649F986F16B54FB92C3E3E7` (FRZ2: `99A6797F...E3E7`) |
| `ports\FRZ2\FRZ2-ports.json` | `H\FRZ2-b93-36-tab-return-freeze\ports\FRZ2\` | `36B36C7EC24D24DB811DFE5C656E4B0E71D44F1E5B5299F6406F37B13B30A8B8` (FRZ2: `36B36C7E...A8B8`) |
| base | `H\B36S-b93-36-stage\tools\split-b36.py`, pages `B36S\build\*-b93-36s*.html` | lithium `32BE99E7...96AE`, plain `B4805EB6...1E82` (B36S section 2) |

## 2. The two "800"s: numbering and order

- **WGP1 stays 800** (`B\inputs\r800`). **FRZ2's recipe is numbered 801** in this build (`B\inputs\r801\801-FRZ2-null-js-throw.json`). Only the file name changed; the content and its entry ids (`FRZ2-800a/b/c-...`) are byte-identical to FRZ2's file.
- Order, both pages: recipes `... r780, r790 (BLK2), r800 (WGP1), r801 (FRZ2)`. `reapply.py` applies recipes in command-line order (`main()`: `for f in a.recipes`), and the build log shows them in that order: `BLK2-790` -> `WGP1-800-interface-dispatch` -> `WGP1-800-webgpu-mark-per-build` -> `FRZ2-800a` -> `800b` -> `800c`.
- Each HANDOVER asks for "after r790"; both are. They do not touch the same text: WGP1 edits `jvm:js_translator.js` and inline script 0 (auth vault, just before BLK2's 790 block); FRZ2 edits `js_all:runtime.js`. So the order between them does not change the bytes.
- **FRZ2 port** `B\inputs\ports\FRZ2` is the **first** `--ports` dir (before RULE1/PX1/FB2), as FRZ2 section 2 asks.

## 3. Build

Builder `B\tools\split-b37.py b34 lithium|plain` = B36S `split-b36.py` + 4 changed lines (`fc` diff checked): r800 and r801 appended after r790; FRZ2 ports dir first; output `B\build\...-b93-37...`; tag `B93-37`. Both ran in parallel, about 70 s. Logs `B\logs\build-lithium.log`, `build-plain.log`, empty `.err`. Summary by `H\B34S-b93-34-stage\tools\summ.py`.

| | b93-37-lithium | b93-37 (plain) |
|---|---|---|
| file | `B\build\webcraft-v31-preview-b93-37-lithium.html` | `B\build\webcraft-v31-preview-b93-37.html` |
| bytes | 134,816,824 | 134,816,828 |
| sha256 | `955F9662F46C8CCC86B70006F87C685F0FA8D7B29196F4E3B3734731605D79BF` | `2F9578646B1D40BA3919A476948B2412EF472756988B21E88D78206506A93D12` |
| ok / FAIL / skip | **366 / 0 / 1** (b93-36s 361 + 2 WGP1 + 3 FRZ2) | **366 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (as b93-36s) | same |
| new entries | `WGP1-800-interface-dispatch`, `WGP1-800-webgpu-mark-per-build`, `FRZ2-800a/b/c`: each `exact x1 renamed {}`, once per log | same |
| ports / gpu / recipes | 656 (b93-36s 655, +1 FRZ2) / 56 / 367 | same |
| multi-site / fuzzy | 10 / 60 (as b93-36s) | 10 / 59 |
| weave tag line | `313 of 367 recipes keyed, 14 neutral-listed left out` | same |
| cache tag | `wc-c47b1474a1` (b93-36s `wc-e2dffaff55`) | `wc-507bbc2bf8` (b93-36s `wc-c59a2ec6b6`) |
| syntax | `syntax check: ok 12 scripts` | same |

The cache tag changes (WGP1's translator entry and FRZ2's port are both keyed), so the first load of b93-37 compiles cold, as both HANDOVERs say.

## 4. Proof: only these two fixes differ from b93-36s

`B\tools\diff37.py OLD WGP1 FRZ2 NEW DUMPDIR` compares every part (39 parts: chunks, inline scripts, jvm members, js_all members, boot slots) of b93-36s, WGP1's check build, FRZ2's check build and b93-37. Raw output `B\logs\diff37-lithium.txt`, `diff37-plain.txt`; both say `RESULT PASS`:

- every part equal in b93-36s, WGP1 and FRZ2 is equal in b93-37 (no other change);
- `inline:0` changed only by WGP1: b93-37 = WGP1's build, byte for byte;
- `js_all:runtime` changed only by FRZ2: b93-37 = FRZ2's build, byte for byte;
- `jvm:js_translator` changed by both (WGP1 entry 1 + FRZ2's port in the port block): b93-37 = FRZ2's translator with WGP1's entry 1 applied, after cache-tag normalisation;
- `chunk:p-jvm` / `chunk:p-ppmd` are the compressed containers of those members (proven member by member); ota-hash keys that differ from b93-36s: only `p-jvm`, `p-ppmd`;
- every entry's anchor matches exactly once in b93-36s, and every replacement is present exactly once in b93-37, in the right part; FRZ2's ported class is in the b93-37 translator once (b93-36s 0, FRZ2 build 1);
- inline 0 order: `/* WGP1` (offset 792) before `/* BLK2 ... (recipe 790)` (2412) before `/* CR1 ... (recipe 370)` (9636), each once, as WGP1 section 6 asks.

## 5. Each fix's own offline check on b93-37

- **node --check** (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`, `B\logs\nodecheck.txt`): the 3 changed scripts of each page (`B\src\b37L|b37P\inline_0.js`, `js_all_runtime.js`, `jvm_js_translator.js`, cut from the b93-37 pages): exit 0 (6/6). Control `B\logs\bad.js`: exit 1.
- **WGP1** `t800.js --mutants` (copy `B\tools\t800.js`, reading the byte copy `B\inputs\r800`): `B\logs\t800.txt` = `shipped: 14 pass, 0 fail`, `mutants caught 5 of 6`, `RESULT PASS`, the same as WGP1 section 4 (the same 14 PASS lines; WGP1's saved log just leaves out the per-mutant lines). WGP1's `precheck.py` anchors-once check is covered by section 4 above.
- **FRZ2** (its offline check is its build log): ports 656 (+1), `FRZ2-800a/b/c exact x1`, `syntax check: ok 12 scripts`, port in the translator once: all the same on b93-37 (sections 3 and 4).

## 6. Checklist

`B\v31-preview-b93-37-WHAT-TO-TEST.txt` (16,850 bytes, sha256 `2479EDD2BA702784D410FB2AF4356533CEC4969D7F489EFD729A48039DEF50EA`), made by `B\tools\mkcheck.py` from B36S's b93-36 checklist with exact one-time replacements (it stops if an anchor is not found once):
- title, Desktop paths, intro (b93-37 = b93-36 + the two fixes);
- two new "What is new" bullets (WebGPU with CWB 5.0.1; lobby keeps drawing with More Culling);
- new step 0: starts on WebGPU (not WebGL2) with JJ's `cwb-5.0.1+26.3.jar`, cold **and after F5**, with the `graphics:` and `[WGP1]` lines to look for;
- new step 8: tab hidden (or Chrome minimized) about a minute, then shown: lobby keeps drawing, no `Tesselating block in world` / `FRAME LOOP STOPPED` / null `Symbol(javaException)` error, on both pages; old step 8 is now 8b;
- Console list: `graphics: WebGPU`, `[WGP1]`, `is not for mods` 0, `Tesselating block in world` 0, `FRAME LOOP STOPPED` 0, `[FRZ2]` 0;
- two new "If something fails" items (WebGL2 start; lobby stops after a hide).
Everything else is unchanged from b93-36's file.

## 7. Desktop (`B\logs\desktop-sha256.txt`)

No file of these names existed in `C:\Users\JJ\Desktop\Webcraft\`, so nothing was overwritten. sha256 read back from the Desktop:

| Desktop file | sha256 | = build |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-37-lithium.html` | `955F9662F46C8CCC86B70006F87C685F0FA8D7B29196F4E3B3734731605D79BF` | yes |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-37.html` | `2F9578646B1D40BA3919A476948B2412EF472756988B21E88D78206506A93D12` | yes |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-37-WHAT-TO-TEST.txt` | `2479EDD2BA702784D410FB2AF4356533CEC4969D7F489EFD729A48039DEF50EA` | yes |

## 8. Not checked, risks

- No browser run (the test chat tests b93-37). This is the first page with WGP1 and FRZ2 together. They touch different scripts, so I see no interaction, but the combined page has not been loaded. **Smoke run suggestion** for the test chat: one cold Lithium start with JJ's pack (cwb-5.0.1 + More Culling 1.9.2), checking `graphics: WebGPU`, the `[WGP1]` dispatch line, the lobby drawing, and 0 `Tesselating block in world` after a 60 s hide.
- The FRZ2 port only matches More Culling 1.9.2's class bytes from JJ's jar (FRZ2 section 4). The WGP1 risks in WGP1 section 7 still hold.
- The plain page is 4 bytes larger than Lithium (b93-36s had equal sizes). The parts diff (section 4) shows no content difference beyond the two fixes on either page, so I put this down to different compressed container sizes; I did not trace it further.
- Disk: `B\build` 2 x 135 MB, `B\src` about 34 MB of dumps (can be deleted).

## 9. Reproduce

```
cd B\tools
python split-b37.py b34 lithium > ..\logs\build-lithium.log ; python split-b37.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python diff37.py H\B36S-b93-36-stage\build\webcraft-v31-preview-b93-36s-lithium.html H\WGP1-webgpu-security-fallback\build\webcraft-v31-preview-b93-37-wgp1-lithium.html H\FRZ2-b93-36-tab-return-freeze\build\webcraft-v31-preview-b93-37-frz2-lithium.html ..\build\webcraft-v31-preview-b93-37-lithium.html ..\src\b37L
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' t800.js --mutants
python mkcheck.py
```
Same with `plain` / `b37P` (no `-lithium`).
