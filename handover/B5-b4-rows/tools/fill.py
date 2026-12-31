"""Fill HANDOVER.md's FINAL_SECTION and SCANCODE_RESULT from the final run B5-a3-all-s2."""
from pathlib import Path
B = Path(__file__).resolve().parent.parent
final = r"""Build `OUT\B5-a3.html` (`H5\tools\build-v30.ps1 a3`; reapply log `H5\logs\B5-a3-reapply.log`: every recipe `ok ... exact x1`, syntax check ok on 9 scripts). Run: `H5\tools\run-final.ps1 OUT\B5-a3.html B5-a3-all`, all 140 jars, VERBOSE; it ran in slot 2, so its files carry `-s2`: log `H5\logs\B5-a3-all-s2.log`, records `H5\logs\B5-a3-all-s2-records.json`, shots `H5\logs\shots\B5-a3-all-s2-errors.png`, `-title.png`, `-f3t.png`.

| | B4-v4 | B5-a3 |
|---|---|---|
| Minecraft construction | ok | ok, records written |
| active / partial / error | 129 / 8 / 4 | 129 / 8 / 4 (same 12 non-active mods: nbtac, modernfix, polycompose, polydium, polyplus, zfastnoise, zfastsurface, zmatcomp partial; iris, sodium, sodium-extra, sspb error) |
| kiro-gui-check (mod-errors screen) | GUI 0.86 | GUI 0.86 |
| left-out lines, Polytone / CWB / Debugify (+ the 5 scancode mods) | 0 | 0 (`H5\tools\leftout.py`) |
| Pruned lines, Polytone / CWB / Debugify | 0 | 0 |
| translation errors (`engine has no`, NoSuchMethod/FieldError, `java.lang.Error:`) naming those mods, SDL or KeyEvent | 0 | 0 |
| `KeyEvent.scancode()` errors after key presses | (no keys pressed) | 0 |

- Keys: after the mod-errors screen the run pressed Tab, Tab, ArrowDown, `a` and F3+T. The click meant for Done (740,641) did not leave the mod-errors screen, so the keys went to the game with that screen open; every key goes through `KeyboardHandler.keyPress`, where WalksyLib's ported mixin runs first. F3+T started a resource reload (shot `-f3t.png` shows the loading overlay 45 s later). No scancode error, no new error.
- Other lines in the run that are not B5's: 14 `Failed to save options` NullPointerExceptions (B4-v4's 140-jar run has 13, C2's r2 has 15, the 8-jar runs have 0); Skyboxify's `MixinLevelRenderer_SkyEvents` "Pruned 4 incompatible 26.3 injector(s)" line, identical in B4-v4 (that mixin is not one of B5's rows).
- Probe in the same run (`tools\monprobe.js`): `osName "Linux"`, `debugifyOS "LINUX"`, `forceMac null`; `webcraft.screens=0|Browser screen|0|0|1000|680|0|0|1000|680|30`, `webcraft.screen.api` `none` then `prompt`.
- Not repeated in the full run: the panorama shader proof and F11 (they use the 8-jar set s1 plus the test-only shader jar, which is not one of the 140)."""
sc = r"""on `OUT\B5-a3.html` with all 140 jars, key presses and F3+T gave 0 `KeyEvent.scancode()` errors; the WalksyLib, EclipseUI and TCDCommons ports logged "Applied source compatibility port" at start-up, and the Skyboxify and Fzzy classes are loaded when their screens open (not opened in the run). Before (C2's r2 on the same mods without these entries): `java.lang.Error: net/minecraft/client/input/KeyEvent.scancode()I` on every key press."""
p = B / 'HANDOVER.md'
t = p.read_text(encoding='utf-8').replace('FINAL_SECTION', final).replace('SCANCODE_RESULT', sc)
t = t.replace("- All 140 jars on B5-a2 (final), VERBOSE, compared with B4-v4.", "- All 140 jars on B5-a3 (final), VERBOSE, with key presses and F3+T, compared with B4-v4. (B5-a2's 140-jar run never started: my run script put `--profile` before the jar list, which the driver reads as the list; fixed in `run-html.ps1` / `run-full-html.ps1`.)")
t = t.replace("- Control: the same subset on B4-v4 (no B5 ports).", "- Control: the same subset on B4-v4 (no B5 ports): the PolyGlobals panorama pipeline fails to compile there.")
p.write_text(t, encoding='utf-8')
print(len(t.encode()), 'FINAL_SECTION' in t, 'SCANCODE_RESULT' in t, 'CONTROL_RESULT' in t)
