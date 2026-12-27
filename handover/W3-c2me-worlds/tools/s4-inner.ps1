# W3 step 4 run s4 (s4b and later: TEST build, entries-build\s4c = shipping entries + test-only ModuleEntryPoint probe with the in-browser native vs Java check): shipping entries (W+W2+W3 incl. the ISATarget port) + W3 recipe w3-java-lang-foreign.json + E 030/031/032; C2ME worldgen-only test jar + zmatcomp + zconfig; seed world 90 s: W3 entries with the BENCH copy of BytecodeGen (entries-build\s4)
# + E recipes 030/031/032 (read-only, by path). Jars: C2ME worldgen-only test jar + zmatcomp + zconfig, test-only
# zmatcomp config (invocations = 2). Seed world created, 90 s in the world, saved and dumped for the same-seed check.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s4$($env:W_SFX).html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$E\032-engine-mixin-field-inits.json" --ports "$D\ports" --ports "$H\entries-build\s4c" --gpu "$D\gpu-relocations.json" --tag w3s4 --recipes "$H\recipes\w3-java-lang-foreign.json"
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = "W3-s4$($env:W_SFX)"

python "$H\tools\w-drive.py" "$OUT\W3-s4$($env:W_SFX).html" "$H\subsets\s2-wgonly-zmc.json" "$H\logs\drive-s4.cmd" "$H\logs\drive-s4$($env:W_SFX).out"
"s4 exit $LASTEXITCODE"
