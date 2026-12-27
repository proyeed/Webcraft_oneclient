# Webcraft v31 preview b93-11: source

This is the source of the two preview files JJ tested on 2026-12-27:

- `webcraft-v31-preview-b93-11.html` (plain)
- `webcraft-v31-preview-b93-11-lithium.html` (Lithium)

Both previews are **Webcraft 26.3.3-beta.93** ([github.com/chiikabu/webcraft](https://github.com/chiikabu/webcraft)) with our patches applied on top. We do not change Webcraft's own source tree. Instead, a build script (`reapply.py`) opens Webcraft's single-file HTML build and applies two kinds of patches to the scripts inside it:

- **Recipes** (`recipes/*.json`): find-and-replace edits on Webcraft's JavaScript (the Java-to-JS translator, the boot scripts and other engine scripts). Each recipe has an `id`, a `target` script, the text to find and the text to put in its place. The build log prints `ok`, `FAIL` or `skip` for each recipe.
- **Ports** (`ports/**/*.json`): "source compatibility ports". Each port is a translated replacement for one mod mixin, accessor or helper class, so the mod's real code runs on 26.3 in the browser. When two port folders have an entry for the same original class, the folder listed first wins.

`handover/<task>/HANDOVER.md` explains each fix: what broke, why, and how the recipe or port fixes it. Start with `handover/B93-11/HANDOVER.md` (what b93-11 adds) and `handover/B93-3/HANDOVER.md` (the base recipe set).

## Folder layout

Everything sits under `handover/`, in the same layout as on the build PC (`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`). One folder per task:

| folder | what it holds |
|---|---|
| `B93-11/tools/build93_11.py` | the build entry point for b93-11 |
| `B90-beta90/tools/reapply.py`, `wc.py` | the patcher (`wc.py` reads and writes the scripts inside the HTML) |
| `B90-beta90/tools/build_stock70.py`, `B8-b93/tools/fetch93.py`, `B8-b93/ota/manifest.json` | download and rebuild stock beta.93 (see below) |
| `B90-beta90/gpu-relocations.json` | GPU class renames that `reapply.py` applies |
| `B8-b93/build/*.diff` | what changed in Webcraft between beta.90 and beta.93 (reference) |
| `B93-3/recipes`, `B93-3/recipesL` | base recipe set, plain and Lithium |
| `B93-3/ports/*`, `B90-beta90/p1/ports/*`, `P90-4-b90-start/ports/P90-4`, `P1-pruned-injectors/ports` | all 644 ports |
| `S7-…`, `S8-…`, `S9-…`, `S10-…`, `L1-…`, `L2-…`, `L3-…`, `B93-7`, `B93-9-alttab`, `B93-10-lobby-render`, `P1-pruned-injectors` | each `recipes/` folder holds the extra recipes from that task |
| `P1-preview/webcraft-awt-standins.jar` | the Webcraft AWT stand-ins jar (73,592 bytes, sha256 `2DEB14B3…`). Recipe 260 (B93-10) embeds these bytes so the build ships them |
| other task folders (`C6`, `C8`–`C12`, `P6`, `R010`, `LO1`, `E7`, `O1`, `A2`, `A7`, `U1`, `W3`, …) | hand-written Java/JS/Python sources and tools that the ports were made from, plus each task's `HANDOVER.md` |

## What is NOT in here, and where to get it

- **Stock Webcraft beta.93** (`handover/B8-b93/build/stock-b93-ota.html`, 129.7 MB, sha256 `9D440F99…7771E`). Too big for the repo. Rebuild it:
  1. `python handover\B8-b93\tools\fetch93.py` downloads the beta.93 update chunks listed in `B8-b93/ota/manifest.json` from `https://chiikabu.moe/dl/ota/` and checks each sha256.
  2. `python handover\B90-beta90\tools\build_stock70.py handover\B90-beta90\build\stock-b90-ota.html handover\B8-b93\ota\manifest.json handover\B8-b93\ota\b93-chunks handover\B8-b93\build\stock-b93-ota.html` applies them to stock beta.90. Stock beta.90 is the offline HTML from the [beta.90 release](https://github.com/chiikabu/webcraft/releases) (see `B90-beta90/HANDOVER.md`).
- **The 140 mod jars and the Minecraft jars.** The player loads these in the browser at run time; the build does not use them. The mods come from JJ's OneClient 140-mod pack (Modrinth/CurseForge). Minecraft 26.3 comes from Mojang through Webcraft's own launcher.
- **Built output**: the two preview HTML files, the `p11`/`p11L`/`x11`/`x11L` build folders, translator dumps, decompiled mod code (`dec*`, `orig`), compiled class folders and temp jars.
- **Browser test runs**: Chrome profiles, logs, screenshots.
- No credentials, tokens, cookies or `.env` files.

## Recipe apply order

`build93_11.py` passes recipes to `reapply.py` in this order: every `*.json` in the first folder (sorted by file name), then every `*.json` in each extra folder, in the order given on the command line. Paths are relative to `handover/`.

**Plain (b93-11):**
1. `B93-3/recipes`
2. `S7-b93-startup/recipes`
3. `S8-b93-one-reload/recipes`
4. `L2-early-ctor-plain/recipes`
5. `L3-b93-6/recipes`
6. `S9-b93-join-reload/recipes`
7. `B93-7/recipes`
8. `S10-countdown/recipes`
9. `B93-9-alttab/recipes`
10. `B93-10-lobby-render/recipes`
11. `P1-pruned-injectors/recipes`

**Lithium (b93-11-lithium):**
1. `B93-3/recipesL`
2. `S7-b93-startup/recipes`
3. `L1-lithium-blockinfo/recipes`
4. `S8-b93-one-reload/recipes`
5. `L3-b93-6/recipes`
6. `S9-b93-join-reload/recipes`
7. `B93-7/recipes`
8. `S10-countdown/recipes`
9. `B93-9-alttab/recipes`
10. `B93-10-lobby-render/recipes`
11. `P1-pruned-injectors/recipes`

**Port order** (first folder wins): `B93-3/ports/*` (sorted), `B90-beta90/p1/ports/*` (sorted), `P1-pruned-injectors/ports` (from `B93_EXTRA_PORTS`), then `P90-4-b90-start/ports/P90-4`.

## Build commands

Needs Python 3 and a Node runtime for the syntax check (`NODE`; the script uses `C:\Program Files\KiroCrew\KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`. Edit that line, or the `H` path at the top of `build93_11.py`, if your folders are somewhere else). Run from `handover\` in PowerShell:

```powershell
$P1 = "$PWD\P1-pruned-injectors"
$env:B93_EXTRA_PORTS = "$P1\ports"

# plain
$env:B90_TAG = "B93-11"
python B93-11\tools\build93_11.py B93-3\recipes webcraft-v31-preview-b93-11.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes

# Lithium
$env:B90_TAG = "B93-11L"
python B93-11\tools\build93_11.py B93-3\recipesL webcraft-v31-preview-b93-11-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes
```

A good build ends with `176 ok / 0 FAIL / 1 skip` (the skip is `S1-023`, expected), `644` ports and `syntax check: ok 10 scripts`. The b93-11 builds had sha256 `D023184A…09608` (plain, 135,088,149 bytes) and `E9128FB1…0E64E` (Lithium, 135,088,153 bytes).
