# ALL.patch merge notes

ALL.patch = A + B + C + D applied in that order on b6238a8 (beta.84) with `git apply --3way`, then `git diff b6238a8`.
Every conflict keeps both sides. Order inside each resolved block follows the final patched script dump-all/jvm_js_translator.js.js. All conflicts are in target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js; every other file merged cleanly.

- B over A, `System.setProperty` (java/lang/System natives): kept B's b3-asynclogger-props block (asynclogger.webcraft.* / log4j2 keys) first, then A's tr-rsls-sources-property line (`webcraft.rsls.sources` -> WebcraftOpenAL.configureSources). This matches the dump. Neither part returns early.
- C over A+B, `filterMixinConfigJson` / `filterArr` loop: kept A's ixeris + both polydium skips, then C's 060 lithium/c2me NBT-alloc skips, then A's RSLS and ImmediatelyFast skips. This matches the dump.
- D over A+B+C, concurrent queue natives (after ConcurrentLinkedQueue): kept D's `webcraft/x4/BrowserSpeech` first, then C's A2-narrator `webcraft/text2speech/WebSpeechNarrator`. This matches the dump.
- D over A+B+C, member ports after ItemTransform `apply` (first copy): kept D's X2 and X3 26.2 member-port blocks first, then A's tr-bindgroup-window-shims (BindGroupLayout$Builder.withSampler, Window.isFullscreen). This matches the dump.
- D over A+B+C, member ports after ItemTransform `apply` (second copy): same resolution as the first copy (D X2/X3 first, then A BindGroupLayout/Window). This matches the dump.
- D over A+B+C, `mixinsTargeting` config-plugin scan: kept C's 070 A2-plugin-mixins-targeting (generic plugin scan, interface classes only) first, then D's x4-plugin-mixins-polynametag block. The D block skips names C already added (`mixList.indexOf`). This matches the dump.

Checks: no added or removed line from A-D is lost. `node --check` passes on all 6 changed .js files, and `py_compile` passes on scripts/make_offline.py. No added line contains `</script`, `<!--`, `]]>` or `.innerHTML`. `git apply --check` of ALL.patch on a clean b6238a8 passes. Not built or run (no gradle/java/browser).
