# S14: the "Compiling mods" step on later starts (item it_958b5bba)

Written 2026-12-27, about 1:58 PM PST. `S14` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S14-compile-cache`.
**Static work only. No browser run** (JJ is online and the only tester). No Desktop file was written. S13's lines (menu-frame freeze, Minecraft constructor) were not touched.

## 1. Short answer

- **The cache the brief asks for already exists in Webcraft's translator, and it already works on F5.** It saves woven class bytes in IndexedDB (`minecraft_web263_mxcache`) under two records:
  - `<tag>-v15`: the whole woven result;
  - `<tag>-v16`: one entry per class.

  The keys cover every input the brief lists (section 3). After F5, 1049-1058 of 1348-1357 client classes come from it in every 140-jar log, and 999 of 1337 in JJ's own b93-7-lithium log.
- **What F5 still redoes has to stay live to give the same result as weaving again:**
  - **Mixin setup (7.5-8.3 s here, 4.3 s on JJ's PC).** Mixin's own Java code reads the 329 client mixin configs and 3667 mixin classes and builds its live state. 97 of the configs have a Mixin plugin (`onLoad`, `shouldApplyMixin`, `getMixins`), so that state cannot be rebuilt from a cache. This is why the translator's existing "whole result" path, which skips setup, is switched off on our pack (it needs `pluginFree`).
  - **About 299 classes are woven again on every start.** 159 targets belong to 10 configs whose plugin has a real `preApply`/`postApply` (ModernFix x2, C2ME x2, Crash Patch, Particle Core, PolyCompose x2, PolyCrosshair, spark), and those callbacks must run. 20 more are targets of interface mixins with more than one target. About 120 hold `$Args$`, synthetic or `$md$` names that differ in each Mixin session.
  - **Defining the 1348 woven classes in the same order (about 8-9 s of the 11.7 s apply).** The cached bytes still have to become classes, and the order is part of the result.
- **Translating to JS is not part of this step.** Methods compile lazily (`compileMethod` -> `new Function`) the first time they are called, spread over the whole start. No cache of the generated JS exists, and one cannot be shown to give the same result without a browser run (section 5, F6).
- **The likely cause of "compiling is still bunz": every new preview starts cold.** The cache key starts with the build's cache tag. That tag is the build name plus a hash of all ports and all recipes (`reapply.py` line 170). Boot slot 6 (with S7-211) also deletes the cache DB when a build is opened for the first time. So the first start of b93-13, b93-14 and so on always pays the full 34 s compile (cold weave 26.5 s), and only F5 or a second visit is warm. JJ gets a new preview about every hour, so he mostly sees cold starts.
- **This round's change:** recipe 300, a read-only Console report (the `[S14] compile cache hit|miss <reason> saved Ns` line plus a split line). It cuts no seconds. With it, JJ's next run shows exactly which part of setup and apply costs what on his PC, and why each re-woven class was not reused. Section 5 lists what would cut seconds, each with its expected size and why it was not shipped.

## 2. Ranking: what the compile step does on a cold start, after F5 and on a second visit (our PC, 140 jars, full CPU)

Sources: `CHK-b90-4\logs\chk1.console.log` (cold, then F5), `CHK-b90-5\logs\chk5.console.log`, `LO1-leftout-mixins\logs\lo5*.console.log` and `lo6`, `R010-v29-switchoffs\logs\r3a..r10.console.log`, and JJ's `C:\Users\JJ\.kiro\crew\uploads\da07fe8c039248a2aad6ed7dac4f7f65_-1798404084279.log` (b93-7-lithium, warm). Times come from the `[mods] client N ms:` and `[mods] client mixin timing:` lines.

| rank (F5) | part | cold | after F5 / 2nd visit | JJ warm (b93-7L) | cached today? | evidence |
|---|---|---|---|---|---|---|
| 1 | **Mixin apply**: define all target classes in order + weave the ones not reused | 17.0-20.9 s (0 reused) | **9.9-12.7 s** (1049-1058/1348-1357 reused) | 7.1 s (999/1337) | woven bytes: yes (v16) | 14 cold/warm pairs, e.g. chk1 19352 -> 11708 ms |
| 1a | of which: weaving ~299 classes again | | ~2.4 s (estimate) | | no, on purpose (section 1) | algebra over cold and warm apply: about 8 ms per weave and 6.4 ms per define |
| 1b | of which: defining 1348 classes (`_resolveClassNoInit` per target) | | ~8-9 s (estimate) | | n/a: has to run, in order | same algebra; recipe 300 measures it |
| 2 | **Mixin setup** (Mixin start, 329 configs, 3667 mixin classes, cache check) | 6.6-7.8 s | **7.4-8.3 s** | 4.3 s | no: live Mixin state, 97 plugin configs | same lines; `S14\scan_plugins.json` |
| 3 | **Parts**: jar list from storage, nested-jar inflate (`jo`), Fabric plan x4, SHA-256 of 247 MB of jars, 1.20/1.21 compat mappings | 3.75 s (`parts are here` at 3754 ms) | **3.7 s** (3699 ms) | 4.6 s (4591 ms) | engine parts: yes (`warm-boot mod engine hit`); jar hashes and plan: no | `[mods] client N ms:` lines |
| 4 | Engine unpack before the mods (`boot: ... engine`) | 6.0 s | 0.5 s (warm-boot hit) | | yes | `boot:` lines |
| 5 | Cache write after the weave (`Ie(!0)` -> `so`) | one structured-clone `put` of the records | same, only the re-woven entries are new | | n/a | code (`a()` in the weave). No gap after the timing line in the logs (S11) |
| - | Server worker weave (not in this step: it runs at about 90 s, during the menu build) | 3.2 + 8.5 s | 3.0 + 2.7 s (506/590 reused) | 4.8 + 4.6 s | yes (v16) | `server mixin timing` lines |

**The compile step in total:** cold 34 s (page open to the timing line, chk1), F5 25.9 s, JJ warm about 16 s. The existing cache already saves about 6.5 s per warm start here (chk1: setup+apply 26.5 -> 20.0 s), plus 5.5 s of engine unpack.

**Static cross-check of the reasons** (`S14\tools\scan_plugins.py` over `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods`, 140 jars and 486 with nested jars, output `S14\scan_plugins.json`). The scan uses the translator's own rules from the incremental check:
- 329 client configs, 97 of them with a plugin;
- 10 plugins with a `preApply`/`postApply` that is more than a bare `RETURN`, forcing 159 targets;
- 20 more targets of multi-target interface mixins;
- 1317 targets named, which the ports bring to 1348 at runtime.

So about 179 of the ~299 re-woven classes are forced by rule. Recipe 300 counts the rest live.

## 3. The existing cache, checked against the brief's requirements (built translator, `S14\scratch\x\jvm\js_translator.js`)

| requirement | how the translator does it | checked by |
|---|---|---|
| keyed on all mod jar hashes | v15 key = SHA-256 of `side`, engine table/classes/mixins digests, `rt=` translator\|bridge\|`__webcraftVersion`, and every jar as `name:size:sha256`, sorted by name. Every per-class signature embeds the v15 key. | t300 B2, B3 |
| Webcraft build id | `__webcraftVersion` in `rt`, plus the build's cache tag on both keys | B5, B6, B1 |
| recipe/port set hash | cache tag = hash of ports + recipes (`reapply.py`) | B1 |
| mixin config set | configs live in the jars (jar hashes); Webcraft's own mixin pack digest is in both keys | B3, B7 |
| stored disabled-mod list | a disabled jar is not in the jar list, so the key changes | B4 |
| same classes, same order | cached bytes are handed back through the same `transform` hook while the same `for(m of $) _resolveClassNoInit(m)` loop runs. The define order does not change. | code read |
| Mixin side effects kept | setup always runs live when any config has a plugin. Targets of plugins with real pre/postApply, dropped configs, multi-target interfaces, `$Args$`/synthetic and session-named `$md$` classes are woven live. MixinExtras-generated classes are saved and served through `generate` with their target. | code read + scan |
| no mod or mixin skipped | the cache serves only the bytes Mixin produced; nothing is filtered | code read |
| invalidate on any change | as above; `?nomixincache=1` turns it off | B3-B9 |
| write only after a start reaches the title | **not met**: it writes right after the weave (`Ie(!0)`) and again 5 s after later transforms | see below |

**Write timing, kept as is (my recommendation).** A start that breaks after the weave cannot poison the cache:
- the bytes depend only on the inputs, and those are all in the key;
- classes whose weave failed (`Ae`) and targets of failed mixins (`Q`) are not saved.

Waiting for the title screen would throw away a warm resume after a reload in the 60-150 s between the weave and the title, which S7 found JJ does. It would also make each retry after a failed start (Webcraft's 3-failures rule) cold. If the conductor wants title-only writes anyway, the change is to call `a()` from the title hook (`engineTitle`) instead of `Ie(!0)`.

## 4. Recipe 300 (`S14\recipes\300-S14-compile-cache-line.json`, `jvm:js_translator.js`, 12 entries)

Source: `S14\tools\s14.js`. Generator: `S14\tools\mk300.py`. sha256 `3EF32613D61B947929F29CA4161FD74F3FFD49F1090BCDAC709E0A1BDE234BB0`. It goes after the whole b93-13 set. Every anchor is `exact x1` on b93-13's translator. It is read-only: it adds calls that count and time. No class, cache entry or order changes, and Part C of the test proves the built translator minus 300 equals b93-13's.

| entry | anchor | adds |
|---|---|---|
| funcs | `let ao="minecraft_web263_mxcache"` | the `globalThis.__S14` helper (page and server worker each get their own) |
| why-config / why-iface / why-nobytes | the three places the incremental check forces a target to be woven again | the reason per target (plugin pre/postApply with config name, dropped, parent, interface, missing bytes) |
| line-partial / line-full15 / line-full16 | the three `mixin ... timing` / `cache hit` lines | the report |
| time-qe | `function qe(){` (Mixin start + config registration) | a timing wrapper; the body moves to `__s14qe` unchanged |
| count-served, time-transform | the cache branch and the live `transform` call in `ye` | the served count and the live weave count and ms |
| time-inspect0/1 | the cache check (`Could not inspect prepared mixins for caching`) | start and end time |

Console, one pair per side (the server's arrives as `[worker]`):
```
[S14] compile cache hit (client) 1049/1348 classes from the cache, 299 re-woven live (plugin pre/postApply 159, multi-target interface mixins 20, mixin bytes missing 0, dropped or unmatched configs 0, not cacheable ($Args$/synthetic/$md$) or changed 120); Mixin setup runs live because 97 config(s) have a Mixin plugin saved 6.6s (vs this build's first start here: 26.5 s)
[S14] client compile split: setup 8257 ms (Mixin start and config registration .. ms, cache check .. ms, config and mixin scan and the rest .. ms), apply 11708 ms (live Mixin transforms N class(es) in .. ms, M served from the cache, defining classes and the rest .. ms); plugin configs with pre/postApply: ...
```
- A miss says why:
  - `first start of this build and mod set here: nothing saved yet`;
  - `saved classes do not match: a mod jar, the mod list, a mod config file or the engine changed since they were saved`;
  - `cache off: ...`.
- On a miss it stores that start's setup+apply time in localStorage (`webcraft.s14.cold.<side>.<hash of the key>`, a few bytes). Later hits report `saved` against it. Where no first-start time is stored (the server worker has no localStorage), it estimates 14.4 ms per reused class (cold apply per class in every log: 19.4 s / 1348 and 8.5 s / 590) and says so.

## 5. Other speed-ups looked at, with expected seconds (not shipped unless stated)

Chromebook column: S6's 4x CPU throttle. S6 measured setup at 53 s cold and 25 s warm at 4x, so 4x is a floor.

| # | idea | cold | F5 | Chromebook 4x (F5) | why not now |
|---|---|---|---|---|---|
| F1 | cache tag from ports + `jvm:*` recipes only (drop the build name and boot/js_all-only recipes), and stop slot 6 / S7-211 deleting the Mixin DB on a new build (the 8-entry prune already bounds it) | **first start of a new preview that changes no translator, bridge or port: cold -> warm, about 6.5 s client + 6 s server here** | 0 | about 25 s + 24 s | It is a build-tool change (`B90-beta90\tools\reapply.py` line 170, not mine) plus S7-211 (S7's). It helps only previews whose recipes touch boot/js_all scripts alone (S11's 290 was one; b93-13 was not). It stays exact because the key keeps every jvm recipe and port. **Recommended for the lobby builder:** `tag = 'wc-' + sha256(block + json.dumps([r for r in recipes if r['target'].startswith('jvm:')], sort_keys=True))[:10]` |
| F2 | let plugin-forced targets (159) reuse the cache | | about 1.3 s | about 5 s | Not exact: their pre/postApply callbacks must run on the live ClassNode (ModernFix, C2ME, ...) |
| F3 | multi-target interface mixins (20 targets) | | about 0.16 s | about 0.6 s | too small for the risk |
| F4 | skip Mixin setup on warm starts | | 4.3-8.3 s | 20-30 s | Not exact: 97 plugin configs need `onLoad`/`shouldApplyMixin` live, and later lazy transforms, `mixinsTargeting`, accessors and MixinExtras read Mixin's live state. It needs Mixin itself to build MixinInfo lazily (a Webcraft engine/source change). |
| F5 | jar hashing / nested inflate in a Web Worker | | under 0.5 s on the main thread | about 2 s | SHA-256 (`crypto.subtle`) and inflate (`DecompressionStream`) already run off the main thread. The part that blocks is zip-directory parsing and the 4 Fabric plans. Recipe 300 does not time those; the `[mods] client N ms` lines bound them at about 2.3 s, mostly the storage read. |
| F6 | cache generated JS of methods (`compileMethod` text) | spread over the whole start, not this step | unknown | unknown | Codegen depends on runtime state (`_cacheEpoch`, plans, loaded classes). Proving it identical needs browser runs. |
| F7 | split the weave into async slices (S7/S11) | 0 | 0 | 0 | No seconds saved: it only makes the page live. It is an engine change. |

## 6. Checks (scratch builds under S14, never the Desktop)

Commands, from `handover`, with `B93_EXTRA_PORTS=P1-pruned-injectors\ports;NET1-polyplus-connection\ports`. These are B93-13's two lines with `S14-compile-cache\recipes` added last:
- plain: `B90_TAG=S14 python B93-11\tools\build93_11.py B93-3\recipes S14-compile-cache\scratch\b93-13-s14.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes P1-pruned-injectors\recipes B93-12-lobby-avatar\recipes NET1-polyplus-connection\recipes B93-13\recipes S14-compile-cache\recipes`
- Lithium: `B90_TAG=S14L`, with `B93-3\recipesL` and `L1-lithium-blockinfo\recipes` in place of `L2-early-ctor-plain\recipes`, output `scratch\b93-13L-s14.html`.

| check | plain | Lithium |
|---|---|---|
| build rc | 0 (`scratch\p\build.log`) | 0 (`scratch\pL\build.log`) |
| recipes ok / FAIL / skip | **193 / 0 / 1** (`S1-023`, as in b93-13; 181 + 300's 12) | **193 / 0 / 1** |
| S14-300 entries | all 12 `exact x1` | all 12 `exact x1` |
| ports | 645 | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| scripts vs b93-13 (all extracted, `scratch\x` vs `scratch\x13`) | only `jvm\js_translator.js` differs | |
| `tools\t300.js` on the built translator | **ALL PASS, 49 checks** (`S14\t300.txt`) | **ALL PASS, 49 checks**, Part C against `B93-13\x13L` (`S14\t300-L.txt`) |
| scratch file | `scratch\b93-13-s14.html`, 135,147,133 bytes, checks only | |

`t300.js` (run with `KiroCrew.exe` as Node):
- **Part A** runs recipe 300's helper, cut from the built file: miss, hit, inputs changed, full hit, the worker estimate, cache off, once per side, and the line format.
- **Part B replays the translator's own cache write and read**, cut from the built file (`ro`/`io`/`lo`/`so` and the engineBegin key builder), on a fake IndexedDB:
  - the first start writes the v15 and v16 records, and the v16 record is stamped;
  - an identical start (jars in another order) reads the same keys, the same woven bytes and the same per-class signature back;
  - one changed jar byte, a disabled mod, a changed translator, a changed Webcraft version and a changed engine pack each stop reuse;
  - the server never reads client records, and `?nomixincache=1` turns the cache off.
- **Part C:** each hook is present once, and the built translator with 300's edits taken out equals b93-13's translator once the build tag is normalised.

## 7. Needs a browser run to prove

1. JJ (or a test run when allowed) on the next build that contains 300: one cold start and one F5, then send the `[S14]` lines from the page and the worker. That gives the real setup split (Mixin start vs scan vs cache check), the define vs weave split of apply, and the re-weave reasons. My 1a/1b split and the "about 120 not cacheable" figure are estimates until then.
2. That 300 changes no timing beyond noise. It adds about 300 `performance.now()` calls and one counter per class.
3. F1, if taken: open preview A, then preview B that differs only in boot recipes. B's first start should show `[S14] compile cache hit` with about 1050 reused.

Not checked: no browser run. Recipe 300 saves no seconds itself.
