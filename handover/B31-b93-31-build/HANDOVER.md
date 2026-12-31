# B31: b93-31 = b93-30 + S26 recipe 570 + S28 recipe 590 + S27 recipe 580 (item it_75bfbe67)

Written 2026-12-28, about 8:36 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B31-b93-31-build`, `H` = `...\webcraft-goal\handover`.
I only built the pages and ran static checks. JJ is online, so I started no test Chrome or browser of any kind and did not run InitTest. I edited no recipe and switched off, skipped or stubbed no mod work. I wrote nothing to the Desktop or to another task's folder; the S26, S27 and S28 folders were only read. S29's 600 is not included, as the decision says.

Side note: my first setup command reused a PowerShell variable name. Because PowerShell ignores case in variable names, it created 8 empty folders in `C:\Users\JJ\.kiro\crew\workspace\` (`build`, `tools`, `r570`, `r590`, `r580`, `src`, `out`, and `logs\logs`). I removed them right away. Each one was empty and created by me at 8:30 AM. The `workspace\logs` folder that was already there was not touched.

## 1. Final pages

| | b93-31-lithium | b93-31 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-31-lithium.html` | `D\build\webcraft-v31-preview-b93-31.html` |
| bytes | 134,736,155 | 134,736,159 |
| sha256 | `AA4645EE639BA3FF916EEFDEB2D23743F7BF3711E8D30BC9236419731E076232` | `873DB654B48D167C1E793028AD60214AB170EC9D125054CACB1993091F536CED` |
| recipes ok / FAIL / skip | **307 / 0 / 1** (b93-30: 271 / 0 / 1; the skip is `S1-023-remap-scan-indexof` in both) | **307 / 0 / 1** (same) |
| fuzzy lines | 58 (b93-30: 58) | 57 (b93-30: 57) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build log | `D\logs\build-lithium.log` (77 s, exit 0) | `D\logs\build-plain.log` (77 s, exit 0) |

## 2. Recipe line and inputs

`D\tools\build.ps1 -kind lithium|plain` uses B30's line with three more directories added at the end, in this order: `...;B30\r560;D\r570;D\r590;D\r580`. `build22.py` reads the extra directories in the order given. Tag `B93-31`.

