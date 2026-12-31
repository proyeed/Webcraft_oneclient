# OPT1: empty option values in options.txt (item it_49da9c5f)

Written 2026-12-27, about 3:45 PM PST. `O` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\OPT1-empty-options`. Code-only: no browser run, nothing on the Desktop.

## 1. Answer: the file as stored is empty, and the writer made it so

The read path is fine. Every save since saving started to work (C8's 102) wrote `key:` with no value for every codec-backed option (`OptionInstance`).

Evidence:
- JJ's b93-15-lithium log, line 607 (b93-7-lithium log, line 2942), right after the load errors: `[mods] The engine has no com.google.gson.Gson.toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String; for mods (asked by net/minecraft/client/Options$3.lambda$process$1)`.
- `Options$3` is the save `FieldAccess`. It runs in JS, because mods add mixins to `Options.save` (S5-160 keeps its `val$writer` on the JS side, line 606). Its `process(String, OptionInstance)` lambda does `writePrefix(key); writer.println(GSON.toJson(jsonElement))`.
- `Options.GSON` is an engine object. The engine table (`S8-b93-one-reload\eng93\p-engine-table.bin`) has no `com/google/gson/Gson` class at all: only `JsonArray`, `JsonElement`, `JsonNull`, `JsonObject`, `JsonPrimitive`, `JsonDeserializer` (`O\tools\eng_methods.py`). So the call reaches the translator's lacks branch, then the stub return `Ta(...)`, which returns `""` for a `String` return type. The line becomes `fov:`.
- Only codec options take that path. `lang`, key bindings, `resourcePacks` and the other non-codec lines are written by other code (Webcraft's `writeListOfStrings` runs in the engine), so they kept their values. This matches S8-213's `6 resource pack(s)` at page open and the error list, which names only codec options.
- On the next start, vanilla `Options.load` reads `fov:` as `""`, turns it into `"\"\""`, and the codec fails: `Error parsing option value  for option FOV: Not a number: ""` (two spaces, because the value is empty). Vanilla then keeps the default. No other "engine has no" line names a reader method (the only other one in both logs is `GameConfig$QuickPlayData.isEnabled`).
- Clean profiles never showed the errors because they had no file to read. The empty file is written again on every start, because a save runs during start-up (line 607 comes right after the load).

Storage: `OptionsStorage` (`S8-b93-one-reload\src93\OptionsStorage.java`) stores the text unchanged in localStorage `mc:/options.txt`. It does not cause the problem.

## 2. Fix (real port, nothing switched off)

| recipe | file | what it does |
|---|---|---|
| 330a `OPT1-330a-resolver-gson-tojson` | `O\recipes\330-OPT1-gson-tojson-jsonelement.json` (jvm:js_translator.js) | In the inline-cache resolver, after P90-197's zip view and before the lacks line: `t._wcGsonGap(n, r.name, sig)` answers engine `Gson.toJson(JsonElement)`. |
| 330b `OPT1-330b-stubreturn-gson-tojson` | same file | Adds translator method `_wcGsonGap` and asks it first in `_stubReturn` (interpreter, method-handle and lambda paths). Applies after 197b. |
| 331 `OPT1-331-options-line` | `O\recipes\331-OPT1-options-line.json` (boot:4, before S8-213) | Prints `[OPT1] options.txt: N lines, M empty values (localStorage mc:/options.txt at page open)`, and on each save `(... saved to localStorage mc:/options.txt)`. When M > 0 it also prints `[OPT1] empty keys: ...` (the first 12). It wraps `Storage.prototype.setItem` for that key only and passes the value through unchanged. |

Generator: `O\tools\mk330.py`, which also writes `O\tools\gap.js` (the exact inserted text, used by the tests).

**How `_wcGsonGap` answers.** It only handles the signature `toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String;` on an engine object of class `com/google/gson/Gson`. Every other call goes on to the old path unchanged.
- The answer is the engine's own `JsonElement.toString()`, which is in the engine table. It writes the same tokens as Gson's `Streams.write`. Then the code applies `new Gson()`'s html-safe escapes (`<>&='` become `\u003c` and so on), which can only occur inside string literals.
- A null element gives `null`, as in Gson.
- If `toString` is missing on the engine, primitives are written from `getAsString`/`isString`. Arrays and objects then throw `IllegalStateException`, so the save fails visibly instead of writing an empty value.
- The first use logs one line: `[OPT1] engine Gson.toJson(JsonElement) for mods answered by JsonElement.toString with Gson html-safe escapes (first value ...)`.

