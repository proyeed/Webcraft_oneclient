# B34S: b93-34 stage build = b93-33s + CMP3 650 v2/weavetag v2 + RULE1 ports + NET4 740 (item it_7b22b654)

Written 2026-12-28, about 1:50 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B34S-b93-34-stage`, `H` = `...\webcraft-goal\handover`.

**Check build only, NOT delivered.** Nothing was copied to the Desktop. Offline only, because JJ is online: no browser, CDP, test Chrome, InitTest or engine build. No recipe, port or tool in another hand-over was edited; every input is a byte copy, sha256 checked (`D\logs\inputs-sha256.txt`). No fix was dropped, switched off or stubbed. No clash between the three fixes was found, so there is no question to report.

## 1. Fold-in (each sha256 checked against its hand-over)

| fix | hand-over step | file in `D` | sha256 | where |
|---|---|---|---|---|
| CMP3 650 v2 (replaces CMP2 650) | CMP3 section 4 step 1 | `inputs\r650\650v2-CMP3-inert-plugin-callbacks.json` (CMP2's file removed from that dir) | `2748DFD6C95676B312FE7F7BD2CEC46FCC838A3AE1A8FEA59B33ED2FD09587F6` | same position (after r646, before r700) |
| CMP3 weavetag v2 (replaces S35's) | CMP3 section 4 step 2 | `tools\weavetag.py` (`guard.py`, `reapply.py`, `weave-neutral.json` unchanged S35 copies) | `8D06F069B8A2BD9F24663FF43BD5F180A2E2F374574F8A7FFAA5938E04EE26E5` (was `57CBC104...2829`) | `reapply.py` imports it from its own dir |
| RULE1 ports | RULE1 section 6 step 1 | `inputs\ports\RULE1\RULE1-ports.json` | `0BB10F5183F435AF49C85D508564FA063E5F6804A8DBB6F1EC9F0D30A8F5D007` | front of `B93_FIRST_PORTS` (before PX1, FB2, MIX2); FB3 stays in EXTRA |
| NET4 740 (replaces NET3 730) | NET4 "Fold-in" | `inputs\r740\740-NET4-gate-async-futures.json` | `5042AD767D6F3C67703E4080DADDB7C647E93492750B19465E2ACA1CFEC83D25` | after `r721`; 730 is not on the line (0 `NET3-730` lines in either log) |

**Builder:** `D\tools\split.py b34 lithium|plain`, a copy of SPL1's `split.py` (which reproduced both b93-33s pages byte for byte, SPL1 section 2). The only changes are its header line, `D`, a new split `b34` (= SPL1's `all` + `r740` + `RULE1` first in `first`), the output name, and the tag `B93-34S`. SPL1's `inputs` were copied byte for byte (hashes equal SPL1's `logs\inputs-sha256.txt`) and then changed only as in the table.

## 2. Pages and counts

| | b93-34s-lithium | b93-34s (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-34s-lithium.html` | `D\build\webcraft-v31-preview-b93-34s.html` |
| bytes | 134,801,873 | 134,801,873 |
| sha256 | `7AA7DFC9F2ECCDFFB81804BFD6509C5D4833CCAF6533E8D8366D89A4C11831F2` | `36D4A0D9C48D7B50F8D1DBDFC40B4A3D92FAEC96E8F6AF2CC185B9CCB11B55E0` |
| recipes ok / FAIL / skip | **356 / 0 / 1** (b93-33s 340/0/1; -2 CMP2 650, +2 CMP3 650 v2, +16 NET4 740) | **356 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (exact 0 / fuzzy 0), same as b93-33s | same |
| new / replaced entries | `CMP3-650a-v2`, `CMP3-650b-v2`, `NET4-740-a` ... `-p`: all 18 `exact x1 renamed {}` | same |
| multi-site (x2) and fuzzy | same 10 multi-site recipes; fuzzy lines 60 (b93-33s 60) | same 10; fuzzy 59 (b93-33s 59) |
| ports | 655 (b93-33s 655) | 655 |
| weave tag line | `weave tag: 309 of 357 recipes keyed, 14 neutral-listed left out` (b93-33s 292 of 341; +1 646a by CMP3 v2, +16 NET4) | same |
| cache tag | `wc-e2dffaff55` (b93-33s `wc-c60a5cc986`) | `wc-c59a2ec6b6` (b93-33s `wc-08db05d053`) |
| syntax | `syntax check: ok 12 scripts` | same |
| build | `D\logs\build-lithium.log`, exit 0 | `D\logs\build-plain.log`, exit 0 (both ran together, 70 s) |

