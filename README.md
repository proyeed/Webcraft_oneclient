# Webcraft OneClient

Webcraft OneClient is JJ's browser build of Minecraft 26.3 with the OneClient 140-mod Fabric pack. It is [Webcraft](https://github.com/chiikabu/webcraft) 26.3.3-beta.93 with our own patches (recipes and ports) applied on top, so the real mods run in the browser and the game looks like OneClient (PolyPlus menus).

## Newest build: b93-41 (pushed 2026-12-31)

**b93-41 = b93-40 + recipe 811 v3** (LATCH1: `CountDownLatch` waits work on background fibers; v3 keeps the native class marked `engine:!0` so engine start-up no longer deletes it). Plain and Lithium pages both built with 381 ok / 0 FAIL / 1 skip (`S1-023`, expected).

- Checklist: `builds/b93-41/v31-preview-b93-41-WHAT-TO-TEST.txt`
- sha256 of the built pages: `builds/b93-41/SHA256.txt`
- The built pages (about 135 MB each) are **not** in the repo, because GitHub refuses files over 100 MB. Rebuild them as below.
- How it was built and checked: `handover/B41-b93-41-build/HANDOVER.md`. LATCH1's fix: `handover/LATCH1-latch-await-fibers/HANDOVER.md`.

### Known open issues

- The "Start-up took" box stays on screen for 23-28 s (task CD3 was stopped before a fix).
- The b93-41 plain page's browser test was cut short, so b93-41 plain is not fully tested.
- The 31 s freeze during start-up is still there.

### Rebuild b93-41

