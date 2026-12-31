$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W2-d5'
# step 6 bisect (test jar only): C2ME without its rewrites-chunk-system module, + zconfig, on W2-d.html
python "$H\tools\w-drive.py" "$OUT\W2-d.html" "$H\subsets\c2me-nochunksystem.json" "$H\logs\drive-d5.cmd" "$H\logs\drive-d5.out"
"d5 exit $LASTEXITCODE"
