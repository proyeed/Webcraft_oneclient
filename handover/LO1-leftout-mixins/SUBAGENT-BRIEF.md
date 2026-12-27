# LO1 sub-task brief (shared)

Goal of the parent item: every mod in JJ's pack runs completely in Webcraft (browser Minecraft 26.3, beta.90). No mixin switched
off, no pruned injector, no no-op body, no stand-in. A mixin that does not fit 26.3 gets a REAL PORT: its class bytes rewritten so
it applies to Webcraft's 26.3 code and does the same job there.

## What a "port" is
A JSON file `{"name": "<Mod>: <what changed, 26.3 vs 26.2>", "original": base64(original class bytes from the mod jar),
"ported": base64(new class bytes), "length": len(original bytes)}` (one object, or a list of them). Webcraft swaps the class bytes
at load time when the original bytes match exactly (`B90-beta90\tools\reapply.py`, `webcraftSourcePort`). A port can only replace a
class that exists in the mod jar (also nested jars, same rule); it cannot add new classes, so helper code goes into existing classes
of that mod (new private static methods/fields are fine).
Examples: `handover\B90-beta90\p1\ports\02-A2-live\*.json`, `handover\P90-4-b90-start\ports\P90-4\*.json`,
`handover\P90-4-b90-start\tools\mk-fbevent-port.py` (constant-pool rename), C6's Java ports
`C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\src\...` built by `webcraft-C\tools\c-build.py`.

## Tool chain (Windows, PowerShell)
- JDK 25: `javac`, `java`, `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot\bin\javap.exe`. Compile with `--release 21 -proc:none`.
- Mod jars: `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar` (read only).
- Webcraft beta.90 engine classes (what mixins apply to; `port\` = Webcraft's own rewritten classes, tried first, then the plain
  path): `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\eng90\engine-classes\` (20,430 classes).
- Mojang 26.3 client: `C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.3\minecraft-26.3-client.jar`.
- Mixin: `C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar`;
  MixinExtras `handover\B2-remaining-mods\ports\libs\mixinextras.jar`; fabric-loader `...\PrismLauncher\libraries\net\fabricmc\fabric-loader\0.20.1\fabric-loader-0.20.1.jar`;
  ASM `...\PrismLauncher\libraries\org\ow2\asm\{asm,asm-tree}\9.10.1\*.jar`.
- Fit check of a mod's mixins against the engine: `webcraft-C\tools\FitCheck.java` (usage in its header; run it with the eng90 dir,
  the 26.3 jar, relocations `handover\D-beta70\gpu-relocations.json`). Use it on your ported class to show every injector finds its target.
- Webcraft's log line for each failure is in `handover\CHK-b90-4\logs\chk1.console.log` (search the mixin name).
- KiroCrew.exe can run Node: `$env:ELECTRON_RUN_AS_NODE="1"; & "C:\Program Files\KiroCrew\KiroCrew.exe" script.js`.

## Rules
- Write only inside your own folder `handover\LO1-leftout-mixins\sa-<name>\` (ports in `ports\`, sources/tools in `src\`/`tools\`).
  Do not edit anything else, do not build HTML, do not run a browser (the parent builds and tests).
- Before porting, read what earlier tasks found (grep `handover\*\HANDOVER.md` for the mixin name). Do not redo a port that already
  exists and works; if one exists but never reached the build, say so with its path.
- For each entry: (1) does the 26.3 target class/method exist in eng90 (javap evidence)? (2) If yes: port so it applies and does the
  mod's job on 26.3. (3) If the target is absent, find Webcraft's own equivalent in eng90 and wire to it. (4) If 26.3 already does
  the mixin's job itself, or there is no equivalent at all, do NOT write a no-op port: report it with the javap/log evidence.
- Finish with `sa-<name>\REPORT.md`: one row per entry: verdict (ported / already done by 26.3 / no equivalent), port file path,
  the 26.2 -> 26.3 change, the FitCheck or javap evidence, risks. Keep it factual. Your final message = the table.
