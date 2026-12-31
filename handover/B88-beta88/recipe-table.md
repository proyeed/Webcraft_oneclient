| # | file | recipe | beta.88 result | detail (reapply.py result on beta.88) |
|---|---|---|---|---|
| 1 | 01__010-v29-hooks-C.json | `tr-blaze3d-device-classes` | applies as-is | exact x1 renamed {} |
| 2 | 01__010-v29-hooks-C.json | `tr-legacy-input-and-renames` | applies as-is | fuzzy x1 renamed {'Tt': 'Et', 'Et': 'Tt'} |
| 3 | 01__010-v29-hooks-C.json | `tr-guigraphics-guard` | applies as-is | exact x1 renamed {} |
| 4 | 01__010-v29-hooks-C.json | `tr-gpu-ports-classload` | applies as-is | fuzzy x1 renamed {'Ie': 'Qe', 'cr': 'hr'} |
| 5 | 01__010-v29-hooks-C.json | `tr-remap-trigger-1` | applies as-is | fuzzy x1 renamed {'cr': 'hr'} |
| 6 | 01__010-v29-hooks-C.json | `tr-remap-trigger-2` | applies as-is | exact x1 renamed {} |
| 7 | 01__010-v29-hooks-C.json | `tr-sourceport-jar-entry` | applies as-is | exact x1 renamed {} |
| 8 | 01__010-v29-hooks-C.json | `tr-arraylength-message` | applies as-is | exact x2 renamed {} |
| 9 | 01__010-v29-hooks-C.json | `tr-rsls-sources-property` | applies as-is | fuzzy x1 renamed {'mc': 'Mc'} |
| 10 | 01__010-v29-hooks-C.json | `tr-peer-not-interface-1` | applies as-is | fuzzy x1 renamed {'na': 'ra'} |
| 11 | 01__010-v29-hooks-C.json | `tr-peer-not-interface-2` | applies as-is | fuzzy x1 renamed {'Qt': 'Xt'} |
| 12 | 01__010-v29-hooks-C.json | `tr-bootstrap-redirect-log` | applies as-is | fuzzy x1 renamed {'Za': 'Ga', 'm': 's'} |
| 13 | 01__010-v29-hooks-C.json | `tr-bindgroup-window-shims` | applies as-is | exact x2 renamed {'Ka': 'an'} |
| 14 | 01__010-v29-hooks-C.json | `tr-legacy-getkey` | applies as-is | exact x2 renamed {} |
| 15 | 01__010-v29-hooks-C.json | `tr-legacy-iskeydown` | applies as-is | exact x2 renamed {'Ka': 'an'} |
| 16 | 01__010-v29-hooks-C.json | `tr-legacy-keyevent-ctor` | applies as-is | exact x1 renamed {} |
| 17 | 01__010-v29-hooks-C.json | `tr-mixin-config-filter` | applies as-is | fuzzy x1 renamed {'Hc': 'rh', 'Pu': 'tc'} |
| 18 | 01__010-v29-hooks-C.json | `tr-aw-rename-1` | applies as-is | fuzzy x1 renamed {'Hc': 'rh'} |
| 19 | 01__010-v29-hooks-C.json | `tr-aw-rename-2` | applies as-is | fuzzy x1 renamed {'Hc': 'rh'} |
| 20 | 01__010-v29-hooks-C.json | `tr-ixeris-allowed` | applies as-is | exact x1 renamed {} |
| 21 | 01__010-v29-hooks-C.json | `tr-server-roots-def` | applies as-is | fuzzy x1 renamed {'zl': 'as', 'Gl': 'rs', 'Xl': 'cs'} |
| 22 | 01__010-v29-hooks-C.json | `tr-server-roots-remember` | applies as-is | fuzzy x1 renamed {'Xl': 'cs'} |
| 23 | 01__010-v29-hooks-C.json | `tr-server-jars` | applies as-is | fuzzy x1 renamed {'T': 'E'} |
| 24 | 01__010-v29-hooks-C.json | `tr-kotlin-static-entry` | applies as-is | exact x1 renamed {} |
| 25 | 01__010-v29-hooks-C.json | `tr-mixin-cache-keys` | applies as-is | regex x1 |
| 26 | 01__010-v29-hooks-C.json | `boot-stage-server-and-repair` | applies as-is | exact x1 renamed {} |
| 27 | 01__010-v29-hooks-C.json | `boot-defer-teavm-load` | done upstream | 6e790a5 (#104, beta.71): TeaVM.wasmGC.load runs after the asset globals are set (b88 js_boot_main: index at 58656, load at 59267) |
| 28 | 01__010-v29-hooks-C.json | `boot-asset-snapshot` | re-ported | U1 b84 re-anchor (snapshot kept; the deferred load is upstream now), checked on b88; fuzzy x1 renamed {'R': 'B', 'L': 'T'} |
| 29 | 01__010-v29-hooks-C.json | `runtime-asset-body-repair-fn` | applies as-is | exact x1 renamed {} |
| 30 | 01__010-v29-hooks-C.json | `runtime-asset-body-repair-call` | applies as-is | exact x1 renamed {} |
| 31 | 01__010-v29-hooks-C.json | `modrinth-size-limits` | applies as-is | regex x1 |
| 32 | 01__010-v29-hooks-C.json | `modrinth-ixeris-allowed` | applies as-is | exact x1 renamed {} |
| 33 | 01__010-v29-hooks-C.json | `openal-mono-sources-attr` | applies as-is | exact x1 renamed {} |
| 34 | 01__010-v29-hooks-C.json | `openal-mono-sources-query` | applies as-is | exact x1 renamed {} |
| 35 | 01__010-v29-hooks-C.json | `openal-source-cap` | applies as-is | exact x1 renamed {} |
| 36 | 01__010-v29-hooks-C.json | `openal-configure-sources` | applies as-is | exact x1 renamed {} |
| 37 | 02__020-updater-off.json | `ota-boot-override-off` | applies as-is | exact x1 renamed {} |
| 38 | 02__020-updater-off.json | `updater-no-inplace` | applies as-is | exact x1 renamed {} |
| 39 | 02__020-updater-off.json | `updater-no-check` | applies as-is | exact x1 renamed {} |
| 40 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-1` | applies as-is | fuzzy x1 renamed {'_': 'd', 'v': 'm', 'm': 'f', 'd': 'g', 'b': 'o', 'O': 'S', 'g': 'C', 'S': 'j', 'f': 'O', 'jl': 'Ll', 'C': 'I', 'y': 'b', 's': 'l', 'Jc': 'ih' |
| 41 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-2` | applies as-is | fuzzy x1 renamed {'ue': 'ce', 'he': 'fe', 'fe': 'ge', 'ge': 'me', 'me': 'de', 'Ml': 'Tl', 'oe': 'ue', 's': 'l', 'f': 'O', 'g': 'C', 'M': 'A', 'l': 'y'} |
| 42 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-3` | applies as-is | fuzzy x1 renamed {'Ml': 'Tl'} |
| 43 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-4` | re-ported | anchor without `return ` (upstream #123/#113), same replacement; exact x1 renamed {} |
| 44 | 03__040-ctor-wrapop.json | `c2-ctor-wrapop-5` | applies as-is | fuzzy x1 renamed {'Ma': 'xa'} |
| 45 | 04__041-gameconfig-gamedata.json | `c2-gameconfig-gamedata` | applies as-is | exact x1 renamed {} |
| 46 | 05__042-gameconfig-game-field.json | `c2-gameconfig-game-field` | applies as-is | exact x1 renamed {} |
| 47 | 06__030-accessor-ifaces.E4-1838.json | `E-accessor-ifaces-early-classes` | applies as-is | fuzzy x1 renamed {'V': 'B', 'Nl': 'Vl', 'B': 'R', 'Qa': 'sn'} |
| 48 | 07__032-engine-mixin-field-inits.json | `E-engine-view-mixin-field-inits` | applies as-is | fuzzy x1 renamed {'Wt': 'Gt', '$t': 'Kt', 'qt': 'Yt'} |
| 49 | 07__032-engine-mixin-field-inits.json | `E-engine-view-mixin-field-inits-version` | applies as-is | exact x1 renamed {} |
| 50 | 08__040-A2-queue-iterator-remove.json | `A2-queue-iterator-remove` | applies as-is | exact x1 renamed {'sc': 'Ic', 'Ic': 'Vc'} |
| 51 | 09__050-A2-narrator-speech.json | `A2-narrator-speech-synthesis` | applies as-is | fuzzy x1 renamed {'$u': 'uc', 'Gu': 'oc', 'lc': 'Sc', 'yc': 'Bc', 't': 'V', '_c': 'xc'} |
| 52 | 10__060-A2-native-nbt-alloc-mixins.json | `A2-native-nbt-alloc-mixins` | applies as-is | exact x1 renamed {} |
| 53 | 11__071-A2-plugin-accessors-hold-keptmesh.json | `A2-plugin-accessors-hold-keptmesh` | re-ported | U1 b84 unique anchor (4th config loop from #128) + binds, plus 071's BufferBuilderAccessor exclusion; fuzzy x1 renamed {'Q': 'Se', 'Pu': 'tc', 'Qa': 'sn', 'Ie': 'Qe', 'Tt': 'Et'} |
| 54 | 12__b3-zip-only.json | `b3-zip-tag-engine-alloc` | applies as-is | fuzzy x1 renamed {'z': '$'} |
| 55 | 12__b3-zip-only.json | `b3-zip-instanceof` | applies as-is | fuzzy x1 renamed {'ac': '_c'} |
| 56 | 12__b3-zip-only.json | `b3-zip-init-arg` | applies as-is | fuzzy x1 renamed {'nc': 'jc'} |
| 57 | 12__b3-zip-only.json | `b3-zip-view-methods` | applies as-is | exact x1 renamed {} |
| 58 | 13__047-c3-zip-engine.json | `c3-zip-engine-receiver` | applies as-is | exact x1 renamed {} |
| 59 | 13__047-c3-zip-engine.json | `c3-zip-engine-path` | applies as-is | fuzzy x1 renamed {'an': 'dn'} |
| 60 | 13__047-c3-zip-engine.json | `c3-zip-engine-path-js` | applies as-is | exact x1 renamed {} |
| 61 | 13__047-c3-zip-engine.json | `c3-zip-engine-entry` | applies as-is | exact x1 renamed {} |
| 62 | 14__080-A2-collections-sequenced.json | `A2-collections-unmodifiable-sequenced` | applies as-is | fuzzy x1 renamed {'Er': 'Tr'} |
| 63 | 15__033-bg-threads-progress.json | `E-bg-threads-progress` | applies as-is | fuzzy x1 renamed {'V': 'B', 'Nl': 'Vl', 'B': 'R'} |
| 64 | 16__130-S3-bg-fair-least-used-first.json | `S3-bg-fair-least-used-first` | applies as-is | fuzzy x1 renamed {'fn': 'jn', 'Pu': 'tc'} |
| 65 | 17__131-S3-bg-idle-time-steps.json | `S3-bg-idle-time-steps` | applies as-is | fuzzy x1 renamed {'V': 'B'} |
| 66 | 18__092-A3-connectscreen-native-hooks.json | `A3-connectscreen-native-hooks` | re-ported (binds) | stale free names bound: T->E; exact x1 renamed {'T': 'E'} |
| 67 | 19__094-A6-renderiteminhand-native-hooks.json | `A6-renderiteminhand-native-hooks` | re-ported (binds) | stale free names bound: Ie->Qe, Pu->tc, Qa->sn, T->E, Tt->Et, _c->xc, ac->_c; exact x1 renamed {'Ie': 'Qe', 'Pu': 'tc', 'Qa': 'sn', 'T': 'E', 'Tt': 'Et', '_c': 'xc', 'ac': '_c'} |
| 68 | 20__093-A4-early-class-mixin-field-inits.json | `A4-early-class-mixin-field-inits` | re-ported (binds) | stale free names bound: Qa->sn, V->B; exact x1 renamed {'Qa': 'sn', 'V': 'B'} |
| 69 | 21__010-S1-mixin-config-lenient.json | `S1-010-mixin-config-lenient` | applies as-is | fuzzy x1 renamed {'Hc': 'rh'} |
| 70 | 22__020-S1-interp-field-ic.json | `S1-020-interp-field-ic-method` | applies as-is | fuzzy x1 renamed {'nc': 'jc', 'mc': 'Mc', 'en': 'hn'} |
| 71 | 22__020-S1-interp-field-ic.json | `S1-020-interp-field-ic-use` | applies as-is | exact x1 renamed {} |
| 72 | 23__021-S1-interp-virtual-ic.json | `S1-021-interp-virtual-ic` | applies as-is | fuzzy x1 renamed {'T': 'E', 'Ln': 'wn'} |
| 73 | 23__021-S1-interp-virtual-ic.json | `S1-021-interp-desc-cache` | applies as-is | fuzzy x1 renamed {'Jc': 'ih'} |
| 74 | 24__022-S1-interp-clock-check.json | `S1-022-interp-clock-check` | applies as-is | fuzzy x1 renamed {'fn': 'jn'} |
| 75 | 25__023-S1-remap-scan-indexof.json | `S1-023-remap-scan-indexof` | applies as-is | fuzzy x1 renamed {'Ie': 'Qe', 'cr': 'hr', 'Tt': 'Et'} |
| 76 | 26__024-S1-loop-budget-working-loops.json | `S1-024-loop-budget-working-loops` | applies as-is | fuzzy x1 renamed {'l': 't', 'e': 'n', 'a': 's', 't': 'e'} |
| 77 | 27__030-S1-file-creation-time.json | `S1-030-file-creation-time` | applies as-is | exact x1 renamed {} |
| 78 | 28__031-S1-filechannel-open-dir.json | `S1-031-filechannel-open-dir` | applies as-is | exact x1 renamed {} |
| 79 | 29__040-S1-first-menu-is-title.json | `S1-040-first-menu-is-title` | applies as-is | fuzzy x1 renamed {'E': 'C', 'P': 'z', 'z': 'P'} |
| 80 | 30__050-S2-moddata-persist.json | `S2-050-moddata-persist-init` | applies as-is | exact x1 renamed {} |
| 81 | 30__050-S2-moddata-persist.json | `S2-050-moddata-persist-attach` | applies as-is | exact x1 renamed {} |
| 82 | 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-def` | applies as-is | exact x1 renamed {} |
| 83 | 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-use` | applies as-is | fuzzy x1 renamed {'E': 'T'} |
| 84 | 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-native-depth` | applies as-is | fuzzy x1 renamed {'E': 'T'} |
| 85 | 32__070-S2-lazy-stack-trace.json | `S2-070-lazy-stack-trace` | applies as-is | exact x1 renamed {} |
| 86 | 33__080-S2-semaphore-blocks.json | `S2-080-semaphore-blocks-acquire` | applies as-is | exact x1 renamed {} |
| 87 | 33__080-S2-semaphore-blocks.json | `S2-080-semaphore-blocks-release` | applies as-is | exact x1 renamed {} |
| 88 | 34__081-S2-onspinwait-yields.json | `S2-081-onspinwait-yields` | applies as-is | fuzzy x1 renamed {'dc': 'Ec'} |
| 89 | 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-def` | re-ported (binds) | stale free names bound: Gc->oh, Jc->ih; exact x1 renamed {'Gc': 'oh', 'Jc': 'ih'} |
| 90 | 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-use` | applies as-is | fuzzy x1 renamed {'E': 'T'} |
| 91 | 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-run` | applies as-is | fuzzy x1 renamed {'E': 'T'} |
| 92 | 36__110-S3-mixin-reuse-parent-configs.json | `S3-110-mixin-reuse-parent-configs` | re-ported (binds) | stale free names bound: Q->Se; exact x1 renamed {'Q': 'Se'} |
| 93 | 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-getentry-sig` | applies as-is | exact x1 renamed {} |
| 94 | 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-keep-bytes` | applies as-is | exact x1 renamed {} |
| 95 | 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-getentry-stream` | applies as-is | exact x1 renamed {} |
| 96 | 38__160-B88-139-keep-pack-mods.json | `B88-139-native-safe-pack-mods` | new for b88 | exact x1 renamed {} |
| 97 | 38__160-B88-139-keep-pack-mods.json | `B88-139-voicechat-allowed` | new for b88 | exact x1 renamed {} |
| 98 | 38__160-B88-139-keep-pack-mods.json | `B88-139-modrinth-native-safe-pack-mods` | new for b88 | exact x1 renamed {} |
| 99 | 38__160-B88-139-keep-pack-mods.json | `B88-139-modrinth-voicechat-allowed` | new for b88 | exact x1 renamed {} |
| 100 | 38__160-B88-139-keep-pack-mods.json | `B88-139-modrinth-voicechat-project-allowed` | new for b88 | exact x1 renamed {} |
