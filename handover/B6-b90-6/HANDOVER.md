# B6: preview b90-6 = b90-5 + P6 Polydium ports + C8's ready in-world fixes (item it_3380e41d)

Written 2026-12-27 about 7:55 AM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B6-b90-6`, `L` = `...\handover\LO1-leftout-mixins`.
**Static checks only. b90-6 has not run in a browser** (JJ is online from about 8 AM and tests himself).

## Files (Desktop, new; b90-1..b90-5 untouched, b90-5 files still dated 06:07/06:08)

| file | bytes | sha256 |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-6.html` | 134,798,824 | `B988FA3001EBC7A31C00453B37EB72E95406608051061D4482ACD418AD15ECD1` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-6-lithium.html` | 134,800,172 | `5C876C4DE3EA8E8EF53C88CA7EAD615A91E1544763CD7D595B73805BD8368CE2` |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-6-WHAT-TO-TEST.txt` | 15,277 chars | plain-words notes: not browser-run, what is new, extra checks A-C, then b90-5's checklist (`B\tools\mknotes6.py`) |

Build copies: `B\p6\webcraft-v31-preview-b90-6.html`, `B\p6L\webcraft-v31-preview-b90-6-lithium.html`; logs `B\p6\build.log`, `B\p6L\build.log`.

## How it is built

`python B\tools\build6.py <recipedir> <out>` = LO1's `build5.py` with the port root `B\ports` (same reapply on `B90-beta90\build\stock-b90-ota.html`;
port folders in sorted order FIRST, then `B90 p1\ports\*`, then `P90-4\ports\P90-4`; reapply keeps the first entry per original class).

- `B\recipes6` = `L\recipes6` (b90-5, 63 files incl. R010's 010/060/201) + C8's three beta.90 recipes, named to sort after S5's 160:
  `57__100-c8-client-bg-pump.json` (from `webcraft-C\recipes-c8-b90\100-c8-client-bg-pump.json`),
  `58__101-c8-c2me-fullupdate-dispatch.b90.json`, `59__102-c8-s5-160-class-map.b90.json`. 66 files.
- `B\recipes6L` = `L\recipes6L` (b90-5-lithium, + E10's 097) + the same three. 67 files.
- `B\ports` = copy of `L\ports` (b90-5: `00-r010`, `10-sa-sp`, `11-sa-rf`, `12-sa-nb`, `13-sa-vk`, `50-c6-final`, `51-a7-held`) plus:
  - `01-p6`: P6's 8 entries from `handover\P6-polydium-superseded\ports\` (MixinCuboidItemSharedQuads, MixinItemLayerSharedQuads, SharedItemQuads,
    MixinEntityOutlineGate, MixinScissorRenderAreaY, MixinGlBlendEnableIndexed, MixinGlRenderPassDirty, GlPassDirty). Placed before `50-c6-final`,
    so they replace C6 final #32 (MixinGlBlendEnableIndexed) and #38 (MixinGlRenderPassDirty) and the older copies in `B90 p1\ports\06-c6-p5` (#33/#40), as P6's hand-over says.
  - `02-c8`: C8's three ports from `webcraft-C\ports-extra-c8\`: `C8-C2ME-MixinChunkBuilder.json`, `C8-C2ME-MixinChunkRenderingDataPreparer.json`
    (needs recipe 101), `C8-PackedPacks-PackedPacksScreenPreloader.json`.

## What came from C8 (its HANDOVER "Ready for b90-5" table, version of 07:33 AM)

All six entries it marks ready, nothing else:
| C8 file | C8 status | in b90-6 |
|---|---|---|
| `recipes-c8-b90\100-c8-client-bg-pump.json` | proven: bg clock advances, c2me work runs | `57__100-...` |
| `recipes-c8-b90\101-c8-c2me-fullupdate-dispatch.b90.json` | proven on c2me subset | `58__101-...` |
| `recipes-c8-b90\102-c8-s5-160-class-map.b90.json` | proven: no `.for is not iterable` at 140 jars | `59__102-...` (after 160) |
| `ports-extra-c8\C8-C2ME-MixinChunkBuilder.json` | proven | `02-c8` |
| `ports-extra-c8\C8-C2ME-MixinChunkRenderingDataPreparer.json` | proven with 101 | `02-c8` |
| `ports-extra-c8\C8-PackedPacks-PackedPacksScreenPreloader.json` | proven (c8f) | `02-c8` |
Not taken (C8 says not for b90): `C8-PolyBlur-*`, `C8-ColorSaturation-*`. C8's open point, copied for JJ's notes: at 140 jars its last runs (on b90-4 + C8) still showed a sky-only frame; its bisect was not finished.

## Clash check (before building)

Script in this hand-over's build step (python, inline): every original class of the 11 new entries (P6 8 + C8 3) against every entry in `L\ports\*`,
`B90 p1\ports\*` and `P90-4\ports\P90-4`. Result: only `P6-MixinGlBlendEnableIndexed` and `P6-MixinGlRenderPassDirty` share a class, with
`50-c6-final\C6-polydium-relocated.final-0416.json` and `B90 p1\ports\06-c6-p5\C6-polydium-relocated.json` (the replacements P6 names). **No C8 entry
shares a class with any LO1, R010 or P6 entry**, and no two new entries share a class. Recipes: no clash showed in the build (every recipe applied exactly once, below).

## Static check results

| check | b90-6 | b90-6-lithium |
|---|---|---|
| reapply build | rc 0, `ports 604`, `recipes 148` | rc 0, `ports 604`, `recipes 149` |
| recipe lines `ok` / failed | 148 / 0 | 149 / 0 |
| C8 recipes | `C8-client-bg-work-epoch` exact x1, `C8-client-bg-frame-pump` exact x1 (js_bridge), `C8-c2me-fullupdate-dispatch-b90` exact x1, `C8-S5-160-nest-scan-class-map-b90` exact x1 (js_translator) | same |
| syntax check | `syntax check: ok 9 scripts` | `syntax check: ok 9 scripts` |
| portcheck (`B\tools\portcheck.py B\ports\01-p6 B\ports\02-c8`) | 11 entries, 0 no match (every `original` = a class in the 140 jars) | same ports |

Port count: b90-5 595 + 8 P6 - 2 replaced C6 + 3 C8 = 604.
P6's own static evidence (PruneCheck/FitCheck before and after, javap of beta.90 targets): `handover\P6-polydium-superseded\work\` and its HANDOVER.

**Not run (needs a browser):** the left-out/pruned lists (`L\tools\leftout.py` reads a browser Console log, so it has nothing to read for b90-6);
whether P6's six mixins really apply (their "left out"/"Pruned" lines should be gone); C8's pump, dispatch and terrain at 140 jars on top of b90-5's
other changes (C8 proved them on b90-4 inputs, not with R010's recipe 010 or LO1's ports); Packed Packs on b90-6; the start-up itself. b90-5 (lo6)
is the last build seen to reach the lobby and OneConfig.

Next step for whoever tests (JJ, or a run when tests resume): one 140-jar run of b90-6 with LO1's step list (`L\logs\lo6.cmd.json`), then
`L\tools\leftout.py` on its log next to `L\logs\lo6.leftout.txt`, and C8's join/terrain steps.
