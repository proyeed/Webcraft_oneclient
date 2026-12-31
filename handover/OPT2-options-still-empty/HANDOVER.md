# OPT2: options.txt still saved codec options empty in b93-21 (item it_23210c29)

Written 2026-12-27, about 5:25 PM PST. `O` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\OPT2-options-still-empty`. Nothing was written on the Desktop.

## 1. Why OPT1's fix missed

- OPT1's recipes did apply. `CR1-lobby-crash\p21L\build.log` shows `OPT1-330a`, `OPT1-330b` and `OPT1-331` as `ok ... exact x1`.
- The fix never ran. T21's log (`T21-b93-21-test\logs\t21a.console.log`, line 1311, 38.9 s) still prints `[mods] The engine has no com.google.gson.Gson.toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String; for mods (asked by net/minecraft/client/Options$3.lambda$process$1)`. OPT1's `[OPT1] engine Gson.toJson ... answered` line never appears. Line 8715 shows the result at the F5 start: `251 lines, 110 empty values`, followed by the `Error parsing option value` errors.
- The call site and class were the ones OPT1 named (`Options$3.lambda$process$1`). Nothing overwrote the file later. The miss was in how `_wcGsonGap` recognised the receiver object:
  - `_wcGsonGap(n, c, sig)` answered only when `c` was `com/google/gson/Gson`.
  - In the inline-cache resolver `Ra`, `c` is `r.name`, where `r = t._resolveClassNoInit(t._getClassName(n))` is the class of the receiver object.
  - `com/google/gson/Gson` is not in the engine table. The translator therefore wraps an engine Gson object in a generated native class. `qe(...)` calls `registerNativeClass("web/engine/Other$N", ...)` and stores the real engine name in `_engName` (`"com.google.gson.Gson"`). So `r.name` is the generated wrapper name and never matches.
  - The lacks line still names Gson because `lacks()` prints `j.x_className(n.__e)`, the engine's own class name.
  - `_stubReturn` receives the same wrapper name (`r.clsName`), so 330b's second check missed for the same reason.
- OPT1's offline test `t330.js` passed only because its mock receivers used the class name `com/google/gson/Gson` directly.

## 2. Fix (real port: nothing forced, skipped or switched off)

Recipe file: `O\recipes\380-OPT2-gson-gap-engine-class.json`. The generator is `O\tools\mk380.py`. Both recipes target `jvm:js_translator.js` and must apply after OPT1-330a and OPT1-330b.

| id | what it does |
|---|---|
| `OPT2-380a-gson-gap-engine-class` | `_wcGsonGap(n,c,sig,o)` now accepts the receiver when any of these is Gson: the class name `c`, the call's bytecode owner `o`, or the `_engName` of the receiver's class (`this._resolveClassNoInit(this._getClassName(n))._engName`, the same engine name the lacks line prints). The signature and engine-object guards are unchanged, and so is OPT1's answer (engine `JsonElement.toString()` plus Gson's html-safe escapes). |
| `OPT2-380b-resolver-pass-owner` | The resolver passes `a.o` (the call's owner, `com/google/gson/Gson`) as the 4th argument: `t._wcGsonGap(n,r.name,i+a.d,a.o)`. |

## 3. Apply check

- `O\tools\t380.py` on `O\work\b93-21-lithium-copy.html`, a copy of the Desktop b93-21-lithium page. Both recipes report `exact x1 renamed {}`, and `node --check` on the patched translator gives rc 0. Output: `O\work\t380.txt`.
- Test build `O\build\webcraft-opt2-test-b93-21-lithium.html` (135,195,154 bytes). It uses b93-21-lithium's line from `CR1 tools\build21.py` plus `O\recipes` at the end (`O\tools\build_test.py`). The result is 232 recipes, 0 FAIL, and the 1 skip `S1-023` that b93-21 also has. `syntax check: ok 11 scripts`. Log: `O\build\build.log`.

## 4. Browser run o2a (about 5:06-5:17 PM PST)

- Setup: T21's harness, copied to `O\tools` (`p4go.py`, `watch.py`, `locked.py`). Slot 2 was held from 8.07 GB free and then released, with the 2-minute gap. The profile `O\prof-o2a` started clean. The run used all 140 jars plus `P1-preview\webcraft-awt-standins.jar` (`seeded 141 jars`). The watcher reported `command exited rc=0` after 638 s.
- Logs: `O\logs\o2a.stdout`, the full CDP Console in `O\logs\o2a.console.log`, steps in `O\logs\o2a.repl.txt`, and screenshots in `O\shots\o2a-*.png`.
- Console:
  - Line 1311 (42.8 s) now reads `[OPT1] engine Gson.toJson(JsonElement) for mods answered by JsonElement.toString with Gson html-safe escapes (first value false)`.
  - The `engine has no com.google.gson.Gson.toJson` line is gone.
  - At the F5 start (360.0 s): `[OPT1] options.txt: 251 lines, 1 empty values`, and the only empty key is `lastServer`. Desktop also writes `lastServer:` empty when no server has been joined, and that line is not a codec line.
  - `Error parsing option value` appears 0 times in the whole run.
- Steps: the lobby, then the gear, the FOV slider, Video Settings, GUI Scale and Render Distance, Done and Escape (T21's click path).
  - Live values before F5: `fov 92, guiScale 1, renderDistance 6`. The defaults at start were `70 / 0 / 4`.
  - Live values after F5: `fov 92, guiScale 1, renderDistance 6`.
- Raw `mc:/options.txt`, read from localStorage and dumped through the Console:
  - The file before F5 (40 s after Escape) is `O\logs\o2a-options-before-f5.txt`. It has 252 lines and 8365 chars, and the only empty value is `lastServer:`.
  - The file after F5 (the re-start's own save) is `O\logs\o2a-options-after-f5.txt`. It is byte-identical to the file before F5: both have sha256 `F04EC62D7F8B581BC77B6667739071B3AD4C0EC2172C06BE2113DE84580BC311`.
  - Sample lines, the same before and after F5: `version:5023`, `ao:false`, `enableVsync:false`, `fov:0.55`, `guiScale:1`, `maxFps:260`, `renderDistance:6`, `simulationDistance:5`, `lang:en_us`, `preferredGraphicsBackend:"default"`, `inactivityFpsLimit:"minimized"`.
  - `fov:0.55` is desktop's encoding: the FOV codec stores (92-70)/40. Strings are JSON-quoted as on desktop.

**Result: pass.** Codec options are saved with real values, and FOV, GUI Scale and Render Distance held after F5.

## 5. For the next Desktop build

Add `OPT2-options-still-empty\recipes` after `OPT1-empty-options\recipes`, at the end of the line as in `O\tools\build_test.py`. Both plain and Lithium builds use the same translator text. Only the Lithium build was checked here.

## 6. Not done / risks

- The plain (non-Lithium) page was not built or run. The anchors are OPT1's own inserted text, which is identical in both lines.
- OPT1-331's `(saved to localStorage ...)` line did not print in o2a. The `setItem` wrapper is evidently not the path `OptionsStorage` uses to write, but the stored values above prove the save. That line is only a diagnostic.
- OPT1's known shortcuts stay as they are: a `JsonNull` member inside an object is kept, and NaN is written where desktop would throw. No vanilla option codec produces either.