No mixin, option or mod was dropped, and no value is forced. Old empty lines need no special code: the first load after the fix logs the vanilla errors once and keeps each default, exactly as desktop does with such a file. The save that follows in the same start-up writes real values, so from the second start on there are 0 errors and settings persist.

## 3. Checks

- **Scratch builds** of b93-15's two lines plus `O\recipes`, with `REAPPLY_TAG_MODE=jvm` and `B93_EXTRA_PORTS=<P1>\ports;<NET1>\ports`. Script: `O\tools\build_scratch.ps1`. Free memory before the build was 15.08 GB.

| | plain `O\scratch\o1` | Lithium `O\scratch\o1L` |
|---|---|---|
| file | `webcraft-opt1-scratch.html`, 135,151,797 bytes, sha256 `B330577444BA6067C93A3B8DAB7D7DC550CF4AD7BD35F35EA27E109CEC9D1FF7` | `webcraft-opt1-scratch-lithium.html`, 135,151,793 bytes, sha256 `6EB400D4EB4DC903AD368E529FF1E8F3808A8CDD68E5907C1C2B1CB56A9A805E` |
| recipes ok / FAIL / skip | 202 / **0** / 1 (`S1-023`, as in b93-15; b93-15's 199 + 330a, 330b, 331, all `exact x1`) | 202 / **0** / 1 |
| ports | 645 | 645 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| cache tag | `wc-f319c5fd49` (new, because of the jvm recipe) | `wc-a800b66585` |

- **Built-file test** `O\tools\t330built.js` on `O\scratch\x1L` (the extracted Lithium build): ALL PASS, 7 of 7 (`O\t330built-x1L.txt`). The inserted text matches `gap.js` x1; the resolver asks before the lacks line; the `[OPT1]` wrapper sits before S8-213; slot 4 parses. `node --check` on the built translator: rc 0.
- **Offline round-trip test** `O\tools\t330.js`: ALL PASS, 62 of 62 (`O\tools\t330.txt`). Reference values come from the engine's own Gson bytecode (`B8-b93\eng93\engine-classes`) run on the JDK 25 here, via `O\tools\java\GsonRef.java`, which writes `ref.json`.
  - Guards: other Gson methods, other classes and non-engine receivers are not answered.
  - 19 cases (booleans, int/long/float/double including `1.0E-5`, enum-like strings, `<>&='`, quotes, backslash, tab, newline, `\u2028`, control characters, non-ASCII, empty string, an array, an object): each answer equals desktop `new Gson().toJson(el)`, on both the main path and the fallback path.
  - Round trip: an options.txt with 13 empty codec keys plus 4 non-codec lines gives `[OPT1] options.txt: 17 lines, 13 empty values (...)`. A desktop `Options.load` (real `JsonParser`) reads `""` for each empty key. The save through `_wcGsonGap` logs `17 lines, 0 empty values (saved ...)`. Desktop load of the saved file then gives the right bool, number or string for all 13 keys, and the non-codec lines are unchanged (`O\tools\rt-before.txt`, `rt-after.txt`).

## 4. For the next preview

- Add `OPT1-empty-options\recipes` at the end of both b93-15 lines, or after B93-16's recipes when building on b93-16. Both recipes anchor only on P90-197 and S8-213 text, which b93-16 does not touch.
- What JJ should see:
  - First start: one `[OPT1] options.txt: N lines, M empty values (localStorage mc:/options.txt at page open)` with M about 140, the old `Error parsing option value` lines one last time, then `[OPT1] engine Gson.toJson(JsonElement) ...` and `[OPT1] options.txt: N lines, 0 empty values (saved ...)`.
  - The line `The engine has no com.google.gson.Gson.toJson(...)` should be gone.
  - After F5: M = 0 and no `Error parsing option value` lines. FOV, GUI Scale, Render Distance and the rest stay as set.

## 5. Not done / risks

- No browser run (JJ is online). Not seen live: that engine `JsonElement.toString()` is reachable through `invokeVirtual` on the real engine object (it is in the engine table; the fallback covers primitives if not).
- Two known differences from desktop are noted as a `shortcut:` comment in `O\tools\mk330.py`. A `JsonNull` member inside a `JsonObject` is kept (`new Gson()` drops it), and NaN/Infinity are written where desktop would throw. No vanilla option codec produces either.
- Only `toJson(JsonElement)` is answered. Other Gson overloads on the engine object (for example `toJson(JsonElement, Appendable)`) still go to the stub, but none appears in either log.
- No preview was made for the Desktop. The scratch HTMLs in `O\scratch` can be deleted.