The builder is `handover/B41-b93-41-build/tools/split-b41.py` (made by `mk-split-b41.py` from B40's builder). Its header comment lists the whole chain back to SPL1/B34S. It reads recipes from many `handover/<task>/recipes` and `handover/<task>/inputs/r*` folders in this repo; the full apply order is the list built in `split-b41.py` lines 34-53. Ports come first from `B38-b93-38-build/inputs/ports/FRZ2`, then `B34S-b93-34-stage/inputs/ports/*`, `MIX2-polydium-oneconfig/ports`, `P1-pruned-injectors/ports`, `NET1-polyplus-connection/ports`.

The tools use the absolute path `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover` (`H` at the top of each script); change it if this repo is somewhere else.

```
cd handover\B41-b93-41-build\tools
python mk-split-b41.py
python split-b41.py b34 lithium > ..\logs\build-lithium.log
python split-b41.py b34 plain   > ..\logs\build-plain.log
```

Not in the repo: the stock page `SRC3-b93-source-190/build/stock-b93-190-hybrid.html` that the builder patches (an HTML build over the size limit; see `handover/SRC3-b93-source-190/HANDOVER.md` for how it was made from stock beta.93), the mod and Minecraft jars, test-browser profiles, logs and screenshots.

### Layout

| folder | what it holds |
|---|---|
| `handover/<task>/` | one folder per crew task, same layout as on the build PC: `HANDOVER.md`/`VERDICT.md`, recipes, ports, inputs, tools, test harnesses and small notes |
| `tools/` | shared tool folders from the work folder (`D-tools`, `E-tools`, `A-tmp`), source files only |
| `builds/b93-41/` | the newest checklist and page sha256 values |
| `notes/` | `KIRO-NOTES.md` (Kiro's resume notes), the work-folder HANDOVER and a plan review |

---

# Older notes: b93-15 / b93-16 source
# Webcraft v31 preview b93-15 / b93-16: source

This is the source of the newest preview files (2026-12-27):

- `webcraft-v31-preview-b93-15.html` (plain) and `webcraft-v31-preview-b93-15-lithium.html` (Lithium)
- `webcraft-v31-preview-b93-16.html` and `-lithium.html`: b93-15 plus one read-only size log recipe (`B93-16-squish/recipes`)

The first commit of this repo holds the b93-11 source; the history shows what each later build added.

Both previews are **Webcraft 26.3.3-beta.93** ([github.com/chiikabu/webcraft](https://github.com/chiikabu/webcraft)) with our patches applied on top. We do not change Webcraft's own source tree. Instead, a build script (`reapply.py`) opens Webcraft's single-file HTML build and applies two kinds of patches to the scripts inside it:

- **Recipes** (`recipes/*.json`): find-and-replace edits on Webcraft's JavaScript (the Java-to-JS translator, the boot scripts and other engine scripts). Each recipe has an `id`, a `target` script, the text to find and the text to put in its place. The build log prints `ok`, `FAIL` or `skip` for each recipe.
- **Ports** (`ports/**/*.json`): "source compatibility ports". Each port is a translated replacement for one mod mixin, accessor or helper class, so the mod's real code runs on 26.3 in the browser. When two port folders have an entry for the same original class, the folder listed first wins.

`handover/<task>/HANDOVER.md` explains each fix: what broke, why, and how the recipe or port fixes it. Start with `handover/B93-15/HANDOVER.md` and `handover/B93-16-squish/HANDOVER.md` (the newest builds), then `B93-14`, `B93-13`, `B93-12-lobby-avatar` and `B93-11` (what each build added) and `handover/B93-3/HANDOVER.md` (the base recipe set).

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
| `B93-3/ports/*`, `B90-beta90/p1/ports/*`, `P90-4-b90-start/ports/P90-4`, `P1-pruned-injectors/ports`, `NET1-polyplus-connection/ports` | all 645 ports |
| `S7-â€¦`, `S8-â€¦`, `S9-â€¦`, `S10-â€¦`, `L1-â€¦`, `L2-â€¦`, `L3-â€¦`, `B93-7`, `B93-9-alttab`, `B93-10-lobby-render`, `P1-pruned-injectors` | each `recipes/` folder holds the extra recipes from that task |
| `B93-12-lobby-avatar`, `NET1-polyplus-connection`, `B93-13`, `S11-startup-freezes`, `S13-long-calls`, `S14-compile-cache`, `B93-15`, `B93-16-squish` | the recipes added after b93-11 (see the apply order below), with tools, tests and each HANDOVER |
| `LAG1-lobby-lag/recipes` | LAG1's two recipes as written; the build uses B93-13's renumbered copies (`B93-13/recipes/282-*`, `283-*`) |
| `S13-long-calls/recipes-hold` | **held**: recipe 296 is NOT on any build line (see `recipes-hold/HELD.md`) |
| `B93-12-lobby-avatar/xmldom` | source of the XML DOM stand-in jar; recipe 272 embeds the jar bytes, so the jar itself is not in the repo |
| `P1-preview/webcraft-awt-standins.jar` | the Webcraft AWT stand-ins jar (73,592 bytes, sha256 `2DEB14B3â€¦`). Recipe 260 (B93-10) embeds these bytes so the build ships them |
| other task folders (`C6`, `C8`â€“`C12`, `P6`, `R010`, `LO1`, `E7`, `O1`, `A2`, `A7`, `U1`, `W3`, â€¦) | hand-written Java/JS/Python sources and tools that the ports were made from, plus each task's `HANDOVER.md` |

## What is NOT in here, and where to get it

- **Stock Webcraft beta.93** (`handover/B8-b93/build/stock-b93-ota.html`, 129.7 MB, sha256 `9D440F99â€¦7771E`). Too big for the repo. Rebuild it:
  1. `python handover\B8-b93\tools\fetch93.py` downloads the beta.93 update chunks listed in `B8-b93/ota/manifest.json` from `https://chiikabu.moe/dl/ota/` and checks each sha256.
  2. `python handover\B90-beta90\tools\build_stock70.py handover\B90-beta90\build\stock-b90-ota.html handover\B8-b93\ota\manifest.json handover\B8-b93\ota\b93-chunks handover\B8-b93\build\stock-b93-ota.html` applies them to stock beta.90. Stock beta.90 is the offline HTML from the [beta.90 release](https://github.com/chiikabu/webcraft/releases) (see `B90-beta90/HANDOVER.md`).
- **The 140 mod jars and the Minecraft jars.** The player loads these in the browser at run time; the build does not use them. The mods come from JJ's OneClient 140-mod pack (Modrinth/CurseForge). Minecraft 26.3 comes from Mojang through Webcraft's own launcher.
- **Built output**: the two preview HTML files, the `p11`/`p11L`/`x11`/`x11L` build folders, translator dumps, decompiled mod code (`dec*`, `orig`), compiled class folders and temp jars.
- **Browser test runs**: Chrome profiles, logs, screenshots.
- No credentials, tokens, cookies or `.env` files.

## Recipe apply order

`build93_11.py` passes recipes to `reapply.py` in this order: every `*.json` in the first folder (sorted by file name), then every `*.json` in each extra folder, in the order given on the command line. Paths are relative to `handover/`.

**Plain (b93-15):**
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
12. `B93-12-lobby-avatar/recipes`
13. `NET1-polyplus-connection/recipes`
14. `B93-13/recipes`
15. `S11-startup-freezes/recipes`
16. `S13-long-calls/recipes`
17. `S14-compile-cache/recipes`
18. `B93-15/recipes`

**Lithium (b93-15-lithium):**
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
12. `B93-12-lobby-avatar/recipes`
13. `NET1-polyplus-connection/recipes`
14. `B93-13/recipes`
15. `S11-startup-freezes/recipes`
16. `S13-long-calls/recipes`
17. `S14-compile-cache/recipes`
18. `B93-15/recipes`

**b93-16 / b93-16-lithium:** the b93-15 list plus `B93-16-squish/recipes` as step 19.

`S13-long-calls/recipes-hold` (recipe 296) is held and is on no line.

**Port order** (first folder wins): `B93-3/ports/*` (sorted), `B90-beta90/p1/ports/*` (sorted), `P1-pruned-injectors/ports` and `NET1-polyplus-connection/ports` (from `B93_EXTRA_PORTS`, in that order), then `P90-4-b90-start/ports/P90-4`.

## Build commands

Needs Python 3 and a Node runtime for the syntax check (`NODE`; the script uses `C:\Program Files\KiroCrew\KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`. Edit that line, or the `H` path at the top of `build93_11.py`, if your folders are somewhere else). Run from `handover\` in PowerShell:

```powershell
$P1 = "$PWD\P1-pruned-injectors"
$NET1 = "$PWD\NET1-polyplus-connection"
$env:B93_EXTRA_PORTS = "$P1\ports;$NET1\ports"
$env:REAPPLY_TAG_MODE = "jvm"   # S14 F1: cache tag from ports + jvm:* recipes only (see B93-15 HANDOVER section 2)

# plain b93-15
$env:B90_TAG = "B93-15"
python B93-11\tools\build93_11.py B93-3\recipes webcraft-v31-preview-b93-15.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes B93-12-lobby-avatar\recipes $NET1\recipes B93-13\recipes S11-startup-freezes\recipes S13-long-calls\recipes S14-compile-cache\recipes B93-15\recipes

# Lithium b93-15
$env:B90_TAG = "B93-15L"
python B93-11\tools\build93_11.py B93-3\recipesL webcraft-v31-preview-b93-15-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes B93-12-lobby-avatar\recipes $NET1\recipes B93-13\recipes S11-startup-freezes\recipes S13-long-calls\recipes S14-compile-cache\recipes B93-15\recipes

# b93-16: the same two lines with B93-16-squish\recipes added at the end, output webcraft-v31-preview-b93-16.html / -lithium.html, B90_TAG B93-16 / B93-16L
```

A good b93-15 build ends with `199 ok / 0 FAIL / 1 skip` (the skip is `S1-023`, expected), `645` ports and `syntax check: ok 10 scripts`, cache tag `wc-a1ab31dbe1` (plain) / `wc-b1eaca9ba0` (Lithium). The b93-15 builds had sha256 `3C946076â€¦FFF171F6` (plain, 135,150,885 bytes) and `0487ADA0â€¦A0D98D40` (Lithium, 135,150,889 bytes). b93-16 adds one recipe entry (`B93-16-size-line`); see its HANDOVER for its build results.
