$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W2-d11'
# step 6 bisect (test jar only): C2ME without fixes-general-threading-issues and notickvd, + zconfig
python "$H\tools\w-drive.py" "$OUT\W2-d.html" "$H\subsets\c2me-nogenthr-notickvd.json" "$H\logs\drive-d11.cmd" "$H\logs\drive-d11.out"
"d11 exit $LASTEXITCODE"
