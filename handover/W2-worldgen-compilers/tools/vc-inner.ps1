$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:SEED_SAVE = "$H\saves\b-zfs-seed\parts.json"
$env:SHOT_PREFIX = 'W2-v'; $env:OUTDIR = "$H\logs\shots"
python "$H\tools\w-drive.py" "$OUT\W2-a.html" --noseed "$H\logs\drive-v.cmd" "$H\logs\drive-v.out"
"vanilla drive exit $LASTEXITCODE"
Remove-Item Env:\SEED_SAVE
& powershell -NoProfile -File "$H\tools\build-and-drive.ps1" c "$H\subsets\zmatcomp.json" "$H\logs\drive-c.cmd" "$H\logs\drive-c.out"
