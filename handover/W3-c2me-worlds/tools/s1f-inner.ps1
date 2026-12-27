# W3 step 1 diagnostic (TEST build W3-s1e-slot2.html from run s1e = W3 entries incl. the flowsched WorkerThread port
# + E 030/031/032): full C2ME + zconfig, seed world, two Java stack dumps 30 s apart while it waits after
# "Selecting global world spawn...". No rebuild (same HTML as s1e).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:OUTDIR = "$H\logs\shots"; $env:SHOT_PREFIX = "W3-s1f$($env:W_SFX)"
python "$H\tools\w-drive.py" "$OUT\W3-s1e-slot2.html" "$H\subsets\c2me-only.json" "$H\logs\drive-s1f.cmd" "$H\logs\drive-s1f$($env:W_SFX).out"
"s1f exit $LASTEXITCODE"
