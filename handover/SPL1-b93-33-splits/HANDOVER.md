# SPL1: b93-33s split check builds a/b/c + every fix's offline harness on the combined pages (item it_bd7ecc60)

Written 2026-12-28, about 1:10 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SPL1-b93-33-splits`, `H` = `...\webcraft-goal\handover`.

Offline only, because JJ is online: no browser, CDP, test Chrome, InitTest or engine build. Check builds only, nothing copied to the Desktop. No recipe, port or tool in B33S or any other hand-over was edited; every input is a byte copy (`D\logs\inputs-sha256.txt`, all equal to `B33S\logs\inputs-sha256.txt`). No fix was dropped, switched off or stubbed. Answers review points F2, I3 and I5 (`H\R2-round-review\REVIEW.md`).

## 1. Result in one paragraph

All six split pages built with 0 FAIL, and every new recipe entry matched `exact x1 renamed {}`. Every per-fix offline harness passed on the combined b93-33s translator (b33L and b33P) with the same numbers its own hand-over reported alone. **No check fails on the combined page that passed alone**, so there is no interference cause to report. No split needed a fix from another split.

## 2. Builder and proof that it equals B33S's chain

`D\tools\split.py a|b|c|all lithium|plain` (driven by `D\tools\run.ps1`) inlines B33S's chain (`build.ps1` -> `build22-b33s.py` -> `build93_11s-b33s.py` -> `reapply.py`) with the same stock (`SRC3\build\stock-b93-190-hybrid.html`), the same B32 b93-32 recipe line (through `B32\r600b`), the same port order, and only the set of b93-33s inputs chosen per split. Recipe dirs keep B33S's relative order.

**Control:** `split.py all` (every input, as B33S) reproduced both B33S pages byte for byte:
- lithium `4ABCCDED3905C32E761CBB6E4C643843E1516FED4053C4F92E97333DFD16C3AA` (= B33S)
- plain `8669B6FAD089AE62B66CDC67423312C4611325068EBD41833B668A2C5273AAFF` (= B33S)

So the splits differ from b93-33s only in the inputs left out. The two control pages were deleted afterwards (duplicates of B33S's); their logs are kept (`D\logs\build-all-*.log`).

## 3. Split pages

| split | inputs on b93-32 | tag mode | page | bytes | sha256 | ok/FAIL/skip | new entries (all exact x1) | ports | cache tag |
|---|---|---|---|---|---|---|---|---|---|
| a speed | r620, r633, r645, r646 (after 645), r650, S35 tool | weave (S35 `reapply.py` + `weave-neutral.json`); `weave tag: 277 of 322 recipes keyed, 14 neutral-listed left out` | `D\build\webcraft-v31-preview-b93-33a-lithium.html` | 134,744,960 | `CD669BB4062BFF90ACAA22388A60AC64B1EBEC490C29E01164849256F0868B46` | 321/0/1 | 11 | 646 | `wc-e6e76c02c1` |
| | | | `D\build\webcraft-v31-preview-b93-33a.html` | 134,744,960 | `0BED114B110F618886345BFFDBADA5684F1CBACBBDD6213D41201F0424E67673` | 321/0/1 | 11 | 646 | `wc-44518e8f8e` |
| b mods | r625 + FB4 port, r710, ports FB2 (FIRST, before MIX2), INJ1, FB3 (not `ports-erd`), FB4 (EXTRA) | jvm (b93-32's, B90 `reapply.py`) | `D\build\webcraft-v31-preview-b93-33b-lithium.html` | 134,780,219 | `AB2DCC2388099B0A5089C26FDC9F772A2B282EEA55029303C6DC0172770D1DE2` | 317/0/1 | 7 | 655 | `wc-12e3f9177c` |
| | | | `D\build\webcraft-v31-preview-b93-33b.html` | 134,780,219 | `D000D98B8CDC5AF5DEBF66D8885A7AE5783CC2E98DDB2A7C060CD5BD5BDAE494` | 317/0/1 | 7 | 655 | `wc-2e8e8655c2` |
| c network | r700, r720, r721, port PX1 (FIRST, wins over NET1's CIOEngine) | jvm | `D\build\webcraft-v31-preview-b93-33c-lithium.html` | 134,752,412 | `6359A6AA1F38936CA0CC1A13B4C9327BD5FBEE4254E302113343E36110D7AA99` | 322/0/1 | 12 | 646 | `wc-163fa21791` |
| | | | `D\build\webcraft-v31-preview-b93-33c.html` | 134,752,412 | `610DF828AB329E7A4D3A1C6518A51D26DC5EF3F60D8157309470DC0E761558AA` | 322/0/1 | 12 | 646 | `wc-50a18cf002` |

Checks on every split page (`D\logs\summary-builds.txt` from `D\tools\summ.py`; raw logs `D\logs\build-<split>-<kind>.log`):
- 0 FAIL; the only skip is `S1-023-remap-scan-indexof` (exact 0 / fuzzy 0), the known skip of b93-32.
- Anchors x2: the same 10 multi-site recipes as b93-32 and b93-33s. Fuzzy lines: 60 lithium / 59 plain, the same as b93-32 and b93-33s.
- New entries: a 11 + b 7 + c 12 = 30 = b93-33s's 30, each `exact x1 renamed {}`.
- Ports: a 646 (none added); b 655 (9 added, FB2 zfastnoise replaces 70-W3's); c 646 (PX1 CIOEngine replaces NET1's, count unchanged). Same as B33S section 3.
- Builder syntax check: a `ok 12 scripts` (646a changes `js_simd_kernels`), b and c `ok 11 scripts`.
- Every build exited 0 in 55-65 s.

**Order rules kept:** 646 after 645 (same split a). 625 after r600b and with the FB4 port (both in b). 700 after r600b. 710 after the 6xx dirs; in split b no 700 is present, and 710 still matched x1, so 710 does not depend on 700's text. 720/721 last, after NET1 280 and PP2 360/363. FB2 and PX1 ports in `B93_FIRST_PORTS` before MIX2.

**Cross-split needs:** none found. Every split's new entries applied exact x1 without the other splits' recipes, and the three sets add up to b93-33s exactly.

**Tag mode choice:** S35 belongs to split a, so b and c use b93-32's jvm tag mode with B90's original `reapply.py` (S35's copy is that file plus weave mode). The tag still moves against b93-32 in every split, so no split reuses b93-32's saved classes. To put S35 into b or c too, set `mode='weave'` for that split in `split.py`.

## 4. Harness reruns on the combined b93-33s translator (b33L and b33P)

Inputs: `H\B33S-b93-33-stage\src\b33L|b33P` (read-only). Raw outputs in `D\logs\harness\`, summaries `D\logs\harness\A-summary.md` and `B-summary.md`, adapted tool copies in `D\harness\`.

| check | page | combined result | alone (hand-over) | verdict |
|---|---|---|---|---|
| I3: HOOK2 h710 `--mutants` | L, P | 9 pass, 0 fail, M1-M8 CAUGHT | same (HOOK2:61-69) | PASS |
| I3: FB4 `Dormant.java` | L+P | base reload calls 7; good reload 1, web263Reload 6 | same (FB4:129-131) | PASS (class files only) |
| I3: FB4 rule run by the combined translator's own dormant code (new `D\harness\fb4\fb4dormant.js`, includes `_callSites` path) | L, P | 625 row once, old row gone; `reload` always woven, `web263Reload` parked under `model_loading`; 5 pass; control with 625 reverted 3 pass / 2 fail (caught) | FB4:134-135 | PASS |
| I3: 625 row after 710's regrouping | L, P | 710 only moves `SimpleModelWrapper` rows to `renderer_api_mesh` and changes wakes; the ModelManager row keeps group `model_loading` | n/a | PASS |
| I5: NET2 `t700.js` | L, P | 39 ok, 0 FAIL | NET2:136 | PASS |
| I5: PX1 `t720.mjs` (combined translator + vault, local mock and local worker) | L, P | 26 ok, 0 FAIL | PX1:105 | PASS |
| S32 `test620.js` (recipe texts and texts cut from combined file) + `refs.js` | L, P | diffs 0, broken variants 3/3 caught; refs tn 6, an 6, S32tg 4, S32ag 4 | S32:84-98 | PASS |
| S33 `h633.js` equality + `cmp.py` | L, P | 6,002 lines, 0 errors, sha `4af3b9d07e10e6bc`, 0 differ | S33:100 | PASS |
| S33 `t633` on combined text | L, P | new_vs_old 0, cap64_vs_old 0; mutK/mutV/mutR caught with S33's numbers | S33:109 | PASS |
| CMP1 `h645.js` (645+646) | L, P | 339 entries, bad 0, wasmNull 0 | CMP1:62 | PASS |
| CMP2 effective bytes | L, P | 15/15 plugin classes same sha256 as CMP2's | CMP2:59 | PASS |
| CMP2 walker + `h650.js` (rule cut from combined translator) | L, P | 763 agree, UNSAFE 0, mutant 4 unsafe (caught); output identical to CMP2's `h650.txt` | CMP2:68-77 | PASS |
| S35 `tagproof.py` on b93-33s inputs | L, P | `wc-c60a5cc986` / `wc-08db05d053`, 292 of 341 keyed, 14 neutral; `weave tag: 0 failures`; broken tags all caught | S35:116, 139 | PASS |
| `node --check` translator, bridge, kernels, vault | L, P | 8/8 exit 0 | B33S | PASS |

**Fails on combined but passed alone:** none.

## 5. How to bisect with these pages

If b93-33s fails in JJ's test: test split a, then b, then c (lithium first). The split that shows the failure holds the cause. Within it, use REVIEW.md's G1-G3 order (a: 650 then 620; b: 625+FB4 port together, then 710; c: 700). A failure that no split shows alone points at an interaction between splits; the harness rerun found none offline.

## 6. Not checked, risks

- No browser run of any split (JJ online): no start time, Console, F5, join or FPS numbers.
- Splits b and c use jvm tag mode, so their first start weaves cold like any jvm recipe change, and their warm starts do not test S35.
- 600b's JIT-speed risk (B33S section 5) applies per split as well; not re-timed.
- Not run: PX1's Worker-only tests (they read no page text), CMP1 `pd646.py` (needs a CMP1 page pair; a recipe-text check stood in) and `big32.js` (measurement only), S33's h633 mutant translators (t633 mutants cover them on the combined text). S33's desktop JVM reference file was reused, not regenerated.
- Disk: the six split pages are about 135 MB each (`D\build`), deletable once bisecting is no longer needed.

## 7. Reproduce

```
cd D\tools
& .\run.ps1 -splits all,a,b,c -kinds lithium,plain   # from a PowerShell prompt (comma lists do not pass through -File)
python summ.py ..\logs\build-a-lithium.log ...
```
