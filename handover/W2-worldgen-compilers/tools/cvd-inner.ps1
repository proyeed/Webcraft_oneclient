$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
# 1. W2-c (zmatcomp port, cache fix) with zfastnoise + zfastsurface + zmatcomp + zconfig, seed world
& powershell -NoProfile -File "$H\tools\build-and-drive.ps1" c "$H\subsets\zmatcomp.json" "$H\logs\drive-c.cmd" "$H\logs\drive-c.out"
# 2. second vanilla reopen of the b world (run-to-run feature noise of vanilla 26.3 on this seed)
$env:SEED_SAVE = "$H\saves\b-zfs-seed\parts.json"
$env:SHOT_PREFIX = 'W2-v2'; $env:OUTDIR = "$H\logs\shots"
python "$H\tools\w-drive.py" "$OUT\W2-a.html" --noseed "$H\logs\drive-v2.cmd" "$H\logs\drive-v2.out"
"vanilla 2 exit $LASTEXITCODE"
Remove-Item Env:\SEED_SAVE
# 3. step 6: W2-d (all W2 + W entries, D recipes + E's two) with the 6 worldgen jars, seed world
& powershell -NoProfile -File "$H\tools\build-and-drive-e.ps1" d "$H\subsets\worldgen.json" "$H\logs\drive-d.cmd" "$H\logs\drive-d.out"
