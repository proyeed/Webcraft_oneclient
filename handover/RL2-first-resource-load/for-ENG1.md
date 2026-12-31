# For the owner of ENG1-engine-patch-stage: adding RL2 to the staged engine tree

RL2 did not edit any file in `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage`. To stage it:

1. In `ENG1-engine-patch-stage\src`, run `git apply C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RL2-first-resource-load\RL2-stored-inspect.patch`
   (sha256 `CE46F7DEA7546EDD5E791356550F0417963D575A7C8EE149476B33A2BCC565CF`; `git apply --check` exits 0 on today's tree).
   It touches `WebSaves.java`, `mods/WebMods.java` and `mods/ModJarInspector.java`, and adds `mods/StoredModWrites.java`. It changes no Mojang twin, manifest or pack revision.
2. Regenerate `patches\ENG1-engine.patch` from the tree (or keep RL2 as a second patch that the build applies after `--only checkout`), so that the `checkout` step's "holds ENG1-engine.patch" check still passes.
3. Suggested line for `BUILD.md`'s list:
   - **RL2 (2026-12-28):** `ModJarInspector.inspectStored` + `StoredModWrites`. install()'s `scanStorage` reuses the fold's inspect result for each stored jar when no write reached `/config/mods` in between. It saves about 1 s of pass 1 (estimate). Proof and checks are in `handover\RL2-first-resource-load\HANDOVER.md`. Browser check: pass-1 `WebMods.scanStorage` falls from about 1.4 s to about 0.1 s in a profile, and the `[webmods] installed (...)` line is unchanged.
