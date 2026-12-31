# B88s: beta.88 source patch carrying the B88 recipe set (item it_345c8544)

Written 2026-12-26 about 2:30 PM PST. `B88` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88`. No Gradle build, no browser, no test slot: only git, `node --check` (KiroCrew.exe as Node 24.22), `py_compile` and the repo's own UglifyJS as a static tool.

## Result

| what | path | check |
|---|---|---|
| Branch | `b88-source` in worktree `B88\src-b88` (clone `B88\src`), base **13d9d33** "Release 26.3.3-beta.88 (#149)" | 39 commits, `git log 13d9d33..b88-source` |
| Whole patch | `B88\source\B88-source-13d9d33.patch` (487,886 bytes, sha256 `D236C7FB3609F7FB...`) | **`git apply --check` clean on a fresh 13d9d33 worktree** (`B88\src-clean`) |
| Recipe coverage | `B88\source\B88-coverage.json` (one row per recipe: commit that carries it, static evidence) and `B88\source\B88-coverage-manifest.json` (the `{patch, base, recipes}` form the build script's `recipes` step reads) | 102 of 102 recipe ids carried |
| Syntax | every changed .js: `minecraft-web-jvm-translator.js`, `-jvm-bridge.js`, `-modrinth.js`, `-openal.js`, `-shell.js`, `-updater.js` | **`node --check` rc 0 on all 6** (`B88\tools\nodecheck.py`; a broken file gives rc 1, checked); `scripts/make_offline.py` `py_compile` ok |
| TeaVM runtime text patch (S2-070) | `gradle/web263/wasm-runtime-patch.gradle.kts` | its "original" text occurs exactly once in TeaVM's generated `wasm-gc-runtime.js` (U1 clone build dir, same runtime as beta.88: x84/x88 `runtime.js` identical) and the patched runtime parses (`B88\tools\check_runtime070.cjs`) |

Changed files against 13d9d33: translator +1048/-, bridge +181, wasm-runtime-patch.gradle.kts +105, make_offline.py, modrinth.js, openal.js, shell.js, updater.js, mixins.txt (9 files, +1310/-89).

The preview recipe set (`B88\recipes`) now holds 102 recipes: P1's 95 minus `boot-defer-teavm-load` (upstream), plus recipe **160** from the start-up task (`38__160-S5-held-field-readers.json`, copy of `webcraft-S1\recipes5\160-S5-held-field-readers.json`, sha256 1715D909...), and my keep-pack-mods recipe **renumbered to 161** (`39__161-B88-139-keep-pack-mods.json`). A dry run of the preview build applies all 102 on beta.88, syntax check ok on 9 scripts (`B88\build\dry4-b88.log`). **The preview HTML was not rebuilt** (waits for "tests resume").

## How the 38 missing ids were carried

The repo's own UglifyJS with the release flags (`asset_pack.js_minify_args_for`: `-c directives=false,passes=3,inline=false -m`) turns the beta.88 source of the translator, bridge, modrinth and updater scripts into **byte-identical** copies of the released scripts (`B88\tools\minify_selfcheck.py`; shell.js differs by 3 bytes from its boot slot). So every short name in a recipe can be traced to the source's own name through a source map:

- `B88\tools\srcport.py`: re-minifies the current source with a source map, finds the recipe's anchor there (short names as wildcards), maps the changed text back to the source span, and renames the recipe's names to the source's names (anchor names via the match, other names via a snippet that names them uniquely). Then it re-minifies and checks the context is found once and the new string literals/properties are present. `B88\tools\port_all.py` ran it per recipe, one commit each (logs `B88\verify\port_all.log`, `port_all2.log`).
- The rest were written by hand (`B88\tools\hand_ports.py`, `manual_ports.py`), reading the source around each place, as readable source in the file's own style (comments name the recipe).
- Every auto port was read back. Two auto names were wrong and are fixed: A3's `"L"+l+";)V"` meant CallbackInfo (`CI`), not `runMh` (580f646), and A6's same `l` (forced to `CI`, 30a8f67). Auto ports that duplicated hand ports were reverted (78b70b4, cf31a3c, 100976a). A re-run of the hand script had added the S2-060/S3-100 helper definitions 8 times; one copy is kept (580f646).

| recipe (B88 file) | ids | carried by | how |
|---|---|---|---|
| 071 | A2-plugin-accessors-hold-keptmesh | 833d90e (+ db08467) | srcport into the 4th config loop (`_mxByTarget`), the loop the recipe targets. U3's patch had put **070** into the first loop; 070 is removed (db08467) |
| 130 | S3-bg-fair-least-used-first | d284e95 | hand: readable least-used-first order in `stepBackgroundThreads` (wake pass, sort by decayed `_bgUse`, then budgeted run) |
| 131 | S3-bg-idle-time-steps | d284e95 | hand: `requestIdleCallback` stepping added inside U3's E-033 installer `((V,q)=>{...})(mixins,rt)` |
| 092 | A3-connectscreen-native-hooks | f451fce, 580f646 | srcport before `const MC_C=...`; CallbackInfo name fixed |
| 094 | A6-renderiteminhand-native-hooks | 30a8f67 | srcport text (block scope `{let __G=...}`) after A3's block, before `const MC_C` |
| 093 | A4-early-class-mixin-field-inits | ec31580 | hand: inside U3's E-accessor installer (recipe text, `Qa` -> `parseClass`) |
| S1 010 | S1-010-mixin-config-lenient | dadeb97 | srcport (`JSON.parse` -> lenient parse; `rh` -> `decodeUtf8Bytes`) |
| S1 020 | S1-020-interp-field-ic-method, -use | 088c9a7, 5c52e7c | srcport (new `_s1GetFieldIC` method; params named `fieldName`/`obj`) and hand (background interpreter `case 0xB4`) |
| S1 021 | S1-021-interp-virtual-ic, -desc-cache | 5c52e7c, df56e4f | hand: inline cache on the ref in the background invokevirtual; srcport for the descriptor cache |
| S1 022 | S1-022-interp-clock-check | b8b759b | srcport (`ops&63` -> `ops&1023`) |
| S1 023 | S1-023-remap-scan-indexof | 6e02d37 | hand: one latin1 decode + `indexOf` for the 48 markers in `remap262ClassBytes`, byte scan as fallback |
| S1 024 | S1-024-loop-budget-working-loops | 6e02d37 | hand: `stepTrip` budget x10 when steps take >= 0.25 ms each |
| S1 030 | S1-030-file-creation-time | de0da58 | hand (bridge `creationTime` kept per path) |
| S1 031 | S1-031-filechannel-open-dir | de0da58 | hand (bridge: directory opened for read = empty read-only channel) |
| S1 040 | S1-040-first-menu-is-title | 446854f | hand (`minecraft-web-shell.js` `onLogLine`) |
| S2 050 | S2-050-moddata-persist-init, -attach | de0da58 | hand (bridge: the recipe's IndexedDB mod-data store before `var VFS=createVirtualFs();`, attach in `attachEngine`) |
| S2 060 | S2-060-interp-leaf-def, -use, -native-depth | 409393c, 2175deb, 420299a | hand (helper before `stepBgFiber`, `Ft` -> `decodeCodeForBg`), srcport (use, native depth) |
| S2 070 | S2-070-lazy-stack-trace | 446854f | hand: text patch of TeaVM's `takeStackTrace()` in `wasm-runtime-patch.gradle.kts` (same style as U1/E's runtime patches; fails the build if the text is not found) |
| S2 080 | S2-080-semaphore-blocks-acquire, -release | 8be635d | hand: `_semAcqWait` / `_semRelNotify` in the Semaphore natives (`Z` -> `rt`) |
| S2 081 | S2-081-onspinwait-yields | 92827cb | srcport (`onSpinWait` -> `threadYieldFn`) |
| S3 100 | S3-100-cha-safe-def, -use, -run | 409393c, 3a8aed6, 8be635d | hand (helpers; `Gc` -> `BG_YIELD_SIGNAL`, `Jc` -> `parseMethodDescriptor`), srcport (use), hand (run) |
| S3 110 | S3-110-mixin-reuse-parent-configs | 3626f02 | srcport (`Q` -> `readMixinConfig`) |
| S4 140 | S4-zip-getentry-sig, -keep-bytes, -getentry-stream | dc81ca5 | hand: getEntry/getInputStream in U3's readable zip view (`zipViewMethod`) |
| 161 (was B88 160) | B88-139-native-safe-pack-mods, -voicechat-allowed, -modrinth-native-safe-pack-mods, -modrinth-voicechat-allowed, -modrinth-voicechat-project-allowed | ff51e8b, 088002b, 6d86332, 27e4002, 2709d78 | srcport and hand |
| S5 160 | S5-160-hold-finds-nest-readers, -no-setter-keeps-value, -no-setter-holds | 3d85337 | the start-up task's own beta.88 patch `source\160-held-field-readers.beta88.patch` (sha B4E0EC16...), applied cleanly |

The other 61 recipe ids are in U3's patch (first commit 4ec315d, `U3-branch-0001.patch`), unchanged except E 030 below. `boot-defer-teavm-load` stays out (upstream 6e790a5 #104).

## Incoming patches

| patch | status | where |
|---|---|---|
| **S5 160** held-field readers (Options.save NPE behind the 2nd resource reload) | `git apply --check` clean on 13d9d33 and on the branch: **merged** (3d85337) | copy `B88\source\incoming\160-held-field-readers.beta88.patch` |
| **M1 120** engine immutable args (villager `List$11` -> ImmutableList cast) | clean: **merged** (d4195d9) | copy `B88\source\incoming\120-M1-engine-immutable-args.beta88.patch` (sha C7AA5420...). Its beta.70 recipe is **not** in the preview set (FROM-M1 asks for it; not in this item) |
| **E9 hook points** (`E-tools\beta88-patch\E9-hook-points-beta88.patch` + NOTE: GuiRenderer.executeDraw hook slot, 095 split callers, 096 executeDrawRange through mixins) | clean on 13d9d33, **not clean on the branch**: its `mixins.txt` line is already there from U3 (E5 line, a no-op), and its translator hunk after `mixins.arm();` collides with U3's E-033/E-accessor installers at the same spot. **Not merged.** A rebased copy that keeps both (U3's installers, then E9's 096 installer) is `B88\source\E9-hook-points-on-b88-source.patch`: `git apply --check` clean on `b88-source`, translator `node --check` ok | copies `B88\source\incoming\E9-hook-points-beta88.patch`, `E9-NOTE.md` |
| **E 030 from the JSON** (world-loading task, section 15: rebuild from `webcraft-E\recipes\030-accessor-ifaces.json`, not from `hook-accessor-ifaces.js`) | the live JSON (sha B7D357ED..., 12:47 PM) differs from the pinned E4-1838 030 (DFDD9291) by 5 insertions/deletions (the E9 accessor retry for engine-table classes, and a 10-s re-check). **Carried in the source** (3642bf7, `B88\tools\e030_live.py`, each piece placed by its unchanged neighbours). **The preview set still has the pinned 030**; the next preview should take the live 030 too | copy `B88\source\incoming\030-accessor-ifaces.E-live.json` |

## The 24 recipes U3's patch carried that the preview did not

Checked against their hand-overs (sub-agent research, read only). `a4-build-c6.py` (the preview's recipe list) simply does not list them; no hand-over drops them on purpose, and no upstream commit 11bf377..13d9d33 does any of them.

- **Left out:** `A2-plugin-mixins-targeting` (**070**): 071 replaces it, and 070 blanks the OneClient card (db08467). `b3-asynclogger-props`: B4's `b4-asynclogger-props-bridge` replaces it (B4: "B3's ... on the translator native never ran") (f036d8d).
- **Kept: real fixes the beta.88 preview misses. Flagged so the next preview gets them:**

| recipe | fixes |
|---|---|
| E-jso-null-functor (E 031) | `asFunction(null)` in TeaVM's runtime returns null (SelectWorldScreen / Create New World TypeError) |
| W3-java-lang-foreign, -varhandle-get, -varhandle-set | `java.lang.foreign` subset C2ME calls (Arena, MemorySegment, Linker, layout VarHandles) |
| b3-asynclogger-queue, b4-asynclogger-props-bridge | the real Async Logger port (frame-flushed log queue, its System properties); the preview has only v29's switch-off |
| b3-cwb-sdl-fullscreen, b4-cwb-launch-query, b5-cwb-f11-screen, b5-cwb-fullscreen-screen, b5-cwb-screens-props, b5-cwb-sdl-window | Cubes Without Borders on the browser Fullscreen API and screens (the preview's cwb ports read `webcraft.screens*`, which only these define). The two SDL ones are medium confidence: it was not traced whether mods reach the bridge stub or the vendor SDLVideo path |
| b3-polytone-shims | 26.2 `getFragmentShader/getVertexShader`, `RenderPass.bindTexture` for Polytone's RenderPassMixin |
| x2-member-ports, x2-static-field-ports, x3-member-ports, x3-static-field-ports | about 27 re-added 26.2 members and static fields (Collective, wWaypoints, TCDCommons, ImmediatelyFast sign buffering, OBE) |
| x2-narrator-speech-synthesis, x4-browser-speech-native, x4-text2speech-classes, x4-text2speech-mixin-bytes | the vanilla/other-mod narrator through `speechSynthesis` and real `com.mojang.text2speech` classes (Better Narrator Error, ModernFix GameNarratorMixin); A2 050 covers only PolyPlus's narrator. Keep the 4 together |
| x4-plugin-mixins-polynametag | PolyNametag's two plugin-listed non-interface mixins (071 adds only interfaces) |

Several of these also need **port entries the preview does not carry** (X2/X3/X4 entries, B4's Async Logger port, B4's cwb MainMixin port, Polytone's RenderPassMixin rewrite, W3's C2ME entries). Adding them to the next preview means adding those ports too.

## Queued source build (run only after Kiro says JJ is offline)

Not run. It needs about 30 minutes and peaks around 12 GB in use. Its steps take shared slots through U1's `ulock.py`.

```
cd C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\tools\build-b88-src.py --patch C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\source\B88-source-13d9d33.patch --coverage C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\source\B88-coverage-manifest.json --ports C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\ports-merged --gpu C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\gpu-relocations.json --recipes C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\recipes --out C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B88-v31src.html --src C:\Users\JJ\.kiro\crew\workspace\webcraft-B88s-src --hook-table C:\Users\JJ\.kiro\crew\workspace\webcraft-U2-src\target_teavm_263\build\mod-engine\engine-table.json
```

- `build-b88-src.py` = U3's `build-v31-src.py` with BASE 13d9d33 and this folder's clone. Its `checkout` step makes the `--src` worktree at 13d9d33 and applies the patch. Its `recipes` step finds all 102 ids in the manifest.
- `B88\ports-merged` = P1's 7 port folders as one folder, in the same order (85 files; the first entry per class wins, as in the recipe build).
- To include E9, apply `B88\source\E9-hook-points-on-b88-source.patch` on the branch and regenerate the patch with `git diff 13d9d33 b88-source`.
- Afterwards: the 140-jar comparison run against the recipe build (`u1-test.ps1`), when tests resume.

## Not checked / risks

- No build and no run. The source changes are checked by `git apply --check`, `node --check`, and the minifier's mapping. Readable hand ports (130, 131, 093, S1-020/021/023/024/030/031/040, S2-050/060/070/080, S3-100, S4, 161) were checked by reading the source around them and by the coverage script (every new string literal of each recipe is present in the branch), not by re-minifying and comparing.
- srcport's names for the auto ports were read back, and the two wrong ones are fixed. A wrong rename in code that is not run until a world loads would only show in a run.
- The branch carries the 22 real fixes that the preview lacks, so a source build will not match the beta.88 preview build mod for mod until the next preview takes them (and their ports).
- The E9 patch and the live E 030 have never run on beta.88 (E9's NOTE: "Not built or run").
