# Repro: B4 zip view for engine ZipFiles fails when a mod (not engine code) calls ZipFile.entries()

Owner to route: partly-working-mods task (recipe `handover\B4-b3-leftovers\recipes\047-b4-zip-engine.json`, with B3's `b3-zip-*`).

## Symptom (F3+T on the trio set)

Log `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\logs\C2-r2-trio-s2.log` (build `OUT\C2-r2.html`, Polydium's own ZipPackIndex, no diagnostic class), lines 179-182:

```
CONSOLE log [INFO] minecraft - Reloading ResourceManager: vanilla, ...
CONSOLE warning [mods] The engine has no java.util.zip.ZipFile.getName()Ljava/lang/String; for mods (asked by org/polyfrost/polydium/client/perf/ZipPackIndex.<init>)
CONSOLE error [ERROR] minecraft - Error executing task on Client
CONSOLE error java.io.FileNotFoundException: / (Is a directory)
```

Then the ShaderManager, SoundManager and AtlasManager reload listeners fail with `CompletionException: java.io.FileNotFoundException: / (Is a directory)`.

## Why it points at the zip view

- Polydium's `ZipPackIndex.<init>(ZipFile)` (decompiled source `C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\polydium-1.4.25+26.2\src\org\polyfrost\polydium\client\perf\ZipPackIndex.java`) never calls `ZipFile.getName()`. It only calls `zipFile.entries()`, then `ZipEntry.isDirectory()` and `getName()` on the entries.
- So the `getName()` "asked by ZipPackIndex.<init>" is made by the zip view inside `entries()`, on behalf of that mod caller: `b4-zip-engine-path` reads the archive path of an engine ZipFile with its `getName()`. Resolved for a mod caller, that member is not exposed ("The engine has no ... for mods"). My reading, not traced in the recipe's code: the path is then lost and the view opens `/`, which gives the `FileNotFoundException: / (Is a directory)` on the next line.
- B4 checked the view with vanilla `FilePackResources.listResources` as the caller (engine code), where `getName()` resolves. Polydium's `MixinZipPackIndex` wraps that `entries()` call and moves it into a mod class, which is the case the recipe does not cover.

## How to run

- Build: `OUT\C2-r2.html` (or any C2/C3 build with `WC\recipes-extra\b3-zip-only.json` and `047-b4-zip-engine.json`), env `C2_GPU=1`.
- Set: `WC\trio.json` (OptiGUI, PolyCompose, Polydium, fabric-api, kotlin, OneConfig, SSPB).
- Command (task C's tools): `python WC\tools\locked.py python WC\tools\c-cycle.py r2 WC\trio.json --test-only wait:WebModErrorsScreen:420 sleep:15 clickif:WebModErrorsScreen:858,641 wait:TitleScreen:60 sleep:10 chord:F3,T sleep:60 records`
- Expected after a fix: no "engine has no java.util.zip.ZipFile.getName()" line, no `/ (Is a directory)`, and the reload listeners finish.

Not changed by task C: recipes 030-b3-hooks.json and 047-b4-zip-engine.json are read-only for me.
