# B32: b93-32 = b93-31 + S30 recipe 600b (item it_c71ca028)

Written 2026-12-28, about 10:40 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build`, `H` = `...\webcraft-goal\handover`.
Offline only: JJ is online, so no browser of any kind was started, no CDP run, no InitTest. Nothing was written outside `D` (B31 and S30 were only read) and nothing went to the Desktop. No recipe was edited; no mixin or feature was switched off, skipped or stubbed. Recipe 610 (S31) is **not** included.

## 1. Final pages

| | b93-32-lithium | b93-32 (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-32-lithium.html` | `D\build\webcraft-v31-preview-b93-32.html` |
| bytes | 134,739,339 | 134,739,339 |
| sha256 | `7EC7E4C9B28C26797D091C39FB1D6F287B070C4CFE42AE7411B669DBE52F6250` | `DC7ABC8C2B2727ED46BC40FCBF96D83D7F050748A61B59007643C7A0A39C34DC` |
| recipes ok / FAIL / skip | **310 / 0 / 1** (b93-31: 307 / 0 / 1) | **310 / 0 / 1** (b93-31: 307 / 0 / 1) |
| only skip | `S1-023-remap-scan-indexof` (anchor exact 0 / fuzzy 0, the known skip) | same |
| fuzzy lines | 59 (b93-31: 59) | 58 (b93-31: 58) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build | `D\logs\build-lithium.log`, exit 0, 71 s | `D\logs\build-plain.log`, exit 0, 71 s |

Both sha256 values equal S30's own 600b test builds (`S30\build\...-b93-31-s30[-lithium].html`), byte for byte: the build tag (`B93-32` here, `S30` there) is not written into the page, and the inputs are the same.

## 2. Recipe line

`D\tools\build.ps1 -kind lithium|plain` is B31's build script with one directory added at the end: `...;B31\r570;B31\r590;B31\r580;D\r600b`. Tag `B93-32`, output `D\build\webcraft-v31-preview-b93-32%s.html`, builder `H\SRC3-b93-source-190\tools\build22.py`.

| order | recipe | copied from -> to | sha256 (checked, matches S30 HANDOVER) |
|---|---|---|---|
| base | b93-31 line (SRC3 190, B25, FPS1 440, B30 r500-r560, B31 r570/r590/r580) | read in place | as B31 |
| last | `600b-S30-native-interface-bound-fast.json` (3 entries, all `jvm:js_translator.js`) | `H\S30-b93-600-walltime\recipes\` -> `D\r600b\` | `40226D46FE58E57FE21BBF7D6AB1BDCDFC2E7D9384CABBF0570883590E9FBAAE` |

## 3. Checks (raw numbers)

**Build log vs B31** (`D\tools\cmplog.py`, output `D\logs\cmplog-lithium.txt`, `D\logs\cmplog-plain.txt`), same result on both pages:
- new 310 ok / 0 FAIL / 1 skip; old 307 / 0 / 1.
- only new lines: `ok S30-600b-a-fns`, `ok S30-600b-b-bound-root`, `ok S30-600b-c-bound-run`, each `jvm:js_translator.js exact x1 renamed {}`.
- "only in old" lists `P90-197a-zipview-shared` and `R010-201-mixinphase-mathutil-pot`, but both lines are in the new log with the same text (`fuzzy x1 renamed {'wa': 'Ba'}` / `{'Ec': 'Tc'}`); the tool flags them because of leading whitespace only. Nothing is missing.

**Anchors:** all 3 600b anchors matched exact x1 in the build and again x1 when re-applied by `pagediff.py`. Across the whole build, 239 (lithium) / 240 (plain) lines say `exact x1` and 10 say `exact x2`. The 10 x2 lines are the same 10 recipes as in b93-31 (B31's logs also have 10: `tr-arraylength-message`, `tr-bindgroup-window-shims`, `tr-legacy-getkey`, `tr-legacy-iskeydown`, `tr-server-jars`, `x2-member-ports`, `x3-member-ports`, `S7-210-load-note-hook`, `S10-215-countdown-hook`, `S11-290-hook`); they are multi-site recipes carried unchanged from b93-31, not something 600b added.

**Page diff vs b93-31** (`D\tools\pagediff.py`, output `D\logs\pagediff-lithium.txt`, `D\logs\pagediff-plain.txt`), same on both pages:
- 15 chunks old / 15 new, same ids. Only `p-jvm` differs, and among the OTA hashes only `p-jvm`.
- 3 inline scripts, 0 differ. 12 `js_all` members, 0 differ.
- jvm members: only `js_translator` differs. `js_bridge` is byte-equal.
- b93-31's translator + the 3 600b entries (each anchor x1) == b93-32's translator after cache-tag normalisation (`True`). Raw tag change: lithium `wc-a5a2ec2dce` -> `wc-e51dac118c`, plain `wc-a2369ea9c4` -> `wc-f2bf59f59a`.
- So the only change against b93-31 is 600b.

**node --check** (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`, on the dumped members in `D\src\b32L` and `D\src\b32P`): `jvm_js_translator.js` and `jvm_js_bridge.js` exit 0 on both pages (`D\logs\nodecheck.txt`). The builder's own check: `syntax check: ok 11 scripts` on both.

**600b exactness and timing** were proven by S30, not rerun here: byte-equal output to b93-31 in harness modes m0/m1/m3/m5/m6, interpreted ops 70,582,958 -> 58,410,626, Node wall time -1.7% vs b93-31 (S30 HANDOVER sections 3 and 5). Since the b93-32 pages are byte-identical to S30's builds, that evidence applies to these exact files.

## 4. Checklist

`D\v31-preview-b93-32-WHAT-TO-TEST.txt`: cold start time to the lobby (empty storage), Settings opens and settings stay after F5, OneConfig (Right Shift) after F5, the SmartSearch box returns matching results, join localhost:25599 and stay 5 minutes, plus the Console tags (`[S29]` once, `[S26]`/`[S27]`/`[S28]` once, 0 `[S3-leaf] SUSPEND`).

## 5. Not tested, risks

- No browser run (JJ online): no lobby time, Console scan, F5, join or FPS for b93-32. S30 section 8's browser runs (600b vs b93-31 cold start under the same PC load) are still to do; if 600b is not at least as fast as b93-31 in the browser, hold it.
- S30's risk carries over: 600b's cost is a V8 JIT effect sensitive to the translator text, so any later recipe that changes `Sa` needs 600b re-timed offline.
- `D\src\b32L`, `D\src\b32P` (about 20 MB each) are kept for harness reruns.

## 6. Reproduce

```
cd D\tools
powershell -File build.ps1 -kind lithium ; powershell -File build.ps1 -kind plain
python cmplog.py ..\logs\build-lithium.log H\B31-b93-31-build\logs\build-lithium.log
python pagediff.py <b93-31 page> <b93-32 page> ..\src\b32L|b32P ..\r600b\600b-S30-native-interface-bound-fast.json
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\src\b32L\jvm_js_translator.js
```

Not checked: any browser run; the S30 harness was not rerun on these pages (they are byte-equal to S30's builds).
