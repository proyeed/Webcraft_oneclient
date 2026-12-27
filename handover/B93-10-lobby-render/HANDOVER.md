# B93-10 (L4): PolyPlus lobby freezes, Matrix4f.set on null every frame; b93-10 + Lithium (item it_791e7ff3)

Written 2026-12-27, about 1:05 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-10-lobby-render`. Static only: no browser run. Log: `C:\Users\JJ\.kiro\crew\uploads\da07fe8c039248a2aad6ed7dac4f7f65_-1798404084279.log` (30,880 lines, b93-7-lithium).

## 1. The null, with evidence

**The null field is PolyPlus's `polyplus$bobPose` (a static `org.joml.Matrix4f`) of `MixinPauseRenderer`.** Webcraft's port keeps it in the holder class `webcraft/compat/statics/MixinPauseRenderer`, and that class ships only inside `webcraft-awt-standins.jar`. **JJ's mod list has no such jar.**

1. **Who calls `Matrix4f.set(Matrix4fc)`.** `B\tools\m4set.py` (constant-pool scan):
   - PolyPlus 2.4.1 and PolyTime 1.3.4 together have exactly one class with that call: `org/polyfrost/polyplus/mixin/client/pause/MixinPauseRenderer`.
   - Its bytecode (`javap -c`): `getstatic polyplus$bobPose:Lorg/joml/Matrix4f;` -> `PoseStack$Pose.pose()` -> `invokevirtual org/joml/Matrix4f.set(Lorg/joml/Matrix4fc;)` (offsets 0-10). The field is set only in its `static {}` (`new Matrix4f`, `putstatic`).
2. **Where Webcraft's port puts it.** The built translator's port list has `PolyPlus: pause-screen bob matrices live in a holder class (static initializer of a mixin on an early-defined class never runs ...)`. The holder `webcraft/compat/statics/MixinPauseRenderer` (`javap`: `public static final Matrix4f polyplus$bobPose; static {}`) is one of the 43 classes of `handover\P1-preview\webcraft-awt-standins.jar` (sha256 `2DEB14B3029B80999A48E4AFF92242579CECD7426FE9DAF98408D686C4B760BF`, 73,592 bytes). The jar also holds `webcraft/compat/PolyPlusStatics`, the other `webcraft/compat/statics/*` holders, `webcraft/render/OutputTargets`, `webcraft/input/GlfwKeys`, and the `java/awt` and `java/text` stand-ins PolyCompose uses.
3. **JJ's log:**
   - The crash report's `Fabric Mods:` list (lines 4188-4560, 93 top-level mods) has no `webcraft_awt_standins`. The jar's `fabric.mod.json` id is `webcraft_awt_standins`.
   - Line 2975: `Soft-stubbing unknown class: webcraft/compat/statics/PackFolderRepositorySourceMixin`.
   - Line 3684: `Soft-stubbing unknown class: webcraft/compat/PolyPlusStatics`.
   - Line **4137**: `Soft-stubbing unknown class: webcraft/compat/statics/MixinPauseRenderer`. A soft stub has no `static {}`, so `polyplus$bobPose` stays null.
   - Line **4161**: `frame attempt 22 failed`, then `Caused by: ... Matrix4f.set ... on null` (4564), on every frame after.
4. **The same failure was seen before, without the jar.**
   - R010's runs r2-r8 were seeded with 140 jars and no stand-ins jar (`R010-v29-switchoffs\HANDOVER.md` line 76: "The cause was the missing 141st jar").
   - `R010\logs\r7.console.log`: line 6693 `frame attempt 15 failed`, 7102 `Suspected Mods: PolyPlus (polyplus), PolyTime (polytime)`, 7103 `Caused by: java.lang.NullPointerException: Cannot invoke org/joml/Matrix4f.set(...) on null`. That is 404 failed frames and 402 `Lobby swap was left open` lines, the same as JJ's.
   - Every run with the jar reached a drawn, moving lobby, with 0 of each line: CHK-b90-5 chk5, R010 r10, P90-4 r1-r4b.
5. **PolyTime** is named only by the crash report's suspected-mods guess. The 26.3 wasm stack frames are `Throwable$FakeClass.fakeMethod`. No PolyTime class calls `Matrix4f.set(Matrix4fc)`.

**Is the pruned `polyplus$hideLobbyHand` the null?** No.
- It is an `@Inject(HEAD, cancellable)` on `GameRenderer.renderItemInHand` that cancels the hand while the lobby terrain shows. It touches no `Matrix4f`.
- The built translator runs it on the native 26.3 method through recipe 094 (A6: `GameRenderer.renderItemInHand keeps the native body; handlers on it: PolyPlus polyplus$hideLobbyHand (HEAD, cancellable)`).
- In the lobby scene, the worst a missing hand hook can do is draw the first-person hand. P1-pruned-injectors owns the real port.
- `MixinConnectScreen`'s 3 pruned injectors are for server connecting, not frame drawing.

The second page in the log reads `graphics: WebGL2 - WebGL2 forced after a WebGPU failure earlier in this tab (frames failing: net.minecraft.ReportedException: Render Frame)` (line 2586). That earlier WebGPU page failed on the same frames. Webcraft switching to WebGL2 is its own fallback for failing frames, so the WebGPU switch is a consequence of this null, not a second cause.

## 2. Fix: `B\recipes\260-B93-10-bundle-awt-standins.json`

`jvm:js_translator.js`, 1 entry, sha256 `89B527BF0A97BC1E590CC13077F709812223D7EFD4D84F436463DDB7A022655B`, 99,485 bytes, generator `B\tools\mk260.py`.

- **Anchor:** the end of beta.93's `modFiles` (the list `storedMods` returns), `L.sort(function(e,t){...});try{Object.defineProperty(L,"_installed",{value:p,...})}catch(e){}return L}`. `exact x1` on b93-9 and b93-9-lithium.
- **What it does:** if the player has any mods and no `webcraft-awt-standins` jar, it adds the stand-ins jar to this start's jar list. The jar's exact bytes are embedded as base64. It also adds it to `_installed` and logs `[B93-10] Webcraft AWT stand-ins (webcraft-awt-standins.jar, sha256 2DEB14B3029B8099..., 73592 bytes) come with this build: ...`.
  - A jar the player installed is used as is, and not added twice.
  - If the player switched it off in the mod list, it stays off.
  - A start with no mods stays vanilla.
- **Why this is a real port:** the stand-ins are Webcraft-side runtime classes (missing `java.awt` and `java.text` classes, plus the holder classes Webcraft's own PolyPlus ports moved static fields into). Until now they reached the game only when someone installed the extra jar, which every test run did and JJ's profile does not. Now they come with the build, so `polyplus$bobPose` is a real `new Matrix4f()` and PolyPlus's own pause/lobby renderer runs unchanged. No mod, mixin or port is switched off, stubbed or forced.
- The server worker gets the same jar list from the page (`raw.jars`). The jar is `"environment":"client"`, so the server side skips it, as before.

Offline test `B\tools\t260.js` on the recipe text cut from the BUILT translators. **ALL PASS** on both (`B\t260-x10.txt`, `B\t260-x10L.txt`):
- the replacement is present x1;
- the jar is added to a 140-jar list;
- the added bytes hash to the same sha256 as `P1-preview\webcraft-awt-standins.jar`;
- the log line;
- no double add when installed;
- a jar switched off in the mod list is respected;
- no add with zero mods.

B93-9's `t250.js` on b93-10-lithium: ALL PASS.

## 3. Builds (about 1:00 PM PST)

b93-9's two command lines plus `B93-10-lobby-render\recipes` at the end. The countdown (S10 215) and the alt-tab fix (B93-9 250) are kept.
- plain: `B90_TAG=B93-10 python B93-3\tools\build93_3.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-10.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes`
- Lithium: `B90_TAG=B93-10L python B93-3\tools\build93_3.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-10-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes`

| | b93-10 | b93-10-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-10.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-10-lithium.html` |
| bytes | 135,074,597 | 135,074,597 |
| sha256 | `E6F94AA392FF2FA6272E3F44F55FE60F90EA11FAEBBBD3CF011522B6BB48D0ED` | `335501151D79DB0B019D8BFE805D298C4813BA83D9D6B0D701D6123DA7394551` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 175 / 0 / 1 (`S1-023`, as before) | 175 / 0 / 1 |
| 260 | `exact x1` | `exact x1` |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p10\build.log` | `B\p10L\build.log` |

b93-9 and every older file were not touched.

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-10-WHAT-TO-TEST.txt` (79,564 bytes, sha256 `368682ACEF6F35DFED634D47A4F66640CECC4FFBAE17B1D3B5A82A1A164A519B`).
- First check: the OneClient lobby draws and moves.
  - Expected: the `[B93-10]` stand-ins line; no `frame attempt`, `Matrix4f`, `Lobby swap was left open` or `Soft-stubbing unknown class: webcraft/` lines.
  - Then Right Shift opens OneConfig, then F5.
- If it still freezes, it says exactly which block of lines to copy.
- Then b93-9's checklist.

## 4. For b93-11 and the others

- Fold P1-pruned-injectors' recipe in after `B93-10-lobby-render\recipes` when it lands (conductor's plan). Recipe 260 does not touch any of the 17 pruned injectors.
- Any test that seeds `webcraft-awt-standins.jar` as an extra jar still works: 260 sees the installed jar and adds nothing.

## 5. Untested

- No browser run of b93-10.
- That the lobby draws once the holder is real is shown by the earlier runs with the jar, not by a b93-10 run.
- Not checked: whether a second, separate frame failure (R010 r7 later shows `Cannot wait on a fence for the current submit`, also from the missing jar there) remains on JJ's GPU under WebGPU. b93-10's checklist asks for the frame-failure block if any frame fails.
