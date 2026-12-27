# W3 step 2 probe run s2d (config now seeded into IndexedDB too) (TEST build only: s2bench entries + the test-only zmatcomp cache-entry probe): W3 entries with the BENCH copy of BytecodeGen (entries-build\s2c)
# + E recipes 030/031/032 (read-only, by path). Jars: C2ME worldgen-only test jar + zmatcomp + zconfig, test-only
# zmatcomp config (invocations = 2). Seed world created, 90 s in the world, saved and dumped for the same-seed check.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s2d$($env:W_SFX).html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$E\032-engine-mixin-field-inits.json" --ports "$D\ports" --ports "$H\entries-build\s2c" --gpu "$D\gpu-relocations.json" --tag w3s2d
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = "W3-s2d$($env:W_SFX)"
$env:SEED_FILES = "/config/zmatcomp.mixin.toml=$H\subsets\zmatcomp-test.mixin.toml"
python "$H\tools\w-drive.py" "$OUT\W3-s2d$($env:W_SFX).html" "$H\subsets\s2-wgonly-zmc.json" "$H\logs\drive-s2d.cmd" "$H\logs\drive-s2d$($env:W_SFX).out"
"s2d exit $LASTEXITCODE"
