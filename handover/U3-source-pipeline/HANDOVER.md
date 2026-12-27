# U3 hand-over: one-command beta.84 source build for v31 (current port set)

Item it_09bc02e3, started 12:23 AM PST Dec 26. Earlier hand-overs (linked, not copied): U1 `handover\U1-beta84-source\HANDOVER.md` (repo, needs, recipe and port tables), U2 `handover\U2-beta84-offline\HANDOVER.md` (WSC05 fix, ALL-u2.patch build, mod engine). `WU` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

Status 1:45 AM PST: done.
- (1) Parity with C4 + C's 152 GPU relocations: **PASS**.
- (2) `WU\build-v31-src.py` built `OUT\U3-v31src.html` end to end in 29 min. Its 140-jar run gives the same status for every mod as U2-b84-all. One Polydium error is added by the new hook rules (section 3).
- (3) A local branch is committed. It is not upstream-ready: 3 dev_check groups fail because of the recipes' own changes (section 4).

## The one command

```
cd WU
python build-v31-src.py --ports in2\ports --gpu in2\gpu-relocations-C.json --recipes u1\recipes --out OUT\<name>.html --src C:\Users\JJ\.kiro\crew\workspace\webcraft-<name>-src
```

- `--ports`: port-entry folder in reapply.py `--ports` format (files read in name order; the first entry per original class wins). Current set: `WU\in2\ports` = B5, B4, X4, X3, X2, **C4** (`60-C4.json`, read-only copy of `handover\C4-polydium-card\ports\C4-entries.json`, 38 entries), W3, A2, B2, W1, D; 783 kept.
- `--gpu`: GPU relocations JSON. Current: `WU\in2\gpu-relocations-C.json` (C's 152; copy of `webcraft-C\gpu-relocations-C.json`).
- `--recipes`: recipe folder (85 recipes for beta.84, `WU\u1\recipes`). The source build does not apply them as text: the script checks that **every recipe id is carried by the source patch** (coverage manifest `WU\u1\source-patches\ALL-u2-coverage.json`, 85 of 85) and stops with the missing ids otherwise. Their hash goes into the mixin cache tag.
- `--out`: the single offline HTML (sound); the silent variant is written next to it as `<name>-silent.html`.
- Optional: `--patch` (default `WU\u1\source-patches\ALL-u2.patch`), `--coverage`, `--src` (worktree; created at b6238a8 + patch when missing, checked when present), `--link-mb` (default 8192), `--from STEP`, `--only STEP`.

Steps, each through `WU\ulock.py` (free slot, lock line ending ` pid=<N>`, the 1.5 GB stop rule, logged in `locks\lock-events.log`):

| step | what | slot at | measured peak in use (U2/U3 runs) |
|---|---|---|---|
| checkout | git worktree of `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src` at b6238a8 + ALL-u2.patch (git cannot write under Documents, so worktrees live in the workspace); on a rerun the translator is reset to the patch's version | - | - |
| recipes | coverage check (above) | - | - |
| pre | `build.py sources --source-workers 1`, `jar`, `compiler` | 10 GB | 1.0 GB (Gradle cache warm), first run 5.5 min |
| link | `build.py link --link-memory-mb 8192`, Binaryen `wasm-opt` -O3 (`BINARYEN=WU\tools\binaryen-version_134.a`) | 12 GB | 11.7 GB |
| modlink | `gradlew -Pweb263.modEngine=true :target_teavm_263:generateWasmGC` (build.py's Gradle arguments) | 12 GB | 12.3 GB |
| prepare | `scripts/mod_engine/prepare.py` with `WU\mcdir`, `WU\menv\gamelibs`, `WU\menv\mixinlibs`, Fabric API 0.169.0+26.3 | 10 GB | 3.5 GB |
| inject | `WU\inject-ports.py`: port entries + GPU relocations into the translator's `webcraftSourcePorts` / `webcraftGpuRelocations`; the fixed `u1-v15:`/`u1-v16:` mixin cache keys become `p<sha256(ports, relocations, port loader, recipes)[:10]>-v15:/-v16:` | - | - |
| site | `build.py site --fast --mod-engine build/mod-engine`, then `scripts/make_offline.py --formats html --zig <W3's Zig 0.17.1>` | 10 GB | 11.2 GB |
| out | copy `dist\minecraft-26.3-offline-sound.html` / `-silent.html` to `--out` | - | - |

Tools (all in `WU\tools` unless noted; nothing system-wide): JDK 17.0.21.1+2, Node 24.24.0, Python 3.12.8 (numpy, pillow, brotli), Binaryen 134; JDK 25 at `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot` (installed); Zig 0.17.1 from W3's hand-over (read only). Inputs from JJ's launchers: `WU\mcdir` (`make-mcdir.py`: 26.3 jar sha1 e877b6a0..., libraries sha1-checked), `WU\menv` (ASM 9.10.1, Sponge Mixin 0.17.5, MixinExtras Fabric 0.5.5, Fabric API from the release's OTA chunk; see U2).

## 1. C4 entries + C's 152 GPU relocations in the source build: PASS

- Build: U2SRC (b6238a8 + ALL-u2.patch, engines from U2's links), translator reset to the patch's version, `inject-ports.py <translator> in2\ports in2\gpu-relocations-C.json` (783 ports incl. C4's 38, 152 relocations, mixin cache tag `p1172fccebd`), node --check ok, `build.py site --mod-engine` + `make_offline.py` (12:24-12:28 AM, slot 1, peak 2.7 GB) -> `OUT\U3-src-c4-sound.html` (125.8 MB).
- Run: `u1-test.ps1 OUT\U3-src-c4-sound.html U3-src-c4` (12:28-12:41 AM, slot 2, 140 jars + stand-in jar): 142 records, **133 / 5 / 4**, and **every mod's status is identical to U2-b84-all** (`logs\U3-src-c4-records.json` vs `logs\U2-all-c4-records.json`: same 142 ids, 0 differences). Screen `Screen`, no buttons (`NOGUI 0.00`), as U2-b84-all (the card is C5's). Peak 13.2 GB in use (low 1.4 GB free on one 30-s check; the stop rule needs two).
- Stand-in jar in this run and in every U1/U2 140-jar run: the OneClient task's whole jar `webcraft-A\standins\webcraft-awt-standins.jar` (44 classes: java/awt 10, java/text 6, org/lwjgl STB 17, webcraft/compat 7, webcraft/render OutputTargets, webcraft/input, java/util), but its 8:39 PM build (73,339 bytes, sha256 EF46A3A5972D6AFB..., copied to `WU\in\`). The current 8:50 PM build (73,592 bytes, sha256 2DEB14B3029B8099..., same 44 class names) is in `WU\in3\` and is now the default of `u1-test.ps1` (`-Standin`); every run from here on uses it. U2-b84-all used the same 8:39 jar, so the parity above compares like with like.

## 2. Script end-to-end run: build OK (29.2 min); 140-jar run in section 3

Command (12:47-1:16 AM, log `WU\logs\v31src.log`):

```
python build-v31-src.py --ports in2\ports --gpu in2\gpu-relocations-C.json --recipes u1\recipes --out OUT\U3-v31src.html --src C:\Users\JJ\.kiro\crew\workspace\webcraft-U3-src --hook-table C:\Users\JJ\.kiro\crew\workspace\webcraft-U2-src\target_teavm_263\build\mod-engine\engine-table.json
```

`webcraft-U3-src` was a fresh worktree, created at 12:24 AM by this script's own `checkout` step (b6238a8 + ALL-u2.patch). It had never been built before this run. `--hook-table` points at U2's mod-engine table, because a first build has no table of its own until `modlink` has run once. `index_hooks.py` only reads which engine classes and methods exist from it. On later runs in the same worktree, leave it out.

| step | start | slot | result | peak in use (free at start -> low) |
|---|---|---|---|---|
| checkout, recipes | 0:47:37 | - | worktree holds ALL-u2.patch; 85 of 85 recipe ids carried | - |
| pre: sources / jar / compiler | 0:47:37 | 1 | ok (compiler: BUILD SUCCESSFUL 1 min 8 s) | 0.0 / 2.6 / 6.5 GB (16.1 -> 9.5) |
| link (8192 MB, wasm-opt) | 0:54:07 (3 min waiting for 12 GB) | 3 | BUILD SUCCESSFUL 2 min 40 s, then split + -O3 | **11.7 GB** (16.4 -> 4.8) |
| hooks | 0:58:07 | 3 | E5 line `mixin net/minecraft/client/gui/render/GuiRenderer executeDraw` added; `index_hooks.py` over 140 jars: "4547 mixin classes, 3955 distinct targets", **550 new rules, 6699 total** (list: `webcraft-U3-src\build\v31-hook-rules-added.txt`) | 0.9 GB |
| modlink (8192 MB) | 1:01:17 (waited for 12 GB) | 2 | BUILD SUCCESSFUL 4 min 1 s | **12.0 GB** (12.6 -> 0.6 on one 30-s check; the stop rule needs two) |
| prepare | 1:05:47 | 2 | ok | 3.6 GB |
| inject | 1:09:48 | - | 783 ports, 152 GPU relocations, mixin cache tag `p3342743450` (ports + relocations + recipes + hook list) | - |
| site + offline | 1:09:48 | 2 | site ok; offline sound 125.8 MB, silent 63.6 MB | 4.8 GB |
| out | 1:16:50 | - | `OUT\U3-v31src.html` (125,763,582 bytes, sha256 48678ac63c72e1c2...) and `OUT\U3-v31src-silent.html` | - |

Memory: the two links are the heavy steps, at 11.7-12.3 GB in use with an 8 GB TeaVM heap. Start them at 12 GB free or more. With three other tests running, free RAM fell under 1 GB once, during modlink.

## 3. 140-jar run of the scripted build: same statuses as U2-b84-all, one extra Polydium error

Run: `u1-test.ps1 OUT\U3-v31src.html U3-v31src`, 1:20-1:34 AM, slot 1. This is the first run with the **current whole stand-in jar** (8:50 PM build, sha256 2DEB14B3...). Peak 11.1 GB in use.

| build | records | full / partial / refused | per-mod status vs U2-b84-all | per-mod error count vs U2-b84-all |
|---|---|---|---|---|
| U3-v31src (script: + E5 line + 550 index_hooks rules) | 142 | 133 / 5 / 4 | **identical** (142 ids, 0 differences) | one difference: polydium 19 vs 18 |

The one difference comes from the new hook rules:
- index_hooks added `mixin org/lwjgl/system/MemoryStack stackGet`, so Polydium's `perf.MixinRenderThreadStack` now reaches Mixin and fails: `@WrapMethod annotation on polydium$renderThreadStack could not find any targets matching 'webcraft$notInBrowser' in org/lwjgl/system/MemoryStack`.
- In U2-b84-all, MemoryStack had no hook point, so that mixin was never woven and logged nothing.
- The target `webcraft$notInBrowser` comes from D's v29 port entry "**Polydium: MixinRenderThreadStack left out (browser GUI renderer)**" (`90-D.json`; `MixinRenderThreadStackCapture` has a twin). That entry is one of v29's switch-offs, not a real port. The new hook point now makes it visible as an error.
- Polydium stays `partial` in both builds.
- **For the Polydium task (owner of Polydium ports):** replace these two D entries with real 26.3 ports. Webcraft's 26.3 `MemoryStack.stackGet` now has a hook. U3 did not touch them (not doing mod ports).

Everything else is the same: partial modernfix, nbtac, polycompose, polydium, polyplus; refused iris, sodium, sodium-extra, sspb. The screen stays `Screen` with no buttons (`NOGUI 0.00`), as in every 140-jar run so far; the card is C5's.

## 4. Local branch (Still open #3): committed, not commit-ready for upstream

- Branch `u3/beta84-ports` in the beta.84 clone, in worktree `C:\Users\JJ\.kiro\crew\workspace\webcraft-U3-branch`. It has one local commit, `6488666` "Carry the Webcraft v31 recipe set as source for beta.84 (U3)": ALL-u2.patch plus the E5 line in `scripts/mod_engine/mixins.txt` (9 files, +1112/-52). It is not pushed, and no PR was opened.
- The commit as a patch: `WU\u1\source-patches\U3-branch-0001.patch` (436,830 bytes; `git apply --check` ok on b6238a8). The 550 index_hooks rules are not in the commit; the script regenerates them.
- `python scripts/dev_check.py --ci` (Python 3.12.8, Node 24): **8/11 groups pass on the branch**, against 10/11 on stock beta.84. Stock fails only `test_26_3_world_import`, which needs a game file. The branch failures come from what the recipes change. I did not fix them, because each needs a decision that is not mine:
  - `node-selfchecks`, updater tests 16-31 ("concurrent forced update checks ...", "signed file OTA downloads only missing chunks ...", "offline boot swaps signed code ..."): D's 020 turns auto-update and the OTA boot override off, as JJ wants. Upstream's tests (AGENTS.md section 2) require them on. A commit-ready form would put updater-off behind a build flag, with the tests run for both settings.
  - `python-unit-tests` `test_modrinth_project_ids` and the modrinth self-check (95 passed, 1 failed): D's 010 allows Ixeris in the translator and Modrinth lists, while AGENTS.md section 5 keeps `ENGINE_IMPOSSIBLE_MODS` and `IMPOSSIBLE_MODS_BY_*` in sync. Both lists need the same edit, plus the test fixture.
  - `mod-engine-node-tests` 65 and 22 ("prepareMixinCache includes incremental v16 ...", "incremental cache restores ..."): these tests expect the `v16` cache-key text, while the patch writes `u1-v16:`. In a branch, the key should stay upstream's `v16:` with the port hash added after it, so these tests still pass.
- Log files: `WU\logs\devcheck.log` (branch), `WU\logs\devcheck-stock.log` (stock).

## What the v31 integrator runs

1. Put the current port files in a folder (or use `WU\in2\ports`), and choose the GPU relocations file (`WU\in2\gpu-relocations-C.json`).
2. `python WU\build-v31-src.py --ports <folder> --gpu <file> --recipes WU\u1\recipes --out OUT\<name>.html --src C:\Users\JJ\.kiro\crew\workspace\webcraft-<name>-src`. For a first build in a new worktree, add `--hook-table <an existing engine-table.json>`. Expect about 30 minutes, with two waits for 12 GB free.
3. Test with `WU\u1-test.ps1 OUT\<name>.html <tag>`. It seeds the 140 jars plus the whole stand-in jar from `WU\in3` and compares records.
4. A new recipe must first go into the source patch and `ALL-u2-coverage.json`, or the `recipes` step stops and names it.

## Not doing

The OneClient card (C5 owns it), mod ports, other tasks' files (copied read only).
