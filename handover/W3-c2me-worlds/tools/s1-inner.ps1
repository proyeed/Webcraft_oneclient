$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W3-s1'
# W3 step 1 diagnostic (test only): W2-e + full C2ME + zconfig, create the seed world, then dump the server worker's
# JS stack and Java threads while it waits.
python "$H\tools\w-drive.py" "$OUT\W2-e.html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1.cmd" "$H\logs\drive-s1.out"
"s1 exit $LASTEXITCODE"
