# INT1: b93-35s = b93-34s + CD1 recipe 780 (both pages), and RL2 folded into the ENG1 engine stage (item it_cfe49994)

Written 2026-12-28, about 2:15 PM PST (PC clock). `I` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INT1-b93-35-stage`, `H` = `...\webcraft-goal\handover`, `E` = `H\ENG1-engine-patch-stage`.

**Offline only, check build, NOT delivered.** No browser, CDP, test Chrome, InitTest or engine build. Nothing copied to the Desktop. No recipe, port or tool in another hand-over was edited, except ENG1's stage as this item asked (backed up first, section 3). Nothing switched off, skipped, forced or stubbed.

## 1. Inputs (sha256 checked against their hand-overs)

| input | sha256 | hand-over value |
|---|---|---|
| `H\B34S-b93-34-stage\build\webcraft-v31-preview-b93-34s-lithium.html` | `7AA7DFC9...31F2` | B34S section 2: same |
| `H\B34S-b93-34-stage\build\webcraft-v31-preview-b93-34s.html` | `36D4A0D9...55E0` | same |
| `H\CD1-loading-countdown\recipes\780-CD1-countdown-b93.json` (byte copy in `I\inputs\r780`) | `8386E23C...0A53` | CD1 section 4: same |
| `H\RL2-first-resource-load\RL2-stored-inspect.patch` | `CE46F7DEA7546EDD5E791356550F0417963D575A7C8EE149476B33A2BCC565CF` | brief and RL2 section 3: same |
| `E\patches\ENG1-engine.patch` before INT1 | `2047D3C0...BB6C`, 60,888 B | BUILD.md (ENG2): same; it equalled `git -C E\src diff` byte for byte |
| `E\src` base files for RL2: `WebSaves.java`, `mods\WebMods.java`, `mods\ModJarInspector.java` | `E6223D56...`, `26EF0DD0...`, `7E8C2952...` | RL2 section 3: same |

## 2. Part A: pages

**Builder:** `I\tools\split-int1.py b34 lithium|plain`, a copy of B34S's `split.py`. Diff (4 lines): header comment, `I\inputs\r780` added as the last recipe dir (after `r740`, so after S10-215 and S11-290 as CD1 requires), output `I\build\...-b93-35s...`, tag `B93-35S`. Both builds ran together, about 70 s, logs `I\logs\build-lithium.log`, `build-plain.log`, empty `.err`.

| | b93-35s-lithium | b93-35s (plain) |
|---|---|---|
| file | `I\build\webcraft-v31-preview-b93-35s-lithium.html` | `I\build\webcraft-v31-preview-b93-35s.html` |
| bytes | 134,801,937 (b93-34s +64) | 134,801,937 |
| sha256 | `99A532841D92851952D54CF2CA13566D16D06F80D34F8F499DE268989F3C4FD7` | `82E98DA2BB4FAA32580F7B77AA50623432E4D247B678331ACC472737E8684418` |
| ok / FAIL / skip | **360 / 0 / 1** (b93-34s 356/0/1, +4 CD1-780) | **360 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof`, as b93-34s | same |
| 780 entries | `CD1-780a`, `780b`, `780c`, `780d`: each `ok ... boot:4 exact x1 renamed {}` | same |
| multi-site / fuzzy / ports | 10 / 60 / 655 (as b93-34s) | 10 / 59 / 655 |
| weave tag line | `309 of 361 recipes keyed, 14 neutral-listed left out` | same |
| cache tag | `wc-e2dffaff55` (unchanged from b93-34s) | `wc-c59a2ec6b6` (unchanged) |
| syntax | `syntax check: ok 12 scripts` | same |

Both pages are byte-identical to CD1's own check builds (`H\CD1-loading-countdown\build\...-b93-34s*.html`, same sha256). The `B93-35S` build tag does not reach the page bytes, and 780 does not change the weave cache key (CD1 said the same).

**Page diff against b93-34s** (`I\tools\diff35.py`, raw `I\logs\diff35-lithium.txt`, `diff35-plain.txt`; same on both pages):
```
chunks old 15 new 15 same ids True
chunks whose body differs: ['p-boot']
inline scripts 3 3 differ: []
ota-hash keys that differ: ['p-boot']
jvm members 2 2 differ: []
js_all members 12 12 differ: []
boot slots 7 7 differ: [4]
780 CD1-780a/b/c/d anchor in old slot4 x 1 (each)
780 entries applied to old slot4: 4 | old+780 == new slot4: True
cache tags old ['wc-e2dffaff55'] new ['wc-e2dffaff55']      (plain: wc-c59a2ec6b6 both)
```
So the only change is boot slot 4 = b93-34s slot 4 + 780's four edits, and its `p-boot` ota hash. The translator, bridge, every js_all member, the other boot slots and the cache tag are unchanged. New slot 4 sha256 `79CC5917...EEE83` = CD1's `slot4-patched.bin`.

