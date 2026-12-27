# A12: b88-2 stays blank after F5 (static only)

## Fix recipe for b88-3 (read this first)

`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A12-b88-2-blank\191-A12-zip-entries-enum.beta88.json`
(recipe number 191; it does not clash with 160-162, 170, 180-182 or A11's 190.)

- Target: `jvm:js_translator.js`, three entries. Each anchor occurs exactly once in the b88-2 translator. Applied together they pass `node --check` (rc 0, run through KiroCrew.exe as Node).
- `A12-191-zip-entries-js-enum-list` and `A12-191-zip-entries-js-enum`: when mod code calls `ZipFile.entries()` on an engine ZipFile, the zip view (recipe 12 `b3-zip-view-methods`) now returns a translator Enumeration over a plain JS array of the entries it built. This is the same object shape the translator already uses for its own Enumerations. Before, it returned `Collections.enumeration(<engine ArrayList>)`. `stream()`, `size()`, `getEntry()` and `getInputStream()` are unchanged.
- `A12-191-npe-names-owner`: a virtual call on null now says which class the call was made on, for example `Cannot invoke java/util/zip/ZipEntry.isDirectory()Z on null`. Only the message text changes. If b88-3 is still blank, that Console line shows which object was null without guessing.
- Nothing is switched off, stubbed or left out. Quick Pack's hook still runs.
- Owner: this item. The in-world task's folder-pack code is not involved.

How sure I am: the culprit's **path** is proven statically (below). Why the element comes back null is the best explanation I can reach statically, not a proven fact. If b88-3 still shows the error, the new message from `npe-names-owner` names the class, and the fallback is to drop the one b88-2-only port named below. Dropping it would undo a real port, so it should only be a test step.

## What JJ's Console and recording show

Screenshots (`...\uploads\090aa77b...png`, `...\uploads\82d12ee8...png`) and the 3:15 screen recording (`...\uploads\a93dc0cf..._Recording_2026-12-26_162918.mp4`). I pulled 1 frame every 2 s with Medal's own ffmpeg (`C:\Users\JJ\AppData\Local\Medal\recorder-2651.4580.1\ffmpeg7.exe`). The frames are in `frames\` (f001-f098, contact sheets `sheet01-04.png`, and 2 fps around the black switch in `frames\dense\`).

| Time in video | Screen | Console |
|---|---|---|
| 0:00-1:20 (frames 1-40) | Red Mojang screen, "Starting" | Engine and mod start lines, E-032 field-init lines, many `[WARN] minecraft - Missing sprite` lines, some red stack blocks (mixin load failures) |
| 1:20-1:50 (frames 41-55) | Red Mojang screen, "Compiling", bar about 1/3 | `[26.3-offline] warm-boot mod engine ...` / mod engine lines |
| 1:50-2:40 (frames 56-80) | Mojang screen, then the black OneClient loader with a blue bar | `[mod-loader] Mixins of ... failed: IllegalClassLoadError ...` (Polydium, ModernFix accessors, known), `[mods] A4: field initializer ... NullPointerException`, `[mods] Applied source compatibility port: ...` |
| 3:02-3:06 (frames 91-93) | OneClient loader, bar at 2/3 | `[mod:OneConfig/Search] Rebuilt corpus ...`, `[mod:PolyPlus/Lobby] Lobby reveal: Wave`, `PolyPlus: startup screen reader ...`, `Soft-stubbing unknown class: java/awt/Cursor, ArabicShaping, UCharacter` |
| 3:08 (frame 94) onward | Black page (the loader is gone) | `[ERROR] minecraft - Reload listener org.embeddedt.modernfix.util.NamedPreparableResourceListener failed`, then `CompletionException: NullPointerException: Cannot invoke isDirectory()Z on null`, then `[ERROR] 26.3-web - frame attempt 20 failed, continuing (presented frames stay at 19)`, `net.minecraft.ReportedException: Render Frame`, `[26.3-web] frame trap (1/5)`, then `worker READY`, `Lobby swap was left open`, `OneConfig did not start with the game; starting it now`, `PolyPlus/Legal Could not fetch the Terms of Service`, `sounds_index.json: 4869 sounds`, and `File oneconfig:sounds/... does not exist` warnings |

There is no `failed to load - restarting without it`, no `modded game failed; recovering`, and no page reload in the recording. Webcraft's boot recovery (A11 cause B) did not run. A disabled-mod list or other saved recovery state is **not** the cause.

The blank page is the first resource reload failing. Webcraft presented 19 frames, the reload completed with an error, and every later frame throws `Render Frame`.

## Reading the stack

- The `Throwable$FakeClass.fakeMethod(Throwable.java:N)` lines are wasm code offsets (runtime.js `getStack` parses `wasm-function[..]:0x..` and prints the number). For example 34271238 = 0x20AF006, the exception constructor next to `wasm-function[165252]:0x20af00f`. JS frames are dropped, so the trace cannot name the mod method.
- The message text tells the call site apart. The translator writes `Cannot invoke <name><desc> on null` with no class name in only two places: the inline-cache virtual call `Aa` (for a call on a class, not an interface) and the `invokeVirtual` helper. So mod (translated) code made a **virtual** call to `isDirectory()Z` on null. That rules out `Files.isDirectory` (static), which Webcraft's bridge answers without throwing.
- The failing listener is named `NamedPreparableResourceListener` because b88-2 turned ModernFix `measure_time` back on (`09-U1-20-B4` port of `ModernFixEarlyConfig` plus the new `ProfiledReloadInstanceMixin` port). In b88 it was forced off, so this name could not appear. The wrapper only forwards `reload`, `prepareSharedState` and `getName`, so it hides the real listener's class in Webcraft's `Reload listener {} failed` line. This explains the name. It does not cause the NPE.

## b88 → b88-2 diff, and why it points to Quick Pack

Recipes: b88-2 has 27 recipe ids that b88 lacks (S5-160 ×3, the U1 set, M1, A8; see the A11 notes). The script check `tools\a12_freenames.py` found no undefined names. None of these recipes touches `isDirectory`, ZipFile, or pack folders.

Ports: b88 loaded 289 ported classes, b88-2 loads 571 (full list `ports-diff.txt`). I listed every class in the 140 jars that makes a virtual `isDirectory()Z` call (`isdirectory-callers.txt`), then crossed it with the b88-2-only ports and the reload path:

1. **Quick Pack `me/drex/quickpack/mixin/FileResourcesSupplierMixin`**, NEW in b88-2 (`p3\ports\09-U1-20-B4\20-B4.json`, "file trees on 26.3 FileResourcesSupplier.openResources (26.2 openFull)"). In b88 its target `openFull` does not exist in 26.3, so it never ran. In b88-2 it runs every time a zip pack is opened. It calls `SharedZipFileAccess.getOrCreateZipFile()` and then `QuickPack.initializeFileTrees(ZipFile, List)`. That method loops `zip.entries()` and calls `ZipEntry.isDirectory()` on each `nextElement()` (bytecode offset 140) with no null check. This is the only b88-2-new code on the pack-open path with an unguarded virtual `isDirectory()`. **Top suspect.**
2. Respackopts `PackRepositoryMixin` (changed in b88-2): only the primary-pack accessor name changed. It uses `Path`, not `isDirectory`. Ruled out.
3. Simple Voice Chat `VoiceChatResourcePack` (new): it uses `Files.isDirectory`, which is static. Ruled out.
4. PolyPlus `PackFiles`, `FlashbackReplays`, `ReplayModReplays` (A7, new in b88-2): `Files.isDirectory` only. Ruled out.
5. PolyPlus `LobbyPacks`, `CustomPanorama`: every virtual `isDirectory` call is null-guarded or on a non-null parameter. Ruled out.
6. Polydium `ZipPackIndex`: the same loop over `ZipFile.entries()`, but it is in both builds. If 191 helps Quick Pack, it helps here too.
7. ModernFix `ModernFixEarlyConfig` (changed): it calls `exists()` before `isDirectory()` on the same File, so a null File would fail on `exists()` first. Ruled out.

Why F5 and not the first start: Quick Pack's hook only runs when a **zip** pack is opened during the load. Webcraft extracts the mods' built-in resource packs into `/resourcepacks` and selects them (A11 cause A). By the F5 start they are selected for the first load, so the first reload opens zip packs and reaches Quick Pack.

Why the element is null (best static reading): the engine does not give mods `ZipFile.entries()`. Recipe 12's zip view answers it by building entries (the engine's own `getEntry()` result, or a JS `ZipEntry` when the engine has none) and putting them in `new java.util.ArrayList()`. The translator has no JS ArrayList, so that list is an engine object. It is then wrapped with `Collections.enumeration`. A JS-only ZipEntry stored in an engine list comes back as null, so `nextElement()` returns null and Quick Pack calls `isDirectory()` on it. Recipe 191 keeps the entries in a JS array and hands back a translator Enumeration, so nothing passes through the engine list.

