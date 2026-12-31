# B30: b93-30 = b93-29 + S22 recipe 550 + S25 recipe 560 (item it_8275e7b4)

Written 2026-12-28, about 7:47 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B30-b93-30-build`, `H` = `...\webcraft-goal\handover`.
Build and static checks only: JJ is online, so no test Chrome or browser start of any kind was run. Nothing was written to the Desktop or another task's folder. No recipe was edited. No diag was folded in (S22's 551, S23's 561/562 and S25's 596 were not copied; `D\r500` ... `D\r560` each hold exactly one file). InitTest was not run.

## 1. Final pages

| | b93-30-lithium | b93-30 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-30-lithium.html` | `D\build\webcraft-v31-preview-b93-30.html` |
| bytes | 134,731,791 | 134,731,791 |
| sha256 | `CC14EFF5E7869D289C9EA0E97FD91D38A158848E6B17E38291C19B3BA44B245B` | `ABFC5EBF7CB59BA53C04398200A49E8E16062744D4BEA4A787F6B57B5E9CDA43` |
| recipes ok / FAIL / skip | **271 / 0 / 1** (b93-29: 265 / 0 / 1; skip `S1-023-remap-scan-indexof`, same) | **271 / 0 / 1** (same) |
| recipes in header / ports | 272 / 646 | 272 / 646 |
| fuzzy lines (`sls "  fuzzy x"`) | 58 (b93-29: 58) | 57 (b93-29: 57) |
| syntax | `syntax check: ok 11 scripts` (last check line before `wrote`) | `syntax check: ok 11 scripts` |
| build log | `D\logs\build-lithium.log` (78 s, exit 0) | `D\logs\build-plain.log` (73 s, exit 0) |

The two pages have the same byte count this time (b93-29 differed by 4 bytes); their sha256 differ, and each log's recipe lines match its own B29 log apart from the new lines below.

`D\tools\cmplog.py` (copied from B29) against B29's logs, every ok/FAIL/skip line text-exact, both pages give the same result:
```
only in new:
    ok   S22-550a-site-ok-fn          jvm:js_translator.js   exact x1 renamed {}
    ok   S22-550b-static-site         jvm:js_translator.js   exact x1 renamed {}
    ok   S25-560a-fsops-range         jvm:js_translator.js   exact x1 renamed {}
    ok   S25-560b-sg-range            jvm:js_bridge.js       exact x1 renamed {}
    ok   S25-560c-channel-size        jvm:js_bridge.js       exact x1 renamed {}
    ok   S25-560d-channel-read        jvm:js_bridge.js       exact x1 renamed {}
only in old:
(none)
```

## 2. Recipe line

```
$env:SRC3_STOCK      = "H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;D\r500;D\r510;D\r520;D\r530;D\r540;D\r550;D\r560"
$env:SRC3_TAG = "B93-30"; $env:SRC3_OUT = "D\build\webcraft-v31-preview-b93-30%s.html"
cd H; python SRC3-b93-source-190\tools\build22.py lithium > D\logs\build-lithium.log 2>&1
      python SRC3-b93-source-190\tools\build22.py plain   > D\logs\build-plain.log 2>&1
```
(full paths in the actual run.)

| order | recipe | source -> copy | sha256 (checked) |
|---|---|---|---|
| base | b93-25 line (SRC3 190, B25, FPS1 440) | read in place | as B29 |
| 1 | `500-S17-one-stack-capture-per-exception.json` | `H\B29-b93-29-build\r500\` | `D2DA5F383B6073D3BC4DAFF5A128AA33FF4C4AB79EC5DBE35144F208F0C4066E` (= B29) |
| 2 | `510-S18-lookup-fast-paths.json` | `H\B29-b93-29-build\r510\` | `F741555C59474C45D891D078768064A445AA354506F96E852079D456EA13E76A` (= B29) |
| 3 | `520-S19-fskind-modjar.json` | `H\B29-b93-29-build\r520\` | `E43D020755BCFC7E11D788719C7A267F8F93A0696832FD28A75B78E2F5884686` (= B29) |
| 4 | `530-S20-path-chain.json` | `H\B29-b93-29-build\r530\` | `2BDA1D9D7E3B105E29B5EEE416F7676C0D73859F64E17D927F18919BD12CE868` (= B29) |
| 5 | `540-S21-hook-m1-key-test.json` | `H\B29-b93-29-build\r540\` | `3DCF4F82A854C45458A761BAF1C0B957873B6BB08D1BF0BD3B6321FA35B109CF` (= B29) |
| 6 | `550-S22-interp-call-site-cache.json` | `H\S22-b93-interp-calls\recipes\` -> `D\r550\` | `282B19CE7852BE2A271C8D74F3FD9D2C779DAF56EC1CD3D3E3DC94E8E793FA1F` (= S22 HANDOVER section 4) |
| 7 | `560-S25-filechannel-range.json` | `H\S25-b93-filechannel-read\recipes\` -> `D\r560\` | `174A271B81CE7F8C372B78E902A26AA03767CE555509E9671420C2773A174B1F` (= brief and S25 HANDOVER) |

## 3. What 550 and 560 change

- **550** (S22): the background interpreter's `invokestatic` caches each call site's resolved method, reused only while the translator's cache epoch, the class's method memo and its init state are unchanged; otherwise the old code runs. S22: 0 differences in about 94k compared calls; about 0.7 s less background-thread CPU per start.
- **560** (S25): `FileChannel.read`/`size()` on saved files copy only the requested range instead of the whole file each call. In a real start these reads are almost all SmartSearch's Lucene index (`/smartsearch-db/...`). S25: 0 differences over 97k reads; warm index check 47.5 s -> 30.5 s.

## 4. Checklist

`D\v31-preview-b93-30-WHAT-TO-TEST.txt`: T29's b93-29 checklist plus the 550/560 changes, with tests for the mod search (SmartSearch), F5, Settings, a world/server join and a second start with storage kept.

## 5. Not run, risks

- No browser start at all (JJ online): no lobby time, Console scan, F5, Settings, join or FPS sample for b93-30. S22 and S25 ran 550 and 560 on Lithium pages; the plain page with 550 + 560 has not been started by anyone.
- Risk carried from S22: 550 relies on every class/alias change moving the epoch. Recheck with diag 551 on a new beta.
- Risk carried from S25: realms where the storage `g` is attached late take the old fallback path (covered offline only).
- Risks carried from B29 (540, 520/530) are unchanged.
