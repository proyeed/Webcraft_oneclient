$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W2-d13'
# step 6 bisect (test jar only): W2-e with C2ME without the 4 IO modules and fixes-worldgen-threading (keeps
# chunk-system, scheduling, lighting, general-threading, notickvd), + zconfig
python "$H\tools\w-drive.py" "$OUT\W2-e.html" "$H\subsets\c2me-noB.json" "$H\logs\drive-d13.cmd" "$H\logs\drive-d13.out"
"d13 exit $LASTEXITCODE"
