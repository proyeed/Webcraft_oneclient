| file | recipe | beta.90 | detail |
|---|---|---|---|
| 01__010-v29-hooks-C.json | `tr-blaze3d-device-classes` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-legacy-input-and-renames` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-guigraphics-guard` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-gpu-ports-classload` | still needed | applies on beta.90: fuzzy x1 renamed {'u': 'l', 'Ie': 'Xe', 'cr': 'hr'} |
| 01__010-v29-hooks-C.json | `tr-remap-trigger-1` | still needed | applies on beta.90: fuzzy x1 renamed {'cr': 'hr'} |
| 01__010-v29-hooks-C.json | `tr-remap-trigger-2` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-sourceport-jar-entry` | still needed | applies on beta.90: fuzzy x1 renamed {'Vo': 'Jo', 'ko': 'Po'} |
| 01__010-v29-hooks-C.json | `tr-arraylength-message` | still needed | applies on beta.90: exact x2 renamed {} |
| 01__010-v29-hooks-C.json | `tr-rsls-sources-property` | still needed | applies on beta.90: fuzzy x1 renamed {'mc': 'Mc'} |
| 01__010-v29-hooks-C.json | `tr-peer-not-interface-1` | still needed | applies on beta.90: fuzzy x1 renamed {'na': 'la'} |
| 01__010-v29-hooks-C.json | `tr-peer-not-interface-2` | still needed | applies on beta.90: fuzzy x1 renamed {'Qt': 'ta'} |
| 01__010-v29-hooks-C.json | `tr-bootstrap-redirect-log` | still needed | applies on beta.90: fuzzy x1 renamed {'Za': '$a', 'm': 's'} |
| 01__010-v29-hooks-C.json | `tr-bindgroup-window-shims` | still needed | applies on beta.90: exact x2 renamed {'Ka': 'rn', 'yo': 'Eo'} |
| 01__010-v29-hooks-C.json | `tr-legacy-getkey` | still needed | applies on beta.90: exact x2 renamed {} |
| 01__010-v29-hooks-C.json | `tr-legacy-iskeydown` | still needed | applies on beta.90: exact x2 renamed {'Ka': 'rn', 'yo': 'Eo'} |
| 01__010-v29-hooks-C.json | `tr-legacy-keyevent-ctor` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-mixin-config-filter` | still needed | applies on beta.90: fuzzy x1 renamed {'Hc': 'rh', 'Pu': 'tc', 'Bo': 'zo'} |
| 01__010-v29-hooks-C.json | `tr-aw-rename-1` | still needed | applies on beta.90: fuzzy x1 renamed {'Hc': 'rh', 'Vo': 'Jo'} |
| 01__010-v29-hooks-C.json | `tr-aw-rename-2` | still needed | applies on beta.90: fuzzy x1 renamed {'K': '$', '$': 'K', 'Hc': 'rh', 'Vo': 'Jo'} |
| 01__010-v29-hooks-C.json | `tr-ixeris-allowed` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-server-roots-def` | still needed | applies on beta.90: fuzzy x1 renamed {'zl': 'as', 'Gl': 'rs', 'Xl': 'cs'} |
| 01__010-v29-hooks-C.json | `tr-server-roots-remember` | still needed | applies on beta.90: fuzzy x1 renamed {'Xl': 'cs'} |
| 01__010-v29-hooks-C.json | `tr-server-jars` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `tr-kotlin-static-entry` | still needed | applies on beta.90: exact x1 renamed {'yo': 'Eo'} |
| 01__010-v29-hooks-C.json | `tr-mixin-cache-keys` | re-anchored | #150 48b8235 declares the v15/v16 keys with `let`; regex takes var\|let. Still needed: upstream's new runtime stamp changes with the Webcraft version, not with our recipes/ports |
| 01__010-v29-hooks-C.json | `boot-stage-server-and-repair` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `boot-asset-snapshot` | still needed | applies on beta.90: fuzzy x1 renamed {'R': 'T', 'L': 'R'} |
| 01__010-v29-hooks-C.json | `runtime-asset-body-repair-fn` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `runtime-asset-body-repair-call` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `modrinth-size-limits` | still needed | applies on beta.90: regex x1 |
| 01__010-v29-hooks-C.json | `modrinth-ixeris-allowed` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `openal-mono-sources-attr` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `openal-mono-sources-query` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `openal-source-cap` | still needed | applies on beta.90: exact x1 renamed {} |
| 01__010-v29-hooks-C.json | `openal-configure-sources` | still needed | applies on beta.90: exact x1 renamed {} |
| 02__020-updater-off.json | `ota-boot-override-off` | still needed | applies on beta.90: exact x1 renamed {} |
| 02__020-updater-off.json | `updater-no-inplace` | still needed | applies on beta.90: fuzzy x1 renamed {'D': 'C'} |
| 02__020-updater-off.json | `updater-no-check` | still needed | applies on beta.90: exact x1 renamed {} |
| 03__040-ctor-wrapop.json | `c2-ctor-wrapop-1` | merged with upstream | #154 37be6ff added static calls to the ctor @WrapOperation check (`isStaticCall`); our recipe now extends that same check with interface calls (185), a private handler call (183) and non-void returns |
| 03__040-ctor-wrapop.json | `c2-ctor-wrapop-2` | done upstream, dropped | #154 37be6ff: `ve=c.descriptor.slice(0,-2)+(de?"":"L"+me.owner+";")+...`, `wrapper={id,isStatic:!!de,...}` |
| 03__040-ctor-wrapop.json | `c2-ctor-wrapop-3` | done upstream, dropped | #154 37be6ff: `operandMethod(...,isStaticCall)`: `out=creation?[0x01,0x59]:isStaticCall?[]:[0x19,args]` |
| 03__040-ctor-wrapop.json | `c2-ctor-wrapop-4` | still needed | applies on beta.90: fuzzy x1 renamed {'c': 'h', 'u': 'c'} |
| 03__040-ctor-wrapop.json | `c2-ctor-wrapop-5` | done upstream, dropped | #154 37be6ff: `w.fn(rt,w.isStatic?[self,...a,...params]:[self,...a,receiver,...params])` |
| 04__041-gameconfig-gamedata.json | `c2-gameconfig-gamedata` | still needed | applies on beta.90: exact x1 renamed {} |
| 05__042-gameconfig-game-field.json | `c2-gameconfig-game-field` | still needed | applies on beta.90: exact x1 renamed {} |
| 06__030-accessor-ifaces.E-live.json | `E-accessor-ifaces-early-classes` | still needed | applies on beta.90: fuzzy x1 renamed {'V': 'B', 'Nl': 'Vl', 'B': 'R', 'Qa': 'un'} |
| 07__032-engine-mixin-field-inits.json | `E-engine-view-mixin-field-inits` | still needed | applies on beta.90: fuzzy x1 renamed {'Wt': '$t', '$t': 'Yt', 'qt': 'Xt'} |
| 07__032-engine-mixin-field-inits.json | `E-engine-view-mixin-field-inits-version` | still needed | applies on beta.90: exact x1 renamed {} |
| 08__040-A2-queue-iterator-remove.json | `A2-queue-iterator-remove` | still needed | applies on beta.90: fuzzy x1 renamed {'g': 'f', 'sc': 'Ic', 'Ic': 'Vc'} |
| 09__050-A2-narrator-speech.json | `A2-narrator-speech-synthesis` | still needed | applies on beta.90: fuzzy x1 renamed {'$u': 'uc', 'Gu': 'oc', 'lc': 'Sc', 'yc': 'Bc', 't': 'C', '_c': 'xc'} |
| 10__060-A2-native-nbt-alloc-mixins.json | `A2-native-nbt-alloc-mixins` | still needed | applies on beta.90: exact x1 renamed {} |
| 11__070-E-plugin-mixins-config.json | `E-plugin-mixins-config` | still needed | applies on beta.90: fuzzy x1 renamed {'Q': 'Se', 'Vo': 'Jo', 'Hc': 'rh'} |
| 12__b3-zip-only.json | `b3-zip-tag-engine-alloc` | still needed | applies on beta.90: fuzzy x1 renamed {'z': 'K'} |
| 12__b3-zip-only.json | `b3-zip-instanceof` | still needed | applies on beta.90: fuzzy x1 renamed {'ac': '_c'} |
| 12__b3-zip-only.json | `b3-zip-init-arg` | still needed | applies on beta.90: fuzzy x1 renamed {'nc': 'jc'} |
| 12__b3-zip-only.json | `b3-zip-view-methods` | still needed | applies on beta.90: exact x1 renamed {} |
| 13__047-c3-zip-engine.json | `c3-zip-engine-receiver` | still needed | applies on beta.90: exact x1 renamed {} |
| 13__047-c3-zip-engine.json | `c3-zip-engine-path` | still needed | applies on beta.90: fuzzy x1 renamed {'an': '_n'} |
| 13__047-c3-zip-engine.json | `c3-zip-engine-path-js` | still needed | applies on beta.90: exact x1 renamed {} |
| 13__047-c3-zip-engine.json | `c3-zip-engine-entry` | still needed | applies on beta.90: exact x1 renamed {} |
| 14__080-A2-collections-sequenced.json | `A2-collections-unmodifiable-sequenced` | still needed | applies on beta.90: exact x1 renamed {} |
| 15__033-bg-threads-progress.json | `E-bg-threads-progress` | still needed | applies on beta.90: fuzzy x1 renamed {'V': 'B', 'Nl': 'Vl', 'B': 'R'} |
| 16__130-S3-bg-fair-least-used-first.json | `S3-bg-fair-least-used-first` | still needed | applies on beta.90: fuzzy x1 renamed {'fn': 'bn', 'Pu': 'tc'} |
| 17__131-S3-bg-idle-time-steps.json | `S3-bg-idle-time-steps` | still needed | applies on beta.90: fuzzy x1 renamed {'V': 'B'} |
| 18__092-A3-connectscreen-native-hooks.json | `A3-connectscreen-native-hooks` | still needed | applies on beta.90: exact x1 renamed {} |
| 19__094-A6-renderiteminhand-native-hooks.json | `A6-renderiteminhand-native-hooks` | re-bound | beta.90 renamed ACC_ABSTRACT `Jo` -> `Yo` (bind added) |
| 20__093-A4-early-class-mixin-field-inits.json | `A4-early-class-mixin-field-inits` | still needed | applies on beta.90: exact x1 renamed {'Qa': 'un', 'V': 'B'} |
| 21__010-S1-mixin-config-lenient.json | `S1-010-mixin-config-lenient` | still needed | applies on beta.90: fuzzy x1 renamed {'Hc': 'rh'} |
| 22__020-S1-interp-field-ic.json | `S1-020-interp-field-ic-method` | still needed | applies on beta.90: fuzzy x1 renamed {'nc': 'jc', 'Ro': 'Wo', 'mc': 'Mc', 'en': 'gn'} |
| 22__020-S1-interp-field-ic.json | `S1-020-interp-field-ic-use` | still needed | applies on beta.90: exact x1 renamed {} |
| 23__021-S1-interp-virtual-ic.json | `S1-021-interp-virtual-ic` | still needed | applies on beta.90: fuzzy x1 renamed {'ln': 'sn', 'Ln': 'Mn'} |
| 23__021-S1-interp-virtual-ic.json | `S1-021-interp-desc-cache` | still needed | applies on beta.90: fuzzy x1 renamed {'Jc': 'ih'} |
| 24__022-S1-interp-clock-check.json | `S1-022-interp-clock-check` | still needed | applies on beta.90: fuzzy x1 renamed {'fn': 'bn'} |
| 25__023-S1-remap-scan-indexof.json | `S1-023-remap-scan-indexof` | still needed | applies on beta.90: fuzzy x1 renamed {'Ie': 'Xe', 'cr': 'hr'} |
| 26__024-S1-loop-budget-working-loops.json | `S1-024-loop-budget-working-loops` | still needed | applies on beta.90: fuzzy x1 renamed {'l': 't', 'e': 'n', 'a': 's', 't': 'e'} |
| 27__030-S1-file-creation-time.json | `S1-030-file-creation-time` | still needed | applies on beta.90: exact x1 renamed {} |
| 28__031-S1-filechannel-open-dir.json | `S1-031-filechannel-open-dir` | still needed | applies on beta.90: exact x1 renamed {} |
| 29__040-S1-first-menu-is-title.json | `S1-040-first-menu-is-title` | still needed | applies on beta.90: fuzzy x1 renamed {'E': 'C', 'P': 'z', 'z': 'P'} |
| 30__050-S2-moddata-persist.json | `S2-050-moddata-persist-init` | still needed | applies on beta.90: exact x1 renamed {} |
| 30__050-S2-moddata-persist.json | `S2-050-moddata-persist-attach` | still needed | applies on beta.90: exact x1 renamed {} |
| 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-def` | still needed | applies on beta.90: exact x1 renamed {} |
| 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-use` | still needed | applies on beta.90: exact x1 renamed {} |
| 31__060-S2-interp-compiled-leaves.json | `S2-060-interp-leaf-native-depth` | still needed | applies on beta.90: exact x1 renamed {} |
| 32__070-S2-lazy-stack-trace.json | `S2-070-lazy-stack-trace` | still needed | applies on beta.90: exact x1 renamed {} |
| 33__080-S2-semaphore-blocks.json | `S2-080-semaphore-blocks-acquire` | still needed | applies on beta.90: exact x1 renamed {} |
| 33__080-S2-semaphore-blocks.json | `S2-080-semaphore-blocks-release` | still needed | applies on beta.90: exact x1 renamed {} |
| 34__081-S2-onspinwait-yields.json | `S2-081-onspinwait-yields` | still needed | applies on beta.90: fuzzy x1 renamed {'de': 'me', 'dc': 'Tc'} |
| 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-def` | still needed | applies on beta.90: exact x1 renamed {'Gc': 'oh', 'Jc': 'ih'} |
| 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-use` | still needed | applies on beta.90: exact x1 renamed {} |
| 35__100-S3-compiled-calls-by-receiver.json | `S3-100-cha-safe-run` | still needed | applies on beta.90: exact x1 renamed {} |
| 36__110-S3-mixin-reuse-parent-configs.json | `S3-110-mixin-reuse-parent-configs` | still needed | applies on beta.90: exact x1 renamed {'Q': 'Se'} |
| 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-getentry-sig` | still needed | applies on beta.90: exact x1 renamed {} |
| 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-keep-bytes` | still needed | applies on beta.90: exact x1 renamed {} |
| 37__140-S4-engine-zipfile-entry-stream.json | `S4-zip-getentry-stream` | still needed | applies on beta.90: exact x1 renamed {} |
| 38__160-S5-held-field-readers.json | `S5-160-hold-finds-nest-readers` | still needed | applies on beta.90: fuzzy x1 renamed {'Bt': 'Pt', 'kt': 'Dt', 'Ft': 'Bt'} |
| 38__160-S5-held-field-readers.json | `S5-160-no-setter-keeps-value` | still needed | applies on beta.90: exact x1 renamed {} |
| 38__160-S5-held-field-readers.json | `S5-160-no-setter-holds` | still needed | applies on beta.90: fuzzy x1 renamed {'Rt': 'Zt', 'Bt': 'Pt'} |
| 39__161-B88-139-keep-pack-mods.json | `B88-139-native-safe-pack-mods` | still needed, one id dropped | #154 treats `libjcocoa` as optional (`ENGINE_NATIVE_OPTIONAL_BASE_RE` +jcocoa), so `ca-weblite-java-objc-bridge` (OneConfig) is dropped; the other 12 ids are still flagged on stock beta.90 |
| 39__161-B88-139-keep-pack-mods.json | `B88-139-voicechat-allowed` | still needed | applies on beta.90: exact x1 renamed {} |
| 39__161-B88-139-keep-pack-mods.json | `B88-139-modrinth-native-safe-pack-mods` | still needed, one id dropped | same as above, Modrinth twin (`NATIVE_OPTIONAL_BASE_RE` +jcocoa) |
| 39__161-B88-139-keep-pack-mods.json | `B88-139-modrinth-voicechat-allowed` | still needed | applies on beta.90: exact x1 renamed {} |
| 39__161-B88-139-keep-pack-mods.json | `B88-139-modrinth-voicechat-project-allowed` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-030-B3-hooks.json | `b3-asynclogger-queue` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-030-B3-hooks.json | `b3-polytone-shims` | still needed | applies on beta.90: exact x1 renamed {'Ka': 'rn'} |
| 40__U1-030-B3-hooks.json | `b3-cwb-sdl-fullscreen` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-032-E-jso-null-functor.json | `E-jso-null-functor` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-045-B4-asynclogger.json | `b4-asynclogger-props-bridge` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-046-B4-cwb-query.json | `b4-cwb-launch-query` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-048-B5-cwb-screens.json | `b5-cwb-screens-props` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-048-B5-cwb-screens.json | `b5-cwb-sdl-window` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-048-B5-cwb-screens.json | `b5-cwb-fullscreen-screen` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-048-B5-cwb-screens.json | `b5-cwb-f11-screen` | still needed | applies on beta.90: fuzzy x1 renamed {'t': 'n'} |
| 40__U1-051-X2-members.json | `x2-member-ports` | still needed | applies on beta.90: exact x2 renamed {'Ka': 'rn', 'yo': 'Eo'} |
| 40__U1-051-X2-members.json | `x2-static-field-ports` | still needed | applies on beta.90: exact x1 renamed {'mc': 'Mc'} |
| 40__U1-051-X2-members.json | `x2-narrator-speech-synthesis` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-061-X3-members.json | `x3-member-ports` | still needed | applies on beta.90: exact x2 renamed {'Ka': 'rn', 'yo': 'Eo'} |
| 40__U1-061-X3-members.json | `x3-static-field-ports` | still needed | applies on beta.90: exact x1 renamed {'mc': 'Mc'} |
| 40__U1-071-X4-text2speech.json | `x4-text2speech-mixin-bytes` | re-anchored | #151 c76008b added `madeClassBytes` after `classBytes`; the X4 Narrator bytes go after both |
| 40__U1-071-X4-text2speech.json | `x4-plugin-mixins-polynametag` | still needed | applies on beta.90: exact x1 renamed {'Qa': 'un', 'Ie': 'Xe', 'Pu': 'tc', 'Vo': 'Jo'} |
| 40__U1-071-X4-text2speech.json | `x4-text2speech-classes` | still needed | applies on beta.90: exact x1 renamed {'Qa': 'un'} |
| 40__U1-071-X4-text2speech.json | `x4-browser-speech-native` | still needed | applies on beta.90: fuzzy x1 renamed {'$u': 'uc', 'Gu': 'oc', 'lc': 'Sc', 'yc': 'Bc', 't': 'C'} |
| 40__U1-090-W3-java-lang-foreign.json | `W3-java-lang-foreign` | still needed | applies on beta.90: fuzzy x1 renamed {'jc': 'Nc'} |
| 40__U1-090-W3-java-lang-foreign.json | `W3-java-lang-foreign-varhandle-get` | still needed | applies on beta.90: exact x1 renamed {} |
| 40__U1-090-W3-java-lang-foreign.json | `W3-java-lang-foreign-varhandle-set` | still needed | applies on beta.90: exact x1 renamed {} |
| 41__120-M1-engine-immutable-args.json | `M1-engine-immutable-args` | still needed | applies on beta.90: fuzzy x1 renamed {'f': 'g', 'Jc': 'ih', 'g': 'm'} |
| 42__170-A8-realms-not-shipped.json | `A8-realms-not-shipped` | still needed | applies on beta.90: exact x1 renamed {} |
| 43__095-E-split-callers-of-changed.json | `E-split-callers-of-changed` | still needed | applies on beta.90: exact x1 renamed {'Sl': 'Il', 'jl': 'Ll'} |
| 44__096-E-guirenderer-port-range-through-mixins.json | `E-guirenderer-port-range-through-mixins` | still needed | applies on beta.90: fuzzy x1 renamed {'V': 'B', 'Nl': 'Vl', 'B': 'R'} |
| 45__180-S6-one-stack-capture-per-exception.json | `S6-180-stack-once-take` | still needed | applies on beta.90: exact x1 renamed {} |
| 45__180-S6-one-stack-capture-per-exception.json | `S6-180-stack-once-decorate` | still needed | applies on beta.90: exact x1 renamed {} |
| 45__180-S6-one-stack-capture-per-exception.json | `S6-180-stack-once-javaerror` | still needed | applies on beta.90: exact x1 renamed {} |
| 46__181-S6-b88-semaphore-timed-tryacquire.json | `S4-semaphore-timed-tryacquire-waits` | still needed | applies on beta.90: exact x1 renamed {} |
| 47__182-S6-interp-getfield-coerce-once.json | `S6-182-interp-getfield-coerce-once` | still needed | applies on beta.90: fuzzy x1 renamed {'Ro': 'Wo'} |
| 49__191-A12-zip-entries-enum.beta88.json | `A12-191-zip-entries-js-enum-list` | still needed | applies on beta.90: exact x1 renamed {} |
| 49__191-A12-zip-entries-enum.beta88.json | `A12-191-zip-entries-js-enum` | still needed | applies on beta.90: exact x1 renamed {} |
| 49__191-A12-zip-entries-enum.beta88.json | `A12-191-npe-names-owner` | still needed | applies on beta.90: exact x1 renamed {} |
| 50__192-A13-engine-tries-per-page.beta90.json | `A13-192-engine-tries-per-page-b90` | new in b90-1 | exact x1 renamed {} |
| 51__195-B90-154-merges.json | `B90-154-keptmeshes-capture-runs` | new in b90-1 | exact x1 renamed {} |
| 51__195-B90-154-merges.json | `B90-154-standin-classes-yield` | new in b90-1 | exact x1 renamed {} |
| 52__193-A14-accessor-readd-fast.beta88.json | `A14-193-accessor-readd-fast` | new in b90-1 | exact x1 renamed {} |
| 53__194-A14-e095-keep-constructors.beta88.json | `A14-194-e095-keep-constructors` | new in b90-1 | exact x1 renamed {} |
