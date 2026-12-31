# CK1: test checklists fixed (R2 review F1, F7, F12, I1, I4, section 4)

Written 2026-12-28 about 12:53 PM PST (item it_1d1ee351). Offline only: no browser, no CDP, no test Chrome, no InitTest. Only the two checklists below were edited; originals kept as `.orig.txt` next to each.

Files:
- `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\v31-preview-b93-32-WHAT-TO-TEST.txt` (orig: `...WHAT-TO-TEST.orig.txt`)
- `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\v31-preview-b93-33-WHAT-TO-TEST-draft.txt` (orig: `...draft.orig.txt`)
- Diffs: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CK1-checklists\b93-32.diff`, `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CK1-checklists\b93-33-draft.diff` (also inline below)

## What changed

1. **F1 (both files).** Removed "clear site data first (empty storage)". Added a WARNING line (never clear site data in the normal profile; file:// pages share one storage) and two safe cold-start routes: (A) delete only IndexedDB `minecraft_web263_mxcache` in DevTools > Application > Storage > IndexedDB > Delete database, with other Webcraft tabs closed, before starting the game, then close DevTools and F5; or (B) a separate Chrome profile ("Add" > "Continue without an account").
   - Name checked in `S35-cache-tag\HANDOVER.md:8` and in the page source: `let ao="minecraft_web263_mxcache"` in `B33S\src\b33L\jvm_js_translator.js` and the same string in `B32\src\b32L\jvm_js_translator.js`. The only other `indexedDB.open` in the page is `webcraft_ota_v1`, which the steps leave alone.
   - Closing other Webcraft tabs matters: an open connection blocks the delete. DevTools is closed before timing because S17 measured about 14 s of DevTools overhead.
2. **F7 (b93-33 draft).** The `fit Mojang's bodies` row now uses the real Console text (`[mods] Mixins into ... fit Mojang's bodies`, from the translator). 0 expected only for NoiseBasedChunkGenerator (zfastnoise, FB2 section 0) and SectionCompiler, ParticleGroup, ClientLevel (FB3 `F\ports`). LivingEntity, ServerLevel (Lithium no_air_counting), ChunkMap (debugify) still show (FB2: "keep falling back exactly as in b93-32" until the engine build), and so does EntityRenderDispatcher (FB3 `ports-erd` waits for the engine build). A class showing that did not show on b93-32 is a finding.
3. **F12.** Draft: "Faster start" heading replaced by "Start-up changes (speed not measured yet; your times are the test)", "270 fewer" and the S35 credit dropped, a note that the first start is cold anyway; step 2 "F5 should be clearly faster" replaced by: write cold and F5 next to b93-32's, 5-11 s run-to-run noise so two runs each, copy the `[S14] compile cache` lines after F5. b93-32: step 1 now also times F5 and copies the `[S14] compile cache` lines, as the baseline (review section 4 step 1).
4. **I1/I4 (draft).** Step 2 asks for the `[CMP2] ... analyzed plugin matched (SODIUM_PREFIXED_WRITER=true/false)` value on cold start and F5; they must match, a difference is a finding. The Console row says any `[CMP2] ... bytes differ` line is a finding. Both strings checked in the b33L translator.
5. **Section 4 (draft).** New "If something fails" section in plain words: what to copy and say for no lobby/new error, lobby freeze or FPS drop, slow start (`[sync XHR]` lines), F5-only problems (weave cache, with the two flag values), Settings/OneConfig after F5, server disconnect/Ticking entity/blocks/chunks, and the proxy. It lists what to report only; the back-out choices stay with the team.

Nothing else in either checklist was changed.

## Diff: b93-32

``` diff
diff --git "a/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B32-b93-32-build\\v31-preview-b93-32-WHAT-TO-TEST.orig.txt" "b/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B32-b93-32-build\\v31-preview-b93-32-WHAT-TO-TEST.txt"
index 4257cd2..8a440cd 100644
--- "a/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B32-b93-32-build\\v31-preview-b93-32-WHAT-TO-TEST.orig.txt"
+++ "b/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B32-b93-32-build\\v31-preview-b93-32-WHAT-TO-TEST.txt"
@@ -21,12 +21,34 @@ What is new since b93-31 (one change only)
   faster than b93-31). Whether it is faster in the browser is what we need
   you to see.
 
