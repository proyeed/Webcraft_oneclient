# B93-3: beta.93 refused six pack mods as "Incompatible mod"; b93-3 loads them again

Built 2026-12-27 about 11:05 AM PST. Static checks only (JJ is online and testing). No browser run.

## Outputs

| file | sha256 | bytes |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-3.html` | `1CD2E7539D0C8E4D3E4914A26772ABD207CCD9DE28C4F88280EBB4908CCAAABE` | 134,963,673 |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-3-lithium.html` | `EE8610DC66D9E72279AF76299050DD6B9978BADFBEA2C8D028ED52910FD6178D` | 134,965,033 |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-3-WHAT-TO-TEST.txt` | checklist | |

b93-2 and every older file are unchanged.

## Inputs for b93-4 (the start-up speed chat builds on these)

- Recipe dir: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-3\recipes` (Lithium copy: `...\B93-3\recipesL`).
  This is B93-2's set plus one new file, `70__B93-3-pack-mods-not-incompatible.json` (4 entries, same file in both dirs).
- Ports: `...\B93-3\ports\*` (an unchanged copy of B93-2's ports), then `B90-beta90\p1\ports\*`, then `P90-4-b90-start\ports\P90-4`.
- Build: `python B93-3\tools\build93_3.py <recipedir> <out>`. This is reapply.py on `B8-b93\build\stock-b93-ota.html`, with B93-3's port folders first.

## Cause, with code evidence

beta.93 grew its own browser-incompatible table by 12 ids. It keeps one copy in the mod engine and one in the Modrinth/mod-list UI:

- `jvm:js_translator.js`: `ls=new Map([... ["polydium","Polydium requires native desktop Vulkan or Sodium renderers ..."], ["gla",...], ["macos-input-fixes",...], ["macos-input-fixes-helper",...], ["windows-priority-boost","... MMCSS ..."], ["windowspriorityboost",...], ["cubes-without-borders",...], ["cwb",...], ["slipstream",...], ["irenehotwire",...], ["hotwire",...], ["polyplus","PolyPlus bundles native desktop EOS, voice (RNNoise), and FFI cosmetic renderer binaries ..."]])`.
  - The planner reads it first, before any other check: `var o=ss(s.id);if(o)s.impossible=o,s.aside=o,s.blocked=!0`.
  - The filename lookup `ms()` reads the same table, so `WindowsPriorityBoost-1.0.0.jar` also matches as `windowspriorityboost`.
  - The status `impossible` becomes the mod-list text "Incompatible mod": `t.impossible?"Incompatible mod":...`.
- `js_all:js_modrinth.js`: the same 12 entries are in the reason object `t={...}`. The project-id map `Lr={..., hbSfT032:t.polydium, x9BrsVME:t["macos-input-fixes"], "7ZoK90Xo":t["windows-priority-boost"], ETlrkaYF:t["cubes-without-borders"], XDGYMuZ6:t.slipstream, Iw9mZi4a:t.polyplus}` points at them.
- Diff against beta.90 (`B90-beta90\tools\x90`): both tables went from 91 to 103 entries (modrinth) and from 95 to 107 (translator). The added ids are exactly those 12, and none were removed.
  - The native-file scan (`fs`/`Br` regex list), its whitelist Set, and the dependency resolver are the same code in both versions, only with renamed variables.
  - The other new mentions of pack ids are `vs`, the set of dependencies the resolver ignores, which gained `polydium`, and `Ss`, a client entrypoint-key set. Neither refuses a mod.
- Our recipes never knew these ids. B88-139 (`39__161`) only whitelists the native scan and removes voicechat. So b93-1 and b93-2 ran without these six mods. The lobby and ground results from b93-2 do not count.

### CrashPatch "Needs oneconfigv1, which is not installed"

This message is not caused by the table. OneConfig (`OneConfig-26.2-fabric-1.9.5.jar`, which provides `oneconfigv1`) has `"environment":"client"`. CrashPatch 2.3.0 has `"environment":"*"`, and its `mixins.crashpatch.json` lists 6 entries under `mixins` (not `client`).

The engine plans the in-browser game server (side `server`) with `d(e)`. That function drops client-env mods. It drops a `*` mod only when the mod looks client-only, and a non-empty common `mixins` list counts against that. So on the server side, CrashPatch is planned without OneConfig, and the resolver writes `"Needs "+e+", which is not installed"`. The error says "not installed" because `S` is keyed by the mod id `oneconfig`, not by `oneconfigv1`.

CrashPatch is the only `*` mod in the pack that depends on oneconfigv1 and has common mixins. EvergreenHUD and PolySprint put theirs under `client`. CrashPatch is a client mod in fact:
- Its only entrypoint is `client`.
- Its 6 mixins target `DisconnectedScreen`, `ConnectScreen`, `Gui`, `Minecraft`, `TextureManager` and `CrashReport`.
- `Mixin_WarnIfConnectionStuck` calls OneConfig.

The server-side `d()` code is the same in beta.90, so the message could have shown there too. It was easy to miss next to the six refusals.

## The recipe: `70__B93-3-pack-mods-not-incompatible.json`

| id | target | what it does |
|---|---|---|
| B93-3-pack-mods-not-incompatible | jvm:js_translator.js | Takes the 9 pack-mod entries out of `ls`. These are polydium, macos-input-fixes, macos-input-fixes-helper, windows-priority-boost, windowspriorityboost, cubes-without-borders, cwb, slipstream and polyplus. gla, irenehotwire and hotwire stay. |
| B93-3-modrinth-pack-mods-not-incompatible | js_all:js_modrinth.js | The same 9 entries out of the reason object `t`. gla and hotwire stay. |
| B93-3-modrinth-pack-projects-not-incompatible | js_all:js_modrinth.js | The 6 matching project-id entries out of `Lr`. `I8Eiesvj:t.gla` and `"6CCeZxnF":t.irenehotwire` stay. |
| B93-3-crashpatch-client-side-only | jvm:js_translator.js | In the server-side client-only detection, after the environment check: `if("crashpatch"===String(a.json.id\|\|"").toLowerCase())return i(!0),0;`. On the server, CrashPatch is now treated like OneConfig and its other client mods. The client is unchanged: all 6 mixins and the entrypoint run there with OneConfig. |

- Each anchor was checked against stock beta.93 and against the extracted b93-2 Lithium scripts, x1 each. In the build, all 4 applied `exact x1` in both files.
- Sodium, Sodium Extra, Iris, Sodium Shadowy Path Blocks and every other entry stay in both tables.
- Nothing is switched off. The six mods now go through the same loader path as in b90-7, with all their ports.
- `shortcut: CrashPatch is matched by id; upgrade to a general rule (a "*" mod that requires a client-env mod is client-only on the server side) if another such mod joins the pack.`
- Known limit: CrashPatch's `Mixin_IdentifySuspiciousMod` on `CrashReport` does not run inside the in-browser server worker. Server crashes there get no "suspected mod" line. OneConfig cannot load in that worker either.

## Refused list, before and after

Emulated with the engine's own lookups (`ss(id)` and filename `ms()`) over all 140 jars and their nested jars (485 mod entries). Output is in `B93-3\chk\refused-before-after.txt` and `.json`.

| build | refused pack mods |
|---|---|
| stock beta.93 (no recipes) | 14: Ixeris, Windows Priority Boost, Cubes Without Borders, Iris, MacOS Input Fixes Helper, MacOS Input Fixes (2 nested versions), Polydium, PolyPlus, Slipstream, Sodium Extra, Sodium, Sodium Shadowy Path Blocks, Simple Voice Chat |
| b93-2 Lithium (our recipes; Ixeris and voicechat already removed by 010 and 161) | 12: Windows Priority Boost, Cubes Without Borders, Iris, MacOS Input Fixes Helper, MacOS Input Fixes x2, Polydium, PolyPlus, Slipstream, Sodium Extra, Sodium, Sodium Shadowy Path Blocks |
| b93-3 and b93-3 Lithium | 4: Iris, Sodium Extra, Sodium, Sodium Shadowy Path Blocks |

Other refusal paths checked for pack mods:
- No pack mod lists any of the six (or mixinsquared, which Polydium and PolyPlus nest) in `depends`, so nothing cascades.
- The native scan is unchanged from beta.90, and 161 still whitelists polyplus, gg-sona-eos, oneconfig, macos-input-fixes and the others.
- The new `impossible` code in beta.93 is in the same archive classifier (for jars without `fabric.mod.json`) and planner as in beta.90.
- No other mod in the 140 is refused by beta.93.

## Better Screens

- beta.93 does not name Better Screens anywhere. `betterscreens`, `better-screens` and "Better Screens" occur 0 times in the stock translator and modrinth scripts of both beta.90 and beta.93.
- Better Screens 4.0.4 (client) needs only fabric-api and yet_another_config_lib_v3, and neither is refused. It has a `oneconfig:toggle` entrypoint (`dev.microcontrollers.betterscreens.config.OneConfigIntegration`).
- PolyPlus is the one pack jar that references it:
  - `DefaultSettings.applyBetterScreens()` sets the OneClient default `BetterScreensConfig.preventClosingScreens = true` when `modLoaded("betterscreens")`.
  - `PolyPlusOneConfigIntegration` covers its OneConfig page.
  - With PolyPlus refused, Better Screens ran without OneClient's setup and without the OneClient lobby around it. That is the most likely reason JJ saw it as broken in b93-2.
- A14's recipes are in b93-3 and applied `exact x1`: 193 (`52__193-A14-accessor-readd-fast.beta88.json`) and 194 (`53__194-A14-e095-keep-constructors.beta88.json`). Better Screens' 3 port entries match its jar classes.
- Not proven without a browser. If Better Screens still looks wrong in b93-3, the cause is something else and needs JJ's screen and Console. It is the second item in the checklist's first checks.

## Ports that target the six mods

Ports were never skipped by the static checks. portcheck matches each port's original class bytes to the jar, whether or not the engine later refuses the mod. In b93-1 and b93-2 the ports were built in, but the engine never loaded the mods they belong to.

portcheck over every port folder the build loads: `B93-3\chk\portcheck-all.txt`, 867 entries, 0 NO MATCH (643 unique after first-wins). Entries per jar:
- polydium: 301
- polyplus: 68
- cwb: 8
- OneConfig: 8
- betterscreens: 3
- WindowsPriorityBoost, slipstream, macos-input-fixes, CrashPatch: 0 (their mixins load as shipped)

## Checks

| check | b93-3 | b93-3 Lithium |
|---|---|---|
| recipe entries ok / FAIL / skip | 151 / 0 / 1 | 152 / 0 / 1 |
| ports | 643 | 643 |
| syntax check (`node --check`) | ok, 9 scripts | ok, 9 scripts |

- The skip is S1-023, superseded by beta.93's own code, as in b93-2.
- Build logs: `B93-3\p3\build.log`, `B93-3\p3L\build.log`.
- Scripts extracted from both builds to `B93-3\chk\x3` and `x3L`.
  - The pack-mod keys are gone from all three tables.
  - The sodium and gla entries are still there.
  - The CrashPatch rule is present.
- StrictCheck and FitCheck were not rerun: no port or class changed from b93-2. The new recipe only edits engine JS tables.

## Untested

- No browser run. Not yet seen: the mod-list text, the OneClient lobby, Right Shift, Better Screens, and ground on localhost:25599.
- First real run of PolyPlus and Polydium on beta.93. b93-1 and b93-2 never loaded them, so beta.93 engine changes that hit their ports first show up here. These are the B8 rebase changes to 4 engine port bodies and 16 recipes.
- CrashPatch's server-side message is fixed by reasoning from the code. Whether JJ's mod list showed the client or the server record was not confirmed.
