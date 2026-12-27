# B88: Webcraft v31 preview moved to beta.88 (item it_fbb08d39)

Written 2026-12-26 about 1:20 PM PST. `B88` = this folder, `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88`.
No browser, no Chrome, no test-slot lock and no Gradle/TeaVM build was run (JJ is using the PC). Only downloads, the recipe build and static checks.

## Output

| what | path | size / hash |
|---|---|---|
| **Preview for JJ** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b88.html` | 132,810,484 bytes, sha256 `085f81d21aa8ef2734802f34079c71eab329aa9ea22ffdd43b51ecb7f3fd41ba` (same file as `B88\build\webcraft-v31-preview-b88.html`) |
| Stock released beta.88 (no recipes, updater on) | `B88\build\stock-b88-ota.html` | 129,680,617 bytes, sha256 `0da95a38db14...` |
| Recipes for beta.88 (apply order = file name) | `B88\recipes\*.json` | 38 files, 99 recipes |
| Ports / GPU relocations / stand-in jar | `B88\ports\` (P1's 7 folders, 289 entries) / `B88\gpu-relocations.json` (D's 56) / `B88\webcraft-awt-standins.jar` (P1's copy, sha256 2DEB14B3...) | unchanged from P1 |
| Recipe table (one row per recipe) | `B88\recipe-table.md` (also below) | |
| Build log, dry runs, checks | `B88\build\build-b88.log` (UTF-16), `dry-b88.log` (P1 set as-is), `dry3-b88.log`, `rebind-b88.txt`, `freeids-b88.txt`, `fpids-b88.txt` | |
| Upstream source at beta.84 / beta.88 | clone `B88\src` (branches `b84` = b6238a8, `b88` = 13d9d33), worktree `B88\src-b88` | |

Static checks on the Desktop file (`B88\tools\check.py`): `webcraft-version` = **26.3.3-beta.88**; updater off: `updater-no-inplace` True, `updater-no-check` True, `ota-boot-override-off` True; translator carries the A6 (`[mods] A6:`), S3 (`_bgS3Served`, `requestIdleCallback`) and S4 (`S4-140`) code and the cache tag `B88preview-45bbad6076`. `node --check` passed on all 9 changed scripts (reapply.py's syntax check).

## 1. Released beta.88, auto-update off

Same method as U1 used for beta.84 (the in-place updater's own way):
1. `https://chiikabu.moe/dl/ota/manifest.json` -> `B88\ota\manifest-b88.json`: version `26.3.3-beta.88`, releaseDate 2026-12-26, sound cache key `75a7c570b6fb6d658962c25cf51909d5_ac6ab7e9512453eb_sound`. Its **Ed25519 signature verifies** against the `webcraft-ota-pubkey` meta of the released HTML, over `"webcraft-ota-v1\n" + payload` exactly as `scripts/make_offline.py` `verifyManifest` does (`B88\tools\verify_manifest.mjs` -> true).
2. `B88\tools\fetch88.py`: all 15 sound chunks downloaded and checked for size and sha256 against the manifest (`B88\ota\b88-chunks`). Changed against beta.84: p-boot, p-engine, p-engine-classes, p-engine-table, p-engine-wasm, p-jvm, p-ppmd, p-rest, p-wasm. Same: p-engine-fabric, p-engine-intermediary, p-engine-mixins, p-lang, p-limg, p-sfx.
3. `B88\tools\build_stock70.py <U1-stock-b84-ota.html> <manifest> <chunks> <out>` (D's script; it only swaps chunks, sets version / cache key / OTA hashes and self-checks every chunk hash): `stock-b88-ota.html`, `26.3 offline, engine 75a7c570b6fb, sound`.
4. Auto-update off comes from D's recipe 020 (`ota-boot-override-off`, `updater-no-inplace`, `updater-no-check`), which applies as-is on beta.88.

## 2. Upstream beta.84 -> beta.88 (b6238a8..13d9d33, 9 commits) and overlap with our fixes

| commit | what | overlap with our set | action |
|---|---|---|---|
| 9a21e2a (#139, beta.85) | unsupported-mod detection: new id list (voice chat, Essential, Discord RPC, e4mc, ...) and a **native-file scan** of every mod and its nested jars (translator `detectUnsupportedNativePayload` / `detectEngineNativeModReason`, Modrinth twin); shell relabels errors ("Not supported" badges) | **Yes, breaks the pack.** Running Webcraft's own beta.88 code on JJ's 140 jars (`B88\tools\unsupported_check_built.mjs`, 486 zips incl. nested) refuses 11 more mods than the four allowed: polyplus (EOSSDK dll + nested eos), oneconfig (nested java-objc-bridge dylib), smartsearch (nested onnxruntime, tokenizers), spark (async-profiler .so), voicechat (new id list), macos_input_fixes(_helper) (dylib), c2me's nested `c2me-opts-natives-math` (dll), plus Ixeris (already handled by D's 010). All of these were `active`/`partial` on beta.84 with our set (`webcraft-U1\logs\U3-v31src-records.json`). | New recipe **160** (below). Result on the built preview: only **iris, sodium, sodium-extra, sspb** are flagged; stand-in jar: 0 flagged. The shell relabeling only changes text and badges; it refuses nothing. |
| d4a8352 (#147) | integrated-server worker boot diagnostics, Safari fallback (Java: WebWorkerBoot/Transport/Net/Lifecycle, WebSaves, WebServerMain) | none of our recipes touch these (all anchors apply; no recipe targets the worker boot) | none; singleplayer is v32 anyway |
| b3cfa40 (#148) | Xaero spin-wait fix: `stepTrip` (the compiled-loop back-edge check) now steps background threads when a main-thread loop spins >15 ms and no fiber is active; icVirt5..12 and invoker arity up to 12; field IC `any` fast path; auth-hierarchy cache; bridge `_idMap` reset | **Touches the same area as our background-thread and speed recipes but does not replace them.** 033/130/131 (bg-thread progress, fair least-used-first, idle-time steps), S2 080 (Semaphore waits) and 081 (onSpinWait yields) still apply and are still needed: #148 does not change `Thread.onSpinWait`, `Thread.yield`, `Semaphore` or the bg round-robin; its stepping is skipped while `_bgActiveFiber`/`_bgSteppingFromMain` is set. S1 020/021 (interp field/virtual IC) apply to the interpreter, #148 changes the compiled IC paths. (P1's set has no recipe 150.) | carried as-is; the combination with #148 is untested (JJ's hand test) |
| 9f1de18 (#142) | WebRemoteSkins honors `textures.SKIN.url` (Java engine) | no recipe or port touches skins | none |
| 150476c (#144) | `LevelRenderer.prepareChunkRendersIndirect` kept single-exit (Litematica) | no recipe touches it. Mods with RETURN injectors on that method now get one exit point; terrain-drawing work (C7/C8) may see a different hook layout | none; noted for the terrain tasks |
| 109677e, 3846745, 5c55876, 13d9d33 | releases beta.85-88 | - | - |

`git apply --check` of U3's whole source patch `U3-branch-0001.patch` (the beta.84 85-recipe set) on 13d9d33: **clean** (copy in `B88\source\U3-branch-0001.b84.patch`).

## 3. How each P1 recipe was moved

1. **Dry run of P1's set as-is** on beta.88 (`build\dry-b88.log`): the same 4 recipes fail as on beta.84: `boot-defer-teavm-load`, `boot-asset-snapshot` (0 matches), `c2-ctor-wrapop-4` (0), `A2-plugin-accessors-hold-keptmesh` (fuzzy 4).
2. **Those 4** (`tools\fix4.py`): `boot-defer-teavm-load` is done upstream (6e790a5, #104, beta.71; on beta.88 `js_boot_main.js` sets the asset index at offset 58656 and calls `TeaVM.wasmGC.load` once, at 59267) and is dropped. The other three take U1's beta.84 re-anchors, asserted to carry the same code (071 keeps its `render.BufferBuilderAccessor` exclusion).
3. **Stale names inside replacements.** A dry run that says `ok` is not enough: reapply.py renames only short names that appear in the anchor or in `binds`, so a replacement that calls a minified global by its beta.70 name silently calls the wrong function on a newer beta (U1 hit this as `mc.call is not a function`). P1 never had to check this because it built on beta.70. `tools\rebind.py` applies the recipes in order to beta.70 and beta.88 side by side; for each free short name it grows a snippet around its nearest beta.70 use until the snippet names it uniquely, then matches the snippet on beta.88. 13 names in 5 recipes were stale and now have `binds` (table rows 66-68, 89, 92). Example: A6 094 called `Qa(Ie(...))` (class parse) and `Pu` (Array.isArray), which are `sn`/`Qe`/`tc` on beta.88; `Qa` on beta.88 is a different function. Six other hits were locals the replacement declares itself and were removed by hand (`tools\unbind.py`). A rerun proposes only those 6 locals again; 8 names have no beta.70 use and are all locals of the replacement (checked by hand).
4. **New recipe 160** (`recipes\38__160-B88-139-keep-pack-mods.json`, made by `tools\mk160.py`): adds the 13 ids of those mods and their nested modules to Webcraft's own `ENGINE_NATIVE_SAFE_MODS` (upstream's comment: "verified pure-Java fallbacks that must never be flagged by generic native-library file scanning") and to its Modrinth twin. It also removes `voicechat`/`simple-voice-chat` (and project 9eGKb6K1) from the new refusal lists, the same way D's 010 keeps Ixeris. The scan still applies to every other mod. These mods ran on beta.84 without their native side files. Simple Voice Chat still has no browser voice transport (raw UDP), the same as on beta.84; that is not ported here.
5. **Ports and GPU relocations** are class-byte replacements for mod classes, matched by the original bytes (U1 section 4), so they do not depend on the beta: P1's 289 entries and D's 56 relocations are used unchanged.

Build: `python B88\tools\build.py B88\build\stock-b88-ota.html B88\build\webcraft-v31-preview-b88.html` (P1's build.py with tag `B88preview`; it now calls **U1's fixed reapply.py**, the one whose lexer reads comments as tokens. P1 had used D's older copy.) Result: 289 ports, 56 GPU relocations, **99 recipes, all `ok`**, syntax check ok on 9 scripts.

### Recipe table

Summary: 86 apply as-is (reapply.py's own anchor renames included), 3 re-ported (re-anchored), 5 re-ported with binds for stale names, 1 done upstream, 5 new for beta.88, **0 still failing**.

| # | file | recipe | beta.88 result | detail (reapply.py result on beta.88) |
|---|---|---|---|---|
| 1-26, 29-36 | 01__010-v29-hooks-C.json | the other 34 recipes of 010 (tr-*, boot-stage-server-and-repair, runtime-asset-body-repair-*, modrinth-size-limits, modrinth-ixeris-allowed, openal-*) | applies as-is | see `recipe-table.md` rows 1-36 |
| 27 | 01__010-v29-hooks-C.json | `boot-defer-teavm-load` | done upstream | 6e790a5 (#104, beta.71) |
| 28 | 01__010-v29-hooks-C.json | `boot-asset-snapshot` | re-ported | U1 b84 re-anchor; fuzzy x1 {'R': 'B', 'L': 'T'} |
| 37-39 | 02__020-updater-off.json | `ota-boot-override-off`, `updater-no-inplace`, `updater-no-check` | applies as-is | exact x1 |
| 40-42, 44 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-1/2/3/5` | applies as-is | fuzzy x1 |
| 43 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-4` | re-ported | anchor without `return ` (#123/#113), same replacement |
| 45-46 | 04/05 | `c2-gameconfig-gamedata`, `c2-gameconfig-game-field` | applies as-is | exact x1 |
| 47 | 06__030 (E4-1838 pinned) | `E-accessor-ifaces-early-classes` | applies as-is | fuzzy x1 |
| 48-49 | 07__032 | `E-engine-view-mixin-field-inits(-version)` | applies as-is | |
| 50-52 | 08-10 | A2 040 queue-iterator-remove, 050 narrator-speech, 060 native-nbt-alloc | applies as-is | |
| 53 | 11__071 | `A2-plugin-accessors-hold-keptmesh` | re-ported | U1 unique anchor (4th config loop since #128) + binds + 071's exclusion |
| 54-61 | 12 b3-zip-only, 13 047-c3-zip-engine | 8 recipes | applies as-is | |
| 62 | 14__080 | `A2-collections-unmodifiable-sequenced` | applies as-is | |
| 63-65 | 15-17 | 033 bg-threads-progress, 130 S3 fair, 131 S3 idle steps | applies as-is | overlap with #148 noted above |
| 66 | 18__092 | `A3-connectscreen-native-hooks` | re-ported (binds) | T->E |
| 67 | 19__094 | `A6-renderiteminhand-native-hooks` | re-ported (binds) | Ie->Qe, Pu->tc, Qa->sn, T->E, Tt->Et, _c->xc, ac->_c |
| 68 | 20__093 | `A4-early-class-mixin-field-inits` | re-ported (binds) | Qa->sn, V->B |
| 69-79 | 21-29 | S1 010, 020 (x2), 021 (x2), 022, 023, 024, 030, 031, 040 | applies as-is | |
| 80-88 | 30-34 | S2 050 (x2), 060 (x3), 070, 080 (x2), 081 | applies as-is | |
| 89 | 35__100 | `S3-100-cha-safe-def` | re-ported (binds) | Gc->oh, Jc->ih |
| 90-91 | 35__100 | `S3-100-cha-safe-use/run` | applies as-is | |
| 92 | 36__110 | `S3-110-mixin-reuse-parent-configs` | re-ported (binds) | Q->Se |
| 93-95 | 37__140 | S4 zip getentry-sig / keep-bytes / getentry-stream | applies as-is | |
| 96-100 | 38__160 (new) | `B88-139-native-safe-pack-mods`, `-voicechat-allowed`, `-modrinth-native-safe-pack-mods`, `-modrinth-voicechat-allowed`, `-modrinth-voicechat-project-allowed` | new for b88 | exact x1 |

The full 100-row table, with every reapply.py rename, is `B88\recipe-table.md` (made by `tools\mktable.py` from the build log).

## 4. Queued: source build (run only after Kiro says JJ is offline)

This was not run. It needs about 29 minutes and peaks around 12 GB in use, and its steps take shared slots through U1's `ulock.py`.

```
cd C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\tools\build-b88-src.py --patch <beta.88 source patch> --coverage <its coverage json> --ports <B88 ports as one folder> --gpu C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\gpu-relocations.json --recipes C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\recipes --out C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B88-v31src.html --src C:\Users\JJ\.kiro\crew\workspace\webcraft-B88-src --hook-table C:\Users\JJ\.kiro\crew\workspace\webcraft-U2-src\target_teavm_263\build\mod-engine\engine-table.json
```

- `tools\build-b88-src.py` is U3's `build-v31-src.py` with only three changes: `BASE = 13d9d33`, `BASE_REPO` = `B88\src`, and `W` pinned to U1's work folder (tools, `mcdir`, `menv`, `ulock.py`; read only). Its Gradle home is therefore `B88\src\build\gradle-home`, which starts empty, so the first `pre` step is the slow 5.5-minute one.
- **Not ready to run yet.** The script's `recipes` step stops unless every recipe id is carried by the source patch. U3's patch (85 beta.84 recipes) applies cleanly on 13d9d33, but **38 of the 99 B88 recipe ids are not in it**: A2 071, 130, 131, A3 092, A6 094, A4 093, all S1-S4 recipes (25 ids) and the 5 new 160 ids. They have to be written into the source patch and the coverage manifest first. That work has its own build and parity run (U2/U3 did the same for beta.84), so it is a separate line from this item.
- `--ports` takes one folder, and the script keeps the first entry for each class, so the 7 P1 port folders must be merged into one folder in their order.

## Not done / risks

- No browser run: nobody has booted this build yet. P1's caveat still holds: this exact combination has never run, and now it also runs on a new base. If beta.88 shows a start-up failure that P1's beta.70 preview does not, the first suspects are the 5 rebound recipes (rows 66-68, 89, 92), recipe 160, and #148 together with 130/131/081.
- `rebind.py` is a heuristic. Its 13 binds were each checked by reading the beta.70 definition against the beta.88 definition (for example `Gc={__bgYield:!0}` -> `oh={__bgYield:!0}`, `Jc`/`ih` = the descriptor parser, `ac=zu+"Object"` -> `_c=lc+"Object"`), but names it judged "same" were not each checked by hand.
- The OTA chunks are trusted through the manifest signature, checked with the public key from the beta.84 HTML, plus the per-chunk sha256. There is no byte comparison with a from-source beta.88 build, because none was run.
- P1's known open issues carry over unchanged: terrain not drawn, ScalableLux NPE, the Polytone dust cast, slow 140-jar start-up, and the OneConfig save delay.
