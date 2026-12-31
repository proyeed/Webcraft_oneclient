$ErrorActionPreference='Continue'
$env:LOCK_WAIT='6000'
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\run-html.ps1" "C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B4-v4.html" "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\subsets\s1.json" B5-ctl-v4-s1 -Steps "wait:TitleScreen:240|sleep:10|shot:title|records|tail:120"
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\build-v30.ps1" a2
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\run-full-html.ps1" "C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B5-a2.html" B5-a2-all
"chain a2 done $(Get-Date -Format s)"