| file | recipe id | target | beta.84 (reapply) | U1 change | source patch |
|---|---|---|---|---|---|
| 010-D-v29-hooks.json | tr-blaze3d-device-classes | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-legacy-input-and-renames | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-guigraphics-guard | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-gpu-ports-classload | jvm:js_translator.js | ok fuzzy x1 renamed {'Ie': 'Qe', 'cr': 'hr'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-remap-trigger-1 | jvm:js_translator.js | ok fuzzy x1 renamed {'cr': 'hr'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-remap-trigger-2 | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-sourceport-jar-entry | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-arraylength-message | jvm:js_translator.js | ok exact x2 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-rsls-sources-property | jvm:js_translator.js | ok fuzzy x1 renamed {'mc': 'Mc'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-peer-not-interface-1 | jvm:js_translator.js | ok fuzzy x1 renamed {'na': 'ra'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-peer-not-interface-2 | jvm:js_translator.js | ok fuzzy x1 renamed {'Qt': 'Xt'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-bootstrap-redirect-log | jvm:js_translator.js | ok fuzzy x1 renamed {'Za': 'za'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-bindgroup-window-shims | jvm:js_translator.js | ok exact x2 renamed {'Ka': 'en'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-legacy-getkey | jvm:js_translator.js | ok exact x2 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-legacy-iskeydown | jvm:js_translator.js | ok exact x2 renamed {'Ka': 'en'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-legacy-keyevent-ctor | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-mixin-config-filter | jvm:js_translator.js | ok fuzzy x1 renamed {'Hc': 'rh', 'Pu': 'tc'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-aw-rename-1 | jvm:js_translator.js | ok fuzzy x1 renamed {'Hc': 'rh'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-aw-rename-2 | jvm:js_translator.js | ok fuzzy x1 renamed {'Hc': 'rh'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-ixeris-allowed | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-server-roots-def | jvm:js_translator.js | ok fuzzy x1 renamed {'zl': '$l', 'Gl': 'ql', 'Xl': 'as'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-server-roots-remember | jvm:js_translator.js | ok fuzzy x1 renamed {'Xl': 'as'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-server-jars | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-kotlin-static-entry | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | tr-mixin-cache-keys | jvm:js_translator.js | ok regex x1 | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 010-D-v29-hooks.json | boot-stage-server-and-repair | js_all:js_boot_main.js | ok exact x1 renamed {} | applies as is | source-patch (make_offline.py) |
| 010-D-v29-hooks.json | boot-defer-teavm-load | js_all:js_boot_main.js | not in build | dropped: fixed upstream by 6e790a5 (#104, beta.71): TeaVM.wasmGC.load now runs after the asset globals are published | - |
| 010-D-v29-hooks.json | boot-asset-snapshot | js_all:js_boot_main.js | ok fuzzy x1 renamed {'R': 'B', 'L': 'T'} | re-anchored: only the snapshot part is kept (the deferred load is upstream); anchor ends before the main() check, which beta.84 moved | source-patch (make_offline.py) |
| 010-D-v29-hooks.json | runtime-asset-body-repair-fn | js_all:runtime.js | ok exact x1 renamed {} | applies as is | source-patch (wasm-runtime-patch.gradle.kts) |
| 010-D-v29-hooks.json | runtime-asset-body-repair-call | js_all:runtime.js | ok exact x1 renamed {} | applies as is | source-patch (wasm-runtime-patch.gradle.kts) |
| 010-D-v29-hooks.json | modrinth-size-limits | js_all:js_modrinth.js | ok regex x1 | applies as is | source-patch (minecraft-web-modrinth.js) |
| 010-D-v29-hooks.json | modrinth-ixeris-allowed | js_all:js_modrinth.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-modrinth.js) |
| 010-D-v29-hooks.json | openal-mono-sources-attr | boot:5 | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-openal.js) |
| 010-D-v29-hooks.json | openal-mono-sources-query | boot:5 | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-openal.js) |
| 010-D-v29-hooks.json | openal-source-cap | boot:5 | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-openal.js) |
| 010-D-v29-hooks.json | openal-configure-sources | boot:5 | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-openal.js) |
| 020-D-updater-off.json | ota-boot-override-off | inline:webcraft.ota.pendingBoot | ok exact x1 renamed {} | applies as is | source-patch (make_offline.py) |
| 020-D-updater-off.json | updater-no-inplace | js_all:js_updater.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-updater.js) |
| 020-D-updater-off.json | updater-no-check | js_all:js_updater.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-updater.js) |
| 030-B3-hooks.json | b3-asynclogger-props | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-asynclogger-queue | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-polytone-shims | jvm:js_translator.js | ok exact x1 renamed {'Ka': 'en'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-cwb-sdl-fullscreen | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 030-B3-hooks.json | b3-zip-tag-engine-alloc | jvm:js_translator.js | ok fuzzy x1 renamed {'z': '$'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-zip-instanceof | jvm:js_translator.js | ok fuzzy x1 renamed {'ac': '_c'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-zip-init-arg | jvm:js_translator.js | ok fuzzy x1 renamed {'nc': 'jc'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 030-B3-hooks.json | b3-zip-view-methods | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 031-E-accessor-ifaces.json | E-accessor-ifaces-early-classes | jvm:js_translator.js | ok fuzzy x1 renamed {'Nl': 'Vl', 'Qa': 'nn'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 032-E-jso-null-functor.json | E-jso-null-functor | js_all:runtime.js | ok exact x1 renamed {} | applies as is | source-patch (wasm-runtime-patch.gradle.kts) |
| 033-E-engine-mixin-field-inits.json | E-engine-view-mixin-field-inits | jvm:js_translator.js | ok fuzzy x1 renamed {'Wt': 'Gt', '$t': 'Kt', 'qt': 'Yt'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 033-E-engine-mixin-field-inits.json | E-engine-view-mixin-field-inits-version | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 034-E-bg-threads-progress.json | E-bg-threads-progress | jvm:js_translator.js | ok fuzzy x1 renamed {'Nl': 'Vl'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 040-A2-queue-iterator-remove.json | A2-queue-iterator-remove | jvm:js_translator.js | ok exact x1 renamed {'sc': 'Ic', 'Ic': 'Vc'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 041-C2-ctor-wrapop.json | c2-ctor-wrapop-1 | jvm:js_translator.js | ok fuzzy x1 renamed {'_': 'd', 'v': 'm', 'm': 'f', 'd': 'g', 'b | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 041-C2-ctor-wrapop.json | c2-ctor-wrapop-2 | jvm:js_translator.js | ok fuzzy x1 renamed {'ue': 'ce', 'he': 'fe', 'fe': 'ge', 'ge':  | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 041-C2-ctor-wrapop.json | c2-ctor-wrapop-3 | jvm:js_translator.js | ok fuzzy x1 renamed {'Ml': 'El'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 041-C2-ctor-wrapop.json | c2-ctor-wrapop-4 | jvm:js_translator.js | ok exact x1 renamed {} | re-anchored: the beta.84 translator emits "return Tl(...),c.push(u?176:177)", so the anchor starts at c.push | source-patch (minecraft-web-jvm-translator.js) |
| 041-C2-ctor-wrapop.json | c2-ctor-wrapop-5 | jvm:js_translator.js | ok fuzzy x1 renamed {'Ma': 'Ta'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 042-C2-gameconfig-gamedata.json | c2-gameconfig-gamedata | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 043-C2-gameconfig-game-field.json | c2-gameconfig-game-field | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 045-B4-asynclogger.json | b4-asynclogger-props-bridge | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 046-B4-cwb-query.json | b4-cwb-launch-query | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 047-B4-zip-engine.json | b4-zip-engine-receiver | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 047-B4-zip-engine.json | b4-zip-engine-path | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 047-B4-zip-engine.json | b4-zip-engine-entry | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 047c-C3-zip-engine.json | c3-zip-engine-receiver | jvm:js_translator.js | not in build | not in the build: C3 hand-over is work in progress; B4 047 is used | - |
| 047c-C3-zip-engine.json | c3-zip-engine-path | jvm:js_translator.js | not in build | not in the build: C3 hand-over is work in progress; B4 047 is used | - |
| 047c-C3-zip-engine.json | c3-zip-engine-path-js | jvm:js_translator.js | not in build | not in the build: C3 hand-over is work in progress; B4 047 is used | - |
| 047c-C3-zip-engine.json | c3-zip-engine-entry | jvm:js_translator.js | not in build | not in the build: C3 hand-over is work in progress; B4 047 is used | - |
| 048-B5-cwb-screens.json | b5-cwb-screens-props | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 048-B5-cwb-screens.json | b5-cwb-sdl-window | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 048-B5-cwb-screens.json | b5-cwb-fullscreen-screen | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 048-B5-cwb-screens.json | b5-cwb-f11-screen | boot:4 | ok fuzzy x1 renamed {'t': 'n'} | applies as is | source-patch (minecraft-web-shell.js) |
| 050-A2-narrator-speech.json | A2-narrator-speech-synthesis | jvm:js_translator.js | ok fuzzy x1 renamed {'$u': 'uc', 'Gu': 'oc', 'lc': 'Sc', 'yc':  | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 051-X2-members.json | x2-member-ports | jvm:js_translator.js | ok exact x2 renamed {'Ka': 'en'} | binds added: the replacement used Ka (ACC_PUBLIC=1 in beta.70); beta.84 renamed it to en and reuses Ka for an Object.freeze([...]) array, so accessFlags would be an array | source-patch (minecraft-web-jvm-translator.js) |
| 051-X2-members.json | x2-static-field-ports | jvm:js_translator.js | ok exact x1 renamed {'mc': 'Mc'} | binds added: the replacement used mc (Object.prototype.hasOwnProperty in beta.70); beta.84 renamed it to Mc and mc is now the string "java/time/", which caused "mc.call is not a function" in run U1-all-a1 | source-patch (minecraft-web-jvm-translator.js) |
| 051-X2-members.json | x2-narrator-speech-synthesis | jvm:js_bridge.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-bridge.js) |
| 060-A2-native-nbt-alloc-mixins.json | A2-native-nbt-alloc-mixins | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 061-X3-members.json | x3-member-ports | jvm:js_translator.js | ok exact x2 renamed {'Ka': 'en'} | binds added: the replacement used Ka (ACC_PUBLIC=1 in beta.70); beta.84 renamed it to en and reuses Ka for an Object.freeze([...]) array, so accessFlags would be an array | source-patch (minecraft-web-jvm-translator.js) |
| 061-X3-members.json | x3-static-field-ports | jvm:js_translator.js | ok exact x1 renamed {'mc': 'Mc'} | binds added: the replacement used mc (Object.prototype.hasOwnProperty in beta.70); beta.84 renamed it to Mc and mc is now the string "java/time/", which caused "mc.call is not a function" in run U1-all-a1 | source-patch (minecraft-web-jvm-translator.js) |
| 070-A2-plugin-mixins-targeting.json | A2-plugin-mixins-targeting | jvm:js_translator.js | ok fuzzy x1 renamed {'Q': 'Se', 'Pu': 'tc', 'Qa': 'nn', 'Ie': ' | re-anchored + binds: beta.84 (dccf8bb/#128) adds a 4th mixin-config loop, so the anchor now includes the loop head and body start; binds for Qa/Ie/Pu/Vo/Mt/Tt/q (beta.84 names nn/Qe/tc/Vo/Mt/Tt/q) | source-patch (minecraft-web-jvm-translator.js) |
| 071-X4-text2speech.json | x4-text2speech-mixin-bytes | jvm:js_translator.js | ok fuzzy x1 renamed {'ee': 'ye', 'B': 'Ee', 'C': '$'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 071-X4-text2speech.json | x4-plugin-mixins-polynametag | jvm:js_translator.js | ok exact x1 renamed {'Qa': 'nn', 'Ie': 'Qe', 'Pu': 'tc'} | binds added: anchor still matches, but the replacement called Qa/Ie/Pu, which beta.84 renamed to nn/Qe/tc (stale names would call other functions) | source-patch (minecraft-web-jvm-translator.js) |
| 071-X4-text2speech.json | x4-text2speech-classes | jvm:js_translator.js | ok exact x1 renamed {'Qa': 'nn'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 071-X4-text2speech.json | x4-browser-speech-native | jvm:js_translator.js | ok fuzzy x1 renamed {'$u': 'uc', 'Gu': 'oc', 'lc': 'Sc', 'yc':  | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 080-A2-collections-sequenced.json | A2-collections-unmodifiable-sequenced | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 090-W3-java-lang-foreign.json | W3-java-lang-foreign | jvm:js_translator.js | ok fuzzy x1 renamed {'jc': 'Nc'} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 090-W3-java-lang-foreign.json | W3-java-lang-foreign-varhandle-get | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
| 090-W3-java-lang-foreign.json | W3-java-lang-foreign-varhandle-set | jvm:js_translator.js | ok exact x1 renamed {} | applies as is | source-patch (minecraft-web-jvm-translator.js) |