**node --check** (KiroCrew.exe, `ELECTRON_RUN_AS_NODE=1`, `I\logs\nodecheck.txt`): translator, bridge, all 12 js_all members and slot 4 of both pages: 30/30 exit 0; CD1's `check.js` (vm.Script) on slot 4: `syntax ok` on both; a control file with a syntax error exits 1.

**CD1 harness rerun** (`H\CD1-loading-countdown\tools\t_cd1.js`, run in place, on the new pages' slot 4): `I\logs\t_cd1-b35L.txt` and `t_cd1-b35P.txt` are **byte-identical** to CD1's `t_cd1-new.txt`, `t_cd1-built-lithium.txt` and `t_cd1-built-plain.txt` (sha256 `DA2E5553...8D1E`): 32 runs, `ALL PASS`, first-start median error 15-26%, "Start-up took" off by 0 s in all runs. Control: b93-34s's slot 4 (`CD1\xL\boot\slot4.bin`) gives `FAIL`, byte-identical to CD1's `t_cd1-old-b93-34s.txt`.

**Checklist:** `I\v31-preview-b93-35-WHAT-TO-TEST.txt` (sha256 `C3CDC866...8C3F`). It is B34S's draft with the b93-35s paths, CD1's countdown steps (step 2, and the F5 countdown in step 3), the proxy-address step kept (step 7), and a new "If the screen goes black" block from BLK1: A the red "Save its log" button, B chrome://gpu plus `?webgl=1`, C keeping the tab in front (also said before step 1). The safe cold-start block (warning, A delete only `minecraft_web263_mxcache`, B separate Chrome profile) is word for word B34S's (19 lines compared equal). "Clear site data" appears only once, in that warning. `[ENGINE BUILD]` marks step 9 (Mods screen after RL2) and the Console lines that change only after the engine build (fit-Mojang lines for LivingEntity/ServerLevel/ChunkMap/EntityRenderDispatcher, FB5's frame-metadata line, the `[webmods] installed` line).

## 3. Part B: RL2 in the ENG1 engine stage

**Backups first** (`I\backup\ENG1`, hashes `I\logs\backup-sha256.txt`): `BUILD.md` (`5DE34693...79B0`), `HANDOVER.md` (not edited), `patches\ENG1-engine.patch` (`2047D3C0...BB6C`), `WebSaves.java`, `mods\WebMods.java`, `mods\ModJarInspector.java`. `git status` before: `I\logs\eng1-status-before.txt`. To undo: copy those files back, delete `mods\StoredModWrites.java`, and `git -C E\src reset -- target_teavm_263/src/main/java/net/minecraft/client/web/mods/StoredModWrites.java`.

**Steps:**
1. `git -C E\src apply --check -v RL2-stored-inspect.patch`: 4 files `Checking patch`, rc 0 (`I\logs\rl2-apply-check.txt`).
2. `git apply -v`: all 4 `Applied patch ... cleanly`, rc 0 (`I\logs\rl2-apply.txt`). The staged files equal RL2's `src\new` byte for byte: `WebSaves.java` `A1173BCA...50AFA`, `WebMods.java` `8695259E...B24C`, `ModJarInspector.java` `5CE44A6E...CEF62`, `StoredModWrites.java` (new) `B84F9B38...F8DE`.
3. `git add -N` on `StoredModWrites.java` (intent-to-add only, so `git diff` lists the new file), then `E\patches\ENG1-engine.patch` regenerated with `git diff --output`: **71,333 B, sha256 `D3C22ECE755E5FFF8C2ABA857F4BD9845A9478E4873F4D988F882988ADB98AAA`**. Per-file sections vs the old patch (`I\logs\patch-sections.txt`): the 7 sections of 190/FB2/FB3/FB5 are byte-identical; ModJarInspector and WebMods changed; WebSaves and StoredModWrites are new.
4. Fresh-checkout proof: the 10 base files exported from `ace3e3b` with `git archive` into a temp folder, the new combined patch applied there in one step (all 11 `Applied ... cleanly`, rc 0), result equal to `E\src` in 11 of 11 files.
5. ENG1 build script `--only checkout`: `worktree ...\src holds ENG1-engine.patch` (`I\logs\eng1-checkout-check.txt`). **Note:** the old 60,888-byte patch also passes that check (`eng1-checkout-check-oldpatch-control.txt`), because its check is a reverse `--check` and RL2's hunks do not overlap. So the real proof that the patch holds RL2 is the sha256 plus step 4. BUILD.md now says this.

**Compile and harness checks on the staged tree:**

| check | result | compared with |
|---|---|---|
| RL2 `prove.ps1`, INT1 copy `I\rl2h\tools\prove-int1.ps1` (only `D` = `I\rl2h`; `src\new` = the 4 files copied from `E\src`; `src\old` = INT1's backup of the pre-RL2 ENG1 files; broken variants made by RL2's `make_new.py`, whose `new` output equals the staged files 4/4, `I\rl2h\logs\new-vs-staged.txt`) | tracker new 0 violations (move/nomove), brokenTracker 2 / 371 violations (caught); change new PASS, brokenNoWrites `FAIL (2)` (caught); real dump old = new `CE154BE1...11A2`, install-phase reads 892 -> 0, brokenNoRecords 346 (caught) | **`I\rl2h\logs\prove.txt` is line-for-line the same as `RL2\logs\prove.txt`** |
| javac of staged `ModJarInspector.java` + `StoredModWrites.java` with S34's `Run.java` and `WebModDynamicRegistry` stand-in (as ENG1 3.2) | rc 0 | ENG1: rc 0 |
| S34 `Run dump` on that compile (synth, and the 140 real jars) | synth `FC4541AE...B993F`, real `97AED39B...A66909`: **same=True** both (`I\logs\s34-dump-compare.txt`) | ENG1 `logs\s34-dump-*-stage.txt` |
| repo test `python scripts\test_mod_jar_inspector.py` in `E\src` | `Ran 4 tests ... OK` (`I\logs\repo-test-mji.txt`) | ENG1: 4 OK |
| javac of `WebSaves` + `WebMods` + `ModJarInspector` (+ `StoredModWrites`) without the TeaVM/Minecraft classpath, old vs staged | 1318 errors old, 1318 new (all missing outside classes), 0 syntax errors, 0 errors naming an RL2 symbol (`I\logs\javac-rl2-summary.txt`) | RL2 4d: 1318 / 1318 |
| ENG1's port263 javac, mixin-runner compile and FB2/FB3/FB5 `run5-eng1.py` harness | **not rerun**: their 7 input sections are byte-identical in the new patch and those files were not touched, so their results stand | ENG1 3.2/3.3 |

**BUILD.md updated** (`E\BUILD.md`, new sha256 `6445C18E...7C4E`): new patch size and sha256 with the old one and the backup path; patch order 190 -> FB2 -> FB3 -> FB5/ENG2 -> S34 -> RL2 and why RL2 must be after S34 and 190; the RL2 entry (patch sha256, staged file hashes, no manifest/pack-revision/`@JSBody` change); which checksums the build verifies (manifest sha256 per generated port source, unchanged; the checkout reverse check) and the weakness of that check; a browser line for RL2 in the post-build test list. `E\HANDOVER.md` and the build script were not edited (the script's docstring still lists the patches without RL2; its code just takes `ENG1-engine.patch`).

## 4. Still unverified, risks

- No browser run (JJ online): the countdown, the black-screen checks and every other step are unproven in a real page. CD1's harness replays 4 kept b93 logs from one PC; the Chromebook case is those logs stretched x4.
- No engine build: RL2's TeaVM compile and link, its real saving (estimate about 1 s of pass 1) and the real file watchers are unverified. The javac checks run without the TeaVM/Minecraft classpath, so only syntax and RL2's own symbols are proven.
- ENG1's checkout check cannot tell the old patch from the new one; check the patch sha256 before the build.
- `StoredModWrites.java` is marked intent-to-add in `E\src`'s index. A `git stash` or `git reset` there would need care; nothing in BUILD.md does that.
- Disk: `I\build` 2 x 135 MB, `I\src` (dumps for reruns) about 40 MB, `I\rl2h\build`/`work` from the prove run.

## 5. Reproduce

```
cd I\tools
python split-int1.py b34 lithium > ..\logs\build-lithium.log ; python split-int1.py b34 plain > ..\logs\build-plain.log
python H\B34S-b93-34-stage\tools\summ.py ..\logs\build-lithium.log ..\logs\build-plain.log
python diff35.py H\B34S-b93-34-stage\build\webcraft-v31-preview-b93-34s-lithium.html ..\build\webcraft-v31-preview-b93-35s-lithium.html ..\src\b35L
$env:ELECTRON_RUN_AS_NODE='1'; cd H\CD1-loading-countdown\tools; & 'C:\Program Files\KiroCrew\KiroCrew.exe' t_cd1.js I\src\b35L\slot4.bin I\logs\t_cd1-b35L.txt | Out-Null
git -C E\src diff --output=<tmp> ; Get-FileHash <tmp>, E\patches\ENG1-engine.patch      (both D3C22ECE...8AAA)
powershell -NoProfile -ExecutionPolicy Bypass -File I\rl2h\tools\prove-int1.ps1
```
Same with `plain` / `b35P`.

Skipped: ENG1's port/mixin/run5 harness reruns (inputs byte-identical); BLK1's `?nomixincache=1&nocache=1` step was not added to the checklist (not one of the three asked for).
