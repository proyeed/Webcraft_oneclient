# A15: b88-3 "keeps reloading and never loads" (static only)

## Fix recipe for b90-2 (read this first)

`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A15-reload-loop\196-A15-restart-chain-ends.json`
(number 196. No other recipe in `handover\` uses 196. It does not clash with 190-195.)

- All three entries target `jvm:js_translator.js`, and each is applied once.
  - `A15-196-isolation-keeps-start-count`: an automatic "restart without <mod>" **no longer resets** Webcraft's own "the mods did not start 3 times in a row" count. That count is localStorage `minecraft.webmods.engineTries`, kept per page by 192. A menu still resets it (`engineTitle`), and so do the last "start without mods" step and the safe start. The entry also prints `[mods] A15: restart N of 2 without <mod>; modded starts in a row without a menu: K`.
  - `A15-196-restart-note-age`: the one-use restart note is kept for 300 s instead of 60 s. That note is sessionStorage `minecraft.webmods.session`, and it carries `recoverTries` and the mod to skip. A note that is dropped for age now prints `[mods] A15: restart note dropped, written N s ago (limit 300 s)`.
  - `A15-196-restart-note-read-line`: Console tell only. It prints `[mods] A15: restart note read, N automatic restart(s) so far (... s old)`.
- Checked with `tools\mk196.py`. Every anchor is found exactly once, and `node --check` returns rc 0 (KiroCrew.exe as Node, with a broken-file control that returns rc 1). This holds for all three translators:
  - stock beta.90: `B90-beta90\tools\x90\jvm\js_translator.js`
  - b90-1 as built with 192-195: `B90-beta90\p1\x-out\jvm\js_translator.js`
  - b88-3: `B88-beta88\p4\x-out\jvm\js_translator.js`
- The anchors do not use the renamed globals (`nn`/`ln`, `Xo`/`lu`). That is why one file applies to both beta.88 and beta.90. Apply it after 192: 196 calls `Rs()` but does not touch the body that 192 changes.
- No mod is switched off, skipped or stubbed. The only mods held back are the ones Webcraft's own isolation already holds back: the culprit for one restart, then no mods for one start after 2 restarts, or after 3 starts in a row that never reach a menu. The real fix for the Better Screens failure is A14's 193/194, which b90-1 already has.

## Steps for JJ (to stop the loop now)

1. **Close the tab that keeps reloading.** Don't press F5 in it. The "skip this mod" note lives only in that tab.
2. Open a **new tab**. Press F12, then go to Application > Local storage > `file://`. Delete **only** these keys, where they exist:
   - `minecraft.webmods.session.fb`
   - `minecraft.webmods.engineTries`
   - any key that starts with `minecraft.webmods.engineTries:` (b90-1 keeps one per file)

   Delete nothing else. Your worlds, your settings (`options.txt`), your mod list and your mod configs are stored elsewhere, and these steps do not touch them. Session storage starts empty in a new tab, so it needs no clearing.
3. In F12, open Console > the gear icon (Console settings) and tick **"Preserve log"**. Without it, every reload wipes the lines.
4. In that same tab, open **`C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-1.html`**. Don't use b88-3 or b88-3-lithium: they lack A14's Better Screens fixes (193/194), so they fail the same way again.
5. If the screen shows "... failed to load - restarting without it" a **third** time, close the tab and send the Console lines listed below. b90-1 does not have 196 yet, so it can still loop the same way.

## Every path that reloads the page during start (b88-3, checked in code)

The positions are in the b88-3 scripts unpacked in `B88-beta88\p4\x-out` (`js_boot_main.js` and `js_translator.js` are minified, so a line plus a column is given). The Java lines are in the beta.88 source, `webcraft-b88-src\target_teavm_263\src\main\java\net\minecraft\client\web\`.

| # | Trigger | Code | Bounded by |
|---|---|---|---|
| 1 | Mod preparation fails ("Preparing mods") | `js_boot_main.js` line 17 col 55324 (`mods failed to prepare`), reload at col 55938 | `engineRecoverFromFailure` |
| 2 | `main()` throws ("Starting game with mods") | `js_boot_main.js` line 17 col 61461 (`modded game failed; recovering`), reload at col 62170 | `engineRecoverFromFailure` |
| 3 | A later boot step throws | `js_boot_main.js` line 17 col 68981 (`modded startup failed; recovering`), reload at col 68922 | `engineRecoverFromFailure` |
| 4 | **Minecraft construction fails.** This is the Better Screens case: `GameRenderer.<init>` builds its own GuiRenderer. | `WebMain.java:316` prints `[26.3-web] construction failed:`, `:335` calls `WebMods.engineHoldAndReload` (`mods\WebMods.java:9077`), which calls `engineRecoverFromFailure(String(why), 'Mod failed to load', {persistHeld:true})`. It then calls `reloadNow()` (`:5571`), and the `Reload` class (`:5591`, 6 s deadline) runs `jsReloadPage` (`:10844`). | `engineRecoverFromFailure` |
| 5 | WebGPU fails during start | `WebMain.java:317-319` / `webgpu\WebGpuBackend.java:188` prints `graphics: WebGPU failed after start ...; reloading with WebGL2`. | sessionStorage `minecraft-web.webgpuFailed`: once per tab |
| 6 | Updater, auth vault | `js_updater.js` (`location.replace`/`reload`), `inline\0.js` (`webcraft:update-reload`) | Only after a menu is shown; recipe 020 turns the updater off |
| 7 | Mods screen, world open, profile import, shader screen | `ModsScreen.java:819/1460`, `WebWorkerLifecycle.java:238`, `WebProfilePack.java:397`, `ShaderPackScreen.java:729` | Only when JJ clicks something |

Our recipes 191, 192, 180-182, 030-live, 095, 096 and 193-195 add **no** reload. A text search of every b88-3 recipe found no `reload`, `webmods.session` or `recoverTries` except in 010 (the asset-repair cleanup, once per tab) and 192.

How `engineRecoverFromFailure` is meant to stop (`js_translator.js` line 556, starting at col 382958):
- **Restart 1 and restart 2:** it finds a culprit, and other mods are left (`c.filename&&0<d.length&&v<2`). It writes the note `{set: culprit off, failedMods, recoverTries: 1+v}` and reloads. Col 384532: `return Rs(0),{action:"reload",isolated:!0...}`.
- **Third failure:** `v` = 2, so it writes `{held: ...}` and reloads. The next start reads `held` and starts without mods once. That is "starts without mods" (col 384983, `action:"vanilla"`).
- **Backstop:** every modded start adds 1 to `engineTries` (`function Rs`, col 364751). If the count is already 3 or more, the start runs without mods ("Repeated startup failure", col 375004).

## The path that loops

The cap of 2 restarts is counted **only inside the restart note**. The note is read once, at the very start of `engineBegin`, by the session reader at `js_translator.js` line 556 col 372465:
- the reader deletes the note as soon as it reads it;
- it then **silently drops** the note if it is 60 s old or more: `!(6e4<=Date.now()-i._ts)`;
- it prints nothing when it drops one.

Every restart also calls `Rs(0)` (col 384532) and sets the backstop count back to 0.

So when the next start doesn't get the note, this happens:
1. That start loads **all** mods again, with `recoverTries` = 0. Better Screens is not skipped.
2. Better Screens fails the same way in `GameRenderer.<init>` (path 4).
3. Webcraft writes a fresh note with `recoverTries: 1`, sets `engineTries` back to 0, and reloads.
4. Steps 1-3 repeat with no end. Neither the 2-restart cap nor the 3-start backstop is ever reached.

**This is the loop: `engineRecoverFromFailure`'s `return Rs(0),{action:"reload",isolated:!0` (line 556 col 384532), combined with the 60 s drop in the note reader (line 556 col 372465).** It is the same code in stock beta.90 and in b90-1 (`tools\x90` line 170 and `p1\x-out` line 556, with the same text). So b90-1 can loop the same way.

Why the note can arrive late, static reading:
- The note is stamped when the failure is handled.
- It is read only after the old page has saved and unloaded (the Java `Reload` class waits up to 6 s), Chrome has re-read the 134 MB file, and boot has reached `engineBegin`.
- Our own test runs reached `engine` at 2.8-3.9 s (`E-tools\E7-k5-console.log:6186`, `E9-d1-console.log:4339`). On JJ's PC under memory pressure, with an old page holding GBs of wasm memory, it can take much longer.
- This is **not proven**. JJ's Console decides (next section).

The other reading is that the note does arrive and every restart blames a different mod. Then the chain is bounded but long: 3 full modded starts of about 3 minutes each, then one start without mods. If JJ presses F5 after that, the whole chain starts over, because the note has been used up. That also feels like "keeps reloading". 196 shortens neither reading's isolation, but it makes the first reading impossible: once 3 modded starts in a row have not reached a menu, the 4th start runs without mods, as the backstop already intends.

## Console lines that tell the loop apart (tick "Preserve log" first)

- **Before each reload**, one of these:
  - `[26.3-web] construction failed: <class> msg=...` followed by `[26.3-web] cause0 ...` (path 4, Better Screens);
  - `[26.3-offline] modded game failed; recovering so game still loads` (path 2);
  - `[26.3-offline] mods failed to prepare; continuing without broken mods` (path 1);
  - `[26.3-offline] modded startup failed; recovering` (path 3);
  - `[26.3-web] graphics: WebGPU failed after start (...); reloading with WebGL2` (path 5, once per tab).
- **What the screen says:**
  - `<mod> failed to load - restarting without it...` is a restart (1 or 2);
  - `... restarting without broken mods...` is the final step, and the next start runs without mods.
- **After the reload**, the line `[mods] client N ms: parts are here, K mod file(s)`:
  - **K is the full count again, and the same mod is named as the culprit again:** the note was lost. This is the endless loop.
  - **K is one lower, and a different mod is named:** the note arrived. This is the bounded chain.
- `Repeated startup failure` never appears in the endless loop on b88-3 or b90-1, because every restart sets the count back to 0.
- With 196 (b90-2), you will see:
  - `[mods] A15: restart note read, N automatic restart(s) so far (S s old)`: the note arrived, and S says how slow the reload was.
  - `[mods] A15: restart note dropped, written S s ago`: the note was lost.
  - `[mods] A15: restart N of 2 without <mod>; modded starts in a row without a menu: K`.
- `[26.3-web] Reload paused. Keep this tab open. ...` means the save step of the Java `Reload` class failed. In that case the page waits for a click and does not reload by itself.

## Not checked

- This is a static reading only. No browser was run, and nothing on the Desktop was edited.
- How long JJ's reload takes before `engineBegin` is inferred, not measured. His Console lines, or 196's `s old` value, settle it.
- The new `[mods] A15:` lines and the 300 s limit are checked only for anchors and syntax.
- Risk: if the count is already 1 or 2 from earlier unfinished starts, 196 can end an isolation chain one step early, with a single start without mods. That is the backstop's existing behaviour.
