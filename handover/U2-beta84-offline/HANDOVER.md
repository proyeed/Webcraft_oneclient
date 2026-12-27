# U2 hand-over: beta.84 source build finished (offline HTML from source, ALL.patch build, C3 047, C4 card port)

Item it_1a2bd5c1. This follows U1, whose hand-over has the repo, build needs, and the recipe and port tables; they are not copied here: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\U1-beta84-source\HANDOVER.md`.

Paths:
- `WU` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1`
- `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`
- `U1SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src` (stock b6238a8)
- `U2SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-U2-src` (b6238a8 + `ALL-u2.patch`, a git worktree of U1SRC)

## New files for the other tasks

| what | path |
|---|---|
| Stock beta.84 **from source**, single offline HTML | `OUT\U2-src-b84-sound.html` (85.7 MB); silent variant `OUT\U2-src-b84-silent.html` |
| Source build: ALL-u2.patch + mod engine + the 783 ports, single offline HTML | `OUT\U2-src-all-sound.html` (125.8 MB) |
| Recipe build with C3 047, the C4 card port and C's GPU relocations | `OUT\U2-b84-all.html` |
| U1-b84-all rebuilt with C3's 047 (D's GPU relocations, C2 entries) | `OUT\U1-b84-all.html` (overwritten, 134,664,090 bytes) |
| Recipes for beta.84 (85: C3 047 in, B4 047 out) | `WU\u1\recipes\*.json` (written by `WU\mkrecipes.py`) |
| Ports with C4 in place of C2 | `WU\in2\ports\`; `60-C4.json` is a read-only copy of `handover\C4-polydium-card\ports\C4-entries.json` |
| C's GPU relocations (152, a superset of D's 56) | `WU\in2\gpu-relocations-C.json` (copy of `webcraft-C\gpu-relocations-C.json`, which C4's ready note names) |
| Combined source patch with C3 047 | `WU\u1\source-patches\ALL-u2.patch` and `ALL-u2-notes.md`; `ALL.patch` (with B4's 047) is kept |
| Fixed reapply.py (lexer reads comments; needed for binds after a comment) | `WU\U1-tools\reapply.py` (same as U1's hand-over copy) |

## 1. make_offline WSC05 fixed

**Cause (measured with `WU\wscdbg.py`):**
- The `--fast` link skips Binaryen, and TeaVM writes function body sizes in the code section as padded 5-byte LEB128 (`a9 80 80 80 00` for 41).
- `scripts/wsc05.py` re-encodes them minimally (`29`), so its own round-trip check fails. The first differing byte is 5,934,494, inside section 10 (code).
- Python 3.15 and 3.12.8 fail the same way.

**Fix:**
- Binaryen `wasm-opt` version 134, installed in `WU\tools\binaryen-version_134.a`, with the env var `BINARYEN` pointing at it. The release archive's sha256 (ef0abc38...ed16) matches the release's `.sha256` file.
- I ran the repo's own post-link engine step on the already linked output: `buildlib.engine_cache.process_engine(..., wasm_opt=True)`, which splits the module and runs `scripts/optimize_engine.py` at -O3. The Gradle link was not rerun (`WU\engine-opt.py`).
- Then `build.py site --fast` and `make_offline.py --formats html --zig <W3's Zig 0.17.1>`, under Python 3.12.8 from `WU\tools\py312` (`WU\stage-src.py`).
- Zig 0.16, as the docs name, and `--no-cache` were not needed.

