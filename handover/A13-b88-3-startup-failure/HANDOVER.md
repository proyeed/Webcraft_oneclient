# A13: b88-3 says "Repeated startup failure" (static only)

## Fix recipe for b88-4 (read this first)

`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A13-b88-3-startup-failure\192-A13-engine-tries-per-page.beta88.json`
(number 192; it does not clash with 160-162, 170, 180-182, 190 or 191.)

- `A13-192-engine-tries-per-page` (`jvm:js_translator.js`): Webcraft's "mods did not start N times in a row" count is now kept per page file, under the localStorage key `minecraft.webmods.engineTries:<page path>`. A reset also deletes the old shared key `minecraft.webmods.engineTries`.
- `A13-192-boot-clear-tries-per-page` (`js_all:js_boot_main.js`): the boot script's obsolete-asset cleanup clears this page's key as well as the old one.
- Each anchor occurs exactly once in the b88-3 scripts (`p4\x-out`). Applied, both scripts pass `node --check` (rc 0).
- The 3-try safety guard stays exactly as it is. No mod is switched off.

## Steps for JJ (do this first)

1. **Just reload b88-3 once (F5).** When Webcraft showed "started without them", it also reset its failure count to 0. The next load tries all the mods again. Nothing was turned off, so there is nothing to switch back on.
2. Your worlds, settings (`mc:/options.txt`), mod list and mod configs are **not touched** by this message. It skips the mods for that one start only.
3. If it keeps happening: it shows after 3 starts in a row that never reach a menu. Every Webcraft file on your Desktop shares this count, so the blank b88-2 starts counted too. To clear it by hand: F12 → Application → Local Storage → `file://` → delete only the key `minecraft.webmods.engineTries`. Delete nothing else.

**How fast b88-3 should be with mods:** the fast start you saw was Webcraft skipping all 140 mods. With mods it slows back down to about what the b88-2 recording showed: about 1.5 minutes of "Starting"/"Compiling" on the red Mojang screen, then the OneClient loader, about 3 minutes in total before the menu. The first start of a new build can take longer than later ones because its mod cache is new. That slowdown is the mods loading, not a new fault.

## What the message is, in Webcraft's code

The source is `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js` in beta.88 (13d9d33), `engineBegin` at about line 87993:

- Each page load that starts with mods first reads `engineTries()` (localStorage `minecraft.webmods.engineTries`, `ENGINE_MAX_TRIES = 3`) and then adds 1.
- The count goes back to 0 only when:
  - the page reaches a menu: `engineTitle()`, which runs on the shell's `title` event. That event fires on the first `[26.3-web] frame ... screen=<X> overlay=-` line, so the PolyPlus lobby counts as a menu;
  - or Webcraft's own failure handling runs (isolate a mod and reload, or start vanilla).
- If the count is already 3 or more at the start of a load, Webcraft sets `site.mode="safe"`, resets the count to 0, reports "Repeated startup failure", and starts without mods **for that load only**. It writes no session and changes no mod's on/off state.

So a "failed mod start" means any load with mods that never reached a menu. That includes a page that went blank, was reloaded, or was closed before the menu.

## Why b88-3 showed it (culprit)

**Leftover count from b88-2, not a b88-3 fault (most likely).** JJ's blank b88-2 starts (A12) never reached a menu: the resource reload failed and every frame threw. Each one added 1 and nothing reset it. There were three: the first blank start, the F5 he reported, and the 4:26 recording start. All Desktop HTML files are `file://` pages, and Chrome gives them one shared localStorage, so the count was 3 when b88-3 first opened. That makes the very first b88-3 load the safe start. This fits everything JJ saw:

- it says exactly "3 times";
- it was fast (no mod compile ran at all);
- the mods were missing.

Recipe 192 stops one preview's unfinished starts from counting against the next one. Until b88-4, step 1 above is enough.

So b88-3 with mods has probably **not run yet** on JJ's PC. If it fails after he reloads, these are the suspects, in order:

1. **Recipe 191 (mine).** `ZipFile.entries()` from mod code on an engine ZipFile now returns a JS Enumeration. The entries are the same objects as before (the engine's `getEntry` result, or a JS ZipEntry), so callers see the same elements, now non-null. Webcraft's mod loader reads jars with its own `scanZipDirectory` on the raw bytes, not through ZipFile, so the loader's own jar reading is not affected. Remaining risk: a mod that opens a **JarFile**, casts entries to `JarEntry` and gets a JS `ZipEntry`. That risk existed before 191, but 191 now hands over non-null values where the old path gave nulls. The tell is `ClassCastException ... ZipEntry ... JarEntry`.
2. **S6-180 one-stack-capture-per-exception** (`runtime.js` decorate/take/javaerror). It changes every exception's stack handling. A fault there breaks mod start broadly. The tell is an error inside `decorateException` or `getStack`, or a `TypeError` from `runtime.js` right after a mod exception.
3. **E 070 (plugin mixins config) instead of A2's 071, plus live E030, E 095/096 and the E7 ports.** The earlier 140-jar runs kept E070 out until E7's kept meshes were ready, because it blanked the UI. The tell is `[mod-loader]` / `[E-` lines failing for PolyCompose or the GuiRenderer, or a grey/blank card rather than a failed start.
4. **S1-010 mixin-config-lenient (re-anchored).** If the new anchor is wrong, mixin configs fail to parse. The tell is `Mixins of ... failed` for many mods at once, or `mixin config` parse errors.
5. S6-181 (semaphore timed tryAcquire) and S6-182 (getfield coerce once): a hang or a wrong field value. The tell is a stall in "Compiling" with no error, or a NullPointerException in a field read right after `[S6-182]`-related lines.

## Console lines that tell these apart (please ask JJ for the saved log)

- `[mods] client N ms: ...` lines, and whether `Repeated startup failure` appears **again**. If it appears straight away on the reload, the count was not reset. Then do step 3.
- `[minecraft-web] boot: ... title ...s`: the page reached a menu, so the start counted as good.
- The first red line after `[26.3-offline] warm-boot` or `Compiling`. With 191 it names the class for a null call, for example `Cannot invoke java/util/zip/ZipEntry.isDirectory()Z on null`.
- `ClassCastException` mentioning `JarEntry` or `ZipEntry` (suspect 1).
- Errors from `runtime.js` / `decorateException` (suspect 2).
- `[mod-loader] Mixins of ... failed`, `[E-0` or `[E-` lines, and anything about PolyCompose or the GuiRenderer (suspects 3 and 4).
- `[26.3-offline] mods failed to prepare`, `modded game failed; recovering`, `<mod> failed to load - restarting without it`: Webcraft's own isolation ran and names a mod.
- `[S4-140]` / `[C3-zip]` lines: the zip view is in use.

## Not checked

Static only; no browser run. I did not re-read the E 070/095/096, E7, S6 or S1-010 recipes line by line; they are ranked from their notes and history. Recipe 192 was checked for anchors and syntax only.
