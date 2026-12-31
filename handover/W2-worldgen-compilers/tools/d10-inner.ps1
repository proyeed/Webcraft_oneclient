$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W2-d10'
# step 6 bisect (test jar only): C2ME without its IO modules (fixes-chunkio-threading, opts-chunkio, rewrites-chunk-serializer, rewrites-chunkio), + zconfig
python "$H\tools\w-drive.py" "$OUT\W2-d.html" "$H\subsets\c2me-noio.json" "$H\logs\drive-d10.cmd" "$H\logs\drive-d10.out"
"d10 exit $LASTEXITCODE"