+WARNING: never use "Clear site data" (or clear cookies/storage for files)
+in your normal Chrome profile. All Webcraft files you open from disk share
+one storage, so it can wipe the worlds, settings and proxy key of every
+Webcraft page, including the ones on your Desktop.
+
+How to get a cold start safely (pick one):
+  A. Delete only the weave cache:
+     1. Close every other Webcraft tab.
+     2. Open the Lithium file. Do not start the game yet.
+     3. Press F12. Open the "Application" tab (if you don't see it, click
+        ">>" at the top of DevTools).
+     4. On the left, under "Storage", open "IndexedDB".
+     5. Click "minecraft_web263_mxcache". Click "Delete database" on the
+        right. Delete nothing else.
+     6. Close DevTools (it slows the start), press F5, then start the game.
+  B. Or use a separate Chrome profile: click your profile picture at the
+     top right of Chrome -> "Add" -> "Continue without an account", and
+     open the file in that window. It starts empty.
+
 Please try
-1. Cold start: clear site data first (empty storage), then start the Lithium
-   file. Time it from opening the file to the OneClient lobby.
-   Write down the time. b93-31's time on your PC, if you have it, is the
-   one to compare with. It should reach the lobby on WebGPU, with no reload
-   into WebGL2 and no "Resource reload failed" error.
+1. Cold start: do A or B above, then start the Lithium file. Time it from
+   opening the file to the OneClient lobby. Write down the time. b93-31's
+   time on your PC, if you have it, is the one to compare with. Then press
+   F5 in the lobby and time again until the lobby is back. Write down both
+   times (cold and F5), and copy the "[S14] compile cache" lines from the
+   Console after F5. These are the numbers b93-33 will be compared with.
+   It should reach the lobby on WebGPU, with no reload into WebGL2 and no
+   "Resource reload failed" error.
 2. Settings and OneConfig after F5:
    - In the lobby click Settings; Options must open.
    - Change FOV, GUI scale and render distance. Press F5. After the game is

```

## Diff: b93-33 draft

``` diff
diff --git "a/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B33S-b93-33-stage\\v31-preview-b93-33-WHAT-TO-TEST-draft.orig.txt" "b/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B33S-b93-33-stage\\v31-preview-b93-33-WHAT-TO-TEST-draft.txt"
index 6202893..ab3841b 100644
--- "a/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B33S-b93-33-stage\\v31-preview-b93-33-WHAT-TO-TEST-draft.orig.txt"
+++ "b/C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B33S-b93-33-stage\\v31-preview-b93-33-WHAT-TO-TEST-draft.txt"
@@ -11,11 +11,12 @@ started this build in a browser yet. Keep the Webcraft tab in front while
 it starts; a background tab starts much slower.
 
 What is new since b93-32
-- Faster start: nested mod jars unpack in the fast (wasm) unzipper (645/646),
-  hooked-method listener lookups are reused (620), String.replace results
-  are remembered (633), 270 fewer re-weaves on a warm start (650), and the
-  weave cache is no longer thrown away by recipes that cannot change woven
-  classes (S35 cache key).
+- Start-up changes (speed not measured yet; your times are the test):
+  nested mod jars unpack in the wasm unzipper (645/646), hooked-method
+  listener lookups are reused (620), String.replace results are remembered
+  (633), fewer re-weaves on a warm start (650), and a new weave-cache key
+  (S35). This build's first start is cold anyway, so do not expect the
+  first start to be faster.
 - Mods: Fabric model-loading reload hooks (FB4), Fabric protocol-api and
   Architectury break hooks (INJ1), Lithium/debugify/zfastnoise server mixins
   (FB2), SectionCompiler/ParticleGroup/ClientLevel render mixins (FB3), and
@@ -26,16 +27,42 @@ What is new since b93-32
   and FB3 (LivingEntity/ServerLevel/ChunkMap bodies, EntityRenderDispatcher
   mod boats), FB5 and S34's mod-scan unzip fix.
 
+WARNING: never use "Clear site data" (or clear cookies/storage for files)
+in your normal Chrome profile. All Webcraft files you open from disk share
+one storage, so it can wipe the worlds, settings and proxy key of every
+Webcraft page, including the ones on your Desktop.
+
+How to get a cold start safely (pick one):
+  A. Delete only the weave cache:
+     1. Close every other Webcraft tab.
+     2. Open the Lithium file. Do not start the game yet.
+     3. Press F12. Open the "Application" tab (if you don't see it, click
+        ">>" at the top of DevTools).
+     4. On the left, under "Storage", open "IndexedDB".
+     5. Click "minecraft_web263_mxcache". Click "Delete database" on the
+        right. Delete nothing else.
+     6. Close DevTools (it slows the start), press F5, then start the game.
+  B. Or use a separate Chrome profile: click your profile picture at the
+     top right of Chrome -> "Add" -> "Continue without an account", and
+     open the file in that window. It starts empty.
+
 Please try
