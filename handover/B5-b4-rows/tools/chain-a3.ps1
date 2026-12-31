$ErrorActionPreference='Continue'
$env:LOCK_WAIT='6000'
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\build-v30.ps1" a3
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\run-final.ps1" "C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B5-a3.html" B5-a3-all
"chain a3 done $(Get-Date -Format s)"