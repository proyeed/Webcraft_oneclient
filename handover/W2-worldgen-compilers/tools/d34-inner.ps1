$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"
# step 6 bisect of the world-creation stall on W2-d.html (all W2 + W entries, D + E recipes, built in run cvd)
$env:SHOT_PREFIX = 'W2-d3'
python "$H\tools\w-drive.py" "$OUT\W2-d.html" "$H\subsets\worldgen-noc2me.json" "$H\logs\drive-d3.cmd" "$H\logs\drive-d3.out"
"d3 (no c2me) exit $LASTEXITCODE"
$env:SHOT_PREFIX = 'W2-d4'
python "$H\tools\w-drive.py" "$OUT\W2-d.html" "$H\subsets\c2me-only.json" "$H\logs\drive-d4.cmd" "$H\logs\drive-d4.out"
"d4 (c2me + zconfig) exit $LASTEXITCODE"