## Recovery steps for JJ (b88-2, now)

His worlds and settings are not involved. Do not clear site data.

1. The fastest way to start: open the **first** b88 preview (`webcraft-v31-preview-b88.html`). It has neither Quick Pack's new hook nor measure_time.
2. To keep using b88-2 until b88-3 arrives: in game, open Options → Resource Packs and move the mod packs Webcraft added back to "Available". Only the zip packs Webcraft extracted from mods are involved. This needs a start that reaches the menu, so in practice use step 1.
3. Nothing in sessionStorage or localStorage needs deleting for this fault. The `minecraft.webmods.session*` / `engineTries` keys are only for the boot-recovery loop, which did not run here.

## What to send from b88-3 if it is still blank

With F12 open and Preserve log on: the first red line after `Lobby reveal: Wave`. With recipe 191 it reads `Cannot invoke <class>.<method> on null`, which names the null object's class. Also send any `[S4-140]` / `[C3-zip]` lines.

## Other notes

- A11's patch is now `190-A11-fold-mod-packs-into-first-load.beta88.patch` (renamed from 180). The text and the generator `make_a11_fold.py` were updated.
- Static only. No Webcraft browser run. Video frames were read with ffmpeg.
- Not checked: whether the engine really nulls JS objects in its ArrayList (that needs a run), whether the fuzzy-renamed U1 recipes bind the right locals, and the page-load recipes b5-cwb-f11-screen and b5-cwb-screens-props. None of these can produce a translator `isDirectory()Z` NPE inside a reload.