**Result:**
- Files: `dist\minecraft-26.3-offline-sound.html` (85.7 MB) and `-silent` (23.5 MB), copied to `OUT\U2-src-b84-*.html`.
- Archive contents: wasm 4.67 MB; p-jvm 1.83 MB (the release's p-jvm is 1,826,524 bytes).
- Peak memory: 3.4 GB.

**Proof:**
- Headless Chrome with 0 mods: `opened U2-src-b84-sound.html version 26.3.3-beta.84`, then TitleScreen after 8 s, 0 records.
- Screenshot `WU\logs\shots\U2-src-offline-title.png`: title buttons drawn, "webcraft-26.3.3-beta.84".

From now on every source link runs wasm-opt, because `WU\build-src.py` sets `BINARYEN`.

## 2. ALL-u2.patch source build with the mod engine

The worktree `U2SRC` is b6238a8 + `ALL-u2.patch`, which applies cleanly. Every step took a slot through `WU\ulock.py`, and links ran with nothing else of mine running.

| step | command | result | peak memory in use |
|---|---|---|---|
| sources, jar, compiler | `build-src.py sources/jar/compiler` with `U_SRC=U2SRC` | ok, 1 min 5 s (Gradle cache; Gradle home shared with U1SRC) | 1.0 GB |
| vanilla link, 8 GB heap, wasm-opt on (conductor's ruling: start at >=12 GB free) | `build-src.py link --link-memory-mb 8192` | ok: Gradle 2 min 38 s, then split and -O3 | **11.7 GB** (free 13.8 -> low 2.1 GB; stop rule not hit) |
| mod engine link (`-Pweb263.modEngine=true :target_teavm_263:generateWasmGC`, as in `scripts/mod_engine/README.md`, with build.py's Gradle arguments) | `WU\u2-modengine.py link 8192` | ok, 3 min 55 s | **12.3 GB** (low 1.7 GB on one 30-s check, not two) |
| `scripts/mod_engine/prepare.py` | `WU\u2-modengine.py prepare` | ok: `build\mod-engine\` has classes263m.wasm (60.1 MB, wasm-opt), engine-table.json, engine-classes.zip, mixin-classes.zip, fabric-api.jar, intermediary-121.pack | 3.5 GB |
| ports into the source translator | `WU\inject-ports.py <U2SRC translator> WU\in\ports WU\in\gpu-relocations.json` | 783 ports and 56 GPU relocations; `node --check` ok | - |
| site with mod engine, then offline | `MOD_ENGINE=1 stage-src.py` with `U_SRC=U2SRC` | site rc 0; offline sound 125.8 MB, silent 63.6 MB | 11.2 GB |

**Mod engine inputs.** The versions come from `scripts/mod_engine/GAMEPLAY.md` (ASM 9.10.1, Sponge Mixin 0.17.5+mixin.0.8.7, MixinExtras Fabric 0.5.5).
- `WU\menv\mixinlibs`: the 5 ASM 9.10.1 jars and Sponge Mixin 0.17.5, from JJ's Prism libraries; MixinExtras Fabric 0.5.5 from Maven Central, sha1 checked against Maven's `.sha1`.
- `WU\menv\gamelibs`: the 53 game libraries of `WU\mcdir`.
- Fabric API 0.169.0+26.3: the release's own `p-engine-fabric` OTA chunk. Its sha1 (c44058a5...620f) is the pin in `scripts/mod_engine/fabric_api.json`.

**Ports in a source build.**
- `ALL.patch` writes `const webcraftSourcePorts=[]` and D's 56 GPU relocations into the translator; a recipe build gets them from reapply.py's `@@PORT_BLOCK@@`.
- For parity, `WU\inject-ports.py` writes the same 783 entries (`WU\in\ports`, U1 order) and the same 56 relocations into U2SRC's translator before `build.py site`. This is data only.
- The source's mixin cache key is fixed at `u1-v15`/`u1-v16` (see the ALL.patch notes). Bump it by hand when the ports change.

**140-jar parity run.** `WU\u1-test.ps1 OUT\U2-src-all-sound.html U2-src-all` against U1-b84-all, which has the same recipes, ports and GPU relocations as recipes: **see section 5 (result added when the run ends).**

## 3. C3's 047 swapped in

- `047-c3-zip-engine.json` (`handover\C3-polydium-leftovers\recipes`, 9:21 PM; the same bytes as U1's snapshot) replaces `047-B4-zip-engine.json` in `WU\u1\recipes`; `mkrecipes.py` now leaves B4's 047 out.
- On beta.84, its 4 recipes apply: `c3-zip-engine-path` fuzzy with the rename `an->gn`, the other three exact. The free-name check is clean.
- `OUT\U1-b84-all.html` is rebuilt: 85 recipes ok, syntax check ok (`WU\logs\build-all-u2.log`).
- Source: `ALL-u2.patch` is `ALL.patch` with `b4-zip-engine-path` removed. `c3-zip-engine-path` and `-path-js` are added as one helper, `tagEngineZipFile(rt,holder,zip)`, used by both `resolveIcVirt` paths. Receiver and entry are unchanged (`ALL-u2-notes.md`). `git apply --check` is ok on b6238a8.

## 4. C4 card port and the 140-jar menus

| run | build | records full / partial / refused | final screen | card / buttons |
|---|---|---|---|---|
| U1-all-a2 (U1) | beta.84 + recipes + C2 entries | 133 / 5 / 4 | `Screen` | none |
| **U2-all-c4** | `OUT\U2-b84-all.html`: beta.84 + 85 recipes (C3 047) + C4 entries + C's 152 GPU relocations | **133 / 5 / 4** | `Screen` (never WebModErrorsScreen in 600 s) | **none** (`NOGUI 0.00`) |
| C2-c4f-all (Polydium task) | beta.70 + C4 entries + A2 ports + B5, 140 jars | 96 / 42 / 4 | `Screen` | none ("splash only", `OUT\C2-c4f-all-*.png`) |

- In U2-all-c4, the screenshot `WU\logs\shots\U2-all-c4-errors.png` shows the full 3D lobby scene (sky and terrain) with no 2D card.
- The C4 port did run there; the log shows `Applied source compatibility port: Polydium: MixinStagedPoolMappable adds MAP_WRITE ... only when the device reports persistent mapping`.
- The conductor later reported that the OneClient menus task's all21 build draws the onboarding card with 140 jars and full Polydium. The Polydium task owns the card and is doing that diff (conductor, 12:07 AM). U2 did not fix it.

**Which E 030 the U2 builds carry (Polydium task, 12:09 AM):** every U1/U2 build carries the **pinned** 030. `WU\u1\recipes\031-E-accessor-ifaces.json`, the U1 snapshot `WU\in\recipes\031-E-accessor-ifaces.json`, the live `webcraft-E\recipes\030-accessor-ifaces.json` and A2's `webcraft-A2\pinned\030-accessor-ifaces.E4-1838.json` are byte-identical: sha256 DFDD92913274..., 22,260 bytes, written 6:38:53 PM, one recipe `E-accessor-ifaces-early-classes`, with the same `Window.getRefreshRate` member ports. The live file has not changed since the pin, so the parity run already uses the pinned 030. The card gap vs all21 is not this file.

## 5. Parity result: PASS

`WU\u1-test.ps1 OUT\U2-src-all-sound.html U2-src-all` (12:07-12:20 AM, slot 2, 140 jars + A2 stand-in jar, headless Chrome):

| build | records | full / partial / refused | per-mod status vs U1-all-a2 | screen |
|---|---|---|---|---|
| **U2-src-all** (source: ALL-u2.patch + mod engine + injected ports, offline HTML) | 142 | **133 / 5 / 4** | **identical for all 142 ids** (`logs\U2-src-all-records.json` vs `logs\U1-all-a2-records.json`, 0 differences) | `Screen`, no buttons (`NOGUI 0.00`), same as the recipe builds |
| U1-all-a2 (recipes on the released beta.84) | 142 | 133 / 5 / 4 | - | `Screen` |

Partial in both: modernfix, nbtac, polycompose, polydium, polyplus. Refused in both: iris, sodium, sodium-extra, sspb. So the source patches give the same mod results as the recipes. Memory peak of the run: about 14.9 GB in use (free 16.8 -> low 1.9 GB on one check). Not compared: the in-game frames beyond the menu screen (neither build reaches the menus; see section 4). One input differs: the from-source HTML has C3's 047 (ALL-u2.patch), U1-all-a2 had B4's 047; the records are identical anyway.

## Still open

1. **Card:** the OneClient card and menu buttons with all 140 jars on U2-b84-all. The Polydium task owns this, including the all21 diff.
2. **Source build with C4:** inject C4's port and C's 152 GPU relocations into the source translator (`inject-ports.py ... WU\in2\ports WU\in2\gpu-relocations-C.json`), restage and rerun.
3. **Commit-ready ALL-u2.patch:** make it a branch, with the fixed mixin cache tag made derived, `scripts/dev_check.py` passing, and the port table as a build input instead of injected data. Not done; only `node --check` and `git apply --check` were run.
4. **Locks:** every build and test step took a slot through `WU\ulock.py`; lock lines end ` pid=<N>` and are logged in `locks\lock-events.log`. No lock of mine is left after the parity run.
