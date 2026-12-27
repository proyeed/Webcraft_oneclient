# A9: 140-jar OneClient server-list proof (item it_3fd359c4) - hand-over

**Current result (2026-12-26 15:58 PST): stopped, not run.** JJ's correction (relayed 15:20): JJ is the tester and checks the server list himself from the preview checklist, so this task is closed.
- My job had only reached the `A2-a7b4` build, so no browser was started. I stopped the job's own process tree (`taskkill /T` of PIDs 37680 / 14040 / 23864: powershell, `run-a7s3.ps1`, `a4-build-c6.py a7b4`).
- No `A ` lock line remains in `webcraft-goal\locks\` (only E's j1 holds a slot).
- `OUT\A2-a7b4.html` was not finished; if it exists, it is a partial file.
- The commands below stay valid if the conductor wants this run later.

Before this: `handover\A8-oneclient-followup\HANDOVER.md` (recipe 170, the A8 ports, the queued steps), `handover\A7-oneclient-v31-screens\HANDOVER.md` (server-list controls, left-out table). Budget 180 min from 15:17 PST, due about 18:15. Paths: WORK = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`, OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Commands
- Pre-check (15:51): `Test-NetConnection 127.0.0.1 -Port 25599` True, `-Port 8765` True; 11.8 GB free; slots held by M1 (run) and E (j1).
- Build: `python WORK\a4-build-c6.py a7b4 --s3` -> `OUT\A2-a7b4.html`. That is the A2-a6p1 set (C6 + E030/032 + A2 040/050/060/071/080 + S3 033/130/131 + A3 092 + A6 094 + **A8 170** + A4 093) and every port in `WORK\ports`: the A7 ports, the A8 ports `A8-PolyPlus-OnboardingKeyCapture`, `A2-KeyBindsPlatform`, `A7-PolyPlus-RealmsCompat`, and OverflowAnimations' A7 entries as they are. The PolyCompose accessor ports stay out (`WORK\ports-a7-hold\`, E9's kept-mesh path).
- Steps: `python WORK\tools\setup_a7s.py a7s3 --all A2-a7b4.html` -> `WORK\steps-a7s3.json` (116 steps) and `WORK\steps-chain-a7s3.json` (140 jars, `DUMP_MIXINS=1` filtered to the OneClient family, `RELAY_URL=ws://127.0.0.1:8765/socket/`).
  The steps run: onboarding; lobby; Add server "Relay Test" localhost:25599; All servers (947,644); a header shot plus hover shots at 657/683/709 (the Realms check); Refresh (657); Edit via the card menu (rename "Relay Edited"); add "Delete Me" (localhost:25598) and delete it (dialog button 589,364); Direct connect localhost:25599 + Enter; join; Respawn; Escape (pause); Disconnect. Each step has probe-ready.
- Run: `python WORK\fair_chain2.py WORK\steps-chain-a7s3.json` (inside `run-a7s3.ps1`, as a background job). It takes its slot through `a_lock.py` (7 GB to start; the newest run stops below 1.5 GB for two 30 s checks).
- Read: `python WORK\tools\a7_leftouts.py WORK\logs\a7s3.log`, the counts, and `WORK\shots\a7s3-*.png`.

## Results
None: the run was stopped before the build finished (above). No fixes were made in A9.

## What JJ's checklist should look at (from A7/A8, for the person testing by hand)
- **Server list** (lobby > All servers): Add server; card right-click > Edit (rename shows on the card and on the home panel); Delete (confirm dialog, "Delete" button); Refresh; Direct connect (address field and status preview) and join.
- **Realms (recipe 170):**
  - No Realms icon left of Refresh in the server-list header. Refresh and Sort shift one slot left; nothing else moves.
  - No Realms group in the lobby and no Realms button on the main menu or the Multiplayer page.
  - The log has `[mods] A8: Minecraft.allowsRealms() is Webcraft's: false` and no `Soft-stubbing unknown class: com/mojang/realmsclient`.
  - Server joins work as before.
- **Seen in A7 on 6 jars:** the three header icon buttons drew as empty boxes (the glyph was missing). The onboarding key capture (A8 KEYSYM port) should bind and name the pressed key correctly.
