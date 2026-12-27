# W3 step 1 bisect (TEST ONLY, never shipped): W2-e entries + E recipes + test recipe 900 (engine allocator runs mixin
# field initializers). Build W3-s1b.html, then full C2ME + zconfig: create the seed world, dump stacks while it waits.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W3-s1b.html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "$E\030-accessor-ifaces.json" --recipes "$E\031-jso-null-functor.json" --recipes "$H\recipes-test\900-TEST-engine-alloc-mixin-field-inits.json" --ports "$D\ports" --ports "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\entries-build\e" --gpu "$D\gpu-relocations.json" --tag w3s1b
if ($LASTEXITCODE -ne 0) { "build failed $LASTEXITCODE"; exit 1 }
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W3-s1b'
(Get-Content "$H\logs\drive-s1.cmd") -replace 's1-stack', 's1b-stack' -replace 's1-page', 's1b-page' -replace 'shot:s1-', 'shot:s1b-' | Set-Content "$H\logs\drive-s1b.cmd" -Encoding ascii
python "$H\tools\w-drive.py" "$OUT\W3-s1b.html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1b.cmd" "$H\logs\drive-s1b.out"
"s1b exit $LASTEXITCODE"
