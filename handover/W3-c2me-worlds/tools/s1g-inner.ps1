# W3 step 1 diagnostic (TEST build W3-s1g = all W3 entries + the test-only SingleThreadExecutor probe + E 030/031/032): full C2ME + zconfig, seed world created, entered, 60 s, saved and dumped.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s1g$($env:W_SFX).html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$E\032-engine-mixin-field-inits.json" --ports "$D\ports" --ports "$H\entries-build\s1g" --gpu "$D\gpu-relocations.json" --tag w3s1g
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = "W3-s1g$($env:W_SFX)"
python "$H\tools\w-drive.py" "$OUT\W3-s1g$($env:W_SFX).html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1g.cmd" "$H\logs\drive-s1g$($env:W_SFX).out"
"s1g exit $LASTEXITCODE"
