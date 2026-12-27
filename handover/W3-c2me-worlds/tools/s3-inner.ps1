# W3 Done-line run s3: all 140 jars, shipping entries (entries\all-entries.json = W+W2+W3) + E 030/031/032 (by path), full console log (VERBOSE equivalent: every console line goes to drive-s3*.out.console), mod records, mod-errors screen shot.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s3$($env:W_SFX).html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$E\032-engine-mixin-field-inits.json" --ports "$D\ports" --ports "$H\entries-build\s3" --gpu "$D\gpu-relocations.json" --tag w3s3
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = "W3-s3$($env:W_SFX)"
python "$H\tools\w-drive.py" "$OUT\W3-s3$($env:W_SFX).html" --all "$H\logs\drive-s3.cmd" "$H\logs\drive-s3$($env:W_SFX).out"
"s3 exit $LASTEXITCODE"
