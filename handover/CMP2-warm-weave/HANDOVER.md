# CMP2: warm-start Mixin weave, plugin-forced re-weaves; recipe 650 (item it_8a554d67)

Worker: kirocrew-worker, 2026-12-28, 12:07 to about 12:30 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave`, `H` = `...\webcraft-goal\handover`.
Offline only (JJ is online): no browser, no CDP, no InitTest. Everything was written in `D`. S35's cache-key code (`reapply.py` tag) and every other task's file were left untouched. No mod, mixin, plugin callback or feature is skipped, switched off or stubbed.

## 1. Short answer

- **Why 326 targets are re-woven on every warm start.** The translator's cache check (`ts`, the `S=...` test before `getTargets`) works per config. If a config's plugin has a `preApply`/`postApply` that is anything other than a bare `RETURN`, checked through the superclasses and interfaces, **every target of every mixin in that config** is woven live on every start. The check also counts a plugin as active when an interface's bytes cannot be read. This is why spark, whose callbacks are all bare `RETURN`, is forced: its plugin implements `IExtension`.
- **What the plugins actually do.** I walked their bytecode (section 3). Most callbacks act for only a few named mixins:
  - **Polydium** (`mixins.polydium.json`: 616 mixins, 310 targets, the bulk of the 326). `postApply` is a chain of `mixinClassName.endsWith("...")` tests: 34 constant tests and 7 more through `FAR_SKY_MIXINS`. There is also one `startsWith` gated by the static flag `SODIUM_PREFIXED_WRITER`. Only a matching mixin changes the node or any state. `preApply` is a bare `RETURN`. **576 of 616 mixins do nothing** when the flag is false (496 when it is true).
  - **ModernFix** (both configs, 123 mixins). `postApply` acts only for mixin `...reduce_blockstate_cache_rebuilds.BlockStateBaseMixin`, which this ModernFix version does not have. The other call, `ModernFixPlatformHooks.INSTANCE.applyASMTransformers`, is a bare `RETURN` in the fabric implementation, and there is no neoforge implementation. **All 123 do nothing.**
  - **spark** (bare `RETURN`s), **CrashPatch** (only Kotlin non-null checks of the four arguments, which Mixin never passes as null), and **c2me opts-allocs** (`super.preApply`, a bare `RETURN`). **All of their mixins do nothing.**
  - **Still live, because they change state or the node:**
    - PolyCompose: `APPLIED.add(mixinName)` and its missed-injection reports.
    - Particle Core: `AnnotationCleaner`.
    - PolyCrosshair: rewrites `$entitycrosshair$` methods.
    - c2me fixes-worldgen: `ASMTransformerMakeVolatile`.
    - Polydium's 40 matching mixins.
- **Recipe 650** turns that config-level decision into a per-mixin one, but only for these 5 analyzed plugins, and only when the plugin's class bytes as Webcraft serves them (after the source port and remap) are byte-identical (sha256) to the versions I analyzed. A target is still woven live if any of its mixins has a callback that can act, or if anything else forces it (no config, parent, dropped, multi-target interface, missing bytes, not cacheable). Any mismatch or error keeps today's behaviour.
- **Effect (static, client side):** of the 443 targets these 11 configs name, **368 can use the weave cache and 75 stay live** (118 if Polydium's flag is true). Scaled to the 326 seen in t29L, that is about **270 fewer live re-weaves per warm start**.
- **Estimated saving: about 2.0-2.7 s per warm start on our PC (about 8-11 s at the Chromebook 4x throttle), plus about 0.4 s in the server worker** (section 5). The first start of each build is unchanged: it weaves everything live and saves the result.
- **Mixin setup (about 5 s):** I found no exact cut. It is live Mixin state (configs, plugin `onLoad`/`getMixins`/`shouldApplyMixin`, and MixinInfo built from 3,667 mixin classes); see section 6.

## 2. Recipe

`D\recipes\650-CMP2-inert-plugin-callbacks.json`, **sha256 `8B08E7F34217777D70E7AC48938703D0687B651131CF10B2C57321078B02697D`**, 7,159 bytes, generator `D\tools\mk650.py`. The rule's source is `D\tools\cmp2rule.src.js`, and the data comes from `D\logs\rules.json`.

| entry | anchor (x1 in both b93-32 translators) | change |
|---|---|---|
| `CMP2-650a-inert-plugin-rule` | end of the plugin check `...}(L,new Set);for(v of e(q.invokeInterface(a,s+"IMixinConfig","getTargets"...` | adds `CMP2r = S && j && !b && !d.has(_) && L ? rule(q,L) : null` to the same `var` list. So it applies only when the config is forced because of its plugin. |
| `CMP2-650b-inert-plugin-use` | `var O=...getClassName....replace(/\./g,"/");S&&(c.add(y),` | `S&&!(CMP2r&&CMP2r(<dotted mixin name>))&&(c.add(y),` |

What `rule(q, plugin)` does (memoised per plugin, once per realm):
1. It returns `null` unless the plugin is one of the 5 analyzed.
2. Every listed class's `q.getResourceBytes()` (the same bytes Mixin loads: jar entry -> `webcraftSourcePort` -> remap) must match one of the analyzed sha256 values. A small sync SHA-256 is included.
   - Polydium accepts its ported+remapped bytes `f535ef98...` or its ported-only bytes `f31140e0...`.
   - ModernFix also checks `ModernFixPlatformHooks`, `PlatformHookLoader` and `fabric/ModernFixPlatformHooksImpl`, and requires that `neoforge/ModernFixPlatformHooksImpl` does not exist.
   - c2me also checks `ModuleMixinPlugin`.
3. Polydium's `SODIUM_PREFIXED_WRITER` is read live with `q.getStatic`. Anything other than `false`/`0`, or an error, counts as `true` (conservative).
4. It returns `inert(M)`:
   - Polydium: false if `M` matches any of the 41 `endsWith` tests, or, while the flag is true, the `startsWith` prefix.
   - ModernFix: false if `M` equals `BlockStateBaseMixin`.
   - spark, CrashPatch, c2me allocs: always true.
5. It prints one Console line per plugin and realm:
   - `[CMP2] <plugin>: analyzed plugin matched (SODIUM_PREFIXED_WRITER=...)`, or
   - `[CMP2] <plugin>: <class> bytes differ from the analyzed version; its targets stay woven live`.

**Why woven bytes and side effects stay exactly as they are today:**
- A freed target is saved and served by the existing per-class weave cache (S14's v16 record, key unchanged), like the roughly 1,000 classes it already serves.
- On a build's first start nothing changes: everything is woven live with all callbacks, and the result is saved. On later starts the cache returns those exact bytes.
- The only thing a freed target skips is calling `preApply`/`postApply` for mixins whose callbacks were proven to do nothing: no node change, no static or object write, no call other than the pure ones listed in section 3.
- Callbacks that act still run live. That includes every producer and consumer of Polydium's held nodes (`skyboxifyRenderer`, `FAR_SKY_TARGETS`), in the same relative order.
- Plugin setup callbacks (`onLoad`, `getMixins`, `shouldApplyMixin`, `acceptTargets`) still run during setup as before.

## 3. Proof (offline)

**Plugin and target inventory.** `D\tools\plugins.py` locates each plugin class and its supers in JJ's 140 jars, including nested jars. `D\tools\targets.py` reads every mixin's `@Mixin` value/targets and writes `D\logs\targets.json`.

**Effective bytes.** `D\tools\effbytes.js` runs the real b93-32 translator's `webcraftSourcePort` and `tt` under KiroCrew's Node, through a test-only export, and writes `D\scratch\eff\*.class` and `D\logs\effbytes.txt`. Polydium's plugin is ported and remapped; the other 14 classes are unchanged from the jar.

**Bytecode walker** (`D\tools\walker.py`, `D\tools\verdicts.py`; outputs `D\logs\verdicts*.json`, `D\logs\prepost.txt`). For each concrete mixin name `M` it follows every reachable instruction of `preApply` and `postApply`, inherited ones included.
- A string test on `M`, against a constant or a `FAR_SKY_MIXINS` element, is evaluated with the real `M`, and only the branch it takes is followed. The flag is fixed to false or true, or both branches are followed.
- Any other branch is followed both ways.
- Any instruction outside a read-only set (loads/stores of locals, constants, `getstatic` of the plugin's own constant fields, array reads, gotos/ifs, pops, returns, `String.endsWith/startsWith/equals/contains`) counts as "acts". So do the per-plugin calls proven to be no-ops: Kotlin `checkNotNullParameter`, `ModuleMixinPlugin.preApply` (bare `RETURN`), and the fabric `applyASMTransformers` (bare `RETURN`).

| config | mixins | inert (flag false) | acts |
|---|---|---|---|
| mixins.polydium.json (effective bytes, both variants; same result on the jar bytes) | 616 | 576 (496 with flag true) | 40 (120) |
| modernfix-common / -fabric | 117 / 6 | 117 / 6 | 0 |
| spark / crashpatch / c2me-opts-allocs | 6 / 6 / 12 | all | 0 |
| c2me-fixes-worldgen, particle_core, polycompose (x2), polycrosshair | 37, 21, 5+3, 4 | 0 (not given a rule) | all |

**Rule check** (`D\tools\h650.js`, output `D\logs\h650.txt`). It takes the rule text out of the recipe JSON, exactly as it ships.
- **SHA-256:** 54 random buffers of 0-100,000 bytes, 0 differ from Node crypto.
- **Identity:** each plugin with matching bytes turns the rule ON, and with Polydium's ported-only bytes too. One flipped byte in any listed class, any missing class, or ModernFix's neoforge implementation being present turns it OFF (28 cases). A plugin that was not analyzed never gets a rule.
- **Agreement with the walker** (763 real mixin names, all in agreement, plus 43-44 synthetic names made of each test string): the rule says "inert" for **exactly the 723 names the walker proves inert** (643 with the flag true or unreadable), and **0 unsafe** names (rule inert where the walker finds an effect).
- **Broken version caught:** a mutant rule with one Polydium test dropped (`.MixinEtfSubmitDataPool`) gives **4 unsafe** names: the real mixin and the synthetic name, under both flag values.

**Builds** (`D\tools\build.ps1 -kind lithium|plain`, B32's line + `D\r650` last):

| page | file | bytes | sha256 | ok/FAIL/skip | syntax |
|---|---|---|---|---|---|
| Lithium | `D\build\webcraft-v31-preview-b93-32-cmp2-lithium.html` | 134,744,043 | `9BFE36DB8773E60B895D2AB063CD34C79D4682FAF758FF20DEA4CEB75B2D573A` | 312/0/1 | ok 11 scripts |
| plain | `D\build\webcraft-v31-preview-b93-32-cmp2.html` | 134,744,043 | `828B4BD3099B7A4C356DFCEA6C893CB95EAC0ED21BBAA20C833D23F25F34E194` | 312/0/1 | ok 11 scripts |

- Both 650 entries are `exact x1`; the only skip is `S1-023`, as in b93-32.
- `D\logs\pagediff-*.txt`: only `p-jvm`/`js_translator` differs from b93-32, and it equals b93-32 + 650 after cache-tag normalisation.
- `node --check` exits 0 on both translators (`D\logs\nodecheck.txt`).
- 650 does not touch the `u()` anchor that CMP1's 645/646 change, so the three recipes combine.

## 4. What still re-weaves live, and why (kept on purpose)

- **Polydium's 40 acting mixins** (plus 80 more if the flag is true). They change the node (pools, prechecks, Vulkan rewrites) or hold nodes in static fields.
- **PolyCompose:** writes its static `APPLIED` set and reports missed injections.
- **Particle Core** (conditional-mixin `AnnotationCleaner`), **PolyCrosshair** (rewrites methods), **c2me fixes** (makes fields volatile). These only change the node, but I did not prove them free of state, so they stay live (conservative).
- In t29L about 408 of the 746 live transforms are not re-woven targets. They are probably classes passing through the transformer during the weave. A browser run with S14's `[S14]` line on this build will show the new count.

## 5. Saving estimate (method)

- t29L warm client numbers: 746 live transforms in 7,893 ms (10.6 ms each), and 1,737 cold transforms in 13,931 ms (8.0 ms each).
- Freed share: 368 of 443 (83%) of plugin-forced targets, so about 270 of the 326.
- 270 x 8.0-10.6 ms = 2.2-2.9 s. Minus serving and defining from the cache (about 0.65 ms per class, from the "defining classes and the rest 642 ms" for 991 classes) = **about 2.0-2.7 s on the main thread per warm start on our PC, about 8-11 s at 4x.**
- Server worker: 76 forced, 237 live transforms in 1,740 ms; 83% freed is about 0.4 s, off the main thread.
- Not measured in a browser. If Polydium's flag reads true, the freed share drops to about 73%: about 1.8-2.4 s.

## 6. Mixin setup (5 s), what repeats

- Setup is `qe`: Mixin start, 329 config registrations, plugin `onLoad`/`getMixins`/`shouldApplyMixin`, and MixinInfo creation, which parses 3,667 mixin classes with ASM.
- S33's profile: 5,031 ms inclusive, of which 2,881 ms is translator runtime, 1,605 ms compiled Mixin code and 313 ms bridge. The top translator items are `jn` (compiling Mixin/ASM methods to JS, 249 ms) and `ae`/`cn` (class-file decode, about 260 ms).
- The repeated parts are compiling the same Mixin/ASM methods to JS on every start, and parsing the same mixin class files. Neither can be kept across page loads exactly with what is provable offline:
  - Generated JS depends on runtime state (S14 F6).
  - Parsed class objects would have to be rebuilt from storage at about the same cost.
  - Mixin's own state (79 plugin configs with live `onLoad`/`shouldApplyMixin`) has to be built live (S14 F4).
- No exact cut over 0.3 s was found; nothing for setup is shipped.

## 7. Needs a browser run

1. On the cmp2 Lithium page: a cold start, then F5. The F5 `[S14]` line should show far fewer `plugin pre/postApply` re-weaves (expected about 50-60 instead of 326), with `reused` up by the same amount.
2. Expect one `[CMP2] ... analyzed plugin matched` line per plugin in each realm, and note the Polydium flag value. Any `bytes differ` line means that plugin's targets stay live, so no gain there.
3. Check that game behaviour is unchanged: lobby, Settings, OneConfig, join and stay. Pair the warm `[mods] client N ms` and `client mixin timing` lines against b93-32 under the same PC load.

Not checked: any browser run, and the server worker realm (same code, same rule). The walker is a static proof over javap output, not a JVM execution of the callbacks. Risk: none for correctness if a plugin changes (identity check), but no gain for a plugin whose served bytes differ from the analyzed ones.