| order | recipe | copied from -> to | sha256 (checked before use, matches the brief) |
|---|---|---|---|
| base | b93-30 line (SRC3 190, B25, FPS1 440, B30 r500-r560) | read in place | as B30 |
| 8 | `570-S26-bg-leaf-native-class-cha.json` (3 entries) | `H\S26-b93-lucene-bg-compiled\recipes\` -> `D\r570\` | `EEF8D065642A0D87767096B3C55FE35D0F6202A98C3E29C4B848568ABD492EF2` |
| 9 | `590-S28-tokenizer-bound-reader.json` (3 entries) | `H\S28-b93-tokenizer-bound\recipes\` -> `D\r590\` | `7DA2F9228B72565A410BC8A61A75CC54DE729EE491A2DAD5B0036C724B7EFFA5` |
| 10 | `580-S27-charsequence-spec.json` (30 entries) | `H\S27-b93-append-charsequence\recipes\` -> `D\r580\` | `BBB6F7BE7C0FDAD4D643145505F32098E100C9CC807983506724A5C421271F13` |

S28's cross-check (`cross580.py`) used an older 580 (sha256 `1FB8125E...`). This build is the first proof that today's 580 still matches exactly once after 590: every 580 entry logged `exact x1`.

## 3. Checks (all offline)

**Build logs against B30** (`D\tools\cmplog.py`, run on both pages with the same result): every ok/FAIL/skip line from B30 is still there with the same text. The only new lines are the 36 recipe lines, all `exact x1 renamed {}`:
- `S26-570a-fns`, `S26-570b-native-class-targets`, `S26-570c-concat-indy` (js_translator.js);
- `S28-590a-fns`, `S28-590b-bound-root`, `S28-590c-bound-run` (js_translator.js);
- `S27-580a` ... `S27-580j3` (19 entries in js_translator.js) and `S27-580k` ... `S27-580u` (11 entries in js_bridge.js).

**Page diff against b93-30** (`D\tools\pagediff.py`; output in `D\logs\pagediff-lithium.txt` and `D\logs\pagediff-plain.txt`, the same for both pages):
- 15 chunks on both pages. Only `p-jvm` differs, and only its `webcraft-ota-hashes` entry changed. The 3 inline scripts are byte-equal, and all 12 `js_all` members are byte-equal.
- The 2 jvm members are `js_translator` and `js_bridge`. I applied the 36 recipe entries in build order to b93-30's own members (each anchor x1).
  - `js_bridge`: b93-30 + recipes is **byte-equal** to b93-31's bridge.
  - `js_translator`: b93-30 + recipes equals b93-31's translator apart from the build cache tag (lithium `wc-316e20ee7b` -> `wc-a5a2ec2dce`, plain `wc-53ca7aa9f8` -> `wc-a2369ea9c4`), the same kind of difference S26, S27 and S28 saw.
- So the only changes are the 570, 590 and 580 lines.

**S27 probe harness** (`D\tools\h580.js`, a copy of S27's file, against S27's PC JVM reference `S27\scratch\ref-jvm.txt`, 716 lines). The built translator and bridge of each page were dumped to `D\src\b31L` and `D\src\b31P`.

| page | main thread | background thread |
|---|---|---|
| lithium | **0 differences** of 716 | **0 differences** of 716 |
| plain | **0** | **0** |

These outputs are 29,124 bytes each, the same size as S27's built-page output. b93-30 itself had 284 differences.

**S28 / S26 Lucene harness** (`D\tools\h590.js`, a copy of S28's file, with the bridge taken from my dump; SmartSearch analyzer chain, 2,315 real mod-text documents from `S26\scratch\docs.txt`):

| run | vs | result | interpreted ops | getNextToken compiled | yields | `[S3-leaf]` | `[S28]` lines |
|---|---|---|---|---|---|---|---|
| lithium main m0 | S26 PC JVM reference `S26\scratch\ref-jvm.txt` | **0 diff lines, byte-equal** | 0 | 0 | 0 | 0 | 0 |
| lithium bg m0 | same | **0 diff lines, byte-equal** | 70,582,955 (= S28 built) | 51,323 (= S28) | 0 | 0 | 1 |
| plain main m0 | same | **0, byte-equal** | 0 | 0 | 0 | 0 | 0 |
| plain bg m0 | same | **0, byte-equal** | 70,582,955 | 51,323 | 0 | 0 | 1 |
| lithium bg m1 (sleeping reader, 300 docs) | S28 `o-590-bg-m1.txt` | 1 line differs: `appendCS` (expected, see below) | 9,084,669 (= S28) | 0 (refused, = S28) | **880** (= S28) | 0 | 0 |
| lithium bg m3 (reader errors) | S28 `o-590-bg-m3.txt` | 1 line differs: `appendCS` (expected) | 1,915,865 (= S28) | 1,234 (= S28) | 0 | 0 | 1 |
| lithium bg m5 (reader class changes) | S28 `o-590-bg-m5.txt` | 1 line differs: `appendCS` (expected) | 7,887,395 (= S28) | 2,543 (= S28) | **218** (= S28) | 0 | 1 |

The one differing line in m1, m3 and m5 is the planned 580 fix: S28's pages have no 580, so they print `appendCS org.apache.lucene.util.CharsRef@1d58596c`, while b93-31 prints `appendCS probe`, as the PC JVM does. For m0, which has a PC reference, the result is 0 differences. The op counts, compiled-call counts and yield counts are identical to S28's, so 580 did not change what 590 compiles or where threads switch. Raw log: `D\logs\harness.txt`; outputs: `D\out\`.

**Console tag strings in the built page**: `[S26]` and `[S28]` appear once each in js_translator.js, `[S27]` once in js_bridge.js, and `[S3-leaf] SUSPEND reached in compiled path` once (the existing warning).

## 4. Checklist

`D\v31-preview-b93-31-WHAT-TO-TEST.txt`: b93-30's checklist plus what 570, 590 and 580 change. It covers the first start with empty storage (time to the lobby), the OneConfig/SmartSearch search with real words (no `Something@hash` text), PolyPlus menu text and text boxes, F5 with settings kept, a 5-minute server join, and the Console lines `[S26]`, `[S27]` and `[S28]` once each with 0 `[S3-leaf] SUSPEND`.

## 5. Not tested yet, risks

- No browser start of any kind (JJ online): no lobby time, Console scan, F5, Settings, join or FPS sample yet for b93-31. Nobody has started a page with 570 + 580 + 590 together. The plain page with 550 + 560 has also not been started by anyone yet.
- The harnesses cover the Lucene analyzer chain and the CharSequence paths only. SmartSearch's real IndexWriter path, PolyCompose text rendering and other mods' CharSequence users were not run offline. The S27 scan in `S27\logs\scan.txt` lists them.
- Carried risks: from S26, 570 relies on every native class naming its superclass (it checks this and falls back if not). From S28, the 10-native list and the 2e7 loop-limit edge case. From S27, 580 calls `length()`/`charAt()` from natives for mod CharSequences, the way `toString()` was already called. Risks from B30 (550/560) and B29 are unchanged.
- `D\src\b31L` and `D\src\b31P` (translator + bridge dumps, about 20 MB each) are kept so the harness runs can be repeated.

## 6. How to reproduce

```
cd D\tools
powershell -File build.ps1 -kind lithium ; powershell -File build.ps1 -kind plain
python cmplog.py ..\logs\build-lithium.log H\B30-b93-30-build\logs\build-lithium.log
python pagediff.py <b93-30 page> <b93-31 page> ..\src\b31L|b31P ..\r570\*.json ..\r590\*.json ..\r580\*.json
powershell -File harness.ps1          (S27 h580 + S28 h590 runs, writes logs\harness.txt)
```

Not checked: any browser run, and whether the `[S26]`/`[S27]`/`[S28]` lines appear once per realm in the real game (offline, each appeared once per runtime).
