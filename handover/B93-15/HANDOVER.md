# B93-15: b93-14 + S13 295 + S14 300 + S14 F1 (Mixin cache survives a new preview) (item it_1cba5708)

Written 2026-12-27, about 2:20 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-15`. Static only: no browser run. The b93-13 and b93-14 files were not touched.

## 1. What was added

| part | source | build log (both copies) |
|---|---|---|
| S13 recipe 295 (main-thread wait log, `[S13]` lines) | `S13-long-calls\recipes\295-S13-main-thread-wait-log.json` | `S13-295-main-wait-log exact x1`, `S13-295-main-wait-per-thread exact x1` |
| S13 recipe 296 | `S13\recipes-hold` | **left out**, as asked. S13's `t_s13.js` reports "without 296" on the built file. |
| S14 recipe 300 (`[S14] compile cache` lines) | `S14-compile-cache\recipes\300-S14-compile-cache-line.json` | all 12 entries `exact x1` on the b93-14 set (`S14-300-funcs`, `why-config`, `why-iface`, `why-nobytes`, `line-partial`, `line-full15`, `line-full16`, `time-qe`, `count-served`, `time-transform`, `time-inspect0`, `time-inspect1`) |
| S14 F1, part 1: the cache tag | `B90-beta90\tools\reapply.py` (my edit, at line 170) | `cache tag wc-a1ab31dbe1` (plain), `wc-b1eaca9ba0` (Lithium) |
| S14 F1, part 2: no Mixin-DB delete on a new build | my recipe `B\recipes\301-B93-15-F1-keep-mixin-cache-on-new-build.json` (boot:6, generator `B\tools\mk301.py`) | `B93-15-F1-keep-mixin-cache-on-new-build boot:6 exact x1` |

Order: b93-14's dirs, then `S13\recipes`, `S14\recipes`, `B93-15\recipes`.

## 2. F1 in detail

**reapply.py:** a new opt-in mode, `REAPPLY_TAG_MODE=jvm`, gives `tag = 'wc-' + sha256(port_block + json.dumps([r for r in recipes if r['target'].startswith('jvm:')], sort_keys=True))[:10]`.
- `port_block` is all port entries plus the GPU relocations. This is S14's recommended formula.
- Without the variable, reapply.py computes the old tag exactly as before (`<--tag>-<hash of ports + all recipes>`), so other chats' builds do not change.

**The tag is exact.** It still covers every `jvm:*` recipe (translator and bridge) and every port, so any change that could change woven classes gives a new tag. Only the build name and recipes aimed at `boot:*`, `js_all:*` or `inline:*` are left out.
- Check: a scratch build of the plain set **without** the two boot-only dirs (S11's 290 and my 301) and with a different build name (`B90_TAG=OTHERNAME`) got the **same tag, `wc-a1ab31dbe1`** (`B\scratch\tagcheck.log`; the scratch HTML was deleted).
- Plain and Lithium keep different tags, because their jvm recipe JSON differs (L2's exact 097 vs B93-3's b88 form plus L1). Each copy reuses its own cache.

**Slot 6:** S7-211 used to delete `minecraft_web263_mxcache` the first time a build stamp was opened. Recipe 301 replaces that delete list with the shader cache only, and logs `[B93-15] new build opened: kept the Mixin cache ...`.
- The shader-cache delete and S7-211's stamp list stay.
- The translator's prune keeps 8 entries (S7-211 a/b: `if(!(i.length<=8))`, present x1). With v15/v16 x client/server per build, that is the last 2 builds' worth, so the DB cannot grow without bound.
- In the built b93-15-lithium slot 6, `minecraft_web263_mxcache` appears x0, and the `[B93-15]` line x1.

**Which later previews F1 helps:** only a preview whose new recipes all touch `boot:*`, `js_all:*` or `inline:*` (loader text, countdown and log lines such as S10/S11/LAG1-282), and that changes no translator recipe, no bridge (`jvm:js_bridge.js`) recipe and no port.
- Its first start reuses the previous preview's Mixin cache, warm instead of cold: about 6.5 s client and 6 s server on our PC (S14 row F1), more on a Chromebook.
- Any new translator or bridge recipe or port (as in b93-13 or b93-15 itself) changes the tag, and the first start is cold as before. That is correct, because woven classes may differ.
- **b93-15's own first start is cold**, because it adds jvm recipes 295 and 300.

## 3. Builds (about 2:12 PM PST)

From `handover`, with `REAPPLY_TAG_MODE=jvm` and `B93_EXTRA_PORTS=<P1>\ports;<NET1>\ports`. These are b93-14's two lines plus `S13-long-calls\recipes S14-compile-cache\recipes B93-15\recipes` at the end (`B90_TAG` `B93-15` / `B93-15L`, which no longer affects the tag). Logs: `B\p15\build.log`, `B\p15L\build.log`.

| | b93-15 | b93-15-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-15.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-15-lithium.html` |
| bytes | 135,150,885 | 135,150,889 |
| sha256 | `3C94607618F0ED7084EB88DBE9CDD7A1E1A7A9341EA85BE6D595D6C3FFF171F6` | `0487ADA002B1DE70550B789CA35163E880495A9F73BA2EDA6E11F77EA0D98D40` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | **199 / 0 / 1** (`S1-023`, as before; b93-14's 184 + 295's 2 + 300's 12 + 301's 1) | **199 / 0 / 1** |
| ports | 645, all loaded | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| cache tag | `wc-a1ab31dbe1` | `wc-b1eaca9ba0` |

Tests on the BUILT b93-15-lithium:
- S14 `t300.js`: ALL PASS, 48 passed, 0 failed (`B\t300-x15L.txt`; Parts A and B, Part C needs a base file and was not run).
- S13 `t_s13.js`: ALL PASS (8 checks, `B\t_s13-x15L.txt`).
- S11 `t_s11.js` on slot 4: ALL PASS (22165).
- B93-12 `t27x.js`: ALL PASS.

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-15-WHAT-TO-TEST.txt` (90,881 bytes, sha256 `F91BC95C944694D2989F001128D09EEAE65F11228F4EDBE0B7E821870DC4184E`).
- First: from one cold start and one F5, copy:
  - the `[B93-12] view` lines (3, plus 1 after a resize) and the `[LAG1]` lines, for the squish;
  - the `[S13]` main-thread wait lines;
  - the `[S14] compile cache` lines from the page and the worker;
  - the `[B93-15]` kept-cache line.
- Then b93-14's checklist.

## 4. Untested

- No browser run. Not seen live:
  - the `[S13]` and `[S14]` lines;
  - a warm first start of a later boot-only preview (F1's payoff);
  - the 8-entry prune holding the DB size with two builds' entries.
- The F1 benefit needs JJ to open a later preview that changes boot/js_all only. b93-15 itself starts cold.