**Log vs b93-33s** (`D\tools\cmplog.py`, `D\logs\cmplog-*.txt`): only in new = the 18 entries above; only in old = `CMP2-650a-inert-plugin-rule`, `CMP2-650b-inert-plugin-use`. Nothing else. Summary: `D\logs\summary-builds.txt`.

## 3. Page diff against b93-33s

`D\tools\diff34.py <B33S page> <B34S page> <dumpdir>` (B33S's `pagediff-b33s.py` idea; old text with the CMP2->CMP3 650 replacement swapped, 740 applied x1 each, port table compared entry by entry). Raw: `D\logs\diff34-lithium.txt`, `diff34-plain.txt`; the same on both pages:
```
chunks old 15 new 15 same ids True
chunks whose body differs: ['p-jvm']
inline scripts 3 3 differ: []
ota-hash keys that differ: ['p-jvm']
jvm members 2 2 differ: ['js_translator']
js_all members 12 12 differ: []
boot slots differ: []
swap CMP2-650a-inert-plugin-rule -> CMP3-650a-v2-inert-plugin-rule | old text in old x 1 | same replacement False
swap CMP2-650b-inert-plugin-use -> CMP3-650b-v2-inert-plugin-use | old text in old x 1 | same replacement True
CMP2 650a text left in new x 0 | CMP3 650a-v2 text in new x 1
740 entries applied to old (x1 each): 16 | NET3 730 ids in new: 0
ports old 655 new 655 | gpu same True | added 0 | removed 0 | changed 2
  changed: Particle Core: ParticleGroupCountMixin... -> Particle Core: ... {1024, 256, 16384} ... | new == RULE1 entry: True
  changed: Polytone: 50x particle limit on Webcraft's ParticleGroup ... -> Polytone: ParticleGroupMixin shipped exactly as in polytone-fabric-26.2-5.10.2.jar ... | new == RULE1 entry: True
changed set == RULE1 originals: True
translator: old + (650 swap, 740, ports) == new after cache-tag normalisation: True
bridge equal: True
```
So the pages differ from b93-33s only in the 650a rule text, the 16 NET4 edits, the two RULE1 port entries and the cache tag. The 650b replacement is byte-identical, as CMP3 said.

**node --check** (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`) on the dumped translator, bridge, kernels and vault of both pages (`D\src\b34L`, `D\src\b34P`): 8/8 exit 0; a control file with a syntax error exits 1 (`D\logs\nodecheck.txt`).

## 4. Each fix's offline harness on the combined pages

| harness | run on | combined result | alone (hand-over) | same? |
|---|---|---|---|---|
| CMP3 `h650v2.js` walker + mutants (copy `D\harness\cmp3\h650v2-b34.js`: the rule text is cut from the combined translator instead of the recipe JSON; CMP2/CMP3 data read-only) | b34L, b34P | `shipped unsafe 0; mutant unsafe 4 (caught)`; flag false/true/throws agree 683/763/763, UNSAFE 0; cross-flag checks 2289, v2 UNSAFE 0, 650-live-flag mutant 81, no-prefix mutant 243 | CMP3 section 1 | **yes: output byte-identical to `CMP3\logs\h650v2.txt`** (`D\logs\h650v2-b34*.txt`) |
| RULE1 `check_rule1.py` (copy in `D\harness\rule1\tools`; `run_rule1.py` changed only in its H/T/C paths). The two RULE1 classes are decoded from the combined page's own port table by `D\harness\rule1\mkclasses.py`: each original x1 on the page, bytes equal to RULE1's class files (sha `02E41CFB...A78E`, `52D9DE98...AEEE`) | b34L, b34P | `RESULT pc expect pc PASS`, `RESULT rule1 expect rule1 PASS`; `b33s`, `mut-b4`, `mut-no256`, `mut-257`, `mut-only256` all `FAIL` (caught); every harness run `failures=0` | RULE1 section 4 | **yes: all ok/FAIL/RESULT lines identical to `RULE1\logs\check-behaviour.txt`**; L and P identical (`D\logs\rule1-b34*.txt`) |
| NET4 `t740.js --mutants` (run in place from `NET4\tools`, args: combined translator, B33S translator, NET3 730 translator) | b34L, b34P | `18 pass, 0 fail`; all 9 mutants CAUGHT with 6/4/5/1/2/3/3/1/6 failed checks | NET4 section 4 | **yes**: all 29 lines identical to `NET4\work\t740-b33L.txt` / `-b33P.txt` once ms timings and mock-server ports are masked (`D\logs\t740-b34*.txt`) |
| S35 tag proof, CMP3 form (`D\tools\tagproof_b34.py`: CMP3's `tagproof_cmp3.py` on the b93-34s inputs, plus must-move checks for 740, 650a-v2 and the RULE1 ports) | lithium, plain | v1 on B33S inputs `REPRODUCED` (`wc-c60a5cc986`/`wc-08db05d053`); v2 on B34S inputs `REPRODUCED` this build's tags (`wc-e2dffaff55`/`wc-c59a2ec6b6`), 309 of 357 keyed; `v2 tag: 0 failures` (8 must-move, 5 must-stay); v1 4 failures (the F11 gap); mutants caught (3 and 1) | CMP3 section 2 | **yes**: same failure counts as CMP3; the 4 B34S must-move checks also move (`D\logs\tagproof-b34-*.txt`) |
| S35's whole suite on weavetag v2 (`D\tools\tagproof_s35.py`, CMP3's copy; b93-32 inputs by design) | lithium, plain | `weave tag: 0 failures []`, `RESULT ...: weave tag PASS, broken tags all caught` | CMP3 section 2 | **yes: output byte-identical to CMP3's logs** (`D\logs\tagproof-s35suite-*.txt`) |

**Fails on combined but passed alone:** none.

## 5. Checklist

`D\v31-preview-b93-34-WHAT-TO-TEST-draft.txt` is B33S's draft updated for b93-34s: file paths, the particle and 740 changes, a Resourcify/chat-image step, NET3/NET4/particle Console lines, the CMP3 suffix on the `[CMP2]` Polydium line, and "no stall at about 40 s". The safe cold-start block (the "never use Clear site data" warning, then option A "delete only `minecraft_web263_mxcache`" or option B "separate Chrome profile") is carried word for word from the fixed b93-32 checklist (`H\B32-b93-32-build\v31-preview-b93-32-WHAT-TO-TEST.txt`, 20 lines compared equal). The words "Clear site data" appear only in that warning, never as a step.

## 6. Not checked, risks

- No browser run (JJ online): no start time, Console, F5, join, FPS or particle numbers.
- The cache tag changes again, so the first start weaves cold (expected; it is cold against b93-32 anyway).
- RULE1's harness runs Webcraft's WebMixin on the JVM, not in the translator (as in RULE1). NET4's t740 uses stand-ins for the interpreter loop (as in NET4).
- 600b's JIT-speed risk (B33S section 5) still applies, because 650 v2 and 740 change the translator text again; not re-timed.
- Not rerun: NET4 `scan_cf.py` (jar scan, reads no page) and `scope.js` (the 740 text is the same, and the diff shows it applied x1 on the b93-33s text); CMP3 `findwriter.py` (jar scan); RULE1's `ptd-*` audit (no page input, no change).
- Disk: the two pages are about 135 MB each; `D\src` (about 40 MB) is kept for reruns.

## 7. Reproduce

```
cd D\tools
python split.py b34 lithium > ..\logs\build-lithium.log ; python split.py b34 plain > ..\logs\build-plain.log
python summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python cmplog.py ..\logs\build-lithium.log H\B33S-b93-33-stage\logs\build-lithium.log
python diff34.py H\B33S-b93-33-stage\build\webcraft-v31-preview-b93-33s-lithium.html ..\build\webcraft-v31-preview-b93-34s-lithium.html ..\src\b34L
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\src\b34L\jvm_js_translator.js | Out-Null
& 'C:\Program Files\KiroCrew\KiroCrew.exe' ..\harness\cmp3\h650v2-b34.js ..\src\b34L\jvm_js_translator.js ..\logs\h650v2-b34L.txt | Out-Null
python ..\harness\rule1\mkclasses.py ..\src\b34L\jvm_js_translator.js ..\harness\rule1\classes-b34L ; $env:B34_CLASSES='...\classes-b34L'
python ..\harness\rule1\tools\run_rule1.py rule1 ; python ..\harness\rule1\tools\check_rule1.py rule1 --expect rule1   (and pc, b33s, mut-*)
cd H\NET4-async-futures\tools ; KiroCrew.exe t740.js <D\src\b34L\jvm_js_translator.js> <B33S src\b33L translator> <NET3 work\translator-b33L-730.js> --mutants
cd D\tools ; python tagproof_b34.py lithium ; python tagproof_s35.py lithium
```
Same for `plain` / `b34P`. KiroCrew.exe is a GUI-subsystem program: PowerShell does not wait for it unless its output is piped (`| Out-Null`) or it is run with `Start-Process -Wait`.
