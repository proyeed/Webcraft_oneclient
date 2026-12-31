# S30: why recipe 600 added Node wall time, and recipe 600b (item it_cdbe3792)

Worker: kirocrew-worker, 2026-12-28 from 9:06 AM PST. `S30` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S30-b93-600-walltime`, `S29` = `...\handover\S29-b93-native-interfaces`, `B31` = `...\handover\B31-b93-31-build`.
JJ was online, so **no test Chrome or browser of any kind was started** and InitTest was not run. Everything ran offline: KiroCrew's Node (`KiroCrew.exe`, `ELECTRON_RUN_AS_NODE=1`, Node 24.22.0, V8 15.2.124.43-electron.0), Python, the build's own syntax check. All files were written in `S30`; S26, S28, S29 and B31 were only read. Nothing went to the Desktop. `js_bridge.js` is untouched (the built bridge is byte-equal to b93-31's). No mod work is skipped, delayed, stubbed or switched off; the slice, frame-share cap, loop checks, interpreter, `__s3Chk` and 590 are unchanged.

## 1. Short answer

- **Recipe 600b** (replaces 600, built on b93-31): `S30\recipes\600b-S30-native-interface-bound-fast.json`, **sha256 `40226D46FE58E57FE21BBF7D6AB1BDCDFC2E7D9384CABBF0570883590E9FBAAE`**, 11,635 bytes, 3 entries (`S30-600b-a-fns`, `S30-600b-b-bound-root`, `S30-600b-c-bound-run`), same anchors as 600, all `jvm:js_translator.js`, after 570/590/580. Generator `S30\tools\mk600b.py`, JS source `S30\tools\s30.js.txt` (made from S29's `s29.js.txt` by `S30\tools\ed30.py`).
- **On b93-31, 600b is not slower than no 600** (bg m0, 2,315 docs, harness counters off, 8 alternating rounds): old median **6,672 ms** (6,391-7,274), 600b **6,561 ms** (6,385-6,963), **-1.7%**; per-round difference 600b - old: median -61 ms, mean -104 ms, range -714..+254 ms. Earlier rounds agree: -3.1%, -4.9% (counters on), -6.3% (section 3). Interpreted ops 70,582,958 -> 58,410,626 (-17.2%), output byte-equal.
- **The +12% does not reproduce on b93-31 even with S29's own 600** (+0.1%, +0.5%, -3.0%, +1.1% in four sessions). It reproduces only on S29's base (b93-30 + 570 + 590, no 580): +11.7%, +11.3%, +10.8%, +11.4%.
- **Cause, part 1 (found and fixed):** `__s29Ok` is called about **1.55 million times per run** (every interpreted push of a refused `org/apache/lucene/*` method), and only 54,234 calls are positive. Every negative call went through the large proof function, built `[y].concat(I)` (a new array) and scanned the cache entries. 600b adds a small front, `__s29Ok`, that answers cached hits, dead methods and non-Lucene classes without allocating and reads the roots straight from `y`/`I`; the unchanged proof moved to `__s29Ok1`. On S29's base this removes 40-50% of the cost (+11.3% -> +6.5%, +10.8% -> +7.3%, +11.4% -> +5.8%).
- **Cause, part 2 (located, not explained to the V8 level):** the rest is a JIT effect of the hook inside the giant interpreter function `Sa`, not work done. A variant that runs no proof and only does one cache read per call is still +8-10% on S29's base, while a variant that returns false as its first statement costs nothing (section 4). Per-call work is tiny (front ~ a few property reads), yet the profile spreads the time over `Sa`, `_s1GetFieldIC`, `__s3Run`, `__qp1Step`, `putField`. Ruled out with numbers: getfield cache misses, deopts, S3 re-walks, class-version changes, runtime-object shape, V8 protector cells, inlining budget (section 4). On b93-31's text the same hook costs less than the ops it saves.
- **Exactness** (S26/S28/S29 harness, real b93-31 translator and bridge, 2,315 real mod-text documents): old vs 600b byte-equal in m0/m1/m3/m5/m6, background and main; m0 also equals S26's PC JVM reference. Yields (880, 218, 1,350), `[S3-leaf]` violations (0) and exception traces identical. Mutations caught: flip 2,316 differing lines, anyrecv yields 1,350 -> 0 (section 5).
- **Builds:** both pages 310 ok / 0 FAIL / 1 skip (`S1-023-remap-scan-indexof`, as b93-31), syntax ok 11 scripts; against B31's logs the only new lines are the three `S30-600b-*` lines (section 6).
- **Step 2 (recipe 610, typed native returns) was not started** (section 7).

## 2. What 600b changes (relative to 600)

Only the entry to the proof. `S30\tools\ed30.py` replaces S29's first statements of `__s29Ok` with:

```
function __s29Gq(l,G,y,I,S){ ...same guard test as __s29Gm, root i read as S?I[ri]:ri===0?y:I[ri-1] (no array is built)... }
function __s29Ok(l,T,y,I,S){l.__s29k=null;var md=T.__methodDef,h,E,j,c;if(!md)return!1;h=md.__s29c;
  if(void 0===h){c=T.__clsObj;if(c&&!1===c.__s29r)return!1}          // known non-Lucene class: false, as 600
  else{if(h.dead&&1023&++h.n)return!1;                                // dead method: same counter as 600
       if(h.v===__s3V(l)){if(h.dead)return!1;E=h.E;
         try{for(j=0;j<E.length;j++)if(__s29Gq(l,E[j].G,y,I,S))return!!E[j].ok&&(l.__s29k=md,!0)}catch(x){return!1}
         if(E.length>=8)return!1}}
  return __s29Ok1(l,T,y,I,S)}                                          // 600's own __s29Ok, minus the dead counter line
```

Why the answers are the same as 600: `__s29Ok1` is S29's function with only `if(h&&h.dead&&1023&++h.n)return!1;` removed, and the front runs that exact line first, so the dead counter steps exactly as in 600. The front only returns early where 600 returned the same value: on a version match, the first matching entry (same order, same guard test, the same root values as `[y].concat(I)[ri]` or `I[ri]`), or `E.length>=8` with no match. A throw in the scan returns false, as 600's `try` did. In every other case (no cache, version change, miss with room) it calls `__s29Ok1`, which rescans the same entries (same miss) and goes on exactly as 600. The proof (`__s29W` etc.), guards, cache contents, 600c and the log line are unchanged. Interpreted ops, compiled-call counts (54,234) and yields are identical to 600's in every mode, which confirms it.

## 3. Timing (Node, bg m0, 2,315 docs, `S30_LEAN=1` = harness counter wrapper off unless noted)

Raw: `S30\logs\tim-<tag>.txt`, summary `python S30\tools\timsum.py <tag>`. Each tag is one session; rounds alternate all listed translators. Medians, ms (min-max).

| tag | base | old | 600 | 600b | notes |
|---|---|---|---|---|---|
| **fin** (8 rounds) | b93-31 | **6,672** (6,391-7,274) | 6,748 (6,273-6,954) +1.1% | **6,561** (6,385-6,963) **-1.7%** | final |
| a (5) | b93-31 | 6,505 (6,484-6,897) | 6,509 +0.1% | 6,302 (6,012-6,702) -3.1% | |
| b (5, counters ON as S29 ran) | b93-31 | 7,966 (7,716-8,326) | 8,003 +0.5% | 7,572 (7,322-8,090) -4.9% | |
| e (5) | b93-31 | 6,383 | 6,193 -3.0% | 5,983 -6.3% | same session as the S29-base rows of e |
| c (5, counters on) | S29 base | 7,550 (7,037-8,024) | 8,430 (7,337-8,522) **+11.7%** | | S29's own 600 file |
| d (5, counters on) | S29 base | 6,904 | 7,683 +11.3% | 7,351 +6.5% | |
| e (5) | S29 base | 6,050 | 6,704 +10.8% | 6,494 +7.3% | |
| j (5, `--max-inlined-bytecode-size-cumulative=4000`) | S29 base | 5,952 | 6,633 +11.4% | 6,297 +5.8% | bigger inlining budget changes nothing |

Spread: single runs vary by 5-15% within a session (other load on JJ's PC), and sessions differ by up to 25% (fastest session ~4.9 s, slowest ~8.0 s), so only same-session alternating rows are compared. The S29-base penalty (+10.8 to +11.7%, 4 sessions) is well outside that; the b93-31 differences (-6.3% to +1.1%) are inside it.

## 4. Bisect of the cost (S29 base, where it shows)

Diagnosis-only variants of 600b (`S30\tools\mkvar.py`, built with `S30_JS`/`S30_BASE`/`S30_OUT`, never written to `recipes`); all give the old ops (70,582,958) and byte-equal output.

| variant | what runs per call | vs old (same session) |
|---|---|---|
| off (`return!1` first) | nothing | -2.4% (h), +4.1% (k, noisy session) |
| off2 (`l.__s29k=null;return!1`) | one store | +5.8% (k) |
| off3 (front runs, proof function returns false, no cache made) | front reads `md.__s29c`, `c.__s29r` | +4.2% (k); used as base in l |
| nr1 (proof runs once per method with the walk skipped; then false at once) | front, `h` branch | +10.7% (k), +9.2% (i), +8.5% (j); +7.9% vs off3 (l) |
| nr0 (full proofs once, then false at once) | front, `h` branch | +12.5% (f), +9.4% (g), +7.3% (h), +9.8% (i) |
| nr (full 600b, every answer false) | front + guard scan | +16.1% (e), +12.0% (f) |
| off3A (off3 with the caches in WeakMaps on the runtime) | one WeakMap get | **+9.3% vs off3** (l) |
| nr0A / 600bA (caches moved off method/class objects into WeakMaps) | | +7.8% / +3.2% vs old (g): about 1.5 points better than nr0 / 600b, inside noise, so not shipped |

So the cost tracks **what code the hook contains**, not how much work it does: one extra WeakMap read per call (off3A) costs as much as a full proof pass (nr0). TurboFan's trace (`S30\tools\inl.ps1`, `inlsum.py`, `scratch\inl-*.txt`) shows `__s29Ok` inlined into `Sa` once it has a real body, and a different set of helpers inlined into `Sa` (`Ge`, `On`, `St`, `We`, `ic`, `resolveMemberAlias` inlined fewer times).

Ruled out, with numbers:
- **getfield inline-cache misses** (`tools\mkmiss.py`): 565,610 old vs 565,608 with 600, same sites, same counts.
- **deopt storm** (`tools\deopt.ps1`): 73 vs 84 deopts in a full run; `Sa` 6 vs 5.
- **S3 re-walks / class versions** (`tools\mkchk.py`): 1,863 vs 1,868 re-walks, 48 vs 52 version changes.
- **runtime object shape** (`S30_FAST`, `--allow-natives-syntax`): the runtime object is in dictionary mode in both old and new from the start; class and method objects keep fast properties.
- **V8 protector cells**: all 10 intact after the run in old, off3 and nr1.
- **inlining budget**: raising `--max-inlined-bytecode-size-cumulative` to 4,000 leaves 600 at +11.4% (j).
- **harness counter**: S29 ran with its per-call `_callFound` counter on; with it off (`S30_LEAN=1`) the S29-base gap is the same (e, j vs c, d).
- **GC**: `(garbage collector)` +20-30 ms in the profiles, far below the gap.

CPU profiles (`S30\scratch\prof\*.cpuprofile`; `python tools\profsum2.py off3-1 off3-2 nr1-1 nr1-2`, mean of 2 each): total 8,074 -> 8,855 ms; `Sa` +223, `__qp1Step` +92, `_s1GetFieldIC` +82, `__s3Run` +77, `putField` +29, spread thin, with no `__s29*` function anywhere near the top.

**Node-only or not?** I cannot claim the effect is Node-only. Chrome also runs V8, and the effect depends on the exact translator text and the V8 version (Chrome's is not KiroCrew's 15.2.124.43-electron.0). What the evidence shows is that it is a code-generation effect of `Sa`, that the b93-31 text (the text that would ship) does not show a net cost with 600b in Node, and that the browser number must be measured (section 8).

## 5. Exactness evidence (`S30\tools\runall600b.ps1`, log `S30\logs\offline-600b.txt`)

Harness `S30\tools\h600.js` (S29's, bridge from `S30\src\b31L` = B31's dump, copied from `B31\src\b31L`, translator sha256 `BA8F66BC...`, bridge `BF17DB22...`; `S30_LEAN` and diagnostic printers added, all inert in these runs). Probe `S30\scratch\s29probe.jar` (S29's).

| run | old (b93-31) | 600b | result |
|---|---|---|---|
| bg m0, 2,315 docs | ops 70,582,958, 0 yields, 0 viol | ops **58,410,626**, 0, 0, 54,234 via 600 | **byte-equal** (2,172,829 bytes, 0 diff lines); old bg = S26 PC JVM `ref-jvm.txt` byte-equal; S29's 600 on b93-31 also equal |
| main m0 | 0 ops | 0 ops | byte-equal to each other and to bg |
| bg m1 (sleeping reader, 300) | 9,084,672, **880 yields** | 7,904,761, **880** | byte-equal; main old = main new |
| bg m3 (reader exceptions, 300) | 1,915,868 | 1,269,257 | byte-equal incl. traces; main old = main new |
| bg m5 (reader class switches, 300) | 7,887,398, **218** | 6,707,487, **218** | byte-equal; main equal |
| bg m6 (receiver kinds, 1,100) | 2,554,241, **1,350** | 846,742, **1,350** | byte-equal incl. BadCS traces; main equal |
| mutation flip (m0) | | 58,410,719 | **2,316 lines differ: caught** |
| mutation anyrecv (m6) | | 261,938 | **yields 1,350 -> 0: caught** |
| mutation nosig (m6) | | 2,542,320, 1,350 | equal: not caught, same as S29 (the interface test alone keeps lambdas/proxies out) |

`[S3-leaf]` violations 0 everywhere. bg vs main differs only in m3/m6 exception traces (one frame), as in b93-31 itself and as S28/S29 noted; old and new agree on both threads. All counts equal S29's 600 numbers.

## 6. Builds (`S30\tools\build.ps1 -kind lithium|plain`: B31's line + `S30\recipes`)

| | lithium | plain |
|---|---|---|
| file | `S30\build\webcraft-v31-preview-b93-31-s30-lithium.html` | `S30\build\webcraft-v31-preview-b93-31-s30.html` |
| bytes | 134,739,339 | 134,739,339 |
| sha256 | `7EC7E4C9B28C26797D091C39FB1D6F287B070C4CFE42AE7411B669DBE52F6250` | `DC7ABC8C2B2727ED46BC40FCBF96D83D7F050748A61B59007643C7A0A39C34DC` |
| ok / FAIL / skip | 310 / 0 / 1 (b93-31: 307 / 0 / 1) | 310 / 0 / 1 |
| syntax | `syntax check: ok 11 scripts` | same |
| time | 75 s | 77 s |

`python S30\tools\cmplog.py` against B31's logs, both pages: only new lines are `ok S30-600b-a-fns / S30-600b-b-bound-root / S30-600b-c-bound-run jvm:js_translator.js exact x1 renamed {}`; nothing missing. The lithium page's translator (dumped to `S30\src\s30L`) equals `scratch\translator-600b.js` except the build cache tag (`wc-a5a2ec2dce` -> `wc-e51dac118c`); its bridge is byte-equal to b93-31's; `KiroCrew.exe --check` exit 0.

## 7. What is left

- **Step 2, recipe 610 (typed native returns), not started.** Reason: step 1's diagnosis used the time, and 610 needs a read-and-pinned table of `js_bridge.js` bodies (`LinkedHashMap.values()` = `m.values=function(){for(var e=Nr(this),t=[],r=0;r<e.length;r++)t.push(sp(e[r]));return _(t)}` near offset 880,101 of b93-31's bridge, its iterator, `hasNext/next`, `Object.getClass`, `LinkedHashMap.get` with `Class` keys, whose key lookup `c(this,e)` must be checked for Java `hashCode/equals` callbacks) plus the full proof standard. S29 section 6's plan still applies on top of 600b. What a 610 audit must pin, from a first read of b93-31's bridge (`S30\src\b31L\jvm_js_bridge.js`, read only): `values()` returns `_(t)` = `f("java/util/ArrayList",{_arr:t,_items:t})` (offset ~16,477 region defines `_`), so its class is fixed (`java/util/ArrayList`, native) and its `iterator()`/`hasNext()`/`next()` natives need reading next. `Nr(this)` (offset 30,683) falls back to `ir(null,e)` when `_entries` is not an array (`xr(e)`), which must be shown unreachable or pure for the receivers involved. The `get(Object)` key lookup `c(e,t,r)` (offset ~873,092) can call `A._hx.tableFind`, `tp(M,...)` (equals) and `rp(M,s)` (hashCode); each must be shown to make no Java callback for `java/lang/Class` keys before `restoreState` can be proven. I stopped there rather than ship a partial proof.
- **Open question for V8:** why one extra read in the hook costs ~8% on the S29-base text. Next steps if wanted: `--print-opt-code`/`--trace-turbo` of `Sa` old vs off3A, or keep the hook's inlined body minimal (a pre-filter in `Sa` itself) and measure again on whatever base ships.
- 600 must not ship; 600b replaces it (same anchors, so they cannot both be in a build: the second would fail its anchor).

## 8. Browser runs still to do (when tests may resume)

1. **s30L cold, Lithium page** (`S30\build\...-s30-lithium.html`), DevTools closed (`nocdp.py`, 240 s, 141 jars), paired with a b93-31 Lithium cold start under the same PC load (check the locks folder). Compare the SmartSearch worker's background ms and `Added 2440 ... in N ms` / `Added 404`. If s30 is not at least as fast as b93-31 in the browser, hold 600b. Expect `[S29]` once per realm (600b keeps 600's log line), `[S28]`, `[S26]`, `[S27]` once, 0 `[S3-leaf] SUSPEND`, 1 ResourceManager reload, 0 Resource reload failed, 0 Compose failed, 0 WebGPU failed.
2. **s30P cold, plain page**, the same checks.
3. **Warm start** (`warm.py`) on Lithium: `Added 0 and updated 0` for both batches; OneConfig searches with hits equal to b93-31's.
4. Standard checklist: F5 with settings kept, Settings opens, server join with 5 minutes in the lobby.

## 9. How to reproduce

```
cd S30   (set ELECTRON_RUN_AS_NODE=1; KiroCrew.exe = C:\Program Files\KiroCrew\KiroCrew.exe)
python tools\ed30.py ; python tools\edmk.py ; python tools\mk600b.py              (s30.js.txt, mk600b.py, recipe 600b + scratch\translator-600b.js)
foreach ($m in 'flip','anyrecv','nosig') { $env:MUT600=$m; python tools\mk600b.py } ; $env:MUT600=''
powershell -File tools\runall600b.ps1                                             (proof, logs\offline-600b.txt)
powershell -File tools\tim.ps1 -tag X -rounds 8 -trlist 'src\b31L\jvm_js_translator.js,scratch\translator-600b.js' ; python tools\timsum.py X
python tools\mkvar.py nr1|nr0|nr|off|off2|off3 [s30A.js.txt] ; $env:S30_JS='s30-<v>.js.txt'; $env:S30_BASE='s28L'; $env:S30_OUT='tr-<v>-s28'; python tools\mk600b.py   (diagnosis variants)
powershell -File tools\build.ps1 -kind lithium|plain ; python tools\cmplog.py logs\build-lithium.log ..\B31-b93-31-build\logs\build-lithium.log
```
`tim.ps1` picks the bridge per translator (`s28`/`s29` in the name -> `src\s28L`, else `src\b31L`). Tools copied from S29: `h600.js` (edited by `edh*.py`), `mk600.py`, `dump.py` (now writes to `S30\src`), `profsum.py`; from B31: `cmplog.py`.

Not checked: any browser run; SmartSearch's real IndexWriter path; V8's code for `Sa` at the instruction level. Risk: the hook's JIT effect is text-sensitive, so a later recipe that changes `Sa` could move it; re-time 600b offline on every new base before shipping.
