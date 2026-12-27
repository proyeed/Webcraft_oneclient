# W3 step 1 (TEST build): W2-e entries + E recipes 030, 031 and 032 (the world-loading task's engine mixin field-init
# fix, read-only by path). Build W3-s1c.html, then full C2ME + zconfig: create the seed world, two stack dumps with
# the frame probe (are C2ME's mixin fields set?).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s1c.html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$E\032-engine-mixin-field-inits.json" --ports "$D\ports" --ports "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\entries-build\e" --gpu "$D\gpu-relocations.json" --tag w3s1c
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W3-s1c'
python "$H\tools\w-drive.py" "$OUT\W3-s1c.html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1c.cmd" "$H\logs\drive-s1c.out"
"s1c exit $LASTEXITCODE"