-1. Cold start and the loading-screen countdown: clear site data first
-   (empty storage), then open the Lithium file. Watch the loading box: under
+1. Cold start and the loading-screen countdown: do A or B above, then open
+   the Lithium file. Watch the loading box: under
    the step text it should show "about M:SS left" and count down. Write down
    the countdown shown at the start and the real time from opening the file
    to the OneClient lobby. It should reach the lobby on WebGPU, with no
    reload into WebGL2 and no "Resource reload failed".
 2. F5 timing: in the lobby press F5 and time again until the lobby is back.
-   Write both times down (cold and F5). F5 should be clearly faster than
-   cold, and faster than b93-32's F5.
+   Write both times down (cold and F5) next to b93-32's cold and F5 times.
+   Whether it is faster is what we are measuring; one run can vary by
+   5-11 s, so two runs of each are better. Also note:
+   - the "[S14] compile cache" lines after F5 (copy them; on b93-33 the
+     reused count should be higher than on b93-32's F5);
+   - the "[CMP2] ... Polydium... analyzed plugin matched
+     (SODIUM_PREFIXED_WRITER=true/false)" value on the cold start AND on
+     F5. The two values must be the same. If they differ, that is a
+     finding: copy both lines.
 3. Settings after F5: click Settings; Options must open. Change FOV, GUI
    scale and render distance. Press F5. After the game is back, check they
    stayed. Right Shift must open OneConfig. (If the PolyPlus card "Where to
@@ -58,16 +85,42 @@ Console lines to look for (F12 -> Console, type the tag in the filter box)
 - [CMP1] zip inflate / [CMP1] wasm inflate   once each
 - [S32] hooked-method wrapper                once per page or worker
 - [S33] String.replace(char,char)            once per page or worker
-- [CMP2] <plugin>: analyzed plugin matched   once per plugin; a line saying
-                                             "bytes differ" is a finding
+- [CMP2] <plugin>: analyzed plugin matched   once per plugin; any "[CMP2]
+                                             ... bytes differ" line is a
+                                             finding: copy it
 - [net] NET2 URLConnection GET ... -> HTTP 200   for OneConfig sounds;
                                              count lines ending "[sync XHR]"
 - "Offline sandbox"                          should show 0 times
-- "fit Mojang's bodies" for Lithium no_air_counting / debugify / zfastnoise /
-  SectionCompiler / ParticleGroup / ClientLevel   should show 0 times
+- "[mods] Mixins into ... fit Mojang's bodies" lines:
+    NoiseBasedChunkGenerator (zfastnoise), SectionCompiler, ParticleGroup,
+    ClientLevel                              should show 0 times
+    LivingEntity, ServerLevel (Lithium no_air_counting), ChunkMap
+    (debugify), EntityRenderDispatcher       still show, as in b93-32;
+                                             fixed only in the engine build
+    any class that shows here but not on b93-32 is a finding
 - [S29], [S26], [S27], [S28]                 once each (as in b93-32)
 - [S3-leaf] SUSPEND                          0 times
 
+If something fails (stop at the first failure and tell us)
+- No lobby, or a new red error at start that b93-32 did not have: copy
+  the first red error line and the 20 lines above it. Say which file
+  (Lithium or plain) and whether it was the cold start or F5.
+- The lobby freezes for more than 2 seconds after it appears, or FPS is
+  clearly lower than b93-32 in the lobby: say how long the freeze was and
+  the FPS you saw on both builds.
+- Start-up seems stuck or much slower: count the Console lines ending in
+  "[sync XHR]" before the lobby and copy them.
+- Something is wrong only after F5 (an error, a missing texture, a mod
+  acting differently) but was fine on the cold start: tell us exactly
+  that. It points at the weave cache. Include the two
+  SODIUM_PREFIXED_WRITER values.
+- Settings or OneConfig fail after F5: say which step failed. It worked on
+  b93-32.
+- On the server: a disconnect or "Ticking entity" error, copy the whole
+  error; also say if breaking blocks or chunks loading looks wrong.
+- Proxy (step 5): if joining fails only while the proxy is set, or
+  "Reconnecting to PolyPlus" repeats, copy those lines.
+
 Notes (same as b93-32)
 - If you close the "Prefer vanilla Minecraft?" card with its X, it does not
   come back after F5.

```

## Not done / risks

- Older checklists on JJ's Desktop still say "clear site data": `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-7` through `b93-15-WHAT-TO-TEST.txt`. They were outside this item, so I did not edit them. JJ should not follow them.
- The DevTools steps follow current Chrome menu names (Application > Storage > IndexedDB > "Delete database"). I did not open Chrome to check them, because JJ is online.
- Whether `[S14]` prints a "reused" count in its reason text was not checked; the sheet asks JJ to copy the whole lines.