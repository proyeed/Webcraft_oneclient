# W3 step 1 diagnostic (TEST build W3-s1c.html = W2-e + E 030/031/032): full C2ME + zconfig, one stack dump with
# the C2ME fiber top-frame object summaries (flowsched queue counts, storage thread queues).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = 'W3-s1d'
python "$H\tools\w-drive.py" "$OUT\W3-s1c.html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1d.cmd" "$H\logs\drive-s1d.out"
"s1d exit $LASTEXITCODE"
